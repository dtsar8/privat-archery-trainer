"""Archery form trainer MVP package."""

from .cli import main
from .history import ShotHistory

__version__ = "0.0.1"

__all__ = ["ShotHistory", "main", "__version__"]
