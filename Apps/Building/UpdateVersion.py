import hashlib
import subprocess
import json
import sys
import re
import os

# Generate Hash Function based on Contents
def generateFileHash(file_path: str, is_text: bool=False):
    try:
        if not is_text and hasattr(hashlib, "file_digest"):
            with open(file_path, "rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()
        sha_256 = hashlib.sha256()
        chunk_size = 262144
        mode = "r" if is_text else "rb"
        kwargs = {"encoding": "utf-8", "errors": "ignore", "newline": ""} if is_text else {}
        with open(file_path, mode, **kwargs) as f:
            while chunk := f.read(chunk_size): sha_256.update(chunk.encode("utf-8") if is_text else chunk)
        return sha_256.hexdigest()
    except Exception: return None

# Load Version.json
cur_path = os.path.abspath(os.path.join(os.path.dirname(__file__)))
obx_dir = os.path.abspath(os.path.join(cur_path, "..", ".."))
version_json = {
    "version": "2.6.0o",
    "latest_version": "2.6.0o",
    "hashes": {},
    "download_location": "https://github.com/EfazDev/orangeblox/archive/refs/heads/beta.zip"
}
display_names = {
    "Main.py": "Main Bootstrap",
    "RobloxManager.py": "Roblox Manager",
    "Install.py": "Installer",
    "OrangeAPI.py": "Bootstrap API",
    "OrangeBlox.py": "Bootstrap Loader",
    "PyKits.py": "PyKits API",
    "Modules/config.py": "Configuration Module",
    "Modules/menu.py": "Menu Module",
    "Modules/modmanager.py": "Mod Manager Module",
    "Modules/modscripts.py": "Mod Scripts Module",
    "Modules/options/__init__.py": "Menu Options Init Module",
    "Modules/options/extras.py": "Menu Options Extras Module",
    "Modules/options/installers.py": "Menu Options Installers Module",
    "Modules/options/launching.py": "Menu Options Launching Module",
    "Modules/options/link_shortcuts.py": "Link Shortcuts Module",
    "Modules/options/syncing.py": "Menu Options Syncing Module",
    "Modules/pkg.py": "Python Package Module",
    "Modules/printing.py": "Printing/Logging Module",
    "Modules/roblox/__init__.py": "Roblox Init Module",
    "Modules/roblox/events.py": "Roblox Events Module",
    "Modules/roblox/integrations.py": "Roblox Integrations Module",
    "Modules/roblox/launcher.py": "Roblox Launcher Module",
    "Modules/roblox/mods.py": "Roblox Mods Module",
    "Modules/roblox/state.py": "Roblox State Module",
    "Modules/settings.py": "Settings Module",
    "Modules/startup.py": "Startup Module",
    "Modules/utils.py": "Utilities Module",
    "Modules/discord.py": "Discord RPC Module"
}
if os.path.exists(os.path.join(obx_dir, "Version.json")):
    with open(os.path.join(obx_dir, "Version.json"), "r", encoding="utf-8") as f: version_json = json.load(f)

target_ver = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("OBX_VERSION", "")).strip().lstrip("v")
if target_ver and target_ver != version_json.get("version"):
    old_ver = version_json["version"]
    version_json["version"] = target_ver
    version_json["latest_version"] = target_ver
    version_targets = [
        os.path.join(obx_dir, "Main.py"),
        os.path.join(obx_dir, "Install.py"),
        os.path.join(obx_dir, "OrangeAPI.py"),
        os.path.join(obx_dir, "RobloxFastFlagsInstaller.py"),
        os.path.join(obx_dir, "Apps", "Building", "OrangeBlox.py"),
        os.path.join(obx_dir, "Apps", "Building", "Nuitka", "Rebuild.py"),
        os.path.join(obx_dir, "Apps", "Building", "Nuitka", "Info.plist"),
        os.path.join(obx_dir, "Apps", "Building", "Pyinstaller", "OrangeBlox_macOS.spec"),
        os.path.join(obx_dir, "Apps", "Building", "Pyinstaller", "OrangeBlox_macOSIntel.spec"),
        os.path.join(obx_dir, "Apps", "Building", "Clang", "OrangeLoader.mm"),
    ]
    for root, _, files in os.walk(os.path.join(obx_dir, "Modules")):
        for f in files:
            if f.endswith(".py"): version_targets.append(os.path.join(root, f))
    for tf in version_targets:
        if os.path.exists(tf):
            with open(tf, "r", encoding="utf-8") as f: tc = f.read()
            new_tc = tc.replace(f"# v{old_ver}", f"# v{target_ver}").replace(f"| v{old_ver}", f"| v{target_ver}").replace(f'"{old_ver}"', f'"{target_ver}"').replace(f'"v{old_ver}"', f'"v{target_ver}"').replace(f"<string>{old_ver}</string>", f"<string>{target_ver}</string>")
            if new_tc != tc:
                with open(tf, "w", encoding="utf-8") as f: f.write(new_tc)

