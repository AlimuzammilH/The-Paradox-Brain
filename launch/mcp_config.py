"""Prints the MCP config for this folder (and saves it as mcp-config.json), after fetching the judging model once so
the first question asked through MCP doesn't wait on a large download."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
server = {"command": sys.executable, "args": [str(ROOT / "launch" / "mcp_server.py")]}
config = {"mcpServers": {"paradox-brain": server}}
text = json.dumps(config, indent=2)
(ROOT / "mcp-config.json").write_text(text + "\n", encoding="utf-8")

if os.environ.get("PARADOX_SKIP_PREFETCH") != "1":
    print("Fetching the judging model (first time only, about 1 GB)...", flush=True)
    from paradox.nli import NLI
    NLI().contradiction("It is raining.", "It is not raining.")

print("""
MCP mode is ready. Add this to your MCP client's config file:

  Claude Desktop:  Settings > Developer > Edit Config   (claude_desktop_config.json)
  Cursor:          Settings > MCP > Add new MCP server  (~/.cursor/mcp.json)
  VS Code:         .vscode/mcp.json  (there the top key is "servers" instead of "mcpServers")

If the file already has an "mcpServers" section, add only the "paradox-brain" entry to it.
Then restart the client. Paradox answers with the model set in .env in this folder.
""")
print(text)
print(f"\n(Also saved as {ROOT / 'mcp-config.json'})")
