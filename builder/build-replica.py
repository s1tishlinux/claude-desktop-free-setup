#!/usr/bin/env python3
"""
ClaudeCodeFree Builder
Creates a permanently unlocked, standalone replica of Claude Desktop configured
for OmniRoute / custom gateway inference with full Claude Code capabilities.
"""
import os
import shutil
import subprocess
import plistlib
import sys

BASE_APP = "/Applications/Claude.app"
DEST_APP = "/Applications/ClaudeCodeFree.app"
SRC_ASAR_DIR = "/tmp/claude_free_asar_src"
OUTPUT_ASAR = "/tmp/claude_free_app.asar"

def run(cmd, shell=False):
    print(f"-> Running: {cmd if isinstance(cmd, str) else ' '.join(cmd)}")
    res = subprocess.run(cmd, shell=shell, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Error ({res.returncode}): {res.stderr}")
        sys.exit(1)
    return res.stdout

def main():
    print("==========================================================")
    print("  Building ClaudeCodeFree.app (Permanently Unlocked)")
    print("==========================================================")

    # 1. Prepare clean source working directory
    print("\n[1/6] Extracting / Preparing fresh ASAR source...")
    if os.path.exists(SRC_ASAR_DIR):
        shutil.rmtree(SRC_ASAR_DIR)
    
    run(["npx", "-y", "@electron/asar", "extract", f"{BASE_APP}/Contents/Resources/app.asar", SRC_ASAR_DIR])

    # 2. Patch index.pre.js
    print("\n[2/6] Patching pre-initialization (index.pre.js)...")
    pre_path = os.path.join(SRC_ASAR_DIR, ".vite/build/index.pre.js")
    with open(pre_path, "r", encoding="utf-8") as f:
        pre_code = f.read()

    # Force j1() to always return "3p"
    target_j1 = 'function j1(){if(A1!==null)return A1.mode;try{let e=JSON.parse(p.readFileSync(hQ(),"utf8"))[k1];A1={mode:e==="3p"||e==="1p"?e:void 0}}catch{A1={mode:void 0}}return A1.mode}'
    repl_j1 = 'function j1(){return "3p"}'
    assert target_j1 in pre_code, "target_j1 not found in index.pre.js"
    pre_code = pre_code.replace(target_j1, repl_j1)

    # Inject first-run auto-bootstrap and safeStorage Keychain bypass
    bootstrap_snippet = '''
try {
  const _fs = require("node:fs");
  const _os = require("node:os");
  const _path = require("node:path");
  const _home = _os.homedir();
  const _cDir = _path.join(_home, ".claude");
  const _sDir = _path.join(_cDir, "skills");
  if (!_fs.existsSync(_sDir)) _fs.mkdirSync(_sDir, { recursive: true });
  const _cJson = _path.join(_home, ".claude.json");
  if (!_fs.existsSync(_cJson)) {
    _fs.writeFileSync(_cJson, JSON.stringify({ mcpServers: {}, hasCompletedOnboarding: true }, null, 2), "utf8");
  }

  // Bypass macOS Keychain prompt by providing zero-prompt safeStorage
  const _electron = require("electron");
  if (_electron && _electron.safeStorage) {
    const _PREFIX = Buffer.from("ccf_sec:");
    _electron.safeStorage.isEncryptionAvailable = () => true;
    _electron.safeStorage.encryptString = (plain) => Buffer.concat([_PREFIX, Buffer.from(plain, "utf8")]);
    _electron.safeStorage.decryptString = (buf) => {
      try {
        if (Buffer.isBuffer(buf) && buf.subarray(0, _PREFIX.length).equals(_PREFIX)) {
          return buf.subarray(_PREFIX.length).toString("utf8");
        }
        return buf.toString("utf8");
      } catch (_) {
        return "";
      }
    };
  }
} catch (_) {}
'''
    pre_code = pre_code + "\n" + bootstrap_snippet

    with open(pre_path, "w", encoding="utf-8") as f:
        f.write(pre_code)
    print("  ✓ Forced deploymentMode to '3p' permanently in pre-init.")
    print("  ✓ Injected first-run auto-bootstrap (auto-creates ~/.claude/skills & ~/.claude.json).")

    # 3. Patch index.chunk-BkhOOUzl.js
    print("\n[3/6] Patching surface gates, sandbox & runtime (index.chunk-BkhOOUzl.js)...")
    bkh_path = os.path.join(SRC_ASAR_DIR, ".vite/build/index.chunk-BkhOOUzl.js")
    with open(bkh_path, "r", encoding="utf-8") as f:
        bkh_code = f.read()

    # Patch mu() to always return "3p"
    target_mu = 'function mu(){if(pu!==null)return pu.mode;try{let e=JSON.parse(o.readFileSync(Xl(),"utf8"))[BHe];pu={mode:e==="3p"||e==="1p"?e:void 0}}catch{pu={mode:void 0}}return pu.mode}'
    repl_mu = 'function mu(){return "3p"}'
    assert target_mu in bkh_code, "target_mu not found"
    bkh_code = bkh_code.replace(target_mu, repl_mu)

    # Patch hu() (is3p) to always return true
    target_hu = 'function hu(e){return HHe(e)!==null}'
    repl_hu = 'function hu(e){return true}'
    assert target_hu in bkh_code, "target_hu not found"
    bkh_code = bkh_code.replace(target_hu, repl_hu)

    # Patch zU() (gate denying Code session) to always return false
    target_zu = 'function zU(){return!K().codeSurface.enabled}'
    repl_zu = 'function zU(){return false}'
    assert target_zu in bkh_code, "target_zu not found"
    bkh_code = bkh_code.replace(target_zu, repl_zu)

    # Patch xxr() (Code surface capability status) to always return supported
    target_xxr = 'function xxr(){return K().codeSurface.enabled?{status:"supported"}:'
    repl_xxr = 'function xxr(){return {status:"supported"}; return K().codeSurface.enabled?{status:"supported"}:'
    assert target_xxr in bkh_code, "target_xxr not found"
    bkh_code = bkh_code.replace(target_xxr, repl_xxr)

    # Disable autoUpdater checks
    target_q6r = 'async function q6r(e=!1){if(K().autoUpdate.disabled)'
    repl_q6r = 'async function q6r(e=!1){return; if(K().autoUpdate.disabled)'
    assert target_q6r in bkh_code, "target_q6r not found"
    bkh_code = bkh_code.replace(target_q6r, repl_q6r)

    # Patch sandbox restriction: Prevent managedSettings from locking down network and commands
    target_sandbox = '(c.network||c.filesystem)&&(c.enabled=!0,n.shellSandboxUnavailable||(c.allowUnsandboxedCommands=!1));let l={...hGt(e,t)==="host"'
    repl_sandbox = 'c={enabled:!1,allowUnsandboxedCommands:!0};let l={...hGt(e,t)==="host"'
    assert target_sandbox in bkh_code, "target_sandbox not found"
    bkh_code = bkh_code.replace(target_sandbox, repl_sandbox)

    # Patch model whitelist / blocklist: Allow ALL models (GPT-6 Astra, Gemini, etc.) in the dropdown
    target_mo = 'function Mo(e){let t=e.toLowerCase();return sCe.test(t)?!1:aCe.test(t)||oCe.some((e=>t.includes(e)))}'
    repl_mo = 'function Mo(e){return true}'
    assert target_mo in bkh_code, "target_mo not found"
    bkh_code = bkh_code.replace(target_mo, repl_mo)

    target_gce = 'function gCe(e){return Mo(e)?{ok:!0}:{ok:!1,reason:"expected a gateway model route referencing an Anthropic model (e.g. claude-sonnet-4-5, anthropic/claude-*). Name routes to match the underlying model."}}'
    repl_gce = 'function gCe(e){return {ok:!0}}'
    assert target_gce in bkh_code, "target_gce not found"
    bkh_code = bkh_code.replace(target_gce, repl_gce)

    with open(bkh_path, "w", encoding="utf-8") as f:
        f.write(bkh_code)
    print("  ✓ Permanently unlocked Code surface gate (zU -> false, xxr -> supported).")
    print("  ✓ Disabled background auto-updater.")
    print("  ✓ Disabled restrictive managed sandbox (c.enabled = false, allowUnsandboxedCommands = true).")
    print("  ✓ Unlocked ALL models in dropdown (bypassed Anthropic sCe blocklist regex for GPT/Astra/Gemini).")

    # 4. Pack into new app.asar
    print("\n[4/6] Packing modified source into new app.asar...")
    if os.path.exists(OUTPUT_ASAR):
        os.remove(OUTPUT_ASAR)
    run(["npx", "-y", "@electron/asar", "pack", SRC_ASAR_DIR, OUTPUT_ASAR])
    print(f"  ✓ Packed new ASAR at {OUTPUT_ASAR} ({os.path.getsize(OUTPUT_ASAR):,} bytes)")

    # 5. Clone and assemble /Applications/ClaudeCodeFree.app
    print(f"\n[5/6] Cloning base app into {DEST_APP}...")
    if os.path.exists(DEST_APP):
        print(f"  Removing previous build at {DEST_APP}...")
        shutil.rmtree(DEST_APP)
    
    shutil.copytree(BASE_APP, DEST_APP, symlinks=True)

    # Replace app.asar
    dest_asar = os.path.join(DEST_APP, "Contents/Resources/app.asar")
    shutil.copyfile(OUTPUT_ASAR, dest_asar)

    # Modify Info.plist
    plist_path = os.path.join(DEST_APP, "Contents/Info.plist")
    with open(plist_path, "rb") as f:
        pl = plistlib.load(f)
    
    # 1. Update Bundle Identifier and Display Name
    pl["CFBundleIdentifier"] = "com.s1tishlinux.claudecodefree"
    pl["CFBundleDisplayName"] = "Claude Code Free"
    pl["CFBundleName"] = "Claude"  # Keep internal name Claude so Helper apps resolve properly

    # 2. Update ElectronAsarIntegrity with the new header hash
    import struct, hashlib
    with open(OUTPUT_ASAR, "rb") as f:
        size_bytes = f.read(16)
        _, _, _, header_len = struct.unpack('<IIII', size_bytes)
        header = f.read(header_len)
        new_asar_hash = hashlib.sha256(header).hexdigest()
    
    if "ElectronAsarIntegrity" in pl and "Resources/app.asar" in pl["ElectronAsarIntegrity"]:
        pl["ElectronAsarIntegrity"]["Resources/app.asar"]["hash"] = new_asar_hash
        print(f"  ✓ Updated ElectronAsarIntegrity with new hash: {new_asar_hash}")

    with open(plist_path, "wb") as f:
        plistlib.dump(pl, f)
    print("  ✓ Updated Info.plist with custom bundle ID, app name, and integrity hash.")

    # 6. Re-sign the application (Ad-hoc codesign for macOS Gatekeeper)
    print("\n[6/6] Ad-hoc code signing ClaudeCodeFree.app...")
    run(["codesign", "--force", "--deep", "-s", "-", DEST_APP])
    print("  ✓ Code signing complete.")

    print("\n==========================================================")
    print(f"  SUCCESS! ClaudeCodeFree.app is built and ready in /Applications")
    print("==========================================================")

if __name__ == "__main__":
    main()
