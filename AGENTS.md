# PydanticAI CLI Agent

## Project Identity

This is a **PydanticAI coding-agent CLI** - a terminal-based interface for AI-powered coding assistance.

## Architecture Overview

### Frontend: Textual TUI
The Textual-based terminal UI serves as the **frontend shell** - it provides:
- Interactive chat interface
- Settings management
- Chat organization and search
- Real-time streaming responses

### Backend: Provider-Neutral Runtime
The core runtime is **provider-neutral** and inspired by [Pi](https://pi.ai/)'s architecture:
- Abstract `ChatBackend` protocol supports multiple LLM providers
- Currently implements: OpenRouter, PydanticAI (scaffold)
- Designed for future: multi-provider fallback, custom agents, tool integration

### Key Design Principles
1. **Separation of concerns**: UI layer depends only on backend protocol, not implementations
2. **Provider neutrality**: Easy to add new LLM backends without UI changes
3. **Agent-ready**: Scaffolded for future tool-enabled coding agents

## Development Guidelines

### Preferred Approach: Small, Architectural Steps

When contributing or extending:

1. **Prefer incremental changes** over large refactors
2. **Maintain protocol boundaries** - UI should not depend on specific backends
3. **Keep backward compatibility** when possible
4. **Document architectural decisions** in code comments and docs

### Code Organization

```
src/
├── app.py              # Textual TUI (frontend shell)
├── backends/           # Provider-neutral runtime
│   ├── base.py         # ChatBackend protocol
│   ├── factory.py      # Backend creation
│   ├── openrouter_backend.py
│   └── pydanticai_backend.py
├── commands.py         # Command handlers
├── memory.py           # Context/memory management
└── ...
```

### Future Direction

- Complete PydanticAI backend implementation
- Tool-enabled agents with filesystem/shell access
- Approval gates for dangerous actions
- Structured event streaming
- Multi-provider fallback support

## Getting Started

See [README.md](README.md) and [QUICKSTART.md](QUICKSTART.md) for setup instructions.

## Repository

https://github.com/Fatih0234/pydantic-ai-cli-agent
