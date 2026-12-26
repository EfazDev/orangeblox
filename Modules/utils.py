# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0n
# 

import os
import shutil
import json
import sys
import tempfile
import subprocess
import platform
import datetime
import logging
import hashlib
import typing
import time
import zlib
import re
import concurrent.futures
from urllib.parse import unquote, urlparse

from Modules.pkg import *
from Modules.printing import *
import Modules.config as cf

# Variables
_cached_config_mtime = 0.0
_last_loaded_config = {}
RE_SEMVER = re.compile(r'^\d+\.\d+\.\d+$')
RE_PYVER = re.compile(r'^\d+\.\d+\.\d+(a\d+|b\d+|rc\d+)?$')
RE_ORANGE_IMPORT = re.compile(r'^(import OrangeAPI|from OrangeAPI)', flags=re.MULTILINE)
MODULES_TO_REDIRECT = ("RobloxFastFlagsInstaller", "RobloxManager", "PipHandler", "PyKits", "Install", r"Modules(?:\.\w+)?", "Main", "builtins")
REDIRECT_PATTERN = re.compile(r'^(import|from)\s+(' + '|'.join(MODULES_TO_REDIRECT) + r')\b', flags=re.MULTILINE)
MANIFEST_RULES = {
    "name": (str, None, None), "version": (str, 10, None), "mod_script": (bool, None, None),
    "list_in_normal_mods": (bool, None, None), "mod_script_supports": (str, None, RE_SEMVER),
    "mod_script_end_support": (str, None, RE_SEMVER), "mod_script_end_support_reasoning": (str, 250, None),
    "python_version": (str, None, RE_PYVER)
}
CODESIGN_EXCLUDE_DIRS = (
    "Frameworks",
    "Resources/Assets.car",
    "Resources/BuiltInPlugins",
    "Resources/content",
    "Resources/ExtraContent",
    "Resources/PlatformContent",
    "Resources/StudioContent",
    "Resources/StudioFonts",
    "Resources/shaders",
    "Resources/CloseButton.png",
    "Resources/CloseButton@2x.png",
    "Resources/CloseButtonPressed.png",
    "Resources/CloseButtonPressed@2x.png",
    "Resources/PushBackButton.png",
    "Resources/PushBackButton@2x.png",
    "Resources/PushBackButtonPressed.png",
    "Resources/PushBackButtonPressed@2x.png",
    "Resources/RobloxVersion.json",
    "MacOS/ClientSettings"
)
TYPE_MAP = {"str": str, "str_local": str, "path": str, "int": int, "float": (int, float), "dict": dict, "bool": bool, "list": list}

# Basic Functions
def isYes(text: str): return text.strip().lower() in cf._YES
def isNo(text: str): return text.strip().lower() in cf._NO
def isRequestClose(text: str): return text.strip().lower() in ("exit", "exit()")
def makedirs(a: str): os.makedirs(a, mode=0o755, exist_ok=True)

# Awaiting Functions
if os.name == "nt":
    import msvcrt
    import ctypes
    def getNextKeyboardKey():
        key = msvcrt.getch()
        if key in (b'\x00', b'\xe0'):
            sub_key = msvcrt.getch()
            is_shift = bool(ctypes.windll.user32.GetAsyncKeyState(0x10) & 0x8000)
            if sub_key == b'H': return '_shift_up' if is_shift else '_up'
            elif sub_key == b'P': return '_shift_down' if is_shift else '_down'    
            elif sub_key == b'K': return '_shift_left' if is_shift else '_left'
            elif sub_key == b'M': return '_shift_right' if is_shift else '_right'
        elif key in (b'\r', b'\n'): return '_enter'
        elif key == b'\x03': raise KeyboardInterrupt
        elif key == b'\x08': return '_backspace'
        elif key == b'*': return '*'
        elif b'0' <= key <= b'9': return key.decode('utf-8')
        return None
else:
    import tty
    import termios
    import select
    def getNextKeyboardKey():
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd) 
            select.select([fd], [], [])
            data = os.read(fd, 1024)
            if b'\x1b[1;2A' in data: return '_shift_up'
            if b'\x1b[1;2B' in data: return '_shift_down'
            if b'\x1b[1;2C' in data: return '_shift_right'
            if b'\x1b[1;2D' in data: return '_shift_left'
            if b'\x1b[A' in data: return '_up'
            if b'\x1b[B' in data: return '_down'
            if b'\x1b[C' in data: return '_right'
            if b'\x1b[D' in data: return '_left'
            if b'\r' in data or b'\n' in data: return '_enter'
            if b'\x03' in data: raise KeyboardInterrupt
            if b'\x7f' in data or b'\x08' in data: return '_backspace'
            if b'*' in data: return '*'
            if len(data) == 1 and b'0' <= data <= b'9': return data.decode('utf-8')
        finally: termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return None
