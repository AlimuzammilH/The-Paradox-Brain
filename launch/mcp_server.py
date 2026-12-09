"""MCP mode: what Claude Desktop, Cursor or VS Code start (the setup prints the exact config). Talks over stdin/stdout."""
import os
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAT = {("Windows", "AMD64"): "windows-x64", ("Darwin", "arm64"): "macos-arm64", ("Darwin", "x86_64"): "macos-x64",
        ("Linux", "x86_64"): "linux-x64"}.get((platform.system(), platform.machine()))
if not PLAT:
    sys.exit(f"No Paradox build for {platform.system()} on {platform.machine()}.")
os.chdir(ROOT)                                  # the settings come from .env in this folder
sys.path.insert(0, str(ROOT / "bin" / PLAT))
for k, v in {"HF_HOME": ROOT / "models", "PARADOX_HOME": ROOT / "data", "PYTHONIOENCODING": "utf-8"}.items():
    os.environ.setdefault(k, str(v))

from paradox.mcp_server import main  # noqa: E402

main()
