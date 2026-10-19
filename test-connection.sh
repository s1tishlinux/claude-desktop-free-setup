#!/usr/bin/env bash
# ==============================================================================
# Comprehensive Test & Health Check for Claude Desktop + OmniRoute
# ==============================================================================
set -euo pipefail

GATEWAY_URL="http://localhost:20128"
GATEWAY_KEY="sk-d74b5bb8ab173dc9-6d24a2-1d952929"

echo "=========================================================="
echo "  Claude Desktop + OmniRoute Health Check"
echo "=========================================================="

# Test 1: Check if OmniRoute daemon is running
echo -n "[Test 1/4] OmniRoute daemon listening on port 20128: "
if lsof -iTCP:20128 -sTCP:LISTEN >/dev/null 2>&1; then
    echo "PASS"
else
    echo "FAIL (Port 20128 not active)"
    exit 1
fi

# Test 2: Check Models endpoint with Bearer auth
echo -n "[Test 2/4] Model discovery endpoint (/v1/models): "
MODELS_COUNT=$(curl -s -H "Authorization: Bearer $GATEWAY_KEY" "$GATEWAY_URL/v1/models" | python3 -c "import sys, json; d=json.load(sys.stdin); print(len(d.get('data', [])))" 2>/dev/null || echo "0")
if [ "$MODELS_COUNT" -gt 0 ]; then
    echo "PASS ($MODELS_COUNT models available)"
else
    echo "FAIL (Unable to retrieve models)"
    exit 1
fi

# Test 3: Test live message generation
echo -n "[Test 3/4] Inference completion (/v1/messages): "
REPLY=$(curl -s -X POST "$GATEWAY_URL/v1/messages" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $GATEWAY_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -d '{
    "model": "auto/coding:free",
    "max_tokens": 50,
    "messages": [{"role": "user", "content": "Reply with OK"}]
  }' | python3 -c "import sys, json; d=json.load(sys.stdin); print(d.get('content', [{}])[0].get('text', 'ERROR: ' + str(d))[:60].strip())" 2>/dev/null || echo "ERROR")

if [[ "$REPLY" =~ "OK" ]]; then
    echo "PASS (Response: $REPLY)"
else
    echo "WARN (Response: $REPLY)"
fi

# Test 4: Check Claude Desktop config files
echo -n "[Test 4/4] Desktop 3P config files integrity: "
CONFIG_3P="$HOME/Library/Application Support/Claude-3p/claude_desktop_config.json"
META_3P="$HOME/Library/Application Support/Claude-3p/configLibrary/_meta.json"
PROFILE_3P="$HOME/Library/Application Support/Claude-3p/configLibrary/00000000-0000-4000-8000-000000000001.json"

if [ -f "$CONFIG_3P" ] && [ -f "$META_3P" ] && [ -f "$PROFILE_3P" ]; then
    DEP_MODE=$(python3 -c "import json; print(json.load(open('$CONFIG_3P')).get('deploymentMode'))")
    APPLIED_ID=$(python3 -c "import json; print(json.load(open('$META_3P')).get('appliedId'))")
    CODE_ENABLED=$(python3 -c "import json; print(json.load(open('$PROFILE_3P')).get('isClaudeCodeForDesktopEnabled'))")
    
    if [ "$DEP_MODE" == "3p" ] && [ "$APPLIED_ID" == "00000000-0000-4000-8000-000000000001" ] && [ "$CODE_ENABLED" == "True" ]; then
        echo "PASS (deploymentMode=3p, isClaudeCodeForDesktopEnabled=true)"
    else
        echo "FAIL (Config values mismatch: mode=$DEP_MODE, applied=$APPLIED_ID, code=$CODE_ENABLED)"
        exit 1
    fi
else
    echo "FAIL (Missing config files in Claude-3p)"
    exit 1
fi

echo "=========================================================="
echo "  All systems operational! Claude Code Desktop is ready."
echo "=========================================================="
