# 
# OrangeBlox Installer 🍊
# Made by Efaz from efaz.dev
# v2.6.0o
# 

# Modules
import os
import sys
import json
import stat
import time
import uuid
import zlib
import ctypes
import PyKits
import shutil
import hashlib
import datetime
import platform
import tempfile
import traceback
import subprocess
import re
PyKits.BuiltinEditor()
try: import RobloxManager as rbx
except Exception: PyKits.pip().restartScript("Install.py", sys.argv)

main_os = platform.system()
pip_class = PyKits.pip()
terminal = PyKits.Terminal()
requests = PyKits.request()
file_selector = PyKits.FileSelector()
plist_class = PyKits.plist()
rbxm = rbx.Handler()
current_version = {"version": "2.6.0o"}
cur_path = os.path.dirname(os.path.abspath(__file__))
installer_tmp_dir = os.path.join(tempfile.gettempdir(), "OrangeBloxInstallerStorage")
MOD_CATEGORIES = (
    "AvatarEditorMaps",
    "Cursors",
    "PlayerSounds",
    "Mods",
    "RobloxBrand",
    "RobloxStudioBrand",
)
TYPE_VALIDATORS = {
    "str": str,
    "str_local": str,
    "int": int,
    "float": (int, float),
    "dict": dict,
    "bool": bool,
    "list": list,
}
ignore_files = frozenset({
    "dist", ".git", "build", "CNAME", ".github", ".vscode", "LICENSE",
    "README.md", ".gitignore", "RepairData", ".DS_Store", "__pycache__",
    "VirtualEnvironments", "InstallPython.sh", "InstallPython.command",
    "InstallPython.bat", "Install.command", "Install.bat",
    "Configuration.json", "RobloxFastFlagLogFilesAttached.json",
})
remove_found_files = frozenset({
    "dist", ".git", "build", "CNAME", ".vscode", ".github", "LICENSE",
    "README.md", ".gitignore", ".DS_Store", "__pycache__", "PlayRoblox.exe",
    "RunStudio.exe", "Downloads", "BootstrapImages", "LocalStorage",
    "OTAPatchBackups", "CachedFriendsList.json", "RobloxFastFlagsInstaller.py",
    "RobloxPlayerInstaller.exe", "RobloxStudioInstaller.exe",
    "InstallPython.sh", "InstallPython.command", "InstallPython.bat",
    "Install.command", "Install.bat",
})
bootstrap_images_needed = frozenset({
    "AppIcon.icns", "AppIcon.ico", "AppIcon.png",
    "AppIconPlayRoblox.ico", "AppIconRunStudio.ico", "AppIcon64.png"
})
flag_types = {
    "EFlagRobloxStudioFlags": "dict",
    "EFlagRobloxPlayerFlags": "dict",
    "EFlagDisableAutosaveToInstallation": "bool",
    "EFlagOrangeBloxSyncDir": "path",
    "EFlagBootstrapRobloxInstallFolderName": "str",
    "EFlagBootstrapRobloxStudioInstallFolderName": "str",
    "EFlagRebuildClangAppFromSourceDuringUpdates": "bool",
    "EFlagRebuildPyinstallerAppFromSourceDuringUpdates": "bool",
    "EFlagRebuildNuitkaAppFromSourceDuringUpdates": "bool",
    "EFlagInstallEfazDevECCCertificates": "bool",
    "EFlagDisableDeleteOtherOSApps": "bool",
    "EFlagAvailableInstalledDirectories": "dict",
    "EFlagDisableURLSchemeInstall": "bool",
    "EFlagDisableShortcutsInstall": "bool",
    "EFlagRobloxBootstrapUpdatesAuthorizationKey": "EFlagUpdatesAuthorizationKey",
    "EFlagUpdatesAuthorizationKey": "str",
    "EFlagEnableDebugMode": "bool",
    "EFlagEnabledMods": "dict",
    "EFlagEnabledModOrder": "list",
    "EFlagMakeMainBootstrapLogFiles": "bool",
    "EFlagCompletedTutorial": "bool",
    "EFlagVerifyRobloxHashAfterInstall": "bool",
    "EFlagEnableDuplicationOfClients": "bool",
    "EFlagAllowActivityTracking": "bool",
    "EFlagDisableFastFlagInstallAccess": "bool",
    "EFlagBootstrapUpdateServer": "str",
    "EFlagLinkedComputerID": "str_local",
    "EFlagRobloxStudioEnabled": "bool",
    "EFlagFreshCopyRoblox": "bool",
    "EFlagRobloxPlayerArguments": "str",
    "EFlagRobloxStudioArguments": "str",
    "EFlagTargetRobloxPlayerVersion": "str",
    "EFlagTargetRobloxStudioVersion": "str",
    "EFlagRobloxUnfriendCheckEnabled": "bool",
    "EFlagRobloxUnfriendCheckUserID": "int",
    "EFlagEnableSkipModificationMode": "bool",
    "EFlagDisableRobloxReopenAfterRestart": "bool",
    "EFlagDisableRobloxReinstallNeededChecks": "bool",
    "EFlagEnableMultiAutoReconnect": "bool",
    "EFlagEnableURLQuickLaunch": "bool",
    "EFlagEnableCPUMemoryUsageViewer": "bool",
    "EFlagNotifyServerLocation": "bool",
    "EFlagEnableDiscordRPC": "bool",
    "EFlagEnableDiscordRPCStudio": "bool",
    "EFlagEnableDiscordRPCJoining": "bool",
    "EFlagShowUserProfilePictureInsteadOfLogo": "bool",
    "EFlagShowUsernameInSmallImage": "bool",
    "EFlagAllowBloxstrapSDK": "bool",
    "EFlagAllowBloxstrapStudioSDK": "bool",
    "EFlagAllowPrivateServerJoining": "bool",
    "EFlagUseDiscordWebhook": "bool",
    "EFlagDiscordWebhookURL": "str",
    "EFlagDiscordWebhookUserId": "str",
    "EFlagDiscordWebhookConnect": "bool",
    "EFlagDiscordWebhookDisconnect": "bool",
    "EFlagDiscordWebhookRobloxAppStart": "bool",
    "EFlagDiscordWebhookRobloxAppClose": "bool",
    "EFlagDiscordWebhookRobloxCrash": "bool",
    "EFlagDiscordWebhookBloxstrapRPC": "bool",
    "EFlagDiscordWebhookGamePublished": "bool",
    "EFlagDiscordWebhookGameSaved": "bool",
    "EFlagDiscordWebhookShowPidInFooter": "bool",
    "EFlagForceReconnectOnStudioLost": "bool",
    "EFlagShowRunningAccountNameInTitle": "bool",
    "EFlagShowRunningGameInTitle": "bool",
    "EFlagShowDisplayNameInTitle": "bool",
    "EFlagSimplifiedEfazRobloxBootstrapPromptUI": "bool",
    "EFlagSkipEfazRobloxBootstrapPromptUI": "bool",
    "EFlagDisableBootstrapChecks": "bool",
    "EFlagDisablePythonUpdateChecks": "bool",
    "EFlagDisablePythonModuleUpdateChecks": "bool",
    "EFlagDisableBootstrapCooldown": "bool",
    "EFlagEnableTkinterDockMenu": "EFlagEnableGUIOptionMenus",
    "EFlagEnableGUIOptionMenus": "bool",
    "EFlagBeginMenuCursorAtStart": "bool",
    "EFlagAllowFullDebugMode": "bool",
    "EFlagRobloxClientChannel": "str",
    "EFlagDisableRobloxUpdateChecks": "bool",
    "EFlagRobloxStudioClientChannel": "str",
    "EFlagDisableSettingsAccess": "bool",
    "EFlagRobloxLinkShortcuts": "dict",
    "EFlagRobloxCodesigningName": "str",
    "EFlagEnableMods": "bool",
    "EFlagSelectedModScripts": "dict",
    "EFlagRemoveBuilderFont": "bool",
    "EFlagAvatarEditorBackground": "str",
    "EFlagEnableChangeAvatarEditorBackground": "bool",
    "EFlagSelectedCursor": "str",
    "EFlagEnableChangeCursor": "bool",
    "EFlagSelectedBrandLogo": "str",
    "EFlagEnableChangeBrandIcons": "bool",
    "EFlagSelectedBrandLogo2": "str",
    "EFlagEnableChangeBrandIcons2": "bool",
    "EFlagShowGameNameInStatusBar": "bool",
    "EFlagShowStudioGameNameInStatusBar": "bool",
    "EFlagUseRobloxAppIconAsShortcutIcon": "bool",
    "EFlagReplaceRobloxRuntimeIconWithModIcon": "bool",
    "EFlagSelectedPlayerSounds": "str",
    "EFlagEnableChangePlayerSound": "bool",
    "EFlagDisableModsManagerAccess": "bool",
    "EFlagDisableModScriptsAccess": "bool",
    "EFlagDisableLinkShortcutsAccess": "bool",
    "EFlagReturnToMainMenuInstant": "bool",
    "EFlagRemoveCodeSigningMacOS": "bool",
    "EFlagModScriptRequestTooFastMessage": "bool",
    "EFlagModScriptAPIRefreshTime": "float",
    "EFlagRobloxUnfriendCheckCooldown": "int",
    "EFlagSetDiscordRPCStart": "int",
    "EFlagEndStudioPlaceWhenDisconnected": "bool",
    "EFlagDisableAutoOpenOrangeBloxFromStudio": "bool",
    "EFlagSpecifyPythonExecutable": "path",
    "EFlagEnableSecretJackpot": "bool",
    "EFlagBootstrapCooldownAmount": "int",
    "EFlagSelectedBootstrapLanguage": "str",
    "EFlagUseFollowingAppIconPath": "path",
    "EFlagEnableRoValraServerUptime": "bool",
    "EFlagUseConfigurationWebServer": "bool",
    "EFlagConfigurationWebServerURL": "str",
    "EFlagConfigurationAuthorizationKey": "str",
    "EFlagLimitAPIDocsLocalization": "str",
    "EFlagOverwriteUnneededStudioFonts": "bool",
    "EFlagEnableSeeMoreAwaiting": "bool",
    "EFlagEnableLoop429Requests": "bool",
    "EFlagEnableEndingRobloxCrashHandler": "bool",
    "EFlagEnablePythonVirtualEnvironments": "bool",
    "EFlagBuildPythonCacheOnStart": "bool",
    "EFlagEnableSlientPythonInstalls": "bool",
    "EFlagEnableDefaultDiscordRPC": "bool",
    "EFlagUseIXPFastFlagsMethod": "EFlagUseIXPFastFlagsMethod2",
    "EFlagUseIXPFastFlagsMethod2": "bool",
    "EFlagLastModVersionMacOSCaching": "str",
    "EFlagRobloxChannelUpdateToken": "str",
    "EFlagRobloxSecurityCookieUsage": "bool",
    "EFlagCustomBootstrapName": "str",
    "EFlagCustomBootstrapEmoji": "str",
    "EFlagCustomBootstrapColor": "str",
    "EFlagCustomBootstrapInternetURL": "str",
    "EFlagCustomBootstrapIconPath": "path",
    "EFlagUseEfazDevAPI": "bool",
}
def _normalizeInstallBase(path_val: str) -> str:
    norm = os.path.normpath(path_val)
    if main_os != "Darwin" and os.path.basename(norm).lower() in ("orangeblox", "efazrobloxbootstrap"):
        return os.path.dirname(norm)
    return norm
def build_sma_paths(base_dir: str) -> dict:
    overall_dir = _normalizeInstallBase(base_dir)
    win_base = os.path.join(overall_dir, "OrangeBlox")
    return {
        "OverallInstall": overall_dir,
        "Darwin": [
            os.path.join(overall_dir, "OrangeBlox.app"),
            os.path.join(overall_dir, "OrangeBlox.app"),
            os.path.join(overall_dir, "Play Roblox.app"),
            os.path.join(overall_dir, "Run Studio.app"),
        ],
        "Windows": [
            win_base,
            os.path.join(win_base, "OrangeBlox.exe"),
            win_base,
            win_base,
        ],
    }
default_base_dir = (
    pip_class.getInstallableApplicationsFolder()
    if main_os == "Darwin"
    else pip_class.getLocalAppData()
)
sma = build_sma_paths(default_base_dir)
rebuild_target = []
repair_mode = False
silent_mode = False
update_mode = False
backup_mode = False
rebuild_mode = False
rebuild_only_mode = False
download_mode = False
uninstall_mode = False
instant_install = False
use_x86_windows = False
repair_argv_mode = False
full_rebuild_mode = False
rebuild_from_source = None
install_certificates = False
use_sudo_for_codesign = False
use_installation_syncing = True
remove_unneeded_messages = True
rebuild_from_source_clang = False
disabled_shortcuts_installation = None
disabled_url_scheme_installation = None
disable_remove_other_operating_systems = False
        
def ts(mes: str) -> str: return terminal.stdout_translate(mes)
def trace() -> str:
    _, tb_v, tb_b = sys.exc_info()
    tb_lines = traceback.extract_tb(tb_b)
    lines = [terminal.foreground("Traceback (most recent call last):", color="Magenta", bright=True)]
    for fn, ln, f, tx in tb_lines:
        lines.append(
            f'  File {terminal.foreground(fn, color="Magenta", bright=True)}, '
            f'line {terminal.foreground(ln, color="Magenta", bright=True)}, '
            f'in {terminal.foreground(f, color="Magenta", bright=True)}'
        )
        if tx: lines.append(f"    {tx}")
    exc_t = type(tb_v).__name__
    lines.append(
        f'{terminal.foreground(terminal.bold(f"{exc_t}:"), color="Magenta", bright=True)} '
        f'{terminal.foreground(str(tb_v), color="Magenta", bright=False)}'
    )
    return "\n".join(lines)
def printMainMessage(mes): 
    if not silent_mode: terminal.print_main(ts(mes))
def printErrorMessage(mes): terminal.print_error(mes if silent_mode else ts(mes))
def printSuccessMessage(mes):
    if not silent_mode: terminal.print_success(ts(mes))
def printWarnMessage(mes):
    if not silent_mode: terminal.print_warning(ts(mes))
