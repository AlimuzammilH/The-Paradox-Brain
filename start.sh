#!/usr/bin/env bash
# Linux:  ./start.sh  for a conversation,  ./start.sh --brain  for the brain in your browser,
#         ./start.sh --mcp-setup  for MCP mode (prints the config for Claude Desktop, Cursor or VS Code).
exec bash "$(dirname "$0")/launch/run.sh" "$@"
