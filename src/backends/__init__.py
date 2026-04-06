"""LLM Backend implementations for PydanticAI CLI.

This package provides provider-neutral backend implementations for various LLM providers.
The UI layer should only depend on the base protocol, not on specific implementations.

Example:
    from backends import create_backend, ChatBackend
    
    backend = create_backend(settings, os.environ)
    async for chunk, usage in backend.stream_chat(messages, model):
        print(chunk, end="")
"""
from .base import (
    ChatBackend,
    ModelInfo,
    UsageInfo,
    BackendError,
    ModelNotFoundError,
    AuthenticationError,
    RateLimitError,
)
from .factory import create_backend, get_default_settings
from .openrouter_backend import OpenRouterBackend

# PydanticAI is optional - only import if available
try:
    from .pydanticai_backend import PydanticAIBackend
except ImportError:
    PydanticAIBackend = None  # type: ignore

__all__ = [
    # Base protocol and types
    "ChatBackend",
    "ModelInfo",
    "UsageInfo",
    "BackendError",
    "ModelNotFoundError",
    "AuthenticationError",
    "RateLimitError",
    # Factory
    "create_backend",
    "get_default_settings",
    # Implementations
    "OpenRouterBackend",
    "PydanticAIBackend",
]
