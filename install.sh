#!/usr/bin/env bash
# ==============================================================================
# Claude Code Desktop Free Configuration - Installer & Deployer
# ==============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="$HOME/Library/Application Support/Claude"
CLAUDE_3P_DIR="$HOME/Library/Application Support/Claude-3p"
CLI_DIR="$HOME/.claude"
LOCAL_BIN="$HOME/.local/bin"

echo "=========================================================="
echo "  Claude Code Desktop (Free via OmniRoute) Installer"
echo "=========================================================="

# 1. Create target directories & auto-bootstrap
echo "[1/5] Ensuring directories exist..."
mkdir -p "$CLAUDE_3P_DIR/configLibrary"
mkdir -p "$CLI_DIR/skills"
mkdir -p "$LOCAL_BIN"
[ -d "$HOME/projects" ] && mkdir -p "$HOME/projects/.claude/skills" || true

# 2. Backup existing configs
BACKUP_TS="$(date +%Y%m%d_%H%M%S)"
BACKUP_DIR="$HOME/.claude_desktop_backup_$BACKUP_TS"
echo "[2/5] Creating backup at $BACKUP_DIR..."
mkdir -p "$BACKUP_DIR"
[ -f "$CLAUDE_DIR/claude_desktop_config.json" ] && cp "$CLAUDE_DIR/claude_desktop_config.json" "$BACKUP_DIR/claude_desktop_config.1p.json" || true
[ -f "$CLAUDE_3P_DIR/claude_desktop_config.json" ] && cp "$CLAUDE_3P_DIR/claude_desktop_config.json" "$BACKUP_DIR/claude_desktop_config.3p.json" || true
[ -d "$CLAUDE_3P_DIR/configLibrary" ] && cp -r "$CLAUDE_3P_DIR/configLibrary" "$BACKUP_DIR/configLibrary_3p" || true

# 3. Deploy Desktop configs to Claude-3p ONLY (Keeping official Claude untouched)
echo "[3/5] Deploying Claude-3p gateway configuration (Official Claude is untouched)..."
TARGET="$CLAUDE_3P_DIR"
cp "$SCRIPT_DIR/configs/desktop/claude_desktop_config.json" "$TARGET/claude_desktop_config.json"
cp "$SCRIPT_DIR/configs/desktop/developer_settings.json" "$TARGET/developer_settings.json"
cp "$SCRIPT_DIR/configs/desktop/configLibrary/_meta.json" "$TARGET/configLibrary/_meta.json"
cp "$SCRIPT_DIR/configs/desktop/configLibrary/00000000-0000-4000-8000-000000000001.json" "$TARGET/configLibrary/00000000-0000-4000-8000-000000000001.json"
[ -f "$SCRIPT_DIR/configs/desktop/configLibrary/00000000-0000-4000-8000-000000000002.json" ] && cp "$SCRIPT_DIR/configs/desktop/configLibrary/00000000-0000-4000-8000-000000000002.json" "$TARGET/configLibrary/00000000-0000-4000-8000-000000000002.json" || true


# 4. Deploy CLI wrapper scripts
echo "[4/5] Deploying CLI launchers into $LOCAL_BIN..."
cp "$SCRIPT_DIR/bin/claude-omni" "$LOCAL_BIN/claude-omni"
cp "$SCRIPT_DIR/bin/claude-ar" "$LOCAL_BIN/claude-ar"
chmod +x "$LOCAL_BIN/claude-omni" "$LOCAL_BIN/claude-ar"

# 5. Verification & Reload
echo "[5/5] Checking OmniRoute daemon status..."
if lsof -iTCP:20128 -sTCP:LISTEN >/dev/null 2>&1; then
    echo "  -> OmniRoute daemon is active on port 20128 [OK]"
else
    echo "  -> Starting OmniRoute daemon..."
    nohup omniroute > "$HOME/.omniroute/omniroute.log" 2>&1 &
    sleep 2
fi

echo ""
echo "=========================================================="
echo "  Installation Complete!"
echo "=========================================================="
echo "To restart Claude Desktop and apply changes:"
echo "  pkill -9 -f Claude && open -a 'Claude'"
echo ""
echo "To test the setup:"
echo "  $SCRIPT_DIR/test-connection.sh"
echo "=========================================================="
