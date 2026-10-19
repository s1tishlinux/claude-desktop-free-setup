# Claude Code Desktop Free Architecture

## Overview

Claude Desktop (version 2.42+ on macOS) contains native support for **Third-Party (3P) Inference Gateways**. Under 3P mode, the application can route all inference (Chat, Cowork, and Code) to a custom API gateway such as **OmniRoute** (`http://localhost:20128`) or **AgentRouter** instead of requiring a paid Anthropic cloud subscription.

---

## 1. 1P vs. 3P Mode Mechanics

Claude Desktop’s internal bootloader (`index.pre.js` and `index.chunk-BkhOOUzl.js` inside `app.asar`) implements a strict separation between 1P and 3P modes:

| Dimension | 1P Mode (Default Anthropic) | 3P Mode (Gateway / Custom) |
|---|---|---|
| **`userData` Path** | `~/Library/Application Support/Claude` | `~/Library/Application Support/Claude-3p` |
| **Authentication** | Anthropic OAuth / Session Cookies | Gateway API Key / Bearer Token |
| **Configuration File** | `Claude/claude_desktop_config.json` | `Claude-3p/claude_desktop_config.json` |
| **Profile Storage** | N/A | `Claude-3p/configLibrary/` |
| **Code Tab Licensing** | Paid subscription required | Unlocked via `isClaudeCodeForDesktopEnabled: true` |

### User Data Path Migration (`lQ()` function)
When Claude launches, the Electron pre-initialization script checks `deploymentMode`:
```javascript
function lQ() {
    if (process.env.CLAUDE_USER_DATA_DIR) return T.app.getPath("userData");
    let e = T.app.getPath("userData");
    return e.endsWith("-3p") ? e : `${e}-3p`;
}
```
If `deploymentMode: "3p"` is declared in `claude_desktop_config.json`, the app immediately remounts its entire `userData` folder to `Claude-3p`.

---

## 2. Unlocking the Code Tab (`</> Code`)

In standard mode, clicking the `</>` icon displays:
> *"Ship features, not lines — Get Claude Code"*

This is controlled by the internal surface gate check:
```javascript
function zU() {
    return !K().codeSurface.enabled;
}
function $_r() {
    if (zU()) throw Error("Code sessions have been disabled by your organization.");
}
```
where `K().codeSurface.enabled` maps directly to the profile key:
```json
"isClaudeCodeForDesktopEnabled": true
```

When this flag is enabled in the active profile and the provider is configured as a `gateway`, Claude Desktop boots directly into the full multi-pane Code workspace with:
1. **File Tree & Git Changes Inspector**
2. **Unified Diff Editor**
3. **Embedded Interactive zsh Terminals** (`Terminal 1`, `Terminal 2`)
4. **Session History & Worktree Switcher**

---

## 3. Configuration Directory Layout

```
~/Library/Application Support/Claude-3p/
├── claude_desktop_config.json       # Master config (deploymentMode: "3p")
├── developer_settings.json          # DevTools & diagnostic flags
└── configLibrary/
    ├── _meta.json                   # Active profile pointer (appliedId)
    └── 00000000-0000-4000-8000-000000000001.json   # OmniRoute profile
```

### Profile Configuration Schema (`00000000-0000-4000-8000-000000000001.json`):
```json
{
  "inferenceProvider": "gateway",
  "inferenceGatewayBaseUrl": "http://localhost:20128",
  "inferenceCredentialKind": "static",
  "inferenceGatewayApiKey": "sk-d74b5bb8ab173dc9-6d24a2-1d952929",
  "inferenceGatewayAuthScheme": "bearer",
  "modelDiscoveryEnabled": false,
  "isClaudeCodeForDesktopEnabled": true,
  "coworkTabEnabled": true,
  "chatTabEnabled": true,
  "inferenceModels": [
    { "name": "kiro/claude-sonnet-5", "labelOverride": "Claude Sonnet 5 (Fastest Coding)" },
    { "name": "opencode/gpt-6-astra", "labelOverride": "GPT-6 Astra (Flagship Reasoning)" },
    { "name": "auto/best-coding", "labelOverride": "Auto Best Coding (Smart Auto)" },
    { "name": "auto/claude-opus", "labelOverride": "Claude Opus (Heavy Reasoning)" },
    { "name": "gemini/gemini-2.5-pro", "labelOverride": "Gemini 2.5 Pro (Deep Analysis)" }
  ]
}
```

> **Note on Base URL:** The `inferenceGatewayBaseUrl` must be `http://localhost:20128` (without `/v1`). The desktop client internally appends `/v1/messages` and `/v1/models`. Adding `/v1` causes double-path 404 errors (`/v1/v1/messages`).