# Generate Hashes
generated_hash_json = {}
blocked_scripts = ["RobloxFastFlagsInstaller.py"]
for i in os.listdir(obx_dir):
    if i.endswith(".py") and i not in blocked_scripts:
        generated_hash = generateFileHash(os.path.join(obx_dir, i), is_text=True)
        generated_hash_json[i] = generated_hash
mod_dir = os.path.join(obx_dir, "Modules")
for root, dirs, files in os.walk(mod_dir):
    for i in files:
        if i.endswith(".py") and i not in blocked_scripts:
            file_path = os.path.join(root, i)
            rel_path = os.path.relpath(file_path, obx_dir).replace("\\", "/")
            generated_hash = generateFileHash(file_path, is_text=True)
            generated_hash_json[rel_path] = generated_hash
obx_py_file = os.path.join(obx_dir, "Apps", "Building", "OrangeBlox.py")
saving_hash = json.dumps(generated_hash_json)
with open(obx_py_file, "r", encoding="utf-8") as f: ob_contents = f.read()
pattern = r"embedded_signatures\s*=\s*\{.*?\}.*?# Embedded Signatures for Python Scripts"
replacement = f"embedded_signatures = {saving_hash} # Embedded Signatures for Python Scripts"
new_ob_contents = re.sub(pattern, replacement, ob_contents)
with open(obx_py_file, "w", encoding="utf-8") as f: f.write(new_ob_contents)

generated_hash2 = generateFileHash(obx_py_file, is_text=True)
generated_hash_json["OrangeBlox.py"] = generated_hash2
previous_hashes = version_json["hashes"]
version_json["hashes"] = generated_hash_json
if "https://github.com/EfazDev/orangeblox/" in version_json["download_location"]:
    if "beta" in (subprocess.run("git branch --show-current", shell=True, text=True, capture_output=True).stdout) or not version_json["version"].split(".")[2].isdigit():
        version_json["download_location"] = "https://github.com/EfazDev/orangeblox/archive/refs/heads/beta.zip"
    else:
        version_json["download_location"] = "https://github.com/EfazDev/orangeblox/archive/refs/heads/main.zip"

# Edit Version.txt for Windows
with open(os.path.join(obx_dir, "Apps", "Storage", "Version.txt"), "r", encoding="utf-8") as f: version_txt = f.read()
split_vers = version_json["version"].split(".")
letter_version = None
if not split_vers[2].isdigit():
    letter_version = split_vers[2][-1]
    split_vers[2] = "".join(filter(str.isdigit, split_vers[2])) or "0"
version_txt = re.sub(r"\((\d+, \d+, \d+, \d+)\)", f"({split_vers[0]}, {split_vers[1]}, {split_vers[2]}, {ord(letter_version) if letter_version else 0})", version_txt)
version_txt = re.sub(r'StringStruct\("(FileVersion|ProductVersion)",\s*"[^"]*"\)', rf'StringStruct("\1", "{version_json["version"]}")', version_txt)

# Save Files
with open(os.path.join(obx_dir, "Version.json"), "w", encoding="utf-8") as f: json.dump(version_json, f, indent=4)
with open(os.path.join(obx_dir, "Apps", "Storage", "Version.txt"), "w", encoding="utf-8") as f: f.write(version_txt)

# Build README.md
try:
    table_md = "| File | SHA256 Hash |\n| --- | --- |\n"
    for file_key, file_hash in generated_hash_json.items():
        display = display_names.get(file_key, file_key)
        table_md += f"| {display} ({file_key}) | `{file_hash}` |\n" 
    with open(os.path.join(obx_dir, "README.md"), "r", encoding="utf-8") as f:  read_me_contents = f.read()
    pattern = r"(## Hashes)\n+(.*?)\n+(## Credits)"
    replacement = rf"\1\n{table_md}\n\3"
    read_me_contents = re.sub(pattern, replacement, read_me_contents, flags=re.DOTALL)
    with open(os.path.join(obx_dir, "README.md"), "w", encoding="utf-8") as f: f.write(read_me_contents)
except Exception as e: print("Failed to build README.md, ignored.")