def copyFile(pa, de):
    try:
        if os.path.exists(pa):
            destination_folder = f"{os.path.dirname(de)}"
            if os.path.exists(os.path.join(cf.cur_path, "ExportMode")):
                destination_dir = os.path.join(cf.cur_path, "ExportMode", os.path.dirname(de))
                if not os.path.exists(destination_dir):
                    makedirs(destination_dir)
                    printDebugMessage(f"Created directory: {destination_dir}")
                destination_path = os.path.join(cf.cur_path, "ExportMode", de)
                a = shutil.copy(pa, destination_path)
            if not os.path.exists(destination_folder):
                makedirs(destination_folder)
                printDebugMessage(f"Created directory: {destination_folder}")
            a = shutil.copy(pa, de)
            printDebugMessage(f"Copied File: {os.path.realpath(pa).replace(cf.cur_path, f'.')} => {os.path.realpath(de).replace(cf.cur_path, f'.')}")
            return a
        else:
            printDebugMessage(f"File not found: {os.path.realpath(pa)}")
            return None
    except Exception:
        printDebugMessage(f"Error transferring file: \n{trace()}")
        return None
def formatSize(size_bytes):
    if size_bytes == 0: return ts("0 Bytes")
    size_units = ["Bytes", "KB", "MB", "GB", "TB"]
    unit_index = 0
    while size_bytes >= 1024 and unit_index < len(size_units) - 1: size_bytes /= 1024; unit_index += 1
    return f"{size_bytes:.2f} {size_units[unit_index]}"
def getPathSize(paths, formatWithAbbreviation=True):
    if isinstance(paths, str): paths = [paths]
    total_size = 0
    scandir = os.scandir
    for p in paths:
        try: st = os.stat(p)
        except OSError: continue
        mode = st.st_mode & 0o170000
        if mode == 0o100000:
            total_size += st.st_size
            continue
        if mode != 0o040000: continue
        stack = [p]
        pop = stack.pop
        append = stack.append
        while stack:
            current = pop()
            try:
                with scandir(current) as it:
                    for entry in it:
                        if entry.is_file(follow_symlinks=False): total_size += entry.stat(follow_symlinks=False).st_size
                        elif entry.is_dir(follow_symlinks=False): append(entry.path)
            except OSError: pass
    return formatSize(total_size) if formatWithAbbreviation else total_size
def getFolderSize(folder_path, formatWithAbbreviation=True): return getPathSize([folder_path], formatWithAbbreviation)
def getFileSize(files, formatWithAbbreviation=True): return getPathSize(files, formatWithAbbreviation)
def getRobloxLogFolderSize(static=False):
    log_path = None
    if cf.main_os == "Darwin": log_path = os.path.join(os.path.expanduser("~"), "Library", "Logs", "Roblox")
    elif cf.main_os == "Windows": log_path = os.path.join(rbx.windows_dir, "logs")
    if log_path and os.path.exists(log_path): return getPathSize([log_path], formatWithAbbreviation=not static)
    return 0 if static else ts("0 Bytes")
def returnSettingsPList():
    base = os.path.join(os.path.expanduser("~"), "Library", "Preferences")
    legacy = os.path.join(base, "dev.efaz.robloxbootstrap.plist")
    current = os.path.join(base, "dev.efaz.orangeblox.plist")
    if os.path.exists(legacy): os.remove(legacy)
    return current
def readJSONFile(path, listExpected=False):
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = json.load(f)
            expected_type = list if listExpected else dict
            return content if isinstance(content, expected_type) else None
    except Exception: return None
def checkSyncFolder(path: typing.Optional[str]=None):
    sync_folder = path if path else cf.main_config.get("EFlagOrangeBloxSyncDir")
    return sync_folder and os.path.exists(sync_folder) and os.path.isdir(sync_folder) and not os.path.samefile(sync_folder, os.path.join(cf.cur_path)) and os.path.exists(os.path.join(sync_folder, "Configuration.json")) and os.path.exists(os.path.join(sync_folder, "Mods"))
def displayNotification(title="Unknown Title", message="Unknown Message"):
    try: cf.notification_socket.send("OrangeBloxAppNotification", {"title": title, "message": message, "authorization": cf.socket_authorization})
    except Exception: printErrorMessage(f"There was an error sending a notification. Error: \n{trace()}")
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
def extractMods(zip_files_to_extract, remove_files: bool=False):
    mods_dir = os.path.join(cf.mods_folder, "Mods")
    def extract_mod_zip(mod_path):
        file = os.path.basename(mod_path)
        dow_tar = os.path.join(mods_dir, file.split(".")[0])
        makedirs(dow_tar)
        zip_extract = cf.pip_class.unzipFile(
            mod_path, dow_tar, 
            look_for=["Manifest.json", "ModScript.py", "content", "ExtraContent"], 
            either=True, check=True
        )
        if remove_files and zip_extract.returncode == 0:
            try: os.remove(mod_path)
            except OSError: pass
    if zip_files_to_extract:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor: executor.map(extract_mod_zip, zip_files_to_extract)
def _hasExtraPythonFiles(root_dir: str) -> bool:
    stack = [root_dir]
    scandir = os.scandir
    while stack:
        current = stack.pop()
        try:
            with scandir(current) as it:
                for entry in it:
                    name = entry.name
                    if entry.is_file(follow_symlinks=False):
                        if name.endswith(".py") and name not in ("ModScript.py", ".ModScript_cached.py"): return True
                    elif entry.is_dir(follow_symlinks=False): stack.append(entry.path)
        except OSError: pass
    return False
