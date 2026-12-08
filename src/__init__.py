"""Package initialization for Research Paper Discovery Assistant."""
from .orchestrator import Orchestrator
from .app_interface import AppInterface
from .error_handler import RPDAError

__version__ = "1.0.0"
__all__ = ["Orchestrator", "AppInterface", "RPDAError"]
