"""OpenRouter client module (backward compatibility shim).

This module re-exports from the new backends package for backward compatibility.
New code should import directly from backends or backends.openrouter_backend.

Deprecated: Import from backends module instead:
    from backends import OpenRouterBackend, ModelInfo, UsageInfo
"""
import warnings

# Re-export from new location
from .backends.openrouter_backend import (
    OpenRouterBackend as OpenRouterClient,
    ModelInfo,
    UsageInfo as TokenUsage,
)

# Issue deprecation warning
warnings.warn(
    "Importing from 'openrouter' module is deprecated. "
    "Import from 'backends' or 'backends.openrouter_backend' instead.",
    DeprecationWarning,
    stacklevel=2
)

__all__ = ["OpenRouterClient", "ModelInfo", "TokenUsage"]