def generateModsManifest():
    generated_manifest = {}
    mods_dir = os.path.join(cf.mods_folder, "Mods")
    if not os.path.exists(mods_dir): return generated_manifest
    enabled_mod_config = cf.main_config.setdefault("EFlagEnabledMods", {})
    if not isinstance(enabled_mod_config, dict): enabled_mod_config = cf.main_config["EFlagEnabledMods"] = {}
    zip_files = []
    dir_entries = []
    with os.scandir(mods_dir) as entries:
        for e in entries:
            if e.is_file() and e.name.endswith(".zip"): zip_files.append(e.path)
            elif e.is_dir(): dir_entries.append((e.name, e.path))
    if zip_files:
        extractMods(zip_files, remove_files=True)
        with os.scandir(mods_dir) as entries: dir_entries = [(e.name, e.path) for e in entries if e.is_dir()]
    is_darwin = cf.main_os == "Darwin"
    is_windows = cf.main_os == "Windows"
    event_detections = [(pe, va.get("detection")) for pe, va in rbx.roblox_event_info.items() if va.get("detection")]
    for i, mod_path in dir_entries:
        manifest_path = os.path.join(mod_path, "Manifest.json")
        mod_script_path = os.path.join(mod_path, "ModScript.py")
        mod_info = {
            "name": i, "id": i, "version": "1.0.0", "mod_script": False,
            "mod_script_path": "", "mod_script_supports": "1.0.0",
            "mod_script_end_support": "99.99.99", "mod_script_end_support_reasoning": "",
            "mod_script_supports_operating_system": True, "mod_script_hash": "00000000000000000000000000",
            "manifest_path": "",
            "both_supported": os.path.exists(os.path.join(mod_path, "PlayerStudioSupported")),
            "is_studio_mod": os.path.exists(os.path.join(mod_path, "StudioMod")),
            "list_in_normal_mods": True, "enabled": enabled_mod_config.get(i, False),
            "permissions": [], "python_modules": [], "python_version": "3.0.0"
        }
        if os.path.isfile(manifest_path):
            res_json = readJSONFile(manifest_path)
            if res_json:
                for k, (t, max_len, regex) in MANIFEST_RULES.items():
                    val = res_json.get(k)
                    if isinstance(val, t) and (not max_len or len(val) < max_len) and (not regex or regex.match(val)): mod_info[k] = val
                for lst_key, target_key in (("mod_script_requirements", "permissions"), ("python_modules", "python_modules")):
                    raw_lst = res_json.get(lst_key)
                    if isinstance(raw_lst, list): mod_info[target_key].extend(x for x in raw_lst if isinstance(x, str))
                if (is_darwin and res_json.get("mod_script_does_not_support_macos")) or (is_windows and res_json.get("mod_script_does_not_support_windows")): mod_info["mod_script_supports_operating_system"] = False
                if res_json.get("is_studio_mod"): mod_info["is_studio_mod"] = True
                if res_json.get("player_studio_support"): mod_info["both_supported"] = True
                mod_info["manifest_path"] = manifest_path
        if os.path.isfile(mod_script_path) and not os.path.islink(mod_script_path):
            perms = mod_info["permissions"]
            if "allowAccessingPythonFiles" not in perms and _hasExtraPythonFiles(mod_path): mod_info["mod_script"] = False
            else:
                with open(mod_script_path, "r", encoding="utf-8") as f: org_content = f.read()
                perm_set = set(perms)
                for pe, det in event_detections:
                    if det in org_content and pe not in perm_set:
                        perms.append(pe)
                        perm_set.add(pe)
                if "EfazRobloxBootstrapAPI" in org_content and mod_info["mod_script_supports"] < "1.3.0": mod_info["mod_script_supports"] = "1.3.0"
                elif "OrangeAPI" in org_content and mod_info["mod_script_supports"] < "2.0.0": mod_info["mod_script_supports"] = "2.0.0"
                ms_contents = RE_ORANGE_IMPORT.sub(r'#\1', org_content)
                ms_contents = (
                    ms_contents.replace("EfazRobloxBootstrapAPI", "OrangeAPI")
                    .replace("from OrangeAPI import OrangeAPI;", "import OrangeAPI as orange; OrangeAPI = orange.OrangeAPI();")
                    .replace(" = OrangeAPI()", " = OrangeAPI")
                )
                ms_contents = REDIRECT_PATTERN.sub(r'\1 OrangeAPI', ms_contents)
                if ms_contents != org_content:
                    with open(mod_script_path, "w", encoding="utf-8") as f: f.write(ms_contents)
                mod_info["mod_script_path"] = mod_script_path
                mod_info["mod_script_hash"] = generateFileHash(mod_script_path, is_text=True)
        else: mod_info["mod_script"] = False
        generated_manifest[i] = mod_info
    return generated_manifest
def generateModOrder():
    raw_order = cf.main_config.get("EFlagEnabledModOrder")
    if not isinstance(raw_order, list): raw_order = []
    mods_manifest = generateModsManifest()
    filtered_order = []
    seen = set()
    for m in raw_order:
        if m not in seen and m in mods_manifest and mods_manifest[m].get("enabled", False):
            filtered_order.append(m)
            seen.add(m)
    for mod_id, mod_inf in mods_manifest.items():
        if mod_id not in seen and mod_inf.get("enabled", False):
            filtered_order.append(mod_id)
            seen.add(mod_id)
    cf.main_config["EFlagEnabledModOrder"] = filtered_order
    return filtered_order
def _getMainConfigPath():
    if cf.main_os == "Darwin": return returnSettingsPList()
    return os.path.join(cf.cur_path, "Configuration.json")
