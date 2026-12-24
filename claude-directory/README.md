# Claude directory package

This folder is the copy of the Xnurta MCP plugin that is submitted to the Claude plugin directory. It holds only what the Claude Code plugin needs: `.claude-plugin/`, `.mcp.json` (OAuth) and `skills/`.

**Do not install from this folder.** To install Xnurta MCP, follow the [README](https://github.com/Xnurta/Xnurta-MCP#readme) at the root of this repository.

**Do not edit files here by hand.** Everything in this folder is copied from the repository root by `tools/sync_claude_directory.py`. Run it after every Skill sync or plugin manifest change, before you push:

```bash
python tools/sync_claude_directory.py
```
