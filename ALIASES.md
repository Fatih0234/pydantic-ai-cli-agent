# Convenient Aliases for PydanticAI CLI

Add these to your shell configuration (~/.bashrc, ~/.zshrc, etc.) for easier access:

```bash
# PydanticAI CLI alias - run from anywhere
alias pai='python /path/to/pydantic-ai-cli-agent/pai.py'

# Or if you have a virtual environment
alias pai='source /path/to/pydantic-ai-cli-agent/venv/bin/activate && python /path/to/pydantic-ai-cli-agent/pai.py'
```

## Quick Setup Example

```bash
# In your shell config file
echo 'alias pai="cd ~/git/pydantic-ai-cli-agent && source venv/bin/activate && python pai.py"' >> ~/.bashrc
source ~/.bashrc

# Now you can run from anywhere:
pai
```

## Alternative: Add to PATH

Make pai.py executable and add to your PATH:

```bash
chmod +x pai.py

# Add to ~/.bashrc or ~/.zshrc
export PATH="$PATH:/path/to/pydantic-ai-cli-agent"

# Now you can run:
pai.py
```