def _ensureConfigInstance():
    if not isinstance(cf.main_config, cf.Configuration):
        raw_data = dict(cf.main_config) if isinstance(cf.main_config, dict) else {}
        cf.main_config = cf.Configuration(raw_data)
    if cf.main_config._sync_func is None: cf.main_config._sync_func = _syncConfigIfModified
def _syncConfigIfModified():
    cfg_path = _getMainConfigPath()
    try: mtime = os.path.getmtime(cfg_path)
    except OSError: return
    if mtime != cf.main_config._cached_mtime:
        current_raw = cf.main_config.raw_copy()
        dirty_keys = {
            k: v for k, v in current_raw.items()
            if _last_loaded_config.get(k) != v
        }
        getSettings()
        if dirty_keys: cf.main_config.update(dirty_keys)
def getSettings(updating: bool=False):
    global _cached_config_mtime, _last_loaded_config
    _ensureConfigInstance()
    cfg_path = _getMainConfigPath()
    current_mtime = os.path.getmtime(cfg_path) if os.path.exists(cfg_path) else 0.0
    loaded_dict = {}
    if cf.main_os == "Darwin":
        if os.path.exists(cfg_path):
            app_configuration = cf.plist_class.readPListFile(cfg_path)
            loaded_dict = app_configuration.get("Configuration") or {}
    else:
        if os.path.exists(cfg_path):
            with open(cfg_path, "rb") as f:
                raw_bytes = f.read()
            if raw_bytes[:1] in (b"{", b"[", b" ", b"\t", b"\r", b"\n"):
                try: loaded_dict = json.loads(raw_bytes)
                except Exception: loaded_dict = json.loads(zlib.decompress(raw_bytes))
            else:
                try: loaded_dict = json.loads(zlib.decompress(raw_bytes))
                except Exception: loaded_dict = json.loads(raw_bytes)
    if not updating and loaded_dict.get("EFlagUseConfigurationWebServer") == True and loaded_dict.get("EFlagConfigurationWebServerURL"):
        try:
            req = cf.requests.get(
                loaded_dict.get("EFlagConfigurationWebServerURL") + cf.requests.format_params({"script": "main"}),
                headers={
                    "X-Bootstrap-Version": cf.current_version["version"],
                    "X-Python-Version": platform.python_version(),
                    "X-Authorization-Key": loaded_dict.get("EFlagConfigurationAuthorizationKey", "")
                }
            )
            if req.ok:
                for i, v in req.json.items():
                    flag_type = cf.flag_types.get(i)
                    if flag_type and "_local" not in flag_type and not flag_type.startswith("path"): loaded_dict[i] = v
        except Exception: pass
    flag_types = cf.flag_types
    cleaned_dict = {}
    for i, v in loaded_dict.items():
        ft = flag_types.get(i)
        if not ft: continue
        target_key = i
        while ft in flag_types: target_key = ft; ft = flag_types[ft]
        if ft == "path":
            if isinstance(v, str) and os.path.exists(v): cleaned_dict[target_key] = v
        elif ft in TYPE_MAP and isinstance(v, TYPE_MAP[ft]):
            if not (ft in ("int", "float") and isinstance(v, bool)): cleaned_dict[target_key] = v
    _cached_config_mtime = current_mtime
    cf.main_config.load_state(cleaned_dict, current_mtime)
    if not updating: _last_loaded_config = json.loads(json.dumps(cleaned_dict))
    return cf.main_config
