# Claude Code Desktop Free Configuration & Tools

This repository contains the complete configuration, scripts, and documentation to run **Claude Desktop** and **Claude Code CLI** 100% free using local AI gateways (**OmniRoute** / **AgentRouter**) without requiring an Anthropic subscription or encountering paywalls.

---

## 🚀 Quick Start

### 1. One-Click Install / Restore
To install or restore these settings onto your Mac:
```bash
git clone https://github.com/<your-username>/claude-desktop-free-setup.git
cd claude-desktop-free-setup
chmod +x *.sh bin/*
./install.sh
```

### 2. Verify Everything is Working
Run the automated test suite:
```bash
./test-connection.sh
```

### 3. Launch Claude Desktop
```bash
pkill -9 -f Claude && open -a "Claude"
```
Claude Desktop will open directly into the unlocked **`</> Code` tab** and show **`Gateway`** active at the bottom left.

---

## 📂 Repository Structure

```
.
├── README.md                      # Overview & usage guide
├── install.sh                     # Automated installer / deployer to live locations
├── backup.sh                      # Pulls active machine configs into the repository
├── test-connection.sh             # 4-stage health check & inference verification
├── configs/
│   ├── desktop/                   # Target: ~/Library/Application Support/Claude-3p/
│   │   ├── claude_desktop_config.json
│   │   ├── developer_settings.json
│   │   └── configLibrary/
│   │       ├── _meta.json
│   │       └── 00000000-0000-4000-8000-000000000001.json
│   └── cli/                       # Target: ~/.claude/
│       └── settings.json
├── bin/                           # Target: ~/.local/bin/
│   ├── claude-omni                # Launches Claude CLI routed to OmniRoute
│   └── claude-ar                  # Launches Claude CLI routed to AgentRouter
└── docs/
    └── ARCHITECTURE.md            # In-depth technical breakdown of 1P vs 3P and internal gates
```

---

## 📍 Exact Target File Locations on macOS

| Component | Target Location on macOS | Description |
|---|---|---|
| **Master Desktop Config** | `~/Library/Application Support/Claude-3p/claude_desktop_config.json` | Configures `deploymentMode: "3p"` and tool flags |
| **Developer Settings** | `~/Library/Application Support/Claude/developer_settings.json` | Enables DevTools inspection |
| **Profile Metadata** | `~/Library/Application Support/Claude-3p/configLibrary/_meta.json` | Declares active profile pointer (`appliedId`) |
| **OmniRoute Profile** | `~/Library/Application Support/Claude-3p/configLibrary/00000000-0000-4000-8000-000000000001.json` | Gateway URL, bearer auth, and surface flags |
| **CLI Settings** | `~/.claude/settings.json` | CLI base URL and model overrides |
| **CLI Omni Launcher** | `~/.local/bin/claude-omni` | Shell wrapper for terminal Claude with OmniRoute |
| **CLI AgentRouter Launcher** | `~/.local/bin/claude-ar` | Shell wrapper for terminal Claude with AgentRouter |

---

## 🛠️ CLI Usage

You can also use Claude Code in the terminal with free models:

```bash
# Run Claude Code CLI via OmniRoute
claude-omni

# Or run with a specific free model
ANTHROPIC_MODEL="auto/coding:free" claude-omni

# Switch CLI profiles using llmctl
llmctl switch omni
llmctl profile set auto-coding-free
```

---

## 🔄 Syncing Machine Changes Back to Git

Whenever you adjust settings or add new profiles in Claude Desktop, pull the latest changes into this repo with:
```bash
./backup.sh
git add .
git commit -m "Update Claude Desktop gateway configuration"
git push
```

---

## ❓ Troubleshooting

### "Couldn't load configuration" or "Couldn't update saved configurations"
- Check that `_meta.json` in `~/Library/Application Support/Claude-3p/configLibrary/` has a valid `appliedId` that matches an existing JSON file in that folder.
- Ensure `appliedId` is a 36-character UUID (e.g. `00000000-0000-4000-8000-000000000001`).

### Code tab displays "Get Claude Code"
- Ensure `isClaudeCodeForDesktopEnabled` is set to `true` in your profile JSON.
- Verify `deploymentMode` is set to `"3p"` in `~/Library/Application Support/Claude-3p/claude_desktop_config.json`.
- Fully quit Claude (`pkill -9 -f Claude`) and restart.
