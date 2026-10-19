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

    with open(pre_path, "w", encoding="utf-8") as f:
        f.write(pre_code)
    print("  ✓ Forced deploymentMode to '3p' permanently in pre-init.")

    # 3. Patch index.chunk-BkhOOUzl.js
    print("\n[3/6] Patching surface gates & runtime (index.chunk-BkhOOUzl.js)...")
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

    with open(bkh_path, "w", encoding="utf-8") as f:
        f.write(bkh_code)
    print("  ✓ Permanently unlocked Code surface gate (zU -> false, xxr -> supported).")
    print("  ✓ Disabled background auto-updater.")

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