def saveSettings():
    global _cached_config_mtime, _last_loaded_config
    _ensureConfigInstance()
    respo = {"saved_normally": False, "sync_success": False}
    config_lock = PyKits.Lock(generateFileKey("ConfigWriteLock"))
    config_lock.acquire(timeout=2.0)
    try:
        before_edit = cf.main_config.raw_copy()
        mod_flags_set = set(cf.modified_flags_from_mod_scripts)
        dirty_keys = {
            k: v for k, v in before_edit.items()
            if k not in mod_flags_set and _last_loaded_config.get(k) != v
        }
        removed_keys = (set(_last_loaded_config.keys()) - set(before_edit.keys())) - mod_flags_set
        getSettings(updating=True)
        merged = cf.main_config.raw_copy()
        for k in removed_keys: merged.pop(k, None)
        merged.update(dirty_keys)
        new_dict = {}
        flag_types = cf.flag_types
        for k, v in merged.items():
            flag_type = flag_types.get(k)
            if flag_type is None: continue
            target_key = k
            canon_type = flag_type
            while canon_type in flag_types: target_key = canon_type; canon_type = flag_types[canon_type]
            expected_py_type = TYPE_MAP.get(canon_type)
            if expected_py_type and isinstance(v, expected_py_type):
                if canon_type in ("int", "float") and isinstance(v, bool): continue
                if canon_type == "path" and not os.path.exists(v): continue
                new_dict[target_key] = v
        cfg_path = _getMainConfigPath()
        if new_dict.get("EFlagDisableAutosaveToInstallation") != True and checkSyncFolder(new_dict.get("EFlagOrangeBloxSyncDir")):
            sync_cfg = os.path.join(new_dict.get("EFlagOrangeBloxSyncDir"), "Configuration.json")
            if os.path.exists(sync_cfg):
                with open(sync_cfg, "w", encoding="utf-8") as f: json.dump(new_dict, f, indent=4)
                respo["sync_success"] = True
            else: printErrorMessage("Bootstrap Sync is not supported since the original unextracted directory is not found.")
        if cf.main_os == "Darwin":
            app_configuration = cf.plist_class.readPListFile(cfg_path) if os.path.exists(cfg_path) else {}
            app_configuration["InstalledAppPath"] = os.path.realpath(os.path.join(cf.macos_app_path, "../") + "/")
            app_configuration["Configuration"] = new_dict
            cf.plist_class.writePListFile(cfg_path, app_configuration, binary=True)
        else:
            data_in_string = zlib.compress(json.dumps(new_dict).encode("utf-8"))
            tmp_path = f"{cfg_path}.{os.getpid()}.tmp"
            with open(tmp_path, "wb") as f: f.write(data_in_string)
            os.replace(tmp_path, cfg_path)
        current_mtime = os.path.getmtime(cfg_path) if os.path.exists(cfg_path) else 0.0
        _cached_config_mtime = current_mtime
        cf.main_config.load_state(new_dict, current_mtime)
        _last_loaded_config = json.loads(json.dumps(new_dict))
        respo["saved_normally"] = True
    finally:
        if hasattr(config_lock, "release"): config_lock.release()
    if cf.main_config.get("EFlagUseConfigurationWebServer") == True and cf.main_config.get("EFlagConfigurationWebServerURL"):
        req = cf.requests.post(
            cf.main_config.get("EFlagConfigurationWebServerURL") + cf.requests.format_params({"script": "main"}),
            cf.main_config.raw_copy(),
            headers={
                "X-Bootstrap-Version": cf.current_version["version"],
                "X-Python-Version": platform.python_version(),
                "X-Authorization-Key": cf.main_config.get("EFlagConfigurationAuthorizationKey", "")
            }
        )
        if not req.ok:
            respo["saved_normally"] = False
    return respo
def waitForInternet():
    if cf.pip_class.getIfConnectedToInternet() == False:
        printSystemMessage("--- Waiting for Internet ---")
        printMainMessage("Please connect to your internet in order to continue! If you're connecting to a VPN, try reconnecting.")
        while cf.pip_class.getIfConnectedToInternet() == False:
            time.sleep(0.05)
        return True
def generateCodesignCommand(pa, iden, entitlements: str=None, is_roblox: bool=False):
    commands = [["/usr/bin/xattr", "-cr", pa]]
    codesign_cmd = ["/usr/bin/codesign", "-f", "--deep", "--timestamp=none"]
    if entitlements: codesign_cmd.extend(["--entitlements", entitlements])
    codesign_cmd.extend(["-s", iden, pa])
    commands.append(codesign_cmd)
    return commands
def pythonVersionStr(): return f"{cf.pip_class.getCurrentPythonVersion()}{cf.pip_class.getIfPythonVersionIsBeta() and ' (BETA)' or ''}"
def validateInstallation(): return (cf.main_os == "Darwin" and os.path.exists(os.path.join(cf.macos_app_path, "Contents", "MacOS", "OrangeBlox"))) or (cf.main_os == "Windows" and os.path.exists(os.path.join(cf.cur_path, "OrangeBlox.exe")))
def safeConvertNumber(testing: str, type: typing.Type=int):
    try: return type(testing)
    except: return None
def createDownloadToken(studio: bool=None, binary_type: str="*"):
    if studio == None: studio = cf.run_studio
    if binary_type == "*": binary_type = cf.rbxm.getSystemBinaryType(studio=studio)
    if cf.main_config.get("EFlagRobloxSecurityCookieUsage") == True:
        requesting_channel = cf.rbxm.getUserChannel(studio=studio, debug=(cf.main_config.get("EFlagEnableDebugMode") == True), binary_type=binary_type)
        if requesting_channel.get("success") == True and requesting_channel.get("channel_name") != "LIVE":
            if requesting_channel.get("token"): cf.main_config["EFlagRobloxChannelUpdateToken"] = requesting_channel.get("token")
            return requesting_channel.get("token")
    elif cf.main_config.get("EFlagRobloxSecurityCookieUsage") != True and cf.main_config.get("EFlagRobloxChannelUpdateToken"):
        cf.main_config.pop("EFlagRobloxChannelUpdateToken")
    return None
def fetchRbxChannel(studio: bool=False):
    if cf.main_config.get("EFlagRobloxSecurityCookieUsage") == True:
        requesting_channel = cf.rbxm.getUserChannel(studio=studio, debug=(cf.main_config.get("EFlagEnableDebugMode") == True))
        if requesting_channel.get("success") == True and requesting_channel.get("channel_name") != "LIVE": return requesting_channel.get("channel_name")
    r = cf.rbxm.getCurrentClientVersion(studio=studio)
    if r and r["success"] == True: return r["channel"]
    else: return "LIVE"
def createCookieHeader(studio: bool=None):
    if studio == None: studio = cf.run_studio
    if cf.main_config.get("EFlagRobloxSecurityCookieUsage") == True:
        return cf.rbxm.getRobloxCookieHeader(studio=studio)
    return {}
