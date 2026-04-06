"""Provider-neutral backend interface for LLM operations.

This module defines the abstract interface that all LLM backends must implement.
The UI layer should only depend on this interface, not on specific provider implementations.
"""
from typing import AsyncIterator, Optional, Protocol, runtime_checkable
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ModelInfo:
    """Information about an LLM model.
    
    Provider-agnostic representation of model capabilities and pricing.
    """
    id: str
    name: str
    description: str
    context_length: int
    # Pricing per million tokens (optional, may not be available for all providers)
    prompt_cost: float = 0.0
    completion_cost: float = 0.0
    # Provider-specific metadata
    provider: str = "unknown"
    extra: dict = None
    
    def __post_init__(self):
        if self.extra is None:
            self.extra = {}


@dataclass 
class UsageInfo:
    """Token usage and cost information.
    
    Tracks resource consumption for a single request or aggregated session.
    """
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    # Cost in USD (optional, may not be available for all providers)
    prompt_cost: float = 0.0
    completion_cost: float = 0.0
    total_cost: float = 0.0
    # Additional metadata
    model: Optional[str] = None
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        self.total_tokens = self.prompt_tokens + self.completion_tokens
        self.total_cost = self.prompt_cost + self.completion_cost


@runtime_checkable
class ChatBackend(Protocol):
    """Protocol defining the interface for LLM chat backends.
    
    All provider implementations (OpenRouter, PydanticAI, etc.) must conform to this interface.
    The UI layer interacts only with objects satisfying this protocol.
    
    Example:
        backend: ChatBackend = create_backend(settings, env)
        async for chunk, usage in backend.stream_chat(messages, model):
            print(chunk, end="")
    """
    
    @property
    def provider_name(self) -> str:
        """Return the name of this provider (e.g., 'openrouter', 'pydanticai')."""
        ...
    
    async def stream_chat(
        self,
        messages: list[dict[str, str]],
        model: str,
        **kwargs
    ) -> AsyncIterator[tuple[str, Optional[UsageInfo]]]:
        """Stream a chat response from the LLM.
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            model: Model identifier string
            **kwargs: Provider-specific options (temperature, max_tokens, etc.)
            
        Yields:
            Tuples of (content_chunk, usage_info).
            Usage info is typically only present in the final chunk.
            
        Raises:
            BackendError: If the API request fails
        """
        ...
    
    async def list_models(self, force_refresh: bool = False) -> list[ModelInfo]:
        """List available models from this provider.
        
        Args:
            force_refresh: If True, bypass cache and fetch fresh data
            
        Returns:
            List of ModelInfo objects describing available models
        """
        ...
    
    async def get_model_info(self, model_id: str) -> Optional[ModelInfo]:
        """Get information about a specific model.
        
        Args:
            model_id: The model identifier string
            
        Returns:
            ModelInfo if found, None otherwise
        """
        ...
    
    async def generate_title(
        self,
        conversation: str,
        model: Optional[str] = None
    ) -> str:
        """Generate a concise title for a conversation.
        
        Args:
            conversation: The conversation text to summarize
            model: Optional model to use (defaults to provider's utility model)
            
        Returns:
            A 3-7 word title string
        """
        ...
    
    async def extract_memories(
        self,
        conversation: str,
        existing_memories: str,
        model: Optional[str] = None
    ) -> str:
        """Extract important information from a conversation to add to memories.
        
        Args:
            conversation: The conversation text to analyze
            existing_memories: Current memories to avoid duplication
            model: Optional model to use (defaults to provider's utility model)
            
        Returns:
            New memories as markdown text
        """
        ...
    
    async def close(self) -> None:
        """Clean up resources (close connections, etc.).
        
        Should be called when the application shuts down.
        """
        ...


class BackendError(Exception):
    """Base exception for backend-related errors."""
    pass


class ModelNotFoundError(BackendError):
    """Raised when a requested model is not found."""
    pass


class AuthenticationError(BackendError):
    """Raised when authentication fails."""
    pass


class RateLimitError(BackendError):
    """Raised when rate limits are exceeded."""
    pass
