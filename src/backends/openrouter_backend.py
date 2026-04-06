"""OpenRouter backend implementation.

This module provides an OpenRouter-specific implementation of the ChatBackend protocol.
It wraps the HTTP client and adapts OpenRouter-specific responses to the generic interface.
"""
import httpx
import json
import logging
from typing import AsyncIterator, Optional, Dict, Any

from .base import ChatBackend, ModelInfo, UsageInfo, BackendError


class OpenRouterBackend:
    """OpenRouter implementation of the ChatBackend protocol.
    
    This class wraps the OpenRouter API and conforms to the provider-neutral
    ChatBackend interface. It handles authentication, model management, and
    streaming chat completions.
    
    Example:
        backend = OpenRouterBackend(api_key="sk-or-...")
        async for chunk, usage in backend.stream_chat(messages, model):
            print(chunk, end="")
    """
    
    BASE_URL = "https://openrouter.ai/api/v1"
    PROVIDER_NAME = "openrouter"
    
    def __init__(self, api_key: str, app_name: str = "PydanticAI CLI"):
        """Initialize the OpenRouter backend.
        
        Args:
            api_key: OpenRouter API key
            app_name: Application name for API headers
        """
        self.api_key = api_key
        self.app_name = app_name
        self.client = httpx.AsyncClient(timeout=60.0)
        self._models_cache: Optional[list[ModelInfo]] = None
    
    @property
    def provider_name(self) -> str:
        """Return the provider name."""
        return self.PROVIDER_NAME
    
    async def close(self) -> None:
        """Close the HTTP client."""
        await self.client.aclose()
    
    async def list_models(self, force_refresh: bool = False) -> list[ModelInfo]:
        """List all available models from OpenRouter.
        
        Args:
            force_refresh: If True, bypass cache and fetch fresh data
            
        Returns:
            List of ModelInfo objects
        """
        if self._models_cache and not force_refresh:
            return self._models_cache
        
        try:
            response = await self.client.get(f"{self.BASE_URL}/models")
            response.raise_for_status()
            
            data = response.json()
            models = []
            for m in data.get("data", []):
                pricing = m.get("pricing", {})
                model = ModelInfo(
                    id=m["id"],
                    name=m.get("name", m["id"]),
                    description=m.get("description", ""),
                    context_length=m.get("context_length", 0),
                    prompt_cost=float(pricing.get("prompt", 0)) * 1_000_000,
                    completion_cost=float(pricing.get("completion", 0)) * 1_000_000,
                    provider=self.PROVIDER_NAME,
                    extra={
                        "architecture": m.get("architecture", {}),
                        "top_provider": m.get("top_provider", {}),
                    }
                )
                models.append(model)
            
            self._models_cache = models
            return models
            
        except Exception as e:
            logging.error(f"Failed to fetch models from OpenRouter: {e}")
            return self._models_cache if self._models_cache else []
    
    async def get_model_info(self, model_id: str) -> Optional[ModelInfo]:
        """Get information about a specific model.
        
        Args:
            model_id: The model identifier (e.g., "anthropic/claude-3.5-sonnet")
            
        Returns:
            ModelInfo if found, None otherwise
        """
        models = await self.list_models()
        for model in models:
            if model.id == model_id:
                return model
        return None
    
    async def stream_chat(
        self,
        messages: list[dict[str, str]],
        model: str,
        **kwargs
    ) -> AsyncIterator[tuple[str, Optional[UsageInfo]]]:
        """Stream a chat completion from OpenRouter.
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            model: Model identifier string
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
            
        Yields:
            Tuples of (content_chunk, usage_info)
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": "https://github.com/Fatih0234/pydantic-ai-cli-agent",
            "X-Title": self.app_name,
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            **kwargs
        }
        
        model_info = await self.get_model_info(model)
        
        try:
            async with self.client.stream(
                "POST",
                f"{self.BASE_URL}/chat/completions",
                headers=headers,
                json=payload
            ) as response:
                response.raise_for_status()
                
                async for line in response.aiter_lines():
                    if not line.strip() or not line.startswith("data: "):
                        continue
                    
                    data_str = line[6:]  # Remove "data: " prefix
                    
                    if data_str == "[DONE]":
                        break
                    
                    try:
                        data = json.loads(data_str)
                        
                        # Extract content
                        choices = data.get("choices", [])
                        if choices:
                            delta = choices[0].get("delta", {})
                            content = delta.get("content", "")
                            
                            # Check for usage info (final chunk)
                            usage = None
                            if "usage" in data and model_info:
                                usage_data = data["usage"]
                                usage = UsageInfo(
                                    prompt_tokens=usage_data.get("prompt_tokens", 0),
                                    completion_tokens=usage_data.get("completion_tokens", 0),
                                    model=model
                                )
                                # Calculate costs
                                usage.prompt_cost = (usage.prompt_tokens / 1_000_000) * model_info.prompt_cost
                                usage.completion_cost = (usage.completion_tokens / 1_000_000) * model_info.completion_cost
                                usage.total_cost = usage.prompt_cost + usage.completion_cost
                            
                            if content or usage:
                                yield content, usage
                    
                    except json.JSONDecodeError as e:
                        logging.warning(f"Failed to decode JSON from stream: {data_str[:100]}... Error: {e}")
                        continue
                        
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                raise BackendError(f"Authentication failed: {e}") from e
            elif e.response.status_code == 429:
                raise BackendError(f"Rate limit exceeded: {e}") from e
            raise BackendError(f"API request failed: {e}") from e
        except Exception as e:
            raise BackendError(f"Unexpected error: {e}") from e
    
    async def generate_title(
        self,
        conversation: str,
        model: Optional[str] = None
    ) -> str:
        """Generate a concise title for a conversation.
        
        Args:
            conversation: The conversation text to summarize
            model: Model to use (defaults to claude-3.5-haiku)
            
        Returns:
            A 3-7 word title string
        """
        title_model = model or "anthropic/claude-3.5-haiku"
        
        messages = [
            {
                "role": "system",
                "content": "Generate a concise 3-7 word title for this conversation. "
                          "Only respond with the title, nothing else."
            },
            {
                "role": "user",
                "content": f"Conversation:\n\n{conversation}"
            }
        ]
        
        title = ""
        async for content, _ in self.stream_chat(messages, title_model, stream=False):
            title += content
        
        return title.strip().strip('"').strip("'")
    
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
            model: Model to use (defaults to claude-3.5-haiku)
            
        Returns:
            New memories as markdown text
        """
        memory_model = model or "anthropic/claude-3.5-haiku"
        
        messages = [
            {
                "role": "system",
                "content": "You are extracting important information from a conversation to save as memories. "
                          "Extract: user preferences, ongoing projects, important context, and key facts. "
                          "Format as markdown. Be concise. Only add new information not already in existing memories."
            },
            {
                "role": "user",
                "content": f"Existing memories:\n\n{existing_memories}\n\n"
                          f"New conversation:\n\n{conversation}\n\n"
                          f"Extract new important information to add to memories:"
            }
        ]
        
        memories = ""
        async for content, _ in self.stream_chat(messages, memory_model, stream=False):
            memories += content
        
        return memories.strip()


# For backward compatibility, keep the old names as aliases
OpenRouterClient = OpenRouterBackend
TokenUsage = UsageInfo