def printSystemMessage(mes):
    if not silent_mode: terminal.print_ansi(ts(mes), 202)
printYellowMessage = printWarnMessage
printDebugMessage = printWarnMessage

def ignore_files_func(_dir, files): return ignore_files.intersection(files)
def isYes(text: str) -> bool: return text.strip().lower() in {"y", "yes", "true", "t"}
def isNo(text: str) -> bool: return text.strip().lower() in {"n", "no", "false", "f"}
def isRequestClose(text: str) -> bool: return text.strip().lower() in {"exit", "exit()"}
def makedirs(path: str): os.makedirs(path, exist_ok=True); os.chmod(path, 0o755)
def remove_path(path: str):
    if not os.path.exists(path) and not os.path.islink(path): return
    if os.path.isdir(path) and not os.path.islink(path): shutil.rmtree(path, ignore_errors=True)
    else:
        try: os.remove(path)
        except OSError: pass
def copyTreeWithSymlinks(src, dest, ignored=ignore_files):
    if not os.path.exists(src): return
    try:
        if os.path.basename(src) in ignored: return
        if os.path.lexists(dest):
            if not (os.path.isdir(dest) and not os.path.islink(dest)): os.remove(dest)
        if os.path.islink(src): os.symlink(os.readlink(src), dest)
        elif os.path.isdir(src):
            makedirs(dest)
            with os.scandir(src) as entries:
                for entry in entries:
                    if entry.name not in ignored: copyTreeWithSymlinks(entry.path, os.path.join(dest, entry.name), ignored)
            os.chmod(dest, 0o755)
        else:
            shutil.copy(src, dest)
            src_mode = os.stat(src).st_mode
            os.chmod(dest, 0o755 if (src_mode & stat.S_IXUSR) else 0o644)
    except Exception as e: printDebugMessage(f"An error occurred while transferring a file, a reinstallation may be needed: {e}")
def validateConfig(config: dict) -> dict:
    validated = {}
    for k, v in config.items():
        ft = flag_types.get(k)
        if not ft: continue
        target_key = k
        while ft in flag_types:
            target_key = ft
            ft = flag_types[ft]
        if ft == "path":
            if isinstance(v, str) and os.path.exists(v): validated[target_key] = v
        elif ft in TYPE_VALIDATORS and isinstance(v, TYPE_VALIDATORS[ft]):
            if not (ft in ("int", "float") and isinstance(v, bool)): validated[target_key] = v
    return validated
def isPathInside(child: str, parent: str) -> bool:
    try:
        c = os.path.abspath(child)
        p = os.path.abspath(parent)
        if main_os == "Windows":
            c = os.path.normcase(c)
            p = os.path.normcase(p)
        return os.path.commonpath([c, p]) == p
    except Exception:
        return False
def mergeDirectoryNonDestructive(src_dir: str, dest_dir: str, skip_names: frozenset = frozenset()):
    if not src_dir or not os.path.exists(src_dir): return
    if os.path.abspath(src_dir) == os.path.abspath(dest_dir): return
    if not os.path.exists(dest_dir) and not skip_names:
        makedirs(os.path.dirname(os.path.abspath(dest_dir)))
        try:
            shutil.move(src_dir, dest_dir)
            return
        except OSError: pass
    makedirs(dest_dir)
    with os.scandir(src_dir) as entries:
        for entry in entries:
            if entry.name in skip_names: continue
            dest_entry = os.path.join(dest_dir, entry.name)
            if not os.path.lexists(dest_entry):
                try: shutil.move(entry.path, dest_entry)
                except OSError: copyTreeWithSymlinks(entry.path, dest_entry, ignored=frozenset())
            elif entry.is_dir(follow_symlinks=False) and os.path.isdir(dest_entry) and not os.path.islink(dest_entry):
                mergeDirectoryNonDestructive(entry.path, dest_entry, skip_names=frozenset())
def migrateUserRootFiles(src_dir: str, dest_dir: str):
    if not os.path.isdir(src_dir): return
    makedirs(dest_dir)
    with os.scandir(src_dir) as entries:
        for entry in entries:
            if not entry.is_file(follow_symlinks=False): continue
            name = entry.name
            if (
                name == "URLLaunchExchange"
                or (name.startswith("CachedFriendsList") and name.endswith(".json"))
                or (name.startswith("AppIcon_") and name.endswith(".png"))
            ):
                dest_file = os.path.join(dest_dir, name)
                if not os.path.exists(dest_file):
                    try: shutil.move(entry.path, dest_file)
                    except OSError: shutil.copy2(entry.path, dest_file)
def cleanLegacyStaleFiles(target_dir: str):
    if not target_dir or not os.path.exists(target_dir): return
    if os.path.isdir(os.path.join(target_dir, "Modules", "options")):
        remove_path(os.path.join(target_dir, "Modules", "options.py"))
    if os.path.isdir(os.path.join(target_dir, "Modules", "roblox")):
        remove_path(os.path.join(target_dir, "Modules", "roblox.py"))
    translations_dir = os.path.join(target_dir, "Translations")
    if os.path.isdir(translations_dir):
        has_extensionless = any(
            e.is_file() and "." not in e.name and e.name != ".DS_Store"
            for e in os.scandir(translations_dir)
        )
        if has_extensionless:
            for e in os.scandir(translations_dir):
                if e.is_file() and e.name.endswith(".json"): remove_path(e.path)
    for stale_name in ("Update.zip", "Update"):
        remove_path(os.path.join(target_dir, stale_name))
def cleanBundlerArtifacts(target_dir: str):
    if not target_dir or not os.path.isdir(target_dir): return 0
    bundler_dirs = {
        "_internal", "certifi", "cryptography", "plyer", "truststore",
        "charset_normalizer", "urllib3", "idna", "requests", "objc",
        "CoreFoundation", "Foundation", "AppKit", "Quartz", "Cocoa",
        "PyObjCTools", "win32", "win32com", "pywin32_system32",
        "markupsafe", "jinja2", "pkg_resources", "setuptools",
        "importlib_metadata", "jaraco", "more_itertools", "psutil",
        "pypresence", "posix_ipc", "cffi", "_cffi_backend", "pycparser",
        "lib", "lib-dynload", "tcl", "tcl8", "tcl8.6", "tk", "tk8.6",
        "_tcl_data", "_tk_data",
        "OrangeBlox.build", "OrangeBlox.dist", "OrangeBlox.onefile-build",
    }
    bundler_dirs_lower = {d.lower() for d in bundler_dirs}
    bundler_files = {
        "base_library.zip", "library.zip", "nuitka-crash-report.xml",
        "Python", "Tk", "Tcl", "OrangeBlox.exe.manifest",
    }
    bundler_files_lower = {f.lower() for f in bundler_files}
    protected_names = {
        "Main.py", "Install.py", "PyKits.py", "OrangeAPI.py", "RobloxManager.py",
        "Modules", "Mods", "Images", "Translations", "Licenses", "Versions",
        "Logs", "VirtualEnvironments", "VirtualEnvironment", "Backups",
        "Configuration.json", "FastFlagConfiguration.json", "Version.json",
        "OrangeBlox", "OrangeBlox.exe",
    }
    protected_lower = {p.lower() for p in protected_names}
    is_win = (main_os == "Windows")
    removed = 0
    try:
        entries = list(os.scandir(target_dir))
    except OSError:
        return 0
    for entry in entries:
        name = entry.name
        low = name.lower()
        if (low in protected_lower) if is_win else (name in protected_names):
            continue
        should_remove = False
        if entry.is_dir(follow_symlinks=False):
            if ((low in bundler_dirs_lower) if is_win else (name in bundler_dirs)) or low.endswith((".dist-info", ".egg-info")):
                should_remove = True
        else:
            if (
                ((low in bundler_files_lower) if is_win else (name in bundler_files))
                or low.endswith((".dll", ".pyd", ".dylib", ".so", ".cat", ".manifest", ".pkg"))
                or ".so." in low
                or (low.startswith("pyimod0") and low.endswith(".pyc"))
                or (low.startswith("python3") and low.endswith(".zip"))
            ):
                should_remove = True
        if should_remove:
            remove_path(entry.path)
            removed += 1
            printDebugMessage(f"Removed old bundler artifact: {entry.path}")
    if removed > 0:
        printMainMessage(f"Cleaned {removed} old PyInstaller/Nuitka runtime item(s)..")
    return removed
def migrateLegacyConfig(main_config: dict, mods_root: str = "", path_remaps: tuple = (), new_base: str = "") -> dict:
    icon_path = main_config.get("EFlagCustomBootstrapIconPath")
    if isinstance(icon_path, str) and icon_path:
        for old_prefix, new_prefix in path_remaps:
            if old_prefix and new_prefix and isPathInside(icon_path, old_prefix):
                rel_icon = os.path.relpath(os.path.abspath(icon_path), os.path.abspath(old_prefix))
                candidate = os.path.join(new_prefix, rel_icon)
                if os.path.exists(candidate):
                    main_config["EFlagCustomBootstrapIconPath"] = candidate
                    break
    sync_dir = main_config.get("EFlagOrangeBloxSyncDir")
    if isinstance(sync_dir, str) and sync_dir:
        norm_sync = sync_dir.replace("\\", "/")
        if (
            any(marker in norm_sync for marker in ("OrangeBlox.app", "EfazRobloxBootstrap.app"))
            or (new_base and isPathInside(sync_dir, new_base))
            or any(old_prefix and isPathInside(sync_dir, old_prefix) for old_prefix, _ in path_remaps)
        ):
            main_config.pop("EFlagOrangeBloxSyncDir", None)
    return validateConfig(main_config)
def loadEncryptedJSON(path: str) -> dict:
    with open(path, "rb") as f: raw = f.read()
    try: return json.loads(raw)
    except Exception: return json.loads(zlib.decompress(raw))
def getOriginalInstalledAppPath():
    if main_os == "Darwin":
        pref_path = os.path.expanduser("~/Library/Preferences/dev.efaz.robloxbootstrap.plist")
        if os.path.exists(pref_path):
            plist_info = plist_class.readPListFile(pref_path)
            if plist_info: return plist_info.get("InstalledAppPath"), None
        return None, None
    elif main_os == "Windows":
        try:
            reg_key = win32api.RegOpenKey(win32con.HKEY_CURRENT_USER, r"SOFTWARE\EfazRobloxBootstrap")
            try:
                for val_name in ("InstalledAppPath", "InstallPath"):
                    try:
                        value_data, _ = win32api.RegQueryValueEx(reg_key, val_name)
                        if value_data and isinstance(value_data, str):
                            return _normalizeInstallBase(value_data), pip_class.getLocalAppData()
                    except Exception: pass
            finally:
                win32api.RegCloseKey(reg_key)
        except Exception: pass
        return None, None
    return None, None
def getInstalledAppPath():
    if main_os == "Darwin":
        default_dir = pip_class.getInstallableApplicationsFolder()
        pref_path = os.path.expanduser("~/Library/Preferences/dev.efaz.orangeblox.plist")
        if os.path.exists(pref_path):
            plist_info = plist_class.readPListFile(pref_path)
            if plist_info: return plist_info.get("InstalledAppPath", default_dir), default_dir
        return default_dir, default_dir
    elif main_os == "Windows":
        default_dir = pip_class.getLocalAppData()
        try:
            reg_key = win32api.RegOpenKey(win32con.HKEY_CURRENT_USER, r"SOFTWARE\OrangeBlox")
            try:
                for val_name in ("InstalledAppPath", "InstallPath"):
                    try:
                        value_data, _ = win32api.RegQueryValueEx(reg_key, val_name)
                        if value_data and isinstance(value_data, str):
                            return _normalizeInstallBase(value_data), default_dir
                    except Exception: pass
            finally:
                win32api.RegCloseKey(reg_key)
        except Exception: pass
        return default_dir, default_dir
    return None, None
def setInstalledAppPath(install_app_path: str):
    if main_os == "Darwin":
        pref_path = os.path.expanduser("~/Library/Preferences/dev.efaz.orangeblox.plist")
        plist_info = plist_class.readPListFile(pref_path) if os.path.exists(pref_path) else {}
        plist_info["InstalledAppPath"] = install_app_path
        plist_class.writePListFile(pref_path, plist_info, binary=True)
        remove_path(os.path.expanduser("~/Library/Preferences/dev.efaz.robloxbootstrap.plist"))
    elif main_os == "Windows":
        try:
            reg_key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, r"SOFTWARE\OrangeBlox")
            win32api.RegSetValueEx(reg_key, "InstalledAppPath", 0, win32con.REG_SZ, install_app_path)
            win32api.RegCloseKey(reg_key)
        except Exception: printErrorMessage("There was an error saving the assigned installed path!")
        for old_key in (
            r"Software\Microsoft\Windows\CurrentVersion\Uninstall\EfazRobloxBootstrap",
            r"Software\EfazRobloxBootstrap",
        ):
            try: win32api.RegDeleteKey(win32con.HKEY_CURRENT_USER, old_key)
            except Exception: pass
def getSettings(directory: str="") -> dict:
    main_config = None
    if main_os == "Darwin":
        for pref_name in ("dev.efaz.orangeblox.plist",):
            pref_path = os.path.expanduser(f"~/Library/Preferences/{pref_name}")
            if os.path.exists(pref_path):
                app_cfg = plist_class.readPListFile(pref_path)
                if app_cfg and app_cfg.get("Configuration"):
                    main_config = app_cfg["Configuration"]
                    break
        if main_config is None and directory and os.path.exists(directory):
            try: main_config = loadEncryptedJSON(directory)
            except Exception: pass
        if main_config is None:
            with open(os.path.join(cur_path, "Configuration.json"), "r", encoding="utf-8") as f: main_config = json.load(f)
    else:
        try: main_config = loadEncryptedJSON(directory)
        except Exception:
            with open(os.path.join(cur_path, "Configuration.json"), "r", encoding="utf-8") as f: main_config = json.load(f)
    if main_config.get("EFlagUseConfigurationWebServer") is True and main_config.get("EFlagConfigurationWebServerURL"):
        try:
            req = requests.get(
                main_config["EFlagConfigurationWebServerURL"] + requests.format_params({"script": "installer"}),
                headers={
                    "X-Bootstrap-Version": current_version["version"],
                    "X-Python-Version": platform.python_version(),
                    "X-Authorization-Key": main_config.get("EFlagConfigurationAuthorizationKey", ""),
                },
            )
            if req.ok:
                for k, v in req.json.items():
                    ft = flag_types.get(k)
                    if ft and "_local" not in ft and not ft.startswith("path"): main_config[k] = v
        except Exception: pass
    return validateConfig(main_config)
def saveSettings(main_config: dict, directory: str="") -> dict:
    respo = {"saved_normally": False, "sync_success": False}
    main_config = validateConfig(main_config)
    sync_dir = main_config.get("EFlagOrangeBloxSyncDir")
    if main_config.get("EFlagDisableAutosaveToInstallation") is not True and sync_dir and os.path.exists(sync_dir):
        ff_cfg = os.path.join(sync_dir, "FastFlagConfiguration.json")
        std_cfg = os.path.join(sync_dir, "Configuration.json")
        target_sync = ff_cfg if os.path.exists(ff_cfg) else (std_cfg if os.path.exists(std_cfg) else None)
        if target_sync:
            with open(target_sync, "w", encoding="utf-8") as f: json.dump(main_config, f, indent=4)
            respo["sync_success"] = True
        else: printErrorMessage("Bootstrap Sync is not supported since the original unextracted directory is not found.")
    if main_os == "Darwin":
        remove_path(os.path.expanduser("~/Library/Preferences/dev.efaz.robloxbootstrap.plist"))
        pref_path = os.path.expanduser("~/Library/Preferences/dev.efaz.orangeblox.plist")
        app_cfg = plist_class.readPListFile(pref_path) if os.path.exists(pref_path) else {}
        app_cfg["Configuration"] = main_config
        plist_class.writePListFile(pref_path, app_cfg, binary=True)
    else:
        compressed = zlib.compress(json.dumps(main_config).encode("utf-8"))
        with open(directory, "wb") as f: f.write(compressed)
    if main_config.get("EFlagUseConfigurationWebServer") is True and main_config.get("EFlagConfigurationWebServerURL"):
        requests.post(
            main_config["EFlagConfigurationWebServerURL"] + requests.format_params({"script": "installer"}),
            main_config,
            headers={
                "X-Bootstrap-Version": current_version["version"],
                "X-Python-Version": platform.python_version(),
                "X-Authorization-Key": main_config.get("EFlagConfigurationAuthorizationKey", ""),
            },
        )
    respo["saved_normally"] = True
    return respo
def generateFileHash(file_path: str, is_text: bool=False):
    try:
        if not is_text and hasattr(hashlib, "file_digest"):
            with open(file_path, "rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()
        sha_256 = hashlib.sha256()
        mode = "r" if is_text else "rb"
        kwargs = {"encoding": "utf-8", "errors": "ignore", "newline": ""} if is_text else {}
        with open(file_path, mode, **kwargs) as f:
            while chunk := f.read(262144): sha_256.update(chunk.encode("utf-8") if is_text else chunk)
        return sha_256.hexdigest()
    except Exception: return None
def formatSize(size_bytes: float) -> str:
    if size_bytes == 0: return "0 Bytes"
    size_units = ("Bytes", "KB", "MB", "GB", "TB")
    unit_index = 0
    while size_bytes >= 1024 and unit_index < len(size_units) - 1:
        size_bytes /= 1024
        unit_index += 1
    return f"{size_bytes:.2f} {size_units[unit_index]}"
def getFolderSize(folder_path: str, formatWithAbbreviation: bool=True):
    total_size = 0
    stack = [folder_path]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as it:
                for entry in it:
                    try:
                        if entry.is_file(follow_symlinks=False): total_size += entry.stat(follow_symlinks=False).st_size
                        elif entry.is_dir(follow_symlinks=False): stack.append(entry.path)
                    except Exception: pass
        except Exception: pass
    return formatSize(total_size) if formatWithAbbreviation else total_size
def getPythonExecutables(python_instance: PyKits.pip, arch=None) -> dict:
    exec_array = {1: []}
    if main_os == "Darwin":
        inst_arch = python_instance.getArchitecture()
        arch_prefix = ["/usr/bin/arch", "-x86_64"] if (arch == "intel" or inst_arch == "intel") and platform.machine() == "arm64" else (["/usr/bin/arch", "-arm64"] if inst_arch in ("arm", "arm64") and platform.machine() == "arm64" else [])
        if shutil.which("pyinstaller") or python_instance.installed(["pyinstaller"], boolonly=True): exec_array[3] = arch_prefix + [python_instance.executable, "-m", "PyInstaller"]
        if shutil.which("nuitka") or python_instance.installed(["nuitka"], boolonly=True): exec_array[4] = arch_prefix + [python_instance.executable, "-m", "nuitka"]
        exec_array[2] = [python_instance.executable]
    else:
        py_dir = os.path.dirname(python_instance.executable)
        roaming_pos = os.path.join(pip_class.getLocalAppData(), "..", "Roaming", "Python", os.path.basename(py_dir))
        py_exe = os.path.join(py_dir, "python.exe")
        pyi_roaming = os.path.join(roaming_pos, "Scripts", "pyinstaller.exe")
        pyi_local = os.path.join(py_dir, "Scripts", "pyinstaller.exe")
        if os.path.exists(pyi_roaming): exec_array[3] = [os.path.realpath(pyi_roaming)]
        elif os.path.exists(pyi_local): exec_array[3] = [os.path.realpath(pyi_local)]
        elif python_instance.installed(["pyinstaller"], boolonly=True): exec_array[3] = [py_exe, "-m", "PyInstaller"]
        else: exec_array[3] = None
        has_nuitka = python_instance.installed(["nuitka"], boolonly=True) or any(
            os.path.exists(os.path.join(base, "Scripts", name))
            for base in (roaming_pos, py_dir)
            for name in ("nuitka.cmd", "nuitka.exe")
        )
        exec_array[4] = [py_exe, "-m", "nuitka"] if has_nuitka else None
        exec_array[2] = [py_exe]
    for key, bin_name in ((5, "clang++"), (6, "clang")):
        if main_os == "Darwin" and os.path.exists(f"/usr/bin/{bin_name}"):
            exec_array[key] = [f"/usr/bin/{bin_name}"]
        else:
            found = shutil.which(bin_name)
            if found: exec_array[key] = [found]
    return exec_array
def waitForInternet():
    if not pip_class.getIfConnectedToInternet():
        printSystemMessage("--- Waiting for Internet ---")
        printMainMessage("Please connect to your internet in order to continue! If you're connecting to a VPN, try reconnecting.")
        while not pip_class.getIfConnectedToInternet(): time.sleep(0.05)
        return True
def runChartCode(chart_module, chart_code, *args, environment_variables=None, running=None, is_sub=False):
    if environment_variables is None: environment_variables = {}
    if running is None: running = []
    chart_module.args = args
    if not is_sub: chart_module.cwd = cur_path
    chart_module.cur_path = cur_path
    chart_module.variables = environment_variables
    for code in chart_code:
        try:
            code_id = code[0]
            if code_id == 0:
                printSystemMessage(chart_module.prefix_print + code[1])
                running.append(0)
            elif code_id == 1:
                ids = chart_module.variables.get("IDs")
                if ids:
                    cmd_prefix = ids.get(code[1])
                    if cmd_prefix is not None:
                        cmd_args = [code[2]] if isinstance(code[2], str) else code[2]
                        proc = subprocess.run(cmd_prefix + cmd_args, shell=isinstance(code[2], str), cwd=chart_module.cwd)
                        running.append(proc.returncode)
                    else: running.append(1)
                else:
                    proc = subprocess.run(code[1], shell=isinstance(code[1], str), cwd=chart_module.cwd)
                    running.append(proc.returncode)
            elif code_id == 2:
                for ind in range(5):
                    index, gen_code = code[1]()
                    _, res = runChartCode(chart_module, gen_code, *args, environment_variables=chart_module.variables, running=[], is_sub=True)
                    if res[index] == 0:
                        running.append(0)
                        break
                    elif ind == 4: running.append(res[index])
            elif code_id == 3:
                gen_code = code[1]()
                if gen_code:
                    _, res = runChartCode(chart_module, gen_code, *args, environment_variables=chart_module.variables, running=[], is_sub=True)
                    running.extend(res)
                else: running.append(0)
            elif code_id == 4:
                chart_module.cwd = os.path.realpath(os.path.join(chart_module.cwd, code[1]))
                running.append(0)
            elif code_id == 5:
                chart_module.cwd = cur_path
                running.append(0)
            elif code_id == 6:
                chart_module.variables[code[1]] = code[2]
                running.append(0)
            elif code_id == 7:
                makedirs(code[1])
                running.append(0)
            elif code_id == 8:
                shutil.rmtree(code[1], ignore_errors=True)
                running.append(0)
            elif code_id == 9:
                if os.path.exists(code[1]): shutil.move(code[1], code[2])
                running.append(0)
            elif code_id == 10:
                os.remove(code[1])
                running.append(0)
            else: running.append(-1)
        except Exception:
            running.append(1)
            printDebugMessage(trace())
    return (0 if all(r == 0 for r in running) else 1), running
def setURLScheme(protocol: str, exe_path: str):
    protocol_key = rf"Software\Classes\{protocol}"
    command_key = rf"Software\Classes\{protocol}\shell\open\command"
    try:
        key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, protocol_key)
        win32api.RegSetValue(key, "", win32con.REG_SZ, f"URL:{protocol}")
        win32api.RegSetValueEx(key, "URL Protocol", 0, win32con.REG_SZ, protocol)
        win32api.RegCloseKey(key)
        key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, command_key)
        win32api.RegSetValueEx(key, "", 0, win32con.REG_SZ, f'"{exe_path}" "%1"')
        win32api.RegCloseKey(key)
        printDebugMessage(f'URL scheme "{protocol}" has been set for "{exe_path}"')
    except Exception as e: printErrorMessage(f"An error occurred: {e}")
def setFileType(extension: str, exe_path: str, file_type: str, notify: bool=True):
    try:
        ext = extension if extension.startswith(".") else f".{extension}"
        for subkey, val in (
            (rf"Software\Classes\{ext}", file_type),
            (rf"Software\Classes\{file_type}\shell\open\command", f'"{exe_path}" "%1"'),
            (rf"Software\Classes\{file_type}\DefaultIcon", f"{exe_path},0"),
        ):
            key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, subkey)
            win32api.RegSetValue(key, "", win32con.REG_SZ, val)
            win32api.RegCloseKey(key)
        if notify: ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
        printDebugMessage(f'File Handling "{ext}" has been set for "{exe_path}"')
    except Exception as e: printErrorMessage(f"An error occurred: {e}")
def createWindowsShortcut(shell, target_path: str, shortcut_path: str, working_directory=None, icon_path=None, arguments=None):
    parent = os.path.dirname(shortcut_path)
    if not os.path.exists(parent): makedirs(parent)
    shortcut = shell.CreateShortcut(shortcut_path)
    shortcut.TargetPath = target_path
    if arguments: shortcut.Arguments = arguments
    if working_directory: shortcut.WorkingDirectory = working_directory
    if icon_path: shortcut.IconLocation = icon_path
    shortcut.Save()
def migrateModModes(base_dir: str):
    mod_modes_dir = os.path.join(base_dir, "ModModes")
    if not os.path.exists(mod_modes_dir): return
    printMainMessage("Converting Mod Modes to Mods..")
    mods_root = os.path.join(base_dir, "Mods")
    with os.scandir(mod_modes_dir) as entries:
        for entry in entries:
            if entry.is_dir():
                dest_mod = os.path.join(mods_root, entry.name)
                makedirs(dest_mod)
                pip_class.copyTreeWithMetadata(entry.path, dest_mod, dirs_exist_ok=True)
    shutil.rmtree(mod_modes_dir, ignore_errors=True)
def adaptOldFastFlags(main_config: dict):
    if main_config.get("EFlagRobloxPlayerFlags"): return
    printMainMessage("Converting Fast Flags..")
    player_flags = {k: v for k, v in main_config.items() if not k.startswith("EFlag")}
    for k in player_flags: main_config.pop(k, None)
    main_config["EFlagRobloxPlayerFlags"] = player_flags
    main_config["EFlagRobloxStudioFlags"] = {}
def prepareAppResources(target_dir: str, legacy_bootstrap_dir: str=""):
    # Remove old Python scripts
    printMainMessage("Removing Old Scripts..")
    with os.scandir(target_dir) as entries:
        for entry in entries:
            if entry.name.endswith(".py") and not os.path.exists(os.path.join(cur_path, entry.name)): remove_path(entry.path)

    # Copy main resources
    printMainMessage("Copying Main Resources..")
    if not update_mode and legacy_bootstrap_dir and os.path.exists(legacy_bootstrap_dir): pip_class.copyTreeWithMetadata(legacy_bootstrap_dir, target_dir, dirs_exist_ok=True, ignore=ignore_files_func)
    pip_class.copyTreeWithMetadata(cur_path, target_dir, dirs_exist_ok=True, ignore=ignore_files_func)

    # Clear unneeded files & unused images
    printMainMessage("Clearing Unneeded Files..")
    for item in remove_found_files: remove_path(os.path.join(target_dir, item))
    images_dir = os.path.join(target_dir, "Images")
    if os.path.exists(images_dir):
        with os.scandir(images_dir) as entries:
            for entry in entries:
                if entry.name not in bootstrap_images_needed and entry.is_file(): remove_path(entry.path)
    cleanLegacyStaleFiles(target_dir)
def migrateModStructure(target_dir: str):
    # Convert old AvatarEditorMaps folders to .rbxl files
    avatar_editor_path = os.path.join(target_dir, "Mods", "AvatarEditorMaps")
    if os.path.exists(avatar_editor_path):
        map_folders = [e.name for e in os.scandir(avatar_editor_path) if e.is_dir()]
        if map_folders:
            printMainMessage("Converting Old Avatar Maps..")
            for fold in map_folders:
                src_rbxl = os.path.join(avatar_editor_path, fold, "AvatarBackground.rbxl")
                if os.path.exists(src_rbxl): shutil.copy(src_rbxl, os.path.join(avatar_editor_path, f"{fold}.rbxl"))
                shutil.rmtree(os.path.join(avatar_editor_path, fold), ignore_errors=True)

    # Convert old DeathSounds to PlayerSounds/{name}/ouch.ogg
    death_sound_path = os.path.join(target_dir, "Mods", "DeathSounds")
    if os.path.exists(death_sound_path):
        sound_files = [e.name for e in os.scandir(death_sound_path) if e.is_file()]
        if sound_files:
            printMainMessage("Converting Old Death Sounds..")
            player_sounds_root = os.path.join(target_dir, "Mods", "PlayerSounds")
            for sound_file in sound_files:
                base_name = sound_file.split(".")[0] if "." in sound_file else sound_file
                dest_folder = os.path.join(player_sounds_root, base_name)
                makedirs(dest_folder)
                shutil.copy(
                    os.path.join(death_sound_path, sound_file),
                    os.path.join(dest_folder, "ouch.ogg"),
                    follow_symlinks=False,
                )
            shutil.rmtree(death_sound_path, ignore_errors=True)

    # Reorganize older versions to v2.3.0+
    mods_path = os.path.join(target_dir, "Mods")
    if (
        os.path.exists(mods_path)
        and os.path.exists(os.path.join(target_dir, "AvatarEditorMaps"))
        and os.path.exists(os.path.join(target_dir, "Cursors"))
    ):
        printMainMessage("Organizing Mod Folders..")
        legacy_markers = (
            ("AvatarEditorMaps", "Old.rbxl"),
            ("Cursors", "2006"),
            ("Mods", "KlikoModTool"),
            ("PlayerSounds", "Current"),
            ("RobloxBrand", "OrangeBlox"),
            ("RobloxStudioBrand", "OrangeBlox"),
        )
        for sub, marker in legacy_markers:
            if os.path.exists(os.path.join(mods_path, sub, marker)): shutil.rmtree(os.path.join(mods_path, sub), ignore_errors=True)
        mods2_tmp = os.path.join(target_dir, "Mods2")
        shutil.move(mods_path, mods2_tmp)
        makedirs(mods_path)
        if os.path.exists(mods2_tmp): shutil.move(mods2_tmp, os.path.join(mods_path, "Mods"))
        for cat in ("AvatarEditorMaps", "Cursors", "PlayerSounds", "RobloxBrand", "RobloxStudioBrand"):
            src_cat = os.path.join(target_dir, cat)
            if os.path.exists(src_cat): shutil.move(src_cat, os.path.join(mods_path, cat))
def stageUserData(app_location: str, dest_path: str):
    if os.path.exists(dest_path): shutil.rmtree(dest_path, ignore_errors=True)
    os.mkdir(dest_path)
    printMainMessage("Copying Configuration.json..")
    main_config = getSettings(os.path.join(app_location, "Configuration.json"))
    compressed = zlib.compress(json.dumps(main_config).encode("utf-8"))
    with open(os.path.join(dest_path, "Configuration.json"), "wb") as f: f.write(compressed)
    mods_folder = os.path.join(app_location, "Mods")
    if main_os == "Darwin":
        mods_folder = os.path.join(pip_class.getUserFolder(), "Library", "OrangeBlox", "Mods")
    for cat in MOD_CATEGORIES:
        printMainMessage(f"Copying {cat}..")
        pip_class.copyTreeWithMetadata(
            os.path.join(mods_folder, cat),
            os.path.join(dest_path, cat),
            dirs_exist_ok=True,
            ignore_if_not_exist=True,
        )
    printMainMessage("Creating Metadata..")
    ver = current_version["version"]
    ver_file = os.path.join(app_location, "Version.json")
    if os.path.exists(ver_file):
        with open(ver_file, "r", encoding="utf-8") as f: ver_js = json.load(f)
        if ver_js: ver = ver_js.get("version", ver)
    with open(os.path.join(dest_path, "Metadata.json"), "w", encoding="utf-8") as f:
        json.dump({
            "installer_version": current_version["version"],
            "bootstrap_version": ver,
            "script_hash": generateFileHash(os.path.join(app_location, "Main.py"), is_text=True),
            "operating_system": main_os
        }, f, indent=4)
def startMessage():
    gradient_color_stops = ["#ff4b00", "#ffff00", "#00ff00"]
    printSystemMessage("-----------")
    terminal.print_gradient(f"""{ts('Welcome to OrangeBlox Installer 🍊')}
{ts('Made by Efaz from efaz.dev!')}
v{current_version["version"]}""", color_stops=gradient_color_stops, angle=135)
    printSystemMessage("-----------")
    # Requirement Checks
    if waitForInternet() == True: printSystemMessage("-----------")
    beta_tag = " (BETA)" if pip_class.getIfPythonVersionIsBeta() else ""
    if main_os == "Windows": printMainMessage(f"System OS: {main_os} ({platform.version()}) | Python Version: {pip_class.getCurrentPythonVersion()}{beta_tag}")
    elif main_os == "Darwin": printMainMessage(f"System OS: {main_os} (macOS {platform.mac_ver()[0]}) | Python Version: {pip_class.getCurrentPythonVersion()}{beta_tag}")
    else:
        printErrorMessage("OrangeBlox is only supported for macOS and Windows.")
        input("> ")
        sys.exit(0)
    if not pip_class.osSupported(windows_build=17763, macos_version=(11,0,0)):
        if main_os == "Windows": printErrorMessage("OrangeBlox is only supported for Windows 10.0.17763 (October 2018) or higher. Please update your operating system in order to continue!")
        elif main_os == "Darwin": printErrorMessage("OrangeBlox is only supported for macOS 11.0 (Big Sur) or higher. Please update your operating system in order to continue!")
        if not silent_mode and not rebuild_mode: input("> ")
        sys.exit(0)
    if not pip_class.pythonSupported(3, 11, 0):
        if not pip_class.pythonSupported(3, 6, 0):
            printErrorMessage("Please update your current installation of Python above 3.11.0")
            input("> ")
            sys.exit(0)
        else:
            latest_python = pip_class.getLatestPythonVersion()
            printSystemMessage("--- Python Update Required ---")
            printMainMessage("Hello! In order to use OrangeBlox, you'll need to install Python 3.11 or higher in order to continue. ")
            printMainMessage(f"If you wish, you may install Python {latest_python} by typing \"y\" and continue.")
            printMainMessage("Otherwise, you may close the app by just continuing without typing.")
            if isYes(input("> ")) == True:
                pip_class.pythonInstall(latest_python)
                printSuccessMessage(f"If installed correctly, Python {latest_python} should be available to be used!")
                printSuccessMessage("Please restart the script to install!")
                input("> ")
            sys.exit(0)
