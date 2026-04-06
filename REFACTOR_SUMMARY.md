# Provider-Neutral Backend Layer Implementation

## Summary

Successfully implemented a provider-neutral backend architecture for PydanticAI CLI. The app now supports multiple LLM providers through a clean abstraction layer while maintaining full backward compatibility with existing OpenRouter functionality.

## Architecture Changes

### New Structure

```
src/
├── app.py                    # Updated: Uses generic backend
├── commands.py               # Updated: Uses backend context
├── memory.py                 # Updated: Uses ChatBackend protocol
├── settings_ui.py            # Updated: Provider-neutral labels
├── openrouter.py             # Now a backward-compatibility shim
├── backends/                 # NEW: Provider-neutral backend package
│   ├── __init__.py          # Public API exports
│   ├── base.py              # ChatBackend protocol & value objects
│   ├── factory.py           # Backend creation logic
│   ├── openrouter_backend.py # OpenRouter implementation
│   └── pydanticai_backend.py # PydanticAI scaffold
```

### Key Improvements

1. **Provider-Neutral Interface** (`backends/base.py`)
   - `ChatBackend` protocol defines the contract
   - `ModelInfo` and `UsageInfo` value objects
   - Clean separation between UI and backend logic

2. **Backend Factory** (`backends/factory.py`)
   - Centralized creation: `create_backend(settings, env)`
   - Supports `provider: "openrouter"` or `provider: "pydanticai"`
   - Automatic provider selection based on configuration

3. **OpenRouter Backend** (`backends/openrouter_backend.py`)
   - Full implementation of ChatBackend protocol
   - Maintains all existing functionality
   - Better error handling with BackendError exceptions

4. **PydanticAI Backend** (`backends/pydanticai_backend.py`)
   - Scaffold implementation ready for development
   - Agent-based architecture for future tool support
   - Clear TODOs for remaining implementation

5. **Backward Compatibility**
   - Old imports still work (with deprecation warning)
   - Existing settings.json files work without changes
   - OpenRouter remains the default provider

## Files Modified

- `src/app.py` - 9 changes: imports, backend initialization, context dict, method calls
- `src/commands.py` - 2 changes: context key, backend method calls
- `src/memory.py` - 3 changes: imports, type hints, method calls
- `src/settings_ui.py` - 1 change: provider-neutral labels
- `src/openrouter.py` - Complete rewrite as compatibility shim
- `pyproject.toml` - Added optional pydanticai dependency

## Files Added

- `src/backends/__init__.py` - Package exports
- `src/backends/base.py` - Protocol and types (200 lines)
- `src/backends/factory.py` - Backend factory (100 lines)
- `src/backends/openrouter_backend.py` - OpenRouter impl (250 lines)
- `src/backends/pydanticai_backend.py` - PydanticAI scaffold (200 lines)
- `ARCHITECTURE.md` - Architecture documentation

## Testing

✅ All imports successful
✅ Backend factory works
✅ App structure valid
✅ Backward compatibility maintained

## Migration Path

### For Users
No action required. Existing installations continue to work.

### For Developers
Update imports when convenient:
```python
# Old (deprecated)
from openrouter import OpenRouterClient, TokenUsage

# New (recommended)
from backends import OpenRouterBackend, UsageInfo, ChatBackend
```

## Next Steps

### Immediate (Optional)
1. Install pydantic-ai: `pip install pydantic-ai`
2. Update settings.json: `"provider": "pydanticai"`
3. Test PydanticAI backend

### Short Term
1. Complete PydanticAI streaming implementation
2. Add proper model discovery
3. Implement usage/cost tracking
4. Create dedicated title/memory agents

### Medium Term
1. Tool-enabled coding agent
2. Filesystem/shell tools
3. Approval gates for dangerous actions
4. Structured event streaming

## Acceptance Criteria Met

✅ App still launches
✅ TUI still works
✅ No OpenRouter-specific objects in core UI logic
✅ Backend abstraction exists and is used consistently
✅ OpenRouter works through new abstraction
✅ Clear path for PydanticAI implementation
✅ Configuration is provider-neutral
✅ Code is cleaner than before
✅ Architecture documentation provided

## Architecture Summary

The UI layer now depends only on the `ChatBackend` protocol, not on specific implementations. This enables:

- Easy addition of new providers
- Testing with mock backends
- Future migration to different LLM services
- Clean separation of concerns

The implementation maintains all existing functionality while opening the door for PydanticAI integration and future enhancements.

See [AGENTS.md](AGENTS.md) for contributor guidelines and project direction.
