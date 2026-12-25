"""Procedural tile generation via wave function collapse with adjacency constraints, built from scratch."""

from .wfc import WaveFunctionCollapseError, collapse

__version__ = "0.1.0"

__all__ = ["collapse", "WaveFunctionCollapseError"]
