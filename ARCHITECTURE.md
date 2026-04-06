# PydanticAI CLI Architecture: Provider-Neutral Backend Layer

## Summary

This document describes the architecture of PydanticAI CLI, which supports multiple LLM providers through a provider-neutral backend abstraction layer inspired by [Pi](https://pi.ai/).

## Architecture Overview

### Before (OpenRouter-Only)

```
┌─────────────────────────────────────┐
│           CLIApp                    │
│  ┌───────────────────────────────┐  │
│  │      Textual TUI Layer        │  │
│  └───────────────────────────────┘  │
│              │                      │
│              ▼                      │
│  ┌───────────────────────────────┐  │
│  │    OpenRouterClient (HTTP)   │  │
│  └───────────────────────────────┘  │
└─────────────────────────────────────┘
```

### After (Provider-Neutral)

```
┌─────────────────────────────────────┐
│           CLIApp                    │
│  ┌───────────────────────────────┐  │
│  │      Textual TUI Layer        │  │
│  └───────────────────────────────┘  │
│              │                      │
│              ▼                      │
│  ┌───────────────────────────────┐  │
│  │      ChatBackend (Protocol)    │  │
│  └───────────────────────────────┘  │
│              │                      │
│     ┌────────┴────────┐             │
│     ▼                 ▼             │
│ ┌──────────┐    ┌──────────┐        │
│ │OpenRouter│    │PydanticAI│        │
│ │ Backend  │    │ Backend  │        │
│ └──────────┘    └──────────┘        │
└─────────────────────────────────────┘
```

## Key Components

### 1. Backend Package (`src/backends/`)

The provider-neutral backend package:

```
src/backends/
├── __init__.py              # Public API exports
├── base.py                  # Protocol and value objects
├── factory.py               # Backend creation logic
├── openrouter_backend.py    # OpenRouter implementation
└── pydanticai_backend.py    # PydanticAI implementation (scaffold)
```

### 2. Provider-Neutral Interface (`base.py`)

The `ChatBackend` protocol defines the contract:

- `stream_chat()` - Stream chat responses
- `list_models()` - List available models
- `get_model_info()` - Get model details
- `generate_title()` - Generate conversation titles
- `extract_memories()` - Extract memories from conversations
- `close()` - Cleanup resources

Value objects:
- `ModelInfo` - Model metadata (id, name, pricing, etc.)
- `UsageInfo` - Token usage and cost tracking

### 3. Backend Factory (`factory.py`)

Centralized backend creation:

```python
from backends import create_backend

backend = create_backend(settings, os.environ)
```

Supports:
- `provider: "openrouter"` - Uses OpenRouter API
- `provider: "pydanticai"` - Uses PydanticAI (requires `pip install pydantic-ai`)

### 4. Component Integration

#### `app.py`
- Uses `create_backend()` for initialization
- Context dict passes `"backend"` instead of provider-specific keys

#### `commands.py`
- Updated to use `context["backend"]`
- All commands work with generic backend interface

#### `memory.py`
- Uses `ChatBackend` protocol type hint
- Memory extraction through backend abstraction

#### `settings_ui.py`
- Provider-neutral labels
- Maintains backward compatibility with existing settings

### 5. Backward Compatibility

The old `openrouter.py` module still exists as a shim:

```python
# Old import (still works, but deprecated)
from openrouter import OpenRouterClient, TokenUsage

# New import (recommended)
from backends import OpenRouterBackend, UsageInfo
```

## Configuration

### Settings Format

```json
{
  "provider": "openrouter",
  "default_model": "anthropic/claude-3.5-sonnet",
  "title_update_interval": 300,
  "memory_update_interval": 600,
  "max_memory_entries_in_context": 10,
  "ui": {
    "theme": "textual-dark"
  }
}
```

### Environment Variables

- `OPENROUTER_API_KEY` - For OpenRouter backend
- `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` - For PydanticAI backend

## Migration Guide

### For Users

1. **No action required** - Existing `settings.json` files continue to work
2. The app will default to `provider: "openrouter"` if not specified
3. API keys remain in `.env` file (not stored in settings.json)

### For Developers

#### Import Changes

```python
# Old (deprecated)
from openrouter import OpenRouterClient, TokenUsage

# New
from backends import OpenRouterBackend, UsageInfo, ChatBackend
```

#### Backend Access

```python
# Old
self.openrouter.chat_completion(messages, model)

# New
self.backend.stream_chat(messages, model)
```

#### Context Dict

```python
# Old
context = {
    "openrouter": self.openrouter,
    ...
}

# New
context = {
    "backend": self.backend,
    ...
}
```

## PydanticAI Backend Status

The `PydanticAIBackend` is currently a **scaffold implementation**:

- ✅ Basic structure and interface compliance
- ✅ Agent initialization
- ⚠️ Streaming support (placeholder implementation)
- ⚠️ Model listing (static list)
- ⚠️ Title generation (basic implementation)
- ⚠️ Memory extraction (basic implementation)

To use PydanticAI:

```bash
pip install pydantic-ai
```

Then update `settings.json`:

```json
{
  "provider": "pydanticai",
  "default_model": "openai:gpt-4o"
}
```

## Future Enhancements

### Short Term

1. Complete PydanticAI streaming implementation
2. Add proper model discovery for PydanticAI
3. Add usage/cost tracking for PydanticAI
4. Create utility agents for title/memory tasks

### Medium Term

1. Tool-enabled coding agent with filesystem/shell tools
2. Approval gates for dangerous actions
3. Structured event streaming
4. Provider-specific model catalogs

### Long Term

1. Multi-provider fallback support
2. Custom agent definitions in settings
3. Plugin system for custom backends
4. Test coverage for backend adapters

## Testing

Run the app to verify everything works:

```bash
python pai.py
```

Test imports:

```python
from backends import create_backend, ChatBackend, ModelInfo, UsageInfo
from backends.openrouter_backend import OpenRouterBackend
```

## Files

- `src/app.py` - TUI application using generic backend
- `src/commands.py` - Commands using backend context
- `src/memory.py` - Memory management with ChatBackend protocol
- `src/settings_ui.py` - Provider-neutral settings UI
- `src/openrouter.py` - Backward compatibility shim
- `pyproject.toml` - Optional pydanticai dependency

## Backend Package

- `src/backends/__init__.py` - Package exports
- `src/backends/base.py` - Protocol and value objects
- `src/backends/factory.py` - Backend creation
- `src/backends/openrouter_backend.py` - OpenRouter implementation
- `src/backends/pydanticai_backend.py` - PydanticAI scaffold

## Design Principles

- ✅ App launches successfully
- ✅ TUI works correctly
- ✅ No provider-specific objects in core UI logic
- ✅ Backend abstraction used consistently
- ✅ OpenRouter works through new abstraction
- ✅ Clear path for PydanticAI implementation
- ✅ Configuration is provider-neutral
- ✅ Clean separation of concerns
- ✅ Migration notes provided

## Philosophy

The UI layer depends only on the `ChatBackend` protocol, not on specific implementations. This enables:

- Easy addition of new providers
- Testing with mock backends
- Future migration to different LLM services
- Clean separation of concerns
- Foundation for tool-enabled coding agents

See [AGENTS.md](AGENTS.md) for contributor guidelines and project direction.