def install():
    global disabled_url_scheme_installation, use_x86_windows, rebuild_from_source
    global rebuild_from_source_clang, disable_remove_other_operating_systems
    global disabled_shortcuts_installation, use_installation_syncing
    global install_certificates, rebuild_target
    started_build_time = datetime.datetime.now().timestamp()
    if not os.path.exists(os.path.join(cur_path, "Apps")):
        printErrorMessage("There was an issue while finding the Apps folder for installation.")
        return
    if main_os == "Darwin":
        # Legacy EfazRobloxBootstrap path
        legacy_efaz_app = os.path.join(sma["OverallInstall"], "EfazRobloxBootstrap.app")
        obx_lib = os.path.join(pip_class.getUserFolder(), "Library", "OrangeBlox")

        # Fetch and Adjust Configuration Data
        if overwrited:
            printMainMessage("Getting Configuration File Data..")
            obx_plist_path = os.path.expanduser("~/Library/Preferences/dev.efaz.orangeblox.plist")
            has_plist_cfg = False
            if os.path.exists(obx_plist_path):
                pdata = plist_class.readPListFile(obx_plist_path)
                if pdata and pdata.get("Configuration"):
                    has_plist_cfg = True
            if has_plist_cfg:
                main_config = getSettings()
            else:
                cfg_candidates = (
                    os.path.join(sma[main_os][1], "Contents", "Resources", "FastFlagConfiguration.json"),
                    os.path.join(legacy_efaz_app, "Contents", "Resources", "FastFlagConfiguration.json"),
                    os.path.join(cur_path, "Configuration.json"),
                )
                chosen_cfg = next((p for p in cfg_candidates if os.path.exists(p)), "")
                if chosen_cfg and chosen_cfg.endswith("FastFlagConfiguration.json"):
                    with open(chosen_cfg, "r", encoding="utf-8") as f: main_config = json.load(f)
                else: main_config = getSettings(directory=chosen_cfg)
        else:
            main_config = {}
            local_ff = os.path.join(cur_path, "FastFlagConfiguration.json")
            if os.path.exists(local_ff):
                with open(local_ff, "r", encoding="utf-8") as f: main_config = json.load(f)
        adaptOldFastFlags(main_config)

        # Rebuild Clang Apps from Source
        if rebuild_from_source_clang or (main_config.get("EFlagRebuildClangAppFromSourceDuringUpdates") is True and update_mode):
            printMainMessage("Running Clang++ Rebuild..")
            import Apps.Building.Clang.Rebuild as clangRebuild
            pa = getPythonExecutables(pip_class)
            rebuild_code, _ = runChartCode(clangRebuild, clangRebuild.macos[pip_class.getArchitecture()], environment_variables={"IDs": pa})
            if rebuild_code == 0 and full_rebuild_mode and platform.machine() == "arm64":
                printMainMessage("Running Intel Clang++ Rebuild..")
                rebuild_code, _ = runChartCode(clangRebuild, clangRebuild.macos["intel"], environment_variables={"IDs": pa})
            if rebuild_code == 0:
                printSuccessMessage("Rebuilding Clang App succeeded! Continuing to installation..")
            else:
                printErrorMessage(f"Rebuild failed! Status code: {rebuild_code}")
                return

        # Rebuild Pyinstaller & Nuitka Apps
        if rebuild_from_source == 1 or (main_config.get("EFlagRebuildPyinstallerAppFromSourceDuringUpdates") is True and update_mode):
            import Apps.Building.Pyinstaller.Rebuild as pyinstallerRebuild
            printMainMessage("Running Pyinstaller Rebuild..")
            pa = getPythonExecutables(pip_class)
            rebuild_code, _ = runChartCode(pyinstallerRebuild, pyinstallerRebuild.macos[pip_class.getArchitecture()], environment_variables={"IDs": pa})
            if rebuild_code != 0:
                printErrorMessage(f"Rebuild failed! Status code: {rebuild_code}")
                return
            printSuccessMessage("Rebuilding Pyinstaller App succeeded! Continuing to installation..")
            if full_rebuild_mode and platform.machine() == "arm64":
                printMainMessage("Running Intel Pyinstaller Rebuild..")
                intel_pa = getPythonExecutables(PyKits.pip(arch="intel"), arch="intel")
                rebuild_code, _ = runChartCode(pyinstallerRebuild, pyinstallerRebuild.macos["intel"], environment_variables={"IDs": intel_pa})
                if rebuild_code != 0:
                    printErrorMessage(f"Rebuild failed! Status code: {rebuild_code}")
                    return
                printSuccessMessage("Rebuilding Intel Pyinstaller App succeeded! Continuing to installation..")
        elif rebuild_from_source == 2 or (main_config.get("EFlagRebuildNuitkaAppFromSourceDuringUpdates") is True and update_mode):
            import Apps.Building.Nuitka.Rebuild as nuitkaRebuild
            printMainMessage("Running Nuitka Rebuild..")
            pa = getPythonExecutables(pip_class)
            rebuild_code, _ = runChartCode(nuitkaRebuild, nuitkaRebuild.macos[pip_class.getArchitecture()], environment_variables={"IDs": pa})
            if rebuild_code != 0:
                printErrorMessage(f"Rebuild failed! Status code: {rebuild_code}")
                return
            printSuccessMessage("Rebuilding Nuitka App succeeded! Continuing to installation..")
            if full_rebuild_mode and platform.machine() == "arm64":
                printMainMessage("Running Intel Nuitka Rebuild..")
                intel_pa = getPythonExecutables(PyKits.pip(arch="intel"), arch="intel")
                rebuild_code, _ = runChartCode(nuitkaRebuild, nuitkaRebuild.macos["intel"], environment_variables={"IDs": intel_pa})
                if rebuild_code == 0: printSuccessMessage("Rebuilding Intel Nuitka App succeeded! Continuing to installation..")
                else: printErrorMessage(f"Rebuild failed! Status code: {rebuild_code}")
        if rebuild_only_mode: return

        # Unarchive ZIP file
        zip_path = os.path.join(cur_path, "Apps", "OrangeBloxMac.zip")
        mac_tmp_dir = os.path.join(installer_tmp_dir, "OrangeBloxMac")
        if os.path.exists(zip_path):
            printMainMessage("Unzipping Installation ZIP File..")
            try: pip_class.unzipFile(zip_path, mac_tmp_dir, ["arm64", "intel", "OrangeBlox.app"], either=True)
            except Exception as e: printErrorMessage(f"Something went wrong while trying to unzip macOS apps file: {e}")
        else: printYellowMessage("Something went wrong finding OrangeBloxMac.zip. It will require a OrangeBloxMac folder in order for installation to finish.")
        if not os.path.exists(mac_tmp_dir):
            printErrorMessage("Something went wrong trying to find the installation folder.")
            return
        
        # Delete Other Operating System Files
        if not (disable_remove_other_operating_systems or main_config.get("EFlagDisableDeleteOtherOSApps") is True):
            for zip_name in ("OrangeBloxWindows.zip",):
                zip_path = os.path.join(cur_path, "Apps", zip_name)
                if os.path.exists(zip_path): os.remove(zip_path)
            printMainMessage("To help save space, the script has automatically deleted files made for other operating systems!")
        
        # Remove Old Versions of Loader
        if os.path.exists("/Applications/EfazRobloxBootstrapLoader.app"):
            printMainMessage("Removing Older Versions of Bootstrap Loader..")
            shutil.rmtree("/Applications/EfazRobloxBootstrapLoader.app", ignore_errors=True)
        elif os.path.exists(os.path.join(sma[main_os][1], "Contents", "MacOS", "OrangeBlox.app")):
            printMainMessage("Clearing Bootstrap App..")
            shutil.rmtree(os.path.join(sma[main_os][1], "Contents", "MacOS", "OrangeBlox.app"), ignore_errors=True)

        # Clear old app bundle contents (Frameworks, MacOS, CodeSignature) & leaked bundler files
        del_fram = False
        for ind in (1, 2, 3):
            for sub_name in ("Frameworks", "MacOS", "_CodeSignature"):
                sub_path = os.path.join(sma[main_os][ind], "Contents", sub_name)
                if os.path.exists(sub_path):
                    if not del_fram:
                        printMainMessage("Clearing Old App Bundle Binaries & Frameworks..")
                        del_fram = True
                    shutil.rmtree(sub_path, ignore_errors=True)
        cleanBundlerArtifacts(os.path.join(sma[main_os][1], "Contents", "Resources"))

        # Migrate from Legacy Mod Modes
        migrateModModes(cur_path)
        migrateModModes(os.path.join(sma[main_os][1], "Contents", "Resources"))
        
        # Install to /Applications/
        printMainMessage("Installing to Applications Folder..")
        cur_arch = "arm64" if platform.machine() == "arm64" else "intel"
        arch_candidates = ("arm64", "arm") if cur_arch == "arm64" else ("intel", "x86_64")
        app_src = None
        for cand in arch_candidates:
            cand_path = os.path.join(mac_tmp_dir, cand)
            if os.path.exists(os.path.join(cand_path, "OrangeBlox.app")): app_src = cand_path; break
        if not app_src:
            if os.path.exists(os.path.join(mac_tmp_dir, "OrangeBlox.app")): app_src = mac_tmp_dir
            elif os.path.exists(os.path.join(mac_tmp_dir, "arm64", "OrangeBlox.app")): app_src = os.path.join(mac_tmp_dir, "arm64")
            elif os.path.exists(os.path.join(mac_tmp_dir, "intel", "OrangeBlox.app")): app_src = os.path.join(mac_tmp_dir, "intel")
        if not app_src or not os.path.exists(os.path.join(app_src, "OrangeBlox.app")):
            printErrorMessage("Something went wrong trying to find the installation folder.")
            return
        copyTreeWithSymlinks(os.path.join(app_src, "OrangeBlox.app"), sma[main_os][1], ignored=ignore_files)
        copyTreeWithSymlinks(os.path.join(app_src, "OrangePlayRoblox.app"), sma[main_os][2], ignored=frozenset())
        copyTreeWithSymlinks(os.path.join(app_src, "OrangeRunStudio.app"), sma[main_os][3], ignored=frozenset())

        # Prepare Contents of App Folder
        printMainMessage("Fetching App Folder..")
        resources_fold = os.path.join(sma[main_os][1], "Contents", "Resources")
        if os.path.exists(resources_fold):
            # Copy Resources
            legacy_res = os.path.join(sma["OverallInstall"], "EfazRobloxBootstrap.app", "Contents", "Resources")
            prepareAppResources(resources_fold, legacy_res)

            # Reduce macOS Security Measures
            printMainMessage("Reducing Download Safety Measures..")
            xattr_bin = pip_class.getPathFile("/usr/bin/xattr")
            for ind in (1, 2, 3): subprocess.run([xattr_bin, "-rd", "com.apple.quarantine", sma[main_os][ind]], stdout=subprocess.DEVNULL)

            # Clean App
            printMainMessage("Cleaning App..")
            for ind in (1, 2, 3): remove_path(os.path.join(sma[main_os][ind], "Contents", "Resources", "Apps"))

            # Save Configuration Data
            printMainMessage("Configurating App Data..")
            if use_installation_syncing and not any(m in cur_path for m in ("OrangeBlox.app", "EfazRobloxBootstrap.app")):
                main_config["EFlagOrangeBloxSyncDir"] = cur_path
            main_config["EFlagAvailableInstalledDirectories"] = sma
            if not main_config.get("EFlagLinkedComputerID"): main_config["EFlagLinkedComputerID"] = str(uuid.uuid4())
            main_config = migrateLegacyConfig(
                main_config,
                mods_root=os.path.join(obx_lib, "Mods"),
                path_remaps=(),
                new_base=sma[main_os][1],
            )
            saveSettings(main_config, directory=os.path.join(resources_fold, "FastFlagConfiguration.json"))

            # Write LocatedAppDirectory for mini apps
            contents_dir = os.path.join(sma[main_os][1], "Contents")
            for ind in (2, 3):
                with open(os.path.join(sma[main_os][ind], "Contents", "Resources", "LocatedAppDirectory"), "w", encoding="utf-8") as f: f.write(contents_dir)

            # Finalize Installation
            if sma.get("OverallInstall"): setInstalledAppPath(os.path.realpath(sma["OverallInstall"]))
            remove_path(os.path.join(resources_fold, "FastFlagConfiguration.json"))
            remove_path(os.path.join(resources_fold, "Configuration.json"))

            # Migrate Mods Structure
            migrateModStructure(resources_fold)

            # Remove Old App Bundles
            if os.path.exists(os.path.join(legacy_efaz_app, "Contents", "Resources")):
                printMainMessage("Finalizing App Branding..")
                shutil.rmtree(legacy_efaz_app, ignore_errors=True)

            # Proceed to tell install was success!
            elapsed = round(time.time() - started_build_time, 3)
            result_word = "updated" if overwrited else "installed"
            printSuccessMessage(f"Successfully {result_word} OrangeBlox in {elapsed}s!")
        else: printErrorMessage("Something went wrong trying to find the application folder.")
        shutil.rmtree(mac_tmp_dir, ignore_errors=True)
    elif main_os == "Windows":
        # Legacy EfazRobloxBootstrap path
        legacy_win_dir = os.path.join(sma["OverallInstall"], "EfazRobloxBootstrap")

        # Fetch and Adjust Configuration Data
        if overwrited:
            printMainMessage("Getting Configuration File Data..")
            cfg_candidates = (
                os.path.join(sma[main_os][0], "Configuration.json"),
                os.path.join(sma[main_os][0], "FastFlagConfiguration.json"),
                os.path.join(legacy_win_dir, "FastFlagConfiguration.json"),
                os.path.join(cur_path, "Configuration.json"),
            )
            fast_config_path = next((p for p in cfg_candidates if os.path.exists(p)), os.path.join(cur_path, "Configuration.json"))
            main_config = getSettings(directory=fast_config_path)
        else:
            main_config = {}
            local_cfg = os.path.join(cur_path, "Configuration.json")
            if os.path.exists(local_cfg):
                with open(local_cfg, "r", encoding="utf-8") as f: main_config = json.load(f)
        adaptOldFastFlags(main_config)

        # Rebuild Pyinstaller & Nuitka Apps
        def run_windows_rebuild(rebuild_mod, tool_pkg: str, label: str):
            def _build_arch(arch=None):
                build_pip = PyKits.pip(arch=arch)
                if not build_pip.pythonInstalled():
                    printYellowMessage(f"Skipping {label} Rebuild for {arch}: Python ({arch}) not found.")
                    return
                target_arch = build_pip.getArchitecture()
                if not build_pip.installed([tool_pkg]):
                    printYellowMessage(f"Skipping {label} Rebuild for {target_arch}: {tool_pkg} is not installed.")
                    return
                printMainMessage(f"Running {label} Rebuild for {target_arch}..")
                pa = getPythonExecutables(build_pip)
                code, _ = runChartCode(rebuild_mod, rebuild_mod.windows[target_arch], environment_variables={"IDs": pa})
                if code == 0: printSuccessMessage(f"{label} Rebuild Success!")
                else: printErrorMessage(f"{label} Rebuild failed! Status code: {code}")
            cur_arch = pip_class.getArchitecture()
            _build_arch(cur_arch)
            if full_rebuild_mode:
                if cur_arch == "arm":
                    _build_arch("x64")
                    _build_arch("x86")
                elif cur_arch == "x64": _build_arch("x86")
        if rebuild_from_source in (1, 2) or (update_mode and (main_config.get("EFlagRebuildPyinstallerAppFromSourceDuringUpdates") is True or main_config.get("EFlagRebuildNuitkaAppFromSourceDuringUpdates") is True)):
            import Apps.Building.Pyinstaller.Rebuild as pyinstallerRebuild
            run_windows_rebuild(pyinstallerRebuild, "pyinstaller", "Pyinstaller")
        if rebuild_only_mode: return

        # Unzip Installation ZIP
        win_zip = os.path.join(cur_path, "Apps", "OrangeBloxWindows.zip")
        win_tmp_dir = os.path.join(installer_tmp_dir, "OrangeBloxWindows")
        if os.path.exists(win_zip):
            printMainMessage("Unzipping Installation ZIP File..")
            try: pip_class.unzipFile(win_zip, win_tmp_dir, ["x86"] if pip_class.getIf32BitWindows() else ["x64", "x86", "arm64"], either=True)
            except Exception as e: printErrorMessage(f"Something went wrong while trying to unzip Windows apps file: {e}")
        else: printYellowMessage("Something went wrong finding OrangeBloxWindows.zip. It will require a OrangeBloxWindows folder in order for installation to finish.")
        if not os.path.exists(win_tmp_dir):
            printErrorMessage("Something went wrong trying to find the installation folder.")
            return
        
        # Delete Other Operating System Files
        if not (disable_remove_other_operating_systems or main_config.get("EFlagDisableDeleteOtherOSApps") is True):
            deleted_other_os = False
            for mac_zip in ("OrangeBloxMac.zip",):
                mac_zip_path = os.path.join(cur_path, "Apps", mac_zip)
                if os.path.exists(mac_zip_path):
                    os.remove(mac_zip_path)
                    deleted_other_os = True
            if deleted_other_os: printMainMessage("To help save space, the script has automatically deleted files made for other operating systems!")

        # Convert All Mod Modes to Mods
        migrateModModes(cur_path)
        migrateModModes(sma[main_os][0])

        # Install ECC Certificate
        if install_certificates or (main_config.get("EFlagInstallEfazDevECCCertificates") is True and update_mode):
            printMainMessage("Installing Certificates..")
            cert_proc = subprocess.run([
                pip_class.getPathFile(r"C:\Windows\System32\certutil.exe"),
                "-user", "-addstore", "TrustedPublisher",
                os.path.join(cur_path, "Apps", "Storage", "EfazDevECCSecurityCA.cer"),
            ])
            if cert_proc.returncode == 0: printSuccessMessage("Successfully installed EfazDev Code-signing Certificates!")
            else: printErrorMessage("Unable to install certificates!")

        # Copy Apps
        printMainMessage("Creating paths..")
        makedirs(sma[main_os][0])

        # Close running OrangeBlox executable
        if pip_class.getIfProcessIsOpened("OrangeBlox.exe"):
            printMainMessage("Closing OrangeBlox executable in order to install EXE file..")
            pip_class.endProcess("OrangeBlox.exe")

        # Copy EfazRobloxBootstrap
        if os.path.exists(legacy_win_dir):
            printMainMessage("Copying EfazRobloxBootstrap App..")
            pip_class.copyTreeWithMetadata(legacy_win_dir, sma[main_os][0], dirs_exist_ok=True, ignore=ignore_files_func)

        # Install EXE File
        printMainMessage("Installing EXE File..")
        try:
            cleanBundlerArtifacts(sma[main_os][0])
            def _copy_win_arch(arch_folder: str):
                arch_path = os.path.join(win_tmp_dir, arch_folder)
                shutil.copy(os.path.join(arch_path, "OrangeBlox.exe"), sma[main_os][1])
                pip_class.copyTreeWithMetadata(
                    arch_path,
                    sma[main_os][0],
                    dirs_exist_ok=True,
                    symlinks=True,
                    ignore_if_not_exist=True,
                )
            if pip_class.getIf32BitWindows() or use_x86_windows: _copy_win_arch("x86")
            elif pip_class.getIfArmWindows() and os.path.exists(os.path.join(win_tmp_dir, "arm64", "OrangeBlox.exe")): _copy_win_arch("arm64")
            elif os.path.exists(os.path.join(win_tmp_dir, "x64", "OrangeBlox.exe")): _copy_win_arch("x64")
            else:
                printErrorMessage("There was an issue trying to find the x64 version of the Windows app. Would you like to install the 32-bit version? [32-bit Python is not needed.]")
                if not isNo(input("> ")): _copy_win_arch("x86")
                else: sys.exit(0)
        except Exception as e: printErrorMessage(f"There was an issue installing the EXE file: {str(e)}")

        # Reduce Download Safety Measures
        # This can prevent messages from Microsoft Smartscreen
        printMainMessage("Reducing Download Safety Measures..")
        unblock = subprocess.run(["powershell", "-Command", f'Unblock-File -Path "{sma[main_os][1]}"'], shell=True, stdout=subprocess.DEVNULL)
        if unblock.returncode != 0: printErrorMessage(f"Unable to unblock main bootstrap app: {unblock.returncode}")

        # Setup URL Schemes
        should_set_schemes = (
            (not disabled_url_scheme_installation)
            if not instant_install
            else (main_config.get("EFlagDisableURLSchemeInstall") is not True)
        )
        if should_set_schemes:
            printMainMessage("Setting up URL Schemes..")
            for scheme in ("efaz-bootstrap", "orangeblox", "roblox-player", "roblox"): setURLScheme(scheme, sma[main_os][1])
            setFileType(".obx", sma[main_os][1], "OrangeBlox Backup", notify=True)

        # Setup Shortcuts
        if not (disabled_shortcuts_installation or main_config.get("EFlagDisableShortcutsInstall") is True):
            printMainMessage("Setting up shortcuts..")
            try:
                pythoncom.CoInitialize()
                try:
                    shell = win32client.Dispatch("WScript.Shell")
                    start_menu = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu", "Programs")
                    desktop = os.path.join(os.environ["USERPROFILE"], "Desktop")
                    play_icon = os.path.join(sma[main_os][0], "Images", "AppIconPlayRoblox.ico")
                    studio_icon = os.path.join(sma[main_os][0], "Images", "AppIconRunStudio.ico")
                    shortcuts = (
                        (os.path.join(start_menu, "OrangeBlox.lnk"), None, None),
                        (os.path.join(desktop, "OrangeBlox.lnk"), None, None),
                        (os.path.join(desktop, "Roblox Player.lnk"), "orangeblox://continue", play_icon),
                        (os.path.join(start_menu, "Play Roblox.lnk"), "orangeblox://continue", play_icon),
                        (os.path.join(start_menu, "Roblox", "Roblox Player.lnk"), "orangeblox://continue", play_icon),
                        (os.path.join(desktop, "Roblox Studio.lnk"), "orangeblox://run-studio", studio_icon),
                        (os.path.join(start_menu, "Run Studio.lnk"), "orangeblox://run-studio", studio_icon),
                        (os.path.join(start_menu, "Roblox", "Roblox Studio.lnk"), "orangeblox://run-studio", studio_icon),
                    )
                    for lnk_path, args, icon in shortcuts: createWindowsShortcut(shell, sma[main_os][1], lnk_path, icon_path=icon, arguments=args)
                    del shell
                finally: pythoncom.CoUninitialize()
            except Exception as e: printYellowMessage(f"There was an issue setting shortcuts and may be caused due to OneDrive. Error: {e}")

        # Copy App Resources
        printMainMessage("Fetching App Folder..")
        if os.path.exists(sma[main_os][1]) and os.path.exists(sma[main_os][0]):
            # Prepare Resources
            prepareAppResources(sma[main_os][0])

            # Handle Configuration Files
            printMainMessage("Configurating App Data..")
            if disabled_url_scheme_installation is not None: main_config["EFlagDisableURLSchemeInstall"] = bool(disabled_url_scheme_installation)
            if disabled_shortcuts_installation is not None: main_config["EFlagDisableShortcutsInstall"] = bool(disabled_shortcuts_installation)
            norm_cur = cur_path.replace("\\", "/")
            if (
                use_installation_syncing
                and "/Local/OrangeBlox" not in norm_cur
                and not isPathInside(cur_path, sma[main_os][0])
                and not isPathInside(cur_path, legacy_win_dir)
            ):
                main_config["EFlagOrangeBloxSyncDir"] = cur_path
            main_config["EFlagAvailableInstalledDirectories"] = sma
            if not main_config.get("EFlagLinkedComputerID"): main_config["EFlagLinkedComputerID"] = str(uuid.uuid4())
            main_config = migrateLegacyConfig(
                main_config,
                mods_root=os.path.join(sma[main_os][0], "Mods"),
                path_remaps=(),
                new_base=sma[main_os][0],
            )
            compressed = zlib.compress(json.dumps(main_config).encode("utf-8"))
            with open(os.path.join(sma[main_os][0], "Configuration.json"), "wb") as f: f.write(compressed)
            remove_path(os.path.join(sma[main_os][0], "FastFlagConfiguration.json"))

            # Handle Mods Structure
            migrateModStructure(sma[main_os][0])

            # Remove Apps Folder in Installed Folder
            if os.path.exists(os.path.join(sma[main_os][0], "Apps")):
                printMainMessage("Cleaning App..")
                shutil.rmtree(os.path.join(sma[main_os][0], "Apps"), ignore_errors=True)

            # Mark Installation in Windows
            printMainMessage("Marking Program Installation into Windows..")
            key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, r"Software\OrangeBlox")
            win32api.RegSetValueEx(key, "InstallPath", 0, win32con.REG_SZ, sma[main_os][0])
            win32api.RegSetValueEx(key, "Installed", 0, win32con.REG_DWORD, 1)
            win32api.RegCloseKey(key)
            uninstall_reg = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\OrangeBlox"
            key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, uninstall_reg)
            install_py_path = os.path.join(sma[main_os][0], "Install.py")
            reg_values = (
                ("UninstallString", win32con.REG_SZ, f'"{sys.executable}" "{install_py_path}" -un'),
                ("ModifyPath", win32con.REG_SZ, f'"{sys.executable}" "{install_py_path}" -dm'),
                ("DisplayName", win32con.REG_SZ, "OrangeBlox"),
                ("DisplayVersion", win32con.REG_SZ, current_version["version"]),
                ("DisplayIcon", win32con.REG_SZ, os.path.join(sma[main_os][0], "Images", "AppIcon.ico")),
                ("HelpLink", win32con.REG_SZ, "https://github.com/efazdev/orangeblox"),
                ("URLUpdateInfo", win32con.REG_SZ, "https://github.com/efazdev/orangeblox"),
                ("URLInfoAbout", win32con.REG_SZ, "https://github.com/efazdev/orangeblox"),
                ("InstallLocation", win32con.REG_SZ, sma[main_os][0]),
                ("Publisher", win32con.REG_SZ, "EfazDev"),
                ("EstimatedSize", win32con.REG_DWORD, min(getFolderSize(sma[main_os][0], formatWithAbbreviation=False) // 1024, 0x7FFFFFFF)),
            )
            for val_name, val_type, val_data in reg_values: win32api.RegSetValueEx(key, val_name, 0, val_type, val_data)
            win32api.RegCloseKey(key)

            # Finalize Branding
            if os.path.exists(legacy_win_dir):
                printMainMessage("Finalizing App Branding..")
                shutil.rmtree(legacy_win_dir, ignore_errors=True)
                for old_key in (
                    r"Software\EfazRobloxBootstrap",
                    r"Software\Microsoft\Windows\CurrentVersion\Uninstall\EfazRobloxBootstrap",
                ):
                    try: win32api.RegDeleteKey(win32con.HKEY_CURRENT_USER, old_key)
                    except Exception: printErrorMessage(f'Registry key "{old_key}" not found.')
                try:
                    remove_path(os.path.join(os.environ["USERPROFILE"], "Desktop", "Efaz's Roblox Bootstrap.lnk"))
                    remove_path(os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu", "Programs", "Efaz's Roblox Bootstrap.lnk"))
                except Exception as e: printErrorMessage(f"Unable to remove shortcuts: {e}")
            # Finalize App Location
            if sma.get("OverallInstall"): setInstalledAppPath(os.path.realpath(sma["OverallInstall"]))

            # Success!
            elapsed = round(time.time() - started_build_time, 3)
            result_word = "updated" if overwrited else "installed"
            printSuccessMessage(f"Successfully {result_word} OrangeBlox in {elapsed}s!")
            shutil.rmtree(win_tmp_dir, ignore_errors=True)
        else: printErrorMessage("Something went wrong trying to find the installation folder.")
    else: printErrorMessage("OrangeBlox is only supported for macOS and Windows.")
def requestUpdate():
    global disable_remove_other_operating_systems
    printMainMessage("Would you like to delete other operating system versions? (This may save 30MB+ of space) (y/n)")
    if not isYes(input("> ")): disable_remove_other_operating_systems = True
    printMainMessage("Do you want to update OrangeBlox? (This will reupdate all files based on this Installation folder.) (y/n)")
    if isYes(input("> ")):
        if not remove_unneeded_messages: printMainMessage("Yippieee!!!")
        try: install()
        except Exception as e: printErrorMessage(f"Something went wrong during installation: {e}")
        input("> ")
    elif not remove_unneeded_messages: printMainMessage("Aw, well, better next time! (..maybe)")
def requestUninstall():
    target_check = sma[main_os][1] if main_os == "Darwin" else sma[main_os][0]
    if not os.path.exists(target_check):
        printMainMessage("OrangeBlox is not installed on this system.")
        input("> ")
        sys.exit(0)
    if not repair_mode:
        printMainMessage("Are you sure you want to uninstall OrangeBlox from your system? (This will remove the app from your system and reinstall Roblox.) (y/n)")
        res = input("> ")
    else: res = "y"
    if not isYes(res):
        if not remove_unneeded_messages: printMainMessage("Aw, well, better next time! (..maybe)")
        return
    if main_os == "Darwin":
        if pip_class.getIfProcessIsOpened("OrangeBlox.app"):
            printErrorMessage("Please close OrangeBlox.app first before continuing to uninstall!")
            input("> ")
            sys.exit(0)
        for ind, label in ((1, "Main Bootstrap"), (2, "Play Roblox"), (3, "Run Studio")):
            if os.path.exists(sma[main_os][ind]):
                printMainMessage(f"Removing from Applications Folder ({label})..")
                shutil.rmtree(sma[main_os][ind], ignore_errors=True)
        lib_obx = os.path.join(pip_class.getUserFolder(), "Library", "OrangeBlox")
        if os.path.exists(lib_obx):
            printMainMessage("Removing OrangeBlox Data..")
            shutil.rmtree(lib_obx, ignore_errors=True)
    elif main_os == "Windows":
        if pip_class.getIfProcessIsOpened("OrangeBlox.exe"):
            printMainMessage("Ending OrangeBlox.exe in order to uninstall..")
            pip_class.endProcess("OrangeBlox.exe")
        printMainMessage("Resetting URL Schemes..")
        cur = rbxm.getCurrentClientVersion()
        cur_studio = rbxm.getRobloxInstallFolder(studio=True, directory=rf"{pip_class.getLocalAppData()}\Roblox\Versions")
        try:
            setURLScheme("efaz-bootstrap", "")
            setURLScheme("orangeblox", "")
            setFileType(".obx", "", "Uninstalled OrangeBlox", notify=False)
            if cur and cur.get("success") is True:
                player_exe = rf"{pip_class.getLocalAppData()}\Roblox\Versions\{cur['client_version']}\RobloxPlayerBeta.exe"
                setURLScheme("roblox-player", player_exe)
                setURLScheme("roblox", player_exe)
            if cur_studio:
                studio_dir = (
                    rf"{pip_class.getLocalAppData()}\Roblox\Versions\{cur_studio['version']}"
                    if isinstance(cur_studio, dict) and cur_studio.get("success")
                    else str(cur_studio)
                )
                rbx_studio_beta = rf"{studio_dir}\RobloxStudioBeta.exe"
                setURLScheme("roblox-studio", rbx_studio_beta)
                setURLScheme("roblox-studio-auth", rbx_studio_beta)
                setFileType(".rbxl", rbx_studio_beta, "Roblox Place", notify=False)
                setFileType(".rbxlx", rbx_studio_beta, "Roblox Place", notify=False)
                setFileType(".rbx", rbx_studio_beta, "Roblox Place", notify=False)
            ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
        except Exception as e: printErrorMessage(f"Unable to reset URL schemes: {e}")
        printMainMessage("Removing shortcuts..")
        try:
            pythoncom.CoInitialize()
            try:
                shell = win32client.Dispatch("WScript.Shell")
                desktop = os.path.join(os.environ["USERPROFILE"], "Desktop")
                start_menu = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu", "Programs")
                for base in (desktop, start_menu):
                    for lnk in ("Play Roblox.lnk", "Run Studio.lnk", "OrangeBlox.lnk"): remove_path(os.path.join(base, lnk))
                if cur and cur.get("success") is True:
                    player_exe = rf"{pip_class.getLocalAppData()}\Roblox\Versions\{cur['client_version']}\RobloxPlayerBeta.exe"
                    createWindowsShortcut(shell, player_exe, os.path.join(desktop, "Roblox Player.lnk"))
                    createWindowsShortcut(shell, player_exe, os.path.join(start_menu, "Roblox", "Roblox Player.lnk"))
                if cur_studio:
                    studio_exe = None
                    if isinstance(cur_studio, dict) and cur_studio.get("success") is True: studio_exe = rf"{pip_class.getLocalAppData()}\Roblox\Versions\{cur_studio['version']}\RobloxStudioBeta.exe"
                    elif isinstance(cur_studio, str) and os.path.exists(cur_studio): studio_exe = rf"{cur_studio}\RobloxStudioBeta.exe"
                    if studio_exe:
                        createWindowsShortcut(shell, studio_exe, os.path.join(desktop, "Roblox Studio.lnk"))
                        createWindowsShortcut(shell, studio_exe, os.path.join(start_menu, "Roblox", "Roblox Studio.lnk"))
                del shell
            finally: pythoncom.CoUninitialize()
        except Exception as e: printErrorMessage(f"Unable to remove shortcuts: {e}")
        printMainMessage("Unmarking from Windows Program List..")
        for reg_key in (
            r"Software\OrangeBlox",
            r"Software\Microsoft\Windows\CurrentVersion\Uninstall\OrangeBlox",
        ):
            try: win32api.RegDeleteKey(win32con.HKEY_CURRENT_USER, reg_key)
            except Exception: printErrorMessage(f'Registry key "{reg_key}" not found.')
        if os.path.exists(sma[main_os][0]):
            printMainMessage("Removing App Folder..")
            shutil.rmtree(sma[main_os][0], ignore_errors=True)
    if not repair_mode:
        printMainMessage("Preparing to reinstall Roblox..")
        rbxm.temporaryResetCustomizableVariables()
        installer_copy = (
            rf"{rbx.windows_dir}\RobloxPlayerInstaller.exe"
            if main_os == "Windows"
            else os.path.join(rbx.macOS_dir, rbx.macOS_beforeClientServices, "RobloxPlayerInstaller.app")
        )
        rbxm.installRoblox(debug=True, downloadInstaller=True, downloadChannel=None, copyRobloxInstallerPath=installer_copy)
        printSuccessMessage("Successfully uninstalled OrangeBlox and reinstalled Roblox!")
        input("> ")
def verifyIfReadyForRepair(require_apps_folder: bool=False) -> str:
    if require_apps_folder and not os.path.exists(os.path.join(cur_path, "Apps")):
        printErrorMessage("Please use an installation folder to install a new version from before continuing to repair!")
        input("> ")
        sys.exit(0)
    app_location = os.path.join(sma[main_os][1], "Contents", "Resources") if main_os == "Darwin" else sma[main_os][0]
    if not os.path.exists(app_location):
        printErrorMessage("OrangeBlox is not installed!")
        input("> ")
        sys.exit(0)
    proc_name = "OrangeBlox.app" if main_os == "Darwin" else "OrangeBlox.exe"
    if pip_class.getIfProcessIsOpened(proc_name):
        printErrorMessage(f"Please close {proc_name} first before continuing to repair!")
        input("> ")
        sys.exit(0)
    return app_location
def requestRepair():
    global instant_install, repair_mode, overwrited
    printMainMessage("Are you sure you want to repair/reinstall the bootstrap? (y/n)")
    if not isYes(input("> ")): return
    app_location = verifyIfReadyForRepair(require_apps_folder=True)
    repair_mode = True
    repair_path = os.path.join(cur_path, "RepairData")
    if os.path.exists(repair_path): printYellowMessage("Repair Data already exists!")
    else: printMainMessage("Making Repair Data Folder..")
    printMainMessage("Finding app..")
    stageUserData(app_location, repair_path)
    printMainMessage("Uninstalling Bootstrap..")
    try: requestUninstall()
    except Exception as e:
        printErrorMessage(f"Something went wrong during uninstallation: {e}")
        printErrorMessage("Your data is saved inside the RepairData folder.")
        input("> ")
    printMainMessage("Redirecting to install mode.")
    instant_install = True
    overwrited = False
    try:
        install()
        printMainMessage("Installation was a success! Preparing data..")
        printMainMessage("Copying Configuration.json..")
        ff_repair = os.path.join(repair_path, "FastFlagConfiguration.json")
        if os.path.exists(ff_repair):
            with open(ff_repair, "r", encoding="utf-8") as f: main_config = json.load(f)
        else: main_config = loadEncryptedJSON(os.path.join(repair_path, "Configuration.json"))
        if main_os == "Darwin":
            saveSettings(main_config)
            mods_target_folder = os.path.join(pip_class.getUserFolder(), "Library", "OrangeBlox", "Mods")
        else:
            saveSettings(main_config, directory=os.path.join(app_location, "Configuration.json"))
            shutil.copy(os.path.join(repair_path, "Configuration.json"), os.path.join(app_location, "Configuration.json"))
            mods_target_folder = os.path.join(app_location, "Mods")
        for cat in MOD_CATEGORIES:
            printMainMessage(f"Copying {cat}..")
            pip_class.copyTreeWithMetadata(
                os.path.join(repair_path, cat),
                os.path.join(mods_target_folder, cat),
                dirs_exist_ok=True,
                ignore_if_not_exist=True,
            )
        printMainMessage("Finished transferring! Deleting repair data..")
        shutil.rmtree(repair_path, ignore_errors=True)
        printSuccessMessage("Successfully repaired OrangeBlox!")
        input("> ")
    except Exception as e:
        printErrorMessage(f"Something went wrong during installation: {e}")
        printErrorMessage("Your data is saved inside the RepairData folder.")
        input("> ")
def requestBackup():
    printMainMessage("Are you sure you want to backup bootstrap data? This will save to a new file called Backup.obx (y/n)")
    if not isYes(input("> ")): return
    app_location = verifyIfReadyForRepair(require_apps_folder=False)
    backup_path = os.path.join(cur_path, "Backup")
    if os.path.exists(backup_path): printYellowMessage("Backup Folder already exists!")
    else: printMainMessage("Making Backup Folder..")
    printMainMessage("Finding app..")
    stageUserData(app_location, backup_path)
    printMainMessage("Archiving Backup..")
    backup_obx = os.path.join(cur_path, "Backup.obx")
    backup_zip = os.path.join(cur_path, "Backup.zip")
    remove_path(backup_obx)
    remove_path(backup_zip)
    if main_os == "Darwin":
        items = os.listdir(backup_path)
        s = subprocess.run([pip_class.getPathFile("/usr/bin/zip"), "-r", "-y", backup_zip, *items], cwd=backup_path)
        if s.returncode == 0 and os.path.exists(backup_zip): os.rename(backup_zip, backup_obx)
    elif main_os == "Windows":
        s = subprocess.run(
            f'powershell Compress-Archive -Path * -Update -DestinationPath "{backup_zip}"',
            cwd=backup_path,
            shell=True,
        )
        if s.returncode == 0 and os.path.exists(backup_zip): os.rename(backup_zip, backup_obx)
    printMainMessage("Cleaning up..")
    shutil.rmtree(backup_path, ignore_errors=True)
    printSuccessMessage("Successfully backed up OrangeBlox data!")
    printSuccessMessage(f"Application Path: {app_location}")
    printSuccessMessage(f"File Path: {backup_obx}")
    input("> ")
def display_update_channel_info(latest_vers: dict, cfg: dict) -> str:
    download_location = latest_vers.get("download_location", "https://github.com/EfazDev/orangeblox/archive/refs/heads/main.zip")
    ver_num = latest_vers["latest_version"]
    release_zip = f"https://github.com/EfazDev/orangeblox/releases/download/v{ver_num}/OrangeBlox-v{ver_num}.zip"
    if download_location == "https://github.com/EfazDev/orangeblox/archive/refs/heads/main.zip":
        download_location = release_zip
        printSuccessMessage("✅ This version is a public update available on GitHub for viewing.")
        printSuccessMessage("✅ For information about this update, use this link: https://github.com/EfazDev/orangeblox/releases")
        printSuccessMessage(f"✅ Download Location: {download_location}")
    elif download_location == "https://github.com/EfazDev/orangeblox/archive/refs/heads/beta.zip":
        download_location = release_zip
        printYellowMessage("⚠️ This version is a beta version of OrangeBlox and may cause issues with your installation.")
        printYellowMessage("⚠️ For information about this update, use this link: https://github.com/EfazDev/orangeblox/releases")
        printSuccessMessage(f"⚠️ Download Location: {download_location}")
    elif cfg.get("EFlagRobloxBootstrapUpdatesAuthorizationKey", "") != "":
        printYellowMessage("🔨 This version is an update configured from an organization (this may still be a modified and an unofficial OrangeBlox version.)")
        printYellowMessage("🔨 For information about this update, contact your administrator!")
        printSuccessMessage(f"🔨 Download Location: {download_location}")
    else:
        printErrorMessage("❌ The download location is different from the official GitHub link!")
        printErrorMessage("❌ You may be downloading an unofficial OrangeBlox version! Download a copy from https://github.com/EfazDev/orangeblox!")
        printSuccessMessage(f"❌ Download Location: {download_location}")
    return download_location
            
# Block Non-Main Runtimes
if __name__ != "__main__":
    class OrangeBloxInstallerNotModule(Exception): pass
    raise OrangeBloxInstallerNotModule("The installer for OrangeBlox is only a runable instance, not a module.")

# Argument Based Installs
argv_list = sys.argv[1:]
argv_set = set(argv_list)
if "--rebuild-mode" in argv_set or "-r" in argv_set or "--rebuild-only" in argv_set or "-ro" in argv_set:
    rebuild_mode = True
    disable_remove_other_operating_systems = True
    instant_install = True
elif "--update-mode" in argv_set or "-u" in argv_set:
    silent_mode = True
    instant_install = True
    disable_remove_other_operating_systems = True
    update_mode = True
else:
    if "--install" in argv_set or "-i" in argv_set: instant_install = True
    if "--silent" in argv_set or "-s" in argv_set: silent_mode = True
    elif not ("--no-clear" in argv_set or "-nc" in argv_set): terminal.clear()
    if "--disable-remove" in argv_set: disable_remove_other_operating_systems = True
if "--disable-installation-sync" in argv_set or "-ds" in argv_set: use_installation_syncing = False
if "--enable-unneeded-messages" in argv_set or "-eu" in argv_set: remove_unneeded_messages = False
if "--disable-url-schemes" in argv_set or "-du" in argv_set: disabled_url_scheme_installation = True
if "--disable-shortcuts" in argv_set or "-ds" in argv_set: disabled_shortcuts_installation = True
nuitka_win_redirected = False
if "--rebuild-pyinstaller" in argv_set or "-rp" in argv_set: rebuild_from_source = 1
if "--rebuild-nuitka" in argv_set or "-rn" in argv_set: rebuild_from_source = 2
if main_os == "Windows" and rebuild_from_source == 2:
    rebuild_from_source = 1
    nuitka_win_redirected = True
if "--rebuild-only" in argv_set or "-ro" in argv_set: rebuild_only_mode = True
if "--full-rebuild" in argv_set or "-fb" in argv_set: full_rebuild_mode = True
if "--uninstall-mode" in argv_set or "-un" in argv_set: uninstall_mode = True
if "--repair-mode" in argv_set or "-k" in argv_set: repair_argv_mode = True
if "--backup-mode" in argv_set or "-b" in argv_set: backup_mode = True
if "--use-sudo-for-codesign" in argv_set or "-s" in argv_set: use_sudo_for_codesign = True
if "--rebuild-clang" in argv_set or "-rc" in argv_set: rebuild_from_source_clang = True
if "--use-x86-windows" in argv_set or "-x86" in argv_set: use_x86_windows = True
if "--download-media" in argv_set or "-dm" in argv_set: download_mode = True

# Requirement Checks
startMessage()
if nuitka_win_redirected:
    printYellowMessage("Nuitka rebuilds are disabled on Windows; using Pyinstaller instead.")
if pip_class.getIfRunningWindowsAdmin() and not rebuild_only_mode:
    printSystemMessage("--- Admin Permissions Not Required ---")
    printErrorMessage("Please run OrangeBlox under user permissions instead of running administrator!")
    input("> ")
    sys.exit(0)

# Python Modules (Pypi Installed)
if rebuild_from_source == 1: rebuild_target = ["pyinstaller"]
elif rebuild_from_source == 2: rebuild_target = ["Nuitka"]
os_packages = (
    ["posix-ipc", "pyobjc-core", "pyobjc-framework-Quartz", "pyobjc-framework-Cocoa"]
    if main_os == "Darwin"
    else ["pywin32", "plyer"]
)
try:
    pypresence = pip_class.importModule("pypresence")
    psutil = pip_class.importModule("psutil")
    truststore = pip_class.importModule("truststore")
    if main_os == "Darwin":
        posix_ipc = pip_class.importModule("posix_ipc")
        objc = pip_class.importModule("objc")
    elif main_os == "Windows":
        win32com = pip_class.importModule("win32com")
        plyer = pip_class.importModule("plyer")
    if rebuild_target and not pip_class.installed(rebuild_target, boolonly=True): raise RuntimeError(f"Please install {rebuild_target[0]} for this mode!")
    if rebuild_target and full_rebuild_mode:
        req_check_pkgs = (
            rebuild_target + ["pyobjc-core", "pyobjc-framework-Quartz", "pyobjc-framework-Cocoa", "truststore"]
            if main_os == "Darwin"
            else rebuild_target + ["plyer", "truststore"]
        )
        cur_arch = pip_class.getArchitecture()
        target_archs = []
        if cur_arch == "arm":
            if main_os == "Windows": target_archs = ["x64", "x86"]
            elif rebuild_from_source in (1, 2): target_archs = ["intel"]
        elif cur_arch == "x64": target_archs = ["x86"]
        for arch in target_archs:
            arch_py = PyKits.pip(arch=arch)
            if arch_py.pythonInstalled() and not arch_py.installed(req_check_pkgs, boolonly=True): raise RuntimeError(f"Requesting install for {arch} python!")
except Exception:
    pip_class.debug = True
    pip_class.install(["pypresence", "psutil", "truststore"] + rebuild_target)
    pip_class.install(os_packages)
    if rebuild_target and full_rebuild_mode:
        cur_arch = pip_class.getArchitecture()
        target_archs = (
            (["x64", "x86"] if main_os == "Windows" else ["intel"])
            if cur_arch == "arm"
            else (["x86"] if cur_arch == "x64" else [])
        )
        for arch in target_archs:
            arch_py = PyKits.pip(arch=arch)
            if arch_py.pythonInstalled():
                arch_py.debug = True
                arch_py.install(["pypresence", "psutil", "truststore"] + rebuild_target)
                arch_py.install(os_packages)
    terminal.clear()
    pip_class.restartScript("Install.py", sys.argv)
import psutil
if main_os == "Windows":
    import pythoncom  # type: ignore
    import win32com.client as win32client  # type: ignore
    import win32api  # type: ignore
    import win32con  # type: ignore

# App Paths & Details
makedirs(installer_tmp_dir)
expected_app_path, default_app_path = getInstalledAppPath()
org_expected_app_path, _ = getOriginalInstalledAppPath()
obx_candidate = build_sma_paths(expected_app_path) if expected_app_path else sma
obx_installed = os.path.exists(obx_candidate[main_os][0]) and (
    os.path.exists(obx_candidate[main_os][1]) or os.path.exists(os.path.join(obx_candidate[main_os][0], "Main.py"))
)
active_install_base = expected_app_path if obx_installed else (org_expected_app_path or expected_app_path)
expected_app_paths = build_sma_paths(active_install_base) if active_install_base else sma
efaz_bootstrap_installed = (
    os.path.exists(os.path.join(expected_app_paths["OverallInstall"], "EfazRobloxBootstrap"))
    or os.path.exists(os.path.join(expected_app_paths["OverallInstall"], "EfazRobloxBootstrap.app"))
)
rbx.orangeblox_mode = True
main_config = {}
obx_versions_path = (
    os.path.join(pip_class.getUserFolder(), "Library", "OrangeBlox", "Versions")
    if main_os == "Darwin"
    else os.path.join(expected_app_paths[main_os][0], "Versions")
)
if obx_installed and (
    os.path.exists(obx_versions_path)
    or (main_os == "Darwin" and os.path.exists(os.path.join(expected_app_paths[main_os][1], "Contents", "Resources", "Versions")))
):
    versions_folder = obx_versions_path
    main_config = getSettings(directory=os.path.join(expected_app_paths[main_os][0], "Configuration.json"))
else:
    versions_folder = None
if versions_folder:
    rbx.windows_versions_dir = versions_folder
    rbx.windows_player_folder_name = main_config.get("EFlagBootstrapRobloxInstallFolderName", "com.roblox.robloxplayer")
    rbx.windows_studio_folder_name = main_config.get("EFlagBootstrapRobloxStudioInstallFolderName", "com.roblox.robloxstudio")
    rbx.macOS_dir = os.path.join(versions_folder, "Roblox.app")
    rbx.macOS_studioDir = os.path.join(versions_folder, "Roblox Studio.app")
    rbx.macOS_installedPath = versions_folder
    installed_roblox_version = rbxm.getCurrentClientVersion()
    if installed_roblox_version.get("success") is True:
        installed_studio_version = rbxm.getCurrentClientVersion(studio=True)
        if installed_studio_version.get("success") is True:
            if installed_studio_version["version"] == installed_roblox_version["version"]: printMainMessage(f"Current Roblox & Roblox Studio Version: {installed_roblox_version['version']}")
            else:
                printMainMessage(f"Current Roblox Version: {installed_roblox_version['version']}")
                printMainMessage(f"Current Roblox Studio Version: {installed_studio_version['version']}")
        else: printMainMessage(f"Current Roblox Version: {installed_roblox_version['version']}")
printMainMessage(f"Installation Folder: {cur_path}")
overwrited = False
if obx_installed or efaz_bootstrap_installed:
    overwrited = True
    sma = expected_app_paths

# Installer
printSystemMessage("--- Updater ---" if overwrited else "--- Installer ---")
if silent_mode or instant_install:
    instant_install = True
    try: install()
    except Exception as e: printErrorMessage(f"Something went wrong during installation: {e}")
    if not silent_mode and not rebuild_mode: input("> ")
else:
    printMainMessage("Welcome to OrangeBlox Installer 🍊!")
    printMainMessage("OrangeBlox is a Roblox bootstrap that allows you to add modifications to your Roblox client using files, activity tracking and Python!")
    version_endpoint = (
        "https://obx.efaz.dev/Version.json"
        if current_version["version"].split(".")[2].isdigit()
        else "https://obxbeta.efaz.dev/Version.json"
    )
    if download_mode or not os.path.exists(os.path.join(cur_path, "Apps")):
        waitForInternet()
        latest_vers_res = requests.get(version_endpoint)
        if latest_vers_res.ok:
            latest_vers = latest_vers_res.json
            printSystemMessage("--- Bootstrap Media ---")
            printMainMessage("Would you like to temporarily download the OrangeBlox Installer into a new folder? (y/n)")
            download_location = display_update_channel_info(latest_vers, main_config)
            printSuccessMessage(f"Latest Version: v{latest_vers['latest_version']}")
            if isYes(input("> ")):
                printMainMessage("Downloading latest version..")
                with tempfile.TemporaryDirectory(prefix="OrangeBloxInstaller") as temp_dir:
                    zip_file_path = os.path.join(temp_dir, "Installer.zip")
                    download_update = requests.download(download_location, zip_file_path, threads=4)
                    if download_update.ok:
                        printMainMessage("Download Success! Extracting ZIP now!")
                        zip_extract = pip_class.unzipFile(zip_file_path, temp_dir, ["Main.py", "RobloxManager.py", "OrangeAPI.py", "Configuration.json", "Apps"])
                        if zip_extract.returncode == 0:
                            printMainMessage("Extracted successfully! Running Installer!")
                            subprocess.run(args=[sys.executable, os.path.join(temp_dir, "Install.py")], check=False)
                            printSuccessMessage("Success!")
                            sys.exit(0)
                        else:
                            printMainMessage("Cleaning up files..")
                            printErrorMessage("Extracting ZIP File failed. Would you like to continue without updating? (y/n)")
                            if not isYes(input("> ")): sys.exit(0)
                    else:
                        printErrorMessage("Downloading ZIP File failed. Would you like to continue without updating? (y/n)")
                        if not isYes(input("> ")): sys.exit(0)
        else: printErrorMessage("There was an issue while checking for updates.")
    if not overwrited:
        printMainMessage("Before we continue to installing, you must follow this guide on how to navigate, so you can use for when you're using the bootstrap!")
        printSystemMessage("--- Step 1 ---")
        printMainMessage("First, it's important that you best understand on how the choosing works.")
        printMainMessage('Let\'s start off with a quick input! Let\'s say you want to enable this option (use the prompt here for the example), enter "y"!')
        while not isYes(input("> ")): printErrorMessage("Uhm, not quite. Try again!")
        printSystemMessage("--- Step 2 ---")
        printMainMessage("Congrats! You completed the first step!")
        printMainMessage('Now, let\'s try that again! But instead, enter "n" for you don\'t want this option!')
        while not isNo(input("> ")): printErrorMessage("Uhm, not quite. Try again!")
        printSystemMessage("--- Step 3 ---")
        printMainMessage("You're getting good at this!")
        printMainMessage("Now, let's learn about how you select from a list. Take the list below for an example.")
        printMainMessage("Try selecting a number that is next to that option!")
        ui_messages = (
            "Do jumping-jacks",
            "Do push-ups",
            "Do curl-ups",
            "Do weight-lifting",
            "Do neither",
            "Do all of the above",
        )
        printSystemMessage("--- Select Option ---")
        main_ui_options = {}
        for ind, msg in enumerate(ui_messages, start=1):
            translated = ts(msg)
            printMainMessage(f"[{ind}] {translated}")
            main_ui_options[str(ind)] = translated
        while True:
            res = input("> ").strip()
            if res in main_ui_options:
                printSuccessMessage(f"You have selected {main_ui_options[res]}!")
                break
            printErrorMessage("Uhm, not quite an option here, try again!")
        printMainMessage("And now you're ready on how to navigate! You will have to repeat this again once you install it but at least you know how to do it!")
        printMainMessage("Anyway, here's some questions to answer regarding the install.")
        printMainMessage("Would you like to check for any new bootstrap updates right now? (y/n)")
        a = input("> ")
        if isYes(a) == True:
            latest_vers_res = requests.get(version_endpoint)
            if latest_vers_res.ok:
                latest_vers = latest_vers_res.json
                cur_ver_str = current_version.get("version", "1.0.0")
                lat_ver_str = latest_vers.get("latest_version", "1.0.0")
                parse_ver = lambda v: tuple((0, int(x)) if x.isdigit() else (1, x) for x in re.findall(r"\d+|\w+", str(v)))
                if parse_ver(cur_ver_str) < parse_ver(lat_ver_str):
                    printSystemMessage("--- New Bootstrap Update ---")
                    printMainMessage("We have detected a new version of OrangeBlox! Would you like to install it? (y/n)")
                    download_location = display_update_channel_info(latest_vers, main_config)
                    printSuccessMessage(f"v{cur_ver_str} [Current] => v{lat_ver_str} [Latest]")
                    if isYes(input("> ")):
                        printMainMessage("Downloading latest version..")
                        update_zip_path = os.path.join(cur_path, "Update.zip")
                        update_tmp_dir = os.path.join(installer_tmp_dir, "Update")
                        download_update = requests.download(download_location, update_zip_path, threads=4)
                        if download_update.ok:
                            printMainMessage("Download Success! Extracting ZIP now!")
                            makedirs(update_tmp_dir)
                            zip_extract = pip_class.unzipFile(update_zip_path, update_tmp_dir, ["Main.py", "RobloxManager.py", "OrangeAPI.py", "Configuration.json", "Apps"])
                            if zip_extract.returncode == 0:
                                printMainMessage("Extracted successfully! Installing Files!")
                                with os.scandir(update_tmp_dir) as entries:
                                    for entry in entries:
                                        dest_path = os.path.join(cur_path, entry.name)
                                        if entry.is_dir(): pip_class.copyTreeWithMetadata(entry.path, dest_path, dirs_exist_ok=True)
                                        elif not entry.name.endswith(".json"): shutil.copy2(entry.path, dest_path)
                                printMainMessage("Cleaning up files..")
                                remove_path(update_zip_path)
                                shutil.rmtree(update_tmp_dir, ignore_errors=True)
                                printSuccessMessage(f"Update to v{latest_vers.get('version', lat_ver_str)} was finished successfully! Restarting installer..")
                                subprocess.run(args=[sys.executable] + sys.argv)
                                sys.exit(0)
                            else:
                                printMainMessage("Cleaning up files..")
                                remove_path(update_zip_path)
                                shutil.rmtree(update_tmp_dir, ignore_errors=True)
                                printErrorMessage("Extracting ZIP File failed. Would you like to continue without updating? (y/n)")
                                if not isYes(input("> ")): sys.exit(0)
                        else:
                            printErrorMessage("Downloading ZIP File failed. Would you like to continue without updating? (y/n)")
                            if not isYes(input("> ")): sys.exit(0)
                elif cur_ver_str > lat_ver_str: printSuccessMessage("The bootstrap is a beta version! No updates are needed!")
                else: printMainMessage("The bootstrap is currently on the latest version! No updates are needed!")
            else: printErrorMessage("There was an issue while checking for updates.")

        if main_os == "Windows":
            printMainMessage("Would you like to set the URL Schemes for the Roblox Client and the bootstrap? [Needed for Link Shortcuts and when Roblox updates] (y/n)")
            if not isYes(input("> ")): disabled_url_scheme_installation = True
            printMainMessage("Would you like to make shortcuts for the bootstrap? [Needed for launching through the Windows Start Menu and Desktop] (y/n)")
            if not isYes(input("> ")): disabled_shortcuts_installation = True
        printMainMessage("Install Information!")
        printMainMessage("In order to allow running for the first time, we're gonna reduce download securities for the app bundle. [This won't affect other apps or downloaded files]")
        printMainMessage("This will not bypass scans by your anti-virus software. It will only allow running by the operating system.")
        input("> ")
        printMainMessage("Would you like to allow syncing configurations and mods from this folder to the app? (Only 1 installation folder can be used) (y/n)")
        if not isYes(input("> ")): use_installation_syncing = False
        if main_os == "Windows":
            printMainMessage("Would you like to rebuild the main app based on source code using Pyinstaller? (y/n)")
            printYellowMessage("Pyinstaller is required to be installed for this to work.")
            if isYes(input("> ")):
                if not pip_class.installed(["pyinstaller"], boolonly=True): pip_class.install(["pyinstaller"])
                rebuild_from_source = 1
        else:
            printMainMessage("Would you like to rebuild the main app based on source code?")
            printMainMessage("[1] = Pyinstaller")
            printMainMessage("[2] = Nuitka [CAN TAKE A WHILE]")
            printMainMessage("[n] = No")
            rb_choice = input("> ").strip().lower()
            if rb_choice == "1":
                printYellowMessage("Pyinstaller is required to be installed for this to work.")
                if not pip_class.installed(["pyinstaller"], boolonly=True): pip_class.install(["pyinstaller"])
                rebuild_from_source = 1
                if main_os == "Darwin":
                    printMainMessage("Would you like to rebuild the Bootstrap Loader, Play Roblox app and Run Studio app based on source code? (y/n)")
                    printYellowMessage("Clang++ is required to be installed on your Mac in order to use.")
                    if isYes(input("> ")): rebuild_from_source_clang = True
            elif rb_choice == "2":
                printYellowMessage("Nuitka and a C compiler are required to be installed for this to work.")
                rebuild_from_source = 2
                if main_os == "Darwin":
                    printMainMessage("Would you like to rebuild the Bootstrap Loader, Play Roblox app and Run Studio app based on source code? (y/n)")
                    printYellowMessage("Clang++ is required to be installed on your Mac in order to use.")
                    if isYes(input("> ")): rebuild_from_source_clang = True
        if main_os == "Windows":
            printMainMessage("Would you like to set an install location for the bootstrap? (y/n)")
            if isYes(input("> ")):
                try:
                    folder_res = file_selector.select_folder(title="Select an installation path to install the Bootstrap!", initialdir=default_app_path)
                    if folder_res.ok and os.path.isdir(folder_res.path):
                        folder_path = folder_res.path
                        printMainMessage(f"You have selected the following folder to install the bootstrap into: {folder_path}")
                        printMainMessage(f"Example Resemblance: {os.path.join(folder_path, 'OrangeBlox', 'OrangeBlox.exe')}")
                        printMainMessage("Would you like to install into this folder? (y/n)")
                        if isYes(input("> ")):
                            if os.path.exists(os.path.join(folder_path, "OrangeBlox")): printErrorMessage("An OrangeBlox instance already exists in this folder!")
                            else: sma = build_sma_paths(folder_path)
                        else: printMainMessage("Alright, it's your choice! In order to reselect, please restart setup!")
                    else: printMainMessage("No folder was selected.")
                except Exception: printErrorMessage("There was an error selecting a folder!")
        printMainMessage("Would you like to delete other operating system versions? (This may save 30MB+ of space) (y/n)")
        if not isYes(input("> ")): disable_remove_other_operating_systems = True
        if main_os == "Windows":
            printMainMessage("Would you like to enable installing the latest version of EfazDev ECC Security CA? (y/n)")
            printYellowMessage("This is apart of code-signing and may affect security.")
            if isYes(input("> ")): install_certificates = True
        if not remove_unneeded_messages: printMainMessage("Alright now, last question, select carefully!")
        printMainMessage("Do you want to install OrangeBlox into your system? (y/n)")
        if isYes(input("> ")):
            if not remove_unneeded_messages: printMainMessage("Yippieee!!!")
            try: install()
            except Exception as e: printErrorMessage(f"Something went wrong during installation: {e}")
            input("> ")
        elif not remove_unneeded_messages: printMainMessage("Aw, well, better next time! (..maybe)")
    else:
        if uninstall_mode: requestUninstall()
        elif repair_argv_mode: requestRepair()
        elif backup_mode: requestBackup()
        else:
            printMainMessage("Please select an installer option you want to do!")
            printMainMessage("[1] Update Bootstrap")
            printMainMessage("[2] Uninstall Bootstrap")
            printMainMessage("[3] Repair Bootstrap")
            printMainMessage("[4] Backup Bootstrap")
            printMainMessage("[*] Exit Installer")
            dispatch = {
                "1": requestUpdate,
                "2": requestUninstall,
                "3": requestRepair,
                "4": requestBackup,
            }
            action = dispatch.get(input("> ").strip())
            if action: action()
if update_mode:
    if main_os == "Darwin":
        if os.path.exists(sma[main_os][1]):
            printMainMessage("Loading OrangeBlox executable!")
            subprocess.Popen(
                f"sleep 2 && /usr/bin/open -a '{sma[main_os][1]}'",
                shell=True,
                start_new_session=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        else: printErrorMessage("Bootstrap Launch Failed: App is not installed.")
    elif main_os == "Windows":
        exe_path = os.path.join(sma[main_os][0], "OrangeBlox.exe")
        if os.path.exists(exe_path):
            printMainMessage("Loading OrangeBlox.exe!")
            subprocess.Popen([exe_path])
        else: printErrorMessage("Bootstrap Launch Failed: App is not installed.")
sys.exit(0)