def generateFileKey(id: str, ext: str="", dire: str=""): 
    if dire: return os.path.join(dire, f"{id}_{cf.user_folder_name}{ext}")
    if cf.main_os == "Darwin":
        makedirs(cf.orangeblox_library)
        return os.path.join(cf.orangeblox_library, f"{id}{ext}")
    return os.path.join(cf.cur_path, f"{id}_{cf.user_folder_name}{ext}")
def generateMenuSelection(options: typing.List[typing.Dict[str, str]], before_input: str="", star_option: str="", send_input_response: bool=False, scripted_responses: typing.Dict[str, str]=None, start_index: int=None, max_visible: int=15):
    if scripted_responses is None: scripted_responses = {}
    options = sorted(options, key=lambda x: x.get("index", 0))
    for opt in options:
        if "_lines" not in opt: opt["_lines"] = opt["message"].split("\n")
    before_lines = before_input.split("\n") if before_input else []
    if before_lines: before_lines.append("")
    total_options = len(options)
    max_index = total_options if star_option != "" else total_options - 1
    sel_index = start_index if start_index is not None else (0 if star_option == "" or cf.main_config.get("EFlagBeginMenuCursorAtStart") else total_options)
    sel_buffer = str(start_index + 1) if start_index is not None else ""
    first_run = True
    prev_lines_count = 0
    stdout = sys.__stdout__
    term = cf.terminal
    clear_line_str = term.clear_line()
    pad_unit = f"\n{clear_line_str}"
    wrap_ansi = term.wrap_ansi
    cursor_up = term.cursor_up
    stdout.write(term.hide_cursor())
    stdout.flush()
    try:
        while True:
            output_lines = list(before_lines)
            window_start = 0
            window_end = total_options
            if total_options > max_visible:
                half_window = max_visible // 2
                if sel_index < total_options:
                    window_start = max(0, sel_index - half_window)
                    window_end = min(total_options, window_start + max_visible)
                    if window_end == total_options:
                        window_start = max(0, total_options - max_visible)
                else:
                    window_end = total_options
                    window_start = max(0, total_options - max_visible)
            if window_start > 0: output_lines.append(f"... {window_start} options above ...")
            for i in range(window_start, window_end):
                opt_lines = options[i]["_lines"]
                prefix = "[>] " if i == sel_index else f"[{i+1}] "
                output_lines.append(f"{prefix}{opt_lines[0]}")
                for line in opt_lines[1:]: output_lines.append(f"    {line}")
            if window_end < total_options: output_lines.append(f".. {total_options - window_end} options below ..")
            if star_option != "": output_lines.append(f"[>] {star_option}" if sel_index == total_options else f"[*] {star_option}")
            output_lines.append(f"> {sel_buffer}")
            menu_text = "\n".join(f"{clear_line_str}{wrap_ansi(line, 255)}" for line in output_lines)
            term_cols = max(30, shutil.get_terminal_size((120, 30)).columns)
            current_lines_count = sum(max(1, (len(line) + term_cols - 1) // term_cols) for line in output_lines) - 1
            if not first_run:
                stdout.write(cursor_up(prev_lines_count))
                if current_lines_count < prev_lines_count:
                    diff = prev_lines_count - current_lines_count
                    menu_text += (pad_unit * diff) + cursor_up(diff)
            first_run = False
            prev_lines_count = current_lines_count
            stdout.write(menu_text)
            stdout.flush()
            key = getNextKeyboardKey()
            if isinstance(key, bytes):
                try: key = key.decode("utf-8")
                except Exception: pass
            if key in scripted_responses:
                stdout.write("\n")
                stdout.flush()
                if sel_index == total_options: return "*" if send_input_response else None
                if send_input_response: return str(sel_index + 1)
                ret = options[sel_index].copy()
                ret["target_mode"] = scripted_responses[key]
                ret["current_index"] = sel_index
                return ret
            if key == "*":
                if star_option != "":
                    sel_buffer = "*"
                    sel_index = total_options
            elif key and key.isdigit():
                candidate = sel_buffer + key
                if int(candidate) > total_options: sel_buffer = key if int(key) <= total_options else ""
                else: sel_buffer = candidate
                if sel_buffer:
                    val = int(sel_buffer)
                    sel_index = min(max_index, max(0, val - 1))
                    if sel_buffer == "0":
                        sel_buffer = ""
                        sel_index = total_options
            elif key in ("_backspace", "\x7f", "\x08"):
                if sel_buffer:
                    sel_buffer = sel_buffer[:-1]
                    if sel_buffer: sel_index = min(max_index, max(0, int(sel_buffer) - 1))
                    else: sel_index = total_options
            if key == "_up": sel_index = max_index if sel_index - 1 < 0 else max(0, sel_index - 1)
            elif key == "_down": sel_index = 0 if sel_index + 1 > max_index else min(max_index, sel_index + 1)
            elif key == "_enter":
                stdout.write("\n")
                stdout.flush()
                if sel_index == total_options: return "*" if send_input_response else None
                if send_input_response: return str(sel_index + 1)
                options[sel_index]["current_index"] = sel_index
                return options[sel_index]
            sel_buffer = str(sel_index + 1) if sel_index < total_options else ""
    finally:
        stdout.write(term.show_cursor())
        stdout.flush()
def setInstalledAppPath(install_app_path):
    if cf.main_os == "Darwin":
        macos_preference_expected = returnSettingsPList()
        plist_info = {}
        if os.path.exists(macos_preference_expected): plist_info = cf.plist_class.readPListFile(macos_preference_expected)
        plist_info["InstalledAppPath"] = install_app_path
        cf.plist_class.writePListFile(macos_preference_expected, plist_info, binary=True)
    elif cf.main_os == "Windows":
        import win32api # type: ignore
        import win32con # type: ignore
        app_key = r"Software\EfazRobloxBootstrap"
        uninstall_key = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\EfazRobloxBootstrap"
        try:
            win32api.RegDeleteKey(win32con.HKEY_CURRENT_USER, uninstall_key)
            win32api.RegDeleteKey(win32con.HKEY_CURRENT_USER, app_key)
        except Exception: pass
        try:
            reg_key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, r"SOFTWARE\\OrangeBlox")
            win32api.RegSetValueEx(reg_key, "InstalledAppPath", 0, win32con.REG_SZ, install_app_path)
            win32api.RegCloseKey(reg_key)
        except Exception: printErrorMessage("There was an error saving the assigned installed path!")
def startMessage(first: bool=False, ignore_support: bool=False):
    cf.terminal.clear()
    printSystemMessage("-----------")
    if obName0() != "OrangeBlox" or obName1() != "🍊":
        printSystemMessage(f"Welcome to {obName0()} {obName1()}!")
        printSystemMessage("Custom Theme of OrangeBlox 🍊")
        printSystemMessage("Made by Efaz from efaz.dev!")
        printSystemMessage(f"v{cf.current_version['version']}")
    else:
        color_stops = ["#ff4b00", "#ffff00", "#00ff00"]
        cf.terminal.print_gradient(f"""{ts('Welcome to OrangeBlox 🍊')}
{ts('Made by Efaz from efaz.dev!')}
v{cf.current_version["version"]}""", color_stops=color_stops, angle=135)
    printSystemMessage("-----------")

    # Requirement Checks
    if cf.main_os == "Windows": printMainMessage(f"System OS: {cf.main_os} ({platform.version()}) | Python Version: {pythonVersionStr()}")
    elif cf.main_os == "Darwin": printMainMessage(f"System OS: {cf.main_os} (macOS {platform.mac_ver()[0]}) | Python Version: {pythonVersionStr()}")
    else:
        printErrorMessage(f"{obName0()} is only supported for macOS and Windows.")
        input("> ")
        sys.exit(0)
    if ignore_support == False:
        if not cf.pip_class.osSupported(windows_build=17763, macos_version=(11,0,0)):
            if cf.main_os == "Windows": printErrorMessage(f"{obName0()} is only supported for Windows 10.0.17763 (October 2018) or higher. Please update your operating system in order to continue!")
            elif cf.main_os == "Darwin": printErrorMessage(f"{obName0()} is only supported for macOS 11.0 (Big Sur) or higher. Please update your operating system in order to continue!")
            input("> ")
            sys.exit(0)
        if first == False and cf.main_config.get("EFlagEnableCPUMemoryUsageViewer", True) == True:
            try:
                virutal_memory = psutil.virtual_memory()
                cpu_percent = psutil.cpu_percent(interval=0.1)
                printMainMessage(f"CPU Percentage: {round(cpu_percent, 2)}% | Memory Usage: {formatSize(virutal_memory.total-virutal_memory.available)}/{formatSize(virutal_memory.total)}")
            except: printErrorMessage("CPU Percentage: Error | Memory Usage: Error")
        if not cf.pip_class.pythonSupported(3, 11, 0):
            if not cf.pip_class.pythonSupported(3, 6, 0):
                printErrorMessage("Please update your current installation of Python above 3.11.0")
                input("> ")
                sys.exit(0)
            else:
                latest_python = cf.pip_class.getLatestPythonVersion()
                printSystemMessage("--- Python Update Required ---")
                printMainMessage(f"Hello! In order to use {obName0()}, you'll need to install Python 3.11 or higher in order to continue. ")
                printMainMessage(f"If you wish, you may install Python {latest_python} by typing \"y\" and continue.")
                printMainMessage("Otherwise, you may close the app by just continuing without typing.")
                if isYes(input("> ")) == True:
                    cf.pip_class.pythonInstall(latest_python)
                    printSuccessMessage(f"If installed correctly, Python {latest_python} should be available to be used!")
                    printSuccessMessage("Please restart the script to install!")
                    input("> ")
                sys.exit(0)
    if first == False:
        if cf.main_os == "Windows":
            cf.content_folder_paths["Windows"] = cf.rbxm.getRobloxInstallFolder()
            cf.font_folder_paths["Windows"] = os.path.join(cf.content_folder_paths['Windows'], "content", "fonts") if cf.content_folder_paths.get("Windows") else ""
            if not cf.font_folder_paths["Windows"] or not os.path.exists(cf.font_folder_paths["Windows"]):
                printErrorMessage(f"Please restart {obName0()} in order to reinstall Roblox!")
                input("> ")
                sys.exit(0)
        elif cf.main_os == "Darwin":
            if not os.path.exists(rbx.macOS_dir):
                printErrorMessage(f"Please restart {obName0()} in order to reinstall Roblox!")
                input("> ")
                sys.exit(0)
        installed_roblox_version = cf.rbxm.getCurrentClientVersion()
        if installed_roblox_version["success"] == True:
            installed_roblox_studio_version = cf.rbxm.getCurrentClientVersion(studio=True)
            if installed_roblox_studio_version["success"] == True:
                if installed_roblox_studio_version['version'] == installed_roblox_version['version']: printMainMessage(f"Current Roblox & Roblox Studio Version: {installed_roblox_version['version']}")
                else:
                    printMainMessage(f"Current Roblox Version: {installed_roblox_version['version']}")
                    printMainMessage(f"Current Roblox Studio Version: {installed_roblox_studio_version['version']}")
            else:
                printMainMessage(f"Current Roblox Version: {installed_roblox_version['version']}")
        else:
            printErrorMessage("Something went wrong trying to determine your current Roblox version.")
            input("> ")
            sys.exit(0)
def setLoggingHandler(handler_name):
    def silent_logging_error_handler(self, record):
        try: sys.__stderr__.write(f"--- Logging Error: {record.getMessage()} ---\n")
        except Exception: pass
    logging.Handler.handleError = silent_logging_error_handler
    log_path = os.path.join(cf.cur_path, "Logs")
    if cf.main_os == "Darwin": log_path = os.path.join(cf.pip_class.getLocalAppData(), "Logs", "OrangeBlox")
    if not os.path.exists(log_path): os.makedirs(log_path); os.chmod(log_path, 0o755)
    generated_file_name = f'OrangeBlox_{handler_name}_{datetime.datetime.now().strftime("%B_%d_%Y_%H_%M_%S_%f")}.log' 
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding='utf-8')
    logger = logging.getLogger("OrangeBlox")
    logger.propagate = False
    logger.handlers.clear()
    logger.addHandler(logging.NullHandler())
    logger.setLevel(logging.DEBUG)
    if cf.main_config.get("EFlagMakeMainBootstrapLogFiles") == True:
        file_handler = logging.FileHandler(os.path.join(log_path, generated_file_name), encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
        logger.addHandler(file_handler)
    cf.terminal.logger = logger
    cf.terminal.log_level = logging.INFO
    cf.terminal.inject_full_terminal()
    cf.terminal.change_language(end_language=cf.main_config.get("EFlagSelectedBootstrapLanguage", "en"))
    return True
def createWindowsShortcut(shell, target_path, shortcut_path, working_directory=None, icon_path=None, arguments=None):
    if not os.path.exists(os.path.dirname(shortcut_path)): os.makedirs(os.path.dirname(shortcut_path)); os.chmod(os.path.dirname(shortcut_path), 0o755)
    shortcut = shell.CreateShortcut(shortcut_path)
    shortcut.TargetPath = target_path
    if arguments: shortcut.Arguments = arguments
    if working_directory: shortcut.WorkingDirectory = working_directory
    if icon_path: shortcut.IconLocation = icon_path
    shortcut.Save()
    del shortcut
def checkMacOSCodesign(app_path: str=None, silent: bool=False):
    try:
        if not app_path or not os.path.isfile(app_path): return False
        result = subprocess.run(
            ["/usr/bin/codesign", "-v", app_path],
            stdout=subprocess.DEVNULL if silent else subprocess.PIPE,
            stderr=subprocess.DEVNULL if silent else subprocess.PIPE
        )   
        printDebugMessage(f"Code Signing Validation Response: {result.returncode}")
        return result.returncode == 0
    except Exception:
        printDebugMessage(f"Unable to validate codesign: \n{trace()}")
        return False
def createMacOSCodesign(app_path: str=None, identity: str=None, entitlements: str=None, run_only: bool=False, is_roblox: bool=False):
    if not app_path: return None
    result = None
    moved_dir = []
    staging_root = None
    if is_roblox:
        parent_dir = os.path.dirname(os.path.abspath(app_path))
        staging_root = os.path.join(parent_dir, f".ob_codesign_{os.getpid()}_{int(time.time())}")
        try: os.makedirs(staging_root, exist_ok=True)
        except OSError: staging_root = tempfile.gettempdir()
        contents_dir = os.path.join(app_path, "Contents")
        for ind, dir_name in enumerate(CODESIGN_EXCLUDE_DIRS):
            original_path = os.path.join(contents_dir, dir_name)
            if os.path.exists(original_path):
                tmp_path = os.path.join(staging_root, f"item_{ind}")
                try:
                    os.rename(original_path, tmp_path)
                    moved_dir.append((dir_name, original_path, tmp_path))
                except OSError:
                    try:
                        if os.path.exists(tmp_path): shutil.rmtree(tmp_path)
                        shutil.move(original_path, tmp_path)
                        moved_dir.append((dir_name, original_path, tmp_path))
                    except Exception as e: printDebugMessage(f"Failed to move {dir_name} folder: {e}")
    try:
        for cmd in generateCodesignCommand(app_path, identity, entitlements=entitlements, is_roblox=is_roblox): result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        for dir_name, original_path, tmp_path in moved_dir:
            if os.path.exists(tmp_path):
                try: os.rename(tmp_path, original_path)
                except OSError:
                    try: shutil.move(tmp_path, original_path)
                    except Exception as e: printDebugMessage(f"Failed to restore {dir_name} folder: {e}")
        if staging_root and staging_root != tempfile.gettempdir():
            try: os.rmdir(staging_root)
            except OSError: pass
    return result
if __name__ == "__main__":
    print("This module is not a runable instance.")
    sys.exit(1)
_ensureConfigInstance()