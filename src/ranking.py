"""Ranking module for reranking retrieval results."""
from typing import List, Dict

from .logging_utils import logger


class RankingResult:
    """Represents a ranked result."""

    def __init__(self, chunk_id: str, doc_id: str, content: str, score: float, rank: int):
        """
        Initialize ranking result.

        Args:
            chunk_id: Chunk identifier
            doc_id: Document ID
            content: Chunk content
            score: Relevance score
            rank: Ranking position
        """
        self.chunk_id = chunk_id
        self.doc_id = doc_id
        self.content = content
        self.score = score
        self.rank = rank

    def __repr__(self) -> str:
        return f"RankingResult(rank={self.rank}, chunk={self.chunk_id}, score={self.score:.3f})"


class Ranker:
    """Reranks retrieval results based on various criteria."""

    def __init__(self, citation_graph: Dict = None):
        """
        Initialize ranker.

        Args:
            citation_graph: Optional graph of citations between documents
        """
        self.citation_graph = citation_graph or {}

    def rerank_by_relevance(
        self, results: List, weights: Dict[str, float] = None
    ) -> List[RankingResult]:
        """
        Rerank results using weighted combination of signals.

        Args:
            results: List of RetrievalResult objects
            weights: Weights for different ranking signals

        Returns:
            List of RankingResult objects, reranked and ordered
        """
        if not results:
            return []

        # Default weights
        weights = weights or {
            "relevance": 0.6,
            "recency": 0.2,
            "diversity": 0.2,
        }

        ranked = []
        for idx, result in enumerate(results):
            # Normalize relevance score (already 0-1)
            relevance_score = result.score

            # Recency: earlier results get higher score
            recency_score = 1.0 - (idx / max(len(results), 1))

            # Diversity: penalize similar documents (simple heuristic)
            diversity_score = self._calculate_diversity(result, results[:idx])

            # Combined score
            combined_score = (
                weights.get("relevance", 0.6) * relevance_score
                + weights.get("recency", 0.2) * recency_score
                + weights.get("diversity", 0.2) * diversity_score
            )

            ranked_result = RankingResult(
                chunk_id=result.chunk_id,
                doc_id=result.doc_id,
                content=result.content,
                score=combined_score,
                rank=len(ranked) + 1,
            )
            ranked.append(ranked_result)

        # Sort by score
        ranked.sort(key=lambda x: x.score, reverse=True)

        # Update ranks
        for idx, result in enumerate(ranked):
            result.rank = idx + 1

        logger.debug(f"Reranked {len(ranked)} results")
        return ranked

    def rerank_by_citations(self, results: List) -> List[RankingResult]:
        """
        Rerank results based on citation connections.

        Args:
            results: List of RetrievalResult objects

        Returns:
            List of RankingResult objects with citation-based scores
        """
        ranked = []

        for idx, result in enumerate(results):
            # Base score from retrieval
            base_score = result.score

            # Citation boost: check if document is cited by others
            citation_count = self._count_citations(result.doc_id)
            citation_boost = min(0.2, citation_count * 0.05)  # Cap at 0.2

            # Combined score
            combined_score = base_score + citation_boost

            ranked_result = RankingResult(
                chunk_id=result.chunk_id,
                doc_id=result.doc_id,
                content=result.content,
                score=combined_score,
                rank=idx + 1,
            )
            ranked.append(ranked_result)

        # Sort by score
        ranked.sort(key=lambda x: x.score, reverse=True)

        for idx, result in enumerate(ranked):
            result.rank = idx + 1

        logger.debug(f"Applied citation reranking to {len(ranked)} results")
        return ranked

    def _calculate_diversity(self, result, previous_results: List) -> float:
        """
        Calculate diversity score (avoid similar documents).

        Args:
            result: Current result
            previous_results: Results already ranked

        Returns:
            Diversity score (0-1)
        """
        if not previous_results:
            return 1.0

        # Simple: penalize if same document as previous result
        same_doc_count = sum(1 for r in previous_results if r.doc_id == result.doc_id)
        diversity_penalty = same_doc_count * 0.1

        return max(0.0, 1.0 - diversity_penalty)

    def _count_citations(self, doc_id: str) -> int:
        """
        Count how many times a document is cited.

        Args:
            doc_id: Document identifier

        Returns:
            Citation count
        """
        if doc_id not in self.citation_graph:
            return 0

        return len(self.citation_graph[doc_id])

    def filter_by_score(
        self, results: List[RankingResult], min_score: float = 0.1
    ) -> List[RankingResult]:
        """
        Filter ranked results by minimum score threshold.

        Args:
            results: List of RankingResult objects
            min_score: Minimum acceptable score

        Returns:
            Filtered list of results
        """
        filtered = [r for r in results if r.score >= min_score]
        logger.debug(f"Filtered {len(results)} results to {len(filtered)} above score {min_score}")
        return filtered

    def normalize_scores(self, results: List[RankingResult]) -> List[RankingResult]:
        """
        Normalize scores to 0-1 range.

        Args:
            results: List of RankingResult objects

        Returns:
            Results with normalized scores
        """
        if not results:
            return results

        scores = [r.score for r in results]
        max_score = max(scores) if scores else 1.0
        min_score = min(scores) if scores else 0.0

        for result in results:
            if max_score > min_score:
                result.score = (result.score - min_score) / (max_score - min_score)
            else:
                result.score = 0.0

        return results
