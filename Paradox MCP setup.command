#!/usr/bin/env bash
# Double-click on a Mac: sets up MCP mode and prints the config for Claude Desktop, Cursor or VS Code.
exec bash "$(dirname "$0")/launch/run.sh" --mcp-setup
