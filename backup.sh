#!/usr/bin/env bash
# ==============================================================================
# Pull live configuration from machine back into repository
# ==============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_3P_DIR="$HOME/Library/Application Support/Claude-3p"
CLAUDE_DIR="$HOME/Library/Application Support/Claude"
CLI_DIR="$HOME/.claude"
LOCAL_BIN="$HOME/.local/bin"

echo "Syncing active machine configs into repository..."

# Desktop configs (prefer Claude-3p as primary source)
if [ -d "$CLAUDE_3P_DIR" ]; then
    cp "$CLAUDE_3P_DIR/claude_desktop_config.json" "$SCRIPT_DIR/configs/desktop/" 2>/dev/null || true
    cp "$CLAUDE_3P_DIR/configLibrary/_meta.json" "$SCRIPT_DIR/configs/desktop/configLibrary/" 2>/dev/null || true
    cp "$CLAUDE_3P_DIR/configLibrary/00000000-0000-4000-8000-000000000001.json" "$SCRIPT_DIR/configs/desktop/configLibrary/" 2>/dev/null || true
fi

if [ -f "$CLAUDE_DIR/developer_settings.json" ]; then
    cp "$CLAUDE_DIR/developer_settings.json" "$SCRIPT_DIR/configs/desktop/"
fi

# CLI configs
if [ -f "$CLI_DIR/settings.json" ]; then
    cp "$CLI_DIR/settings.json" "$SCRIPT_DIR/configs/cli/"
fi

# Bin wrappers
[ -f "$LOCAL_BIN/claude-omni" ] && cp "$LOCAL_BIN/claude-omni" "$SCRIPT_DIR/bin/" || true
[ -f "$LOCAL_BIN/claude-ar" ] && cp "$LOCAL_BIN/claude-ar" "$SCRIPT_DIR/bin/" || true

echo "Sync complete! Run 'git status' or 'git diff' to view changes."
