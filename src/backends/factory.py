"""Backend factory for creating provider-specific LLM backends.

This module provides a centralized way to create and configure LLM backends
based on application settings and environment variables.
"""
import os
import logging
from typing import Mapping, Optional

from .base import ChatBackend
from .openrouter_backend import OpenRouterBackend


def create_backend(
    settings: dict,
    env: Optional[Mapping[str, str]] = None
) -> ChatBackend:
    """Create and configure an LLM backend based on settings.
    
    This factory function reads the provider configuration from settings
    and environment variables, then creates the appropriate backend instance.
    
    Args:
        settings: Application settings dictionary
        env: Optional environment variable mapping (defaults to os.environ)
        
    Returns:
        Configured ChatBackend instance
        
    Raises:
        ValueError: If required configuration is missing
        BackendError: If backend creation fails
        
    Example:
        settings = {
            "provider": "openrouter",
            "default_model": "anthropic/claude-3.5-sonnet"
        }
        backend = create_backend(settings, os.environ)
    """
    if env is None:
        env = os.environ
    
    # Determine which provider to use
    provider = settings.get("provider", "openrouter").lower()
    
    if provider == "openrouter":
        return _create_openrouter_backend(settings, env)
    elif provider == "pydanticai":
        return _create_pydanticai_backend(settings, env)
    else:
        raise ValueError(f"Unknown provider: {provider}. "
                        f"Supported providers: openrouter, pydanticai")


def _create_openrouter_backend(
    settings: dict,
    env: Mapping[str, str]
) -> OpenRouterBackend:
    """Create an OpenRouter backend instance.
    
    Args:
        settings: Application settings
        env: Environment variables
        
    Returns:
        Configured OpenRouterBackend
        
    Raises:
        ValueError: If API key is not configured
    """
    # Get API key from environment variable (preferred) or settings
    api_key = env.get("OPENROUTER_API_KEY")
    
    if not api_key:
        # Check legacy settings key for backward compatibility
        api_key = settings.get("openrouter_api_key")
    
    if not api_key:
        logging.warning("No OPENROUTER_API_KEY found in environment or settings. "
                       "Set it in .env file or settings.")
        # Allow creation with dummy key - user will get error when trying to send messages
        api_key = "MISSING_API_KEY_SET_IN_ENV"
    
    # Create backend
    backend = OpenRouterBackend(api_key=api_key)
    
    logging.info(f"Created OpenRouter backend")
    return backend


def _create_pydanticai_backend(
    settings: dict,
    env: Mapping[str, str]
) -> ChatBackend:
    """Create a PydanticAI backend instance.
    
    Args:
        settings: Application settings
        env: Environment variables
        
    Returns:
        Configured PydanticAIBackend
        
    Raises:
        ValueError: If required configuration is missing
        ImportError: If pydantic-ai is not installed
    """
    try:
        from .pydanticai_backend import PydanticAIBackend
    except ImportError as e:
        raise ImportError(
            "PydanticAI backend requires the 'pydantic-ai' package. "
            "Install it with: pip install pydantic-ai"
        ) from e
    
    # Get API key from environment
    api_key = env.get("OPENAI_API_KEY") or env.get("ANTHROPIC_API_KEY")
    
    if not api_key:
        logging.warning("No API key found for PydanticAI backend. "
                       "Set OPENAI_API_KEY or ANTHROPIC_API_KEY in .env")
        api_key = "MISSING_API_KEY"
    
    # Get default model
    default_model = settings.get("default_model", "openai:gpt-4o")
    
    # Create backend
    backend = PydanticAIBackend(
        api_key=api_key,
        default_model=default_model
    )
    
    logging.info(f"Created PydanticAI backend with model {default_model}")
    return backend


def get_default_settings() -> dict:
    """Get default settings for a new installation.
    
    Returns:
        Dictionary with default settings
    """
    return {
        "provider": "openrouter",
        "default_model": "anthropic/claude-3.5-sonnet",
        "title_update_interval": 300,
        "memory_update_interval": 600,
        "max_memory_entries_in_context": 10,
        "keybindings": {
            "quit": "ctrl+q",
            "new_chat": "ctrl+n",
            "search_chats": "ctrl+f",
            "toggle_sidebar": "ctrl+b",
            "send_message": "ctrl+enter",
            "clear_input": "ctrl+u",
            "show_help": "ctrl+h",
            "show_models": "ctrl+m",
            "show_settings": "ctrl+,"
        },
        "ui": {
            "show_timestamps": True,
            "syntax_theme": "monokai",
            "sidebar_width": 30,
            "theme": "textual-dark"
        }
    }
