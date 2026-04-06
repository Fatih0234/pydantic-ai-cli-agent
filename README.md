# PydanticAI CLI

A terminal-based AI coding-agent CLI with persistent memory and intelligent context management.

**This project is in extremely early development. Things will break, UIs will change, and chats might not be forward compatible. Don't expect this to be perfect.**

## Features

- 🖥️ **Beautiful TUI** - Clean terminal interface built with Textual
- 💾 **Persistent Chats** - All conversations saved with UUID-based filenames
- 🧠 **Smart Memory** - AI automatically extracts and remembers important context
- 📊 **Cost Tracking** - Real-time token usage and cost monitoring
- 🗂️ **Folder Organization** - Organize chats into folders with `/move`
- 🔀 **Chat Branching** - Create alternate timelines with `/branch`
- 🗜️ **Context Compression** - Summarize long conversations with `/compact`
- 🔍 **Full-text Search** - Search across all your chats with `/search`
- 🎯 **Dynamic Titles** - Auto-generated and updated chat titles
- 🔧 **Model Switching** - Change models mid-conversation with `/switch`
- 🔌 **Provider-Neutral** - Support for multiple LLM providers (OpenRouter, PydanticAI)

## Installation

### Quick Start (Recommended)

```bash
# Clone the repository
git clone https://github.com/Fatih0234/pydantic-ai-cli-agent.git
cd pydantic-ai-cli-agent

# Create virtual environment (recommended, especially on Arch Linux)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -e .

# Set up your API key
cp .env.example .env
# Edit .env and add your OpenRouter API key
nano .env  # or use your preferred editor

# Run the CLI (it auto-generates config on first run)
python pai.py
```

### Optional: PydanticAI Support

To use PydanticAI as the backend:

```bash
pip install -e ".[pydanticai]"
```

Then update `settings.json`:

```json
{
  "provider": "pydanticai",
  "default_model": "openai:gpt-4o"
}
```

## Configuration

**API Key Setup:**
- Get your API key from [OpenRouter](https://openrouter.ai/keys)
- Add it to `.env` file: `OPENROUTER_API_KEY=your_key_here`
- Never commit your `.env` file to version control (it's in `.gitignore`)

On first run, the CLI will automatically:
- Create `settings.json` with default configuration (no API key stored here for security)
- Set up required directories (`chats/`, `context/`)
- Generate default system prompt and memories files

You can also configure your API key through the UI with `Ctrl+,` (Settings).

## Architecture

This project uses a provider-neutral backend architecture inspired by [Pi](https://pi.ai/). See [ARCHITECTURE.md](ARCHITECTURE.md) for details.

The Textual TUI serves as a frontend shell, while the core runtime is provider-neutral and designed for future tool-enabled coding agents.

## License

0BSD License - see [LICENSE](LICENSE) for details.

## Contributing

Contributions welcome! Please feel free to submit issues and pull requests.

See [AGENTS.md](AGENTS.md) for contributor guidelines and project direction.

## Acknowledgments

- Built with [Textual](https://textual.textualize.io/) - amazing TUI framework
- Powered by [OpenRouter](https://openrouter.ai/) - unified LLM API
- Inspired by [Pi](https://pi.ai/) - provider-neutral agent architecture
