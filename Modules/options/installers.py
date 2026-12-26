# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0n
# 

import os
import sys
import shutil
import tempfile
import platform
import subprocess
import ctypes

import Modules.config as cf
from Modules.printing import *
from Modules.startup import *
from Modules.utils import *

# Helper Functions
def _fetch_latest_version():
    printDebugMessage("Setting Installed App Path to Local User..") 
    if cf.main_os == "Darwin": setInstalledAppPath(os.path.realpath(os.path.join(cf.macos_app_path, "../") + "/"))
    elif cf.main_os == "Windows": setInstalledAppPath(os.path.realpath(cf.cur_path))
    printDebugMessage("Sending Request to Bootstrap Version Servers..") 
    version_server = cf.main_config.get("EFlagBootstrapUpdateServer", "https://obx.efaz.dev/Version.json")
    if not (isinstance(version_server, str) and version_server.startswith("https://")): version_server = "https://obx.efaz.dev/Version.json"
    headers = {
        "X-Bootstrap-Version": cf.current_version.get("version", "1.0.0"), 
        "X-Python-Version": platform.python_version(), 
        "X-Authorization-Key": cf.main_config.get("EFlagUpdatesAuthorizationKey", "")
    }
    try: 
        res = cf.requests.get(version_server, headers=headers)
        printDebugMessage(f'Called ({version_server}): {res.json if res.ok else "Failed"}') 
        return res
    except Exception: return PyKits.InstantRequestJSONResponse(ok=False)
def _print_update_info(latest_vers):
    download_location = latest_vers.get("download_location", "https://github.com/EfazDev/orangeblox/archive/refs/heads/main.zip")
    possible_download_path = os.path.join(cf.user_folder, f"OrangeBlox_v{latest_vers['latest_version']}.zip")
    is_unofficial = False
    if download_location == "https://github.com/EfazDev/orangeblox/archive/refs/heads/main.zip":
        download_location = f"https://github.com/EfazDev/orangeblox/releases/download/v{latest_vers['latest_version']}/OrangeBlox-v{latest_vers['latest_version']}.zip"
        printSuccessMessage("✅ This version is a public update available on GitHub for viewing.")
        printSuccessMessage("✅ For information about this update, use this link: https://github.com/EfazDev/orangeblox/releases")
    elif download_location == "https://github.com/EfazDev/orangeblox/archive/refs/heads/beta.zip":
        download_location = f"https://github.com/EfazDev/orangeblox/releases/download/v{latest_vers['latest_version']}/OrangeBlox-v{latest_vers['latest_version']}.zip"
        printYellowMessage(f"⚠️ This version is a beta version of {obName0()} and may cause issues with your installation.")
        printYellowMessage("⚠️ For information about this update, use this link: https://github.com/EfazDev/orangeblox/releases")
    elif cf.main_config.get("EFlagUpdatesAuthorizationKey", "") != "":
        printYellowMessage("🔨 This version is an update configured from an organization (this may still be a modified and an unofficial OrangeBlox version.)")
        printYellowMessage("🔨 For information about this update, contact your administrator!")
    else:
        is_unofficial = True
        printErrorMessage("❌ The download location is different from the official GitHub link!")
        printErrorMessage(f"❌ You may be downloading an unofficial {obName0()} version! Download a copy from https://github.com/EfazDev/orangeblox!")
    if is_unofficial or cf.main_config.get("EFlagUpdatesAuthorizationKey", "") != "": printErrorMessage(f"Download Location: {download_location} => {possible_download_path}")
    else: printSuccessMessage(f"Download Location: {download_location} => {possible_download_path}")
    return download_location
def _copy_update_files(src_dir, dest_dir):
    for file in os.listdir(src_dir):
        src_path = os.path.join(src_dir, file)
        dest_path = os.path.join(dest_dir, file)
        try:
            if os.path.isdir(src_path): cf.pip_class.copyTreeWithMetadata(src_path, dest_path, dirs_exist_ok=True)
            elif not file.endswith(".json") or file == "Version.json": shutil.copy2(src_path, dest_path)
        except Exception: printDebugMessage(f"Update Error for {src_path}: \n{trace()}")
def _setup_windows_studio_registry():
    def set_url_scheme(protocol, exe_path):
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
    def set_file_type_reg(extension, exe_path, file_type):
        try:
            extension = extension if extension.startswith('.') else f'.{extension}'
            key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, f"Software\\Classes\\{extension}")
            win32api.RegSetValue(key, "", win32con.REG_SZ, file_type)
            win32api.RegCloseKey(key)
            key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, f"Software\\Classes\\{file_type}\\shell\\open\\command")
            win32api.RegSetValue(key, "", win32con.REG_SZ, f'"{exe_path}" "%1"')
            win32api.RegCloseKey(key)
            key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, f"Software\\Classes\\{file_type}\\DefaultIcon")
            win32api.RegSetValue(key, "", win32con.REG_SZ, f"{exe_path},0")
            win32api.RegCloseKey(key)
            ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
            printDebugMessage(f'File Handling "{extension}" has been set for "{exe_path}"')
        except Exception as e: printErrorMessage(f"An error occurred: {e}")
    cur_studio = cf.rbxm.getRobloxInstallFolder(directory=os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "Versions"), studio=True)
    if cur_studio:
        rbx_studio_beta = os.path.join(cur_studio, "RobloxStudioBeta.exe")
        set_url_scheme("roblox-studio", rbx_studio_beta)
        set_url_scheme("roblox-studio-auth", rbx_studio_beta)
        set_file_type_reg(".rbxl", rbx_studio_beta, "Roblox Place")
        set_file_type_reg(".rbxlx", rbx_studio_beta, "Roblox Place")
        set_file_type_reg(".rbx", rbx_studio_beta, "Roblox Place")

# Functions
def continueToOrangeBloxInstaller():
    printSystemMessage(f"--- Run {obName0()} Installer ---")
    has_sync = checkSyncFolder()
    msg = f"Are you sure you want to run {obName0()} installer from installation folder?" if has_sync else f"Are you sure you want to run {obName0()} installer?"
    printMainMessage(msg)
    generated_ui_options = [{"index": 1, "message": ts("Yes"), "func": lambda: None}]
    if has_sync: generated_ui_options.append({"index": 2, "message": ts("Download & Run"), "func": lambda: None})
    generated_ui_options.append({"index": 3, "message": ts("Download & Create"), "func": lambda: None})
    op = generateMenuSelection(generated_ui_options, star_option=ts("No"))
    op_ind = op["index"] if op else 0
    if op_ind == 0: return ts(f"{obName0()} Installer task was canceled!")
    if op_ind == 1 and has_sync:
        printMainMessage("Running Installer..")
        cf.terminal.clear()
        e = cf.terminal.run_process(args=[sys.executable, os.path.join(cf.main_config.get("EFlagOrangeBloxSyncDir"), "Install.py")], cwd=cf.main_config.get("EFlagOrangeBloxSyncDir"))
        if e.returncode == 0: printSuccessMessage(f"{obName0()} Installer has succeeded successfully! Once you continue, this script will reload.")
        else: printErrorMessage("The installer had a problem! Once you continue, this script will reload.")
        input("> ")
        cf.pip_class.restartScript("Main.py", sys.argv)
        sys.exit(0)
    if not cf.pip_class.getIfConnectedToInternet():
        printErrorMessage("Please connect to your internet in order to use this action!")
        return ts(f"{obName0()} Installer task was canceled!")
    latest_vers_res = _fetch_latest_version()
    if not latest_vers_res.ok:
        printErrorMessage(f"There was an issue trying to fetch {obName0()} information!")
        return ts(f"{obName0()} Installer task was canceled!")
    latest_vers = latest_vers_res.json
    download_location = _print_update_info(latest_vers)
    printMainMessage(f"Are you sure you would like to continue through downloading {obName0()} installer? (y/n)")
    if not isYes(input("> ")): return ts(f"{obName0()} Installer task was canceled!")
    dow_tar = None
    if op_ind == 3: # Download & Create
        printMainMessage(f"Please select your sync directory!")
        custom_path = cf.file_selector.select_folder("Select the directory to create a sync directory to!", initialdir=cf.cur_path)
        if custom_path and custom_path.ok: dow_tar = custom_path.path
    else: dow_tar = os.path.join(cf.user_folder, 'OrangeBloxInstaller')
    if not dow_tar: return ts(f"{obName0()} Installer task was canceled!")
    printDebugMessage("Saving Settings..")
    saveSettings()
    printMainMessage(f"Downloading Latest Version of {obName0()}..")
    late_v = latest_vers.get("latest_version")
    zip_path = os.path.join(cf.user_folder, f'OrangeBlox_v{late_v}.zip')
    download_update = cf.requests.download(download_location, zip_path, threads=4)
    if not download_update.ok:
        printErrorMessage(f"There was an issue trying to download {obName0()} from the download server!")
        return ts(f"{obName0()} Installer task was canceled!")
    printMainMessage("Download Success! Extracting ZIP now!")
    zip_extract = cf.pip_class.unzipFile(zip_path, dow_tar, ["Main.py", "RobloxManager.py", "OrangeAPI.py", "Configuration.json", "Apps"])
    if zip_extract.returncode != 0:
        printErrorMessage(f"There was an issue trying to unpack the {obName0()} installation folder!")
        return ts(f"{obName0()} Installer task was canceled!")
    printMainMessage("Removing ZIP File..")
    if os.path.exists(zip_path): os.remove(zip_path)
    if op_ind == 3: # Create Sync Directory Only
        printMainMessage("Registering Sync Directory..")
        printDebugMessage(f'Sync Directory: {dow_tar}')
        cf.main_config["EFlagOrangeBloxSyncDir"] = dow_tar
        saveSettings()
        printSuccessMessage(f"{obName0()} Installer has been created successfully!")
        input("> ")
        return
    temp_sync = False
    if not checkSyncFolder():
        printMainMessage("Registering Sync Directory..")
        printDebugMessage(f'Sync Directory: {dow_tar}')
        cf.main_config["EFlagOrangeBloxSyncDir"] = dow_tar
        saveSettings()
        temp_sync = True
    printMainMessage("Running Installer..")
    cf.terminal.clear()
    e = cf.terminal.run_process(args=[sys.executable, os.path.join(dow_tar, "Install.py")], cwd=dow_tar)
    if e.returncode == 0: printSuccessMessage(f"{obName0()} Installer has succeeded successfully! Once you continue, this script will reload.")
    else: printErrorMessage("The installer had a problem! Once you continue, this script will reload.")
    if not temp_sync and os.path.exists(dow_tar): 
        backup_path = os.path.join(dow_tar, "Backup.obx")
        if os.path.exists(backup_path): shutil.move(backup_path, os.path.join(cf.user_folder, "Documents", "OrangeBlox_Backup.obx"))
        shutil.rmtree(dow_tar, ignore_errors=True)
    input("> ")
    cf.pip_class.restartScript("Main.py", sys.argv)
    sys.exit(0)
def continueToUpdates(): 
    printSystemMessage("--- Checking for Bootstrap Updates ---")
    latest_vers_res = _fetch_latest_version()
    if not latest_vers_res.ok:
        printDebugMessage("Update Check Response failed.")
        return ts("There was an issue while checking for updates.")
    latest_vers = latest_vers_res.json
    curr_v = cf.current_version.get("version", "1.0.0")
    late_v = latest_vers.get("latest_version", "1.0.0")
    if curr_v < late_v:
        printDebugMessage(f"Update v{late_v} detected!")
        printSystemMessage("--- New Bootstrap Update ---")
        printMainMessage(f"We have detected a new version of {obName0()}! Would you like to install it? (y/n)")
        download_location = _print_update_info(latest_vers)
        printSuccessMessage(f"v{curr_v} [Current] => v{late_v} [Latest]")
        if not isYes(input("> ")):
            printDebugMessage("User rejected update.")
            return ts("Update was cancelled!")
        printDebugMessage("Saving Settings..")
        saveSettings()
        printMainMessage("Downloading latest version..")
        temp_dir = os.path.join(tempfile.gettempdir(), "OrangeBloxUpdateTmp")
        os.makedirs(temp_dir, exist_ok=True)
        temp_zip_path = os.path.join(temp_dir, 'Update.zip')
        temp_extract_path = os.path.join(temp_dir, 'Update')
        try:
            download_update = cf.requests.download(download_location, temp_zip_path, threads=4)
            if not download_update.ok:
                printErrorMessage("There was an issue downloading the update due to an curl error!")
                return ts("Update was unable to be installed!")
            printMainMessage("Download Success! Extracting ZIP now!")
            zip_extract = cf.pip_class.unzipFile(temp_zip_path, temp_extract_path, ["Main.py", "RobloxManager.py", "OrangeAPI.py", "Configuration.json", "Apps"])
            if zip_extract.returncode != 0:
                printErrorMessage("There was an issue extracting the update due to an error!")
                shutil.rmtree(temp_dir, ignore_errors=True)
                return ts("Update was unable to be installed!")
            printMainMessage("Extracted successfully! Installing Files!")
            _copy_update_files(temp_extract_path, cf.cur_path)
            if checkSyncFolder():
                printMainMessage("Extending Changes to Installation Folder..")
                _copy_update_files(temp_extract_path, cf.main_config.get("EFlagOrangeBloxSyncDir"))
            file_key = generateFileKey("OrangeBloxUpdate")
            if os.path.exists(file_key): os.remove(file_key)
            printMainMessage("Running Installer..")
            if cf.main_os == "Windows":
                if len(cf.given_args) > 1:
                    filtered_args = cf.given_args[1]
                    url_triggers = ("roblox-player:", "roblox-studio:", "roblox-studio-auth:", "roblox:", "efaz-bootstrap:", "orangeblox:")
                    if any(t in filtered_args for t in url_triggers):
                        printMainMessage("Creating URL Exchange file..")
                        with open(os.path.join(cf.cur_path, "URLLaunchExchange"), "w", encoding="utf-8") as f: f.write(filtered_args)
                cmd = f'start /wait cmd.exe /c ""{sys.executable}" "{os.path.join(cf.cur_path, "Install.py")}" --update-mode"'
                silent_install = subprocess.run(cmd, shell=True, cwd=cf.cur_path)
            else: silent_install = cf.terminal.run_process(args=[sys.executable, "Install.py", "--update-mode"], cwd=cf.cur_path)
            if silent_install.returncode != 0: printErrorMessage("Bootstrap Installer failed.")
            printMainMessage("Cleaning up files..")
            shutil.rmtree(temp_dir, ignore_errors=True)
            printSuccessMessage(f"Update to v{late_v} was finished successfully! Restarting bootstrap..")
            cf.pip_class.restartScript("Main.py", cf.given_args)
            sys.exit(0)
        except Exception as e:
            printErrorMessage(f"Something went wrong while updating {obName0()}!")
            printDebugMessage(f"Updating Error: \n{trace()}")
            shutil.rmtree(temp_dir, ignore_errors=True)
            return ts("Update was unable to be installed!")
    elif curr_v > late_v:
        printSuccessMessage(f"{obName0()} is in a beta version! No updates are needed!")
        return ts("No updates are needed!")
    else:
        printMainMessage(f"{obName0()} is currently on the latest version! No updates are needed!")
        return ts("No updates are needed!")
def continueToUpdatePython():
    is_python_beta = cf.pip_class.getIfPythonVersionIsBeta()
    current_version = cf.pip_class.getCurrentPythonVersion()
    latest_version = cf.pip_class.getLatestPythonVersion(beta=is_python_beta)
    printSystemMessage(f"--- Update to Python {latest_version} ---")
    if current_version == latest_version: 
        printSuccessMessage("You're already in the latest version of Python!")
        return
    printMainMessage(f"Would you like to update Python to {latest_version} using the official Python Installer? (y/n)")
    printMainMessage(cf.terminal.wrap_ansi(f'[v{current_version} => v{latest_version}]', 226 if is_python_beta else 82))
    if isYes(input("> ")):
        silent = cf.main_config.get("EFlagEnableSlientPythonInstalls") == True
        printMainMessage("Python may take a moment to install! Please wait!" if silent else "Python Installer should launch after a moment. Follow the prompts to install!")
        if silent and cf.main_os == "Darwin": printYellowMessage("For macOS users, admin permission is needed in order to install.")
        cf.pip_class.pythonInstall(latest_version, is_python_beta, silent=silent)
        printMainMessage("Validating Python Installation..")
        latest_pip_class = PyKits.pip(find=True)
        latest_pip_class.ignore_same = True
        current_latest = latest_pip_class.getCurrentPythonVersion()
        if current_latest == latest_version:
            printSuccessMessage(f"Python {latest_version} has been successfully installed! Would you like to restart Python? (y/n)")
            if isYes(input("> ")): cf.pip_class.restartScript("Main.py", sys.argv)
            sys.exit(0)
        else: printErrorMessage("Python Installation may have been canceled or failed!")
def continueToUpdatePythonModules():
    printSystemMessage("--- Update Python Modules ---")
    updates = cf.pip_class.updates()
    if updates and updates.get("success"):
        packages = updates.get("packages", [])
        if packages:
            strs = [f"{p['name']} {cf.terminal.wrap_ansi(f'(v{p['version']} => v{p['latest_version']})', 82)}" for p in packages]
            pkg_names = [p["name"] for p in packages]
            printMainMessage("The following modules are available to be updated!")
            printMainMessage(", ".join(strs))
            printMainMessage("Would you like to install the updates to them now?")
            if isYes(input("> ")):
                printMainMessage("Please wait while the modules are being updated!")
                if cf.pip_class.install(pkg_names, upgrade=True).get("success"):
                    printSuccessMessage("Successfully updated all Python modules!")
                    file_key = generateFileKey("PythonModuleUpdate")
                    if os.path.exists(file_key): os.remove(file_key)
                else: printErrorMessage("Unable to update all Python modules.")
            else: return ts("Python Module updating was canceled!")
        else:
            file_key = generateFileKey("PythonModuleUpdate")
            if os.path.exists(file_key): os.remove(file_key)
            printMainMessage("No Python module updates are available right now!")
            return ts("No updates for Python Modules were available!")
    else: 
        printErrorMessage("There was an issue trying to fetch for module updates!")
        return ts("Python Module updating was canceled!")
def continueToInstallRobloxOptions(reinstall=False): 
    def goToReinstall(fullReset=0):
        printSystemMessage("--- Reinstall Roblox ---")
        messages = {
            8: "Are you sure you want to reinstall Vanilla Roblox Studio? (y/n)",
            7: "Are you sure you want to reinstall Vanilla Roblox? (y/n)",
            6: "Are you sure you want to reinstall Roblox Studio? (y/n)",
            3: "Are you sure you want to fully reinstall Roblox and REMOVE your user data? (y/n)",
            2: "Are you sure you want to fully reinstall Roblox? (y/n)",
        }
        printMainMessage(messages.get(fullReset, "Are you sure you want to reinstall Roblox? (y/n)"))
        if cf.main_os == "Windows": printYellowMessage("WARNING! This may force-quit any open Roblox windows!")
        if not isYes(input("> ")): return ts("Roblox reinstallation has been canceled!")
        debug_mode = cf.main_config.get("EFlagEnableDebugMode") == True
        cla = None
        if fullReset in (7, 8): cla = cf.rbxm.temporaryResetCustomizableVariables()
        cf.submit_status.start()
        try:
            if fullReset == 8:
                exe = "RobloxStudioInstaller.app" if cf.main_os == "Darwin" else "RobloxStudioInstaller.exe"
                res = cf.rbxm.installRoblox(studio=True, debug=debug_mode, copyRobloxInstallerPath=(os.path.join(cf.orangeblox_library if cf.main_os == "Darwin" else cf.cur_path, exe)), downloadInstaller=True, disableRobloxAutoOpen=True, downloadToken=createDownloadToken(studio=True))
                msg = "Vanilla Roblox Studio"
            elif fullReset == 7:
                exe = "RobloxPlayerInstaller.app" if cf.main_os == "Darwin" else "RobloxPlayerInstaller.exe"
                res = cf.rbxm.installRoblox(debug=debug_mode, copyRobloxInstallerPath=(os.path.join(cf.orangeblox_library if cf.main_os == "Darwin" else cf.cur_path, exe)), downloadInstaller=True, disableRobloxAutoOpen=True, downloadToken=createDownloadToken(studio=False))
                msg = "Vanilla Roblox"
            elif fullReset == 6:
                res = cf.rbxm.installRoblox(studio=True, debug=debug_mode, disableRobloxAutoOpen=True, downloadToken=createDownloadToken(studio=True))
                msg = "Roblox Studio"
            elif fullReset in (2, 3):
                res = cf.rbxm.reinstallRoblox(debug=debug_mode, clearUserData=(fullReset == 3), disableRobloxAutoOpen=(fullReset == 3), downloadToken=createDownloadToken(studio=False))
                extra = " with user data removed" if fullReset == 3 else " with no user data removed"
                msg = f"Roblox (Fully Reinstalled{extra})"
            else:
                res = cf.rbxm.installRoblox(debug=debug_mode, verifyInstall=cf.main_config.get("EFlagVerifyRobloxHashAfterInstall") != False, downloadToken=createDownloadToken(studio=False))
                msg = "Roblox"
        finally:
            cf.submit_status.end()
            if cla: cla.set()
        success = res and res.get("success")
        return ts(f"{msg} has {'been' if success else 'not been'} installed!")
    def goToUninstall(fullReset=0):
        printSystemMessage("--- Uninstall Roblox ---")
        is_vanilla = fullReset in (7, 8)
        is_studio = fullReset in (6, 8)
        if is_vanilla:
            if cf.main_os == "Darwin":
                app_name = "RobloxStudio.app" if is_studio else "Roblox.app"
                if not os.path.exists(os.path.join(cf.pip_class.getInstallableApplicationsFolder(), app_name)):
                    printErrorMessage(f"Vanilla Roblox{' Studio' if is_studio else ''} is not installed right now!")
                    return ts(f"Roblox{' Studio' if is_studio else ''} was not uninstalled.")
            elif cf.main_os == "Windows":
                dir_path = os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "Versions")
                if not cf.rbxm.getRobloxInstallFolder(directory=dir_path, studio=is_studio):
                    printErrorMessage(f"Vanilla Roblox{' Studio' if is_studio else ''} is not installed right now!")
                    return ts(f"Roblox{' Studio' if is_studio else ''} was not uninstalled.")
        messages = {
            5: "Are you sure you want to uninstall Roblox and REMOVE your user data? (y/n)",
            6: f"Are you sure you want to uninstall Roblox Studio from {obName0()}? (y/n)",
            7: "Are you sure you want to uninstall Vanilla Roblox from your system? (y/n)",
            8: "Are you sure you want to uninstall Vanilla Roblox Studio from your system? (y/n)",
        }
        printMainMessage(messages.get(fullReset, "Are you sure you want to uninstall Roblox? (y/n)"))
        printYellowMessage("WARNING! This will force-quit any open Roblox windows!")
        if not isYes(input("> ")): return ts("Roblox uninstallation has been canceled!")
        debug_mode = cf.main_config.get("EFlagEnableDebugMode") == True
        if is_vanilla:
            if cf.main_os == "Darwin":
                app_name = "RobloxStudio.app" if is_studio else "Roblox.app"
                shutil.rmtree(os.path.join(cf.pip_class.getInstallableApplicationsFolder(), app_name), ignore_errors=True)
            elif cf.main_os == "Windows":
                org_dir = os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "Versions")
                target_exe = "RobloxStudioBeta.exe" if is_studio else "RobloxPlayerBeta.exe"
                for i in os.listdir(org_dir):
                    d = os.path.join(org_dir, i)
                    if os.path.isdir(d) and os.path.exists(os.path.join(d, target_exe)): shutil.rmtree(d, ignore_errors=True)
            name = f"Vanilla Roblox{' Studio' if is_studio else ''}"
            printSuccessMessage(f"{name} has been uninstalled successfully!")
            input("> ")
            return ts(f"{name} has been uninstalled!")
        elif fullReset == 6:
            if not cf.rbxm.getRobloxInstallFolder(studio=True):
                printErrorMessage("Roblox Studio is not installed right now!")
                return ts("Roblox Studio was not uninstalled.")
            cf.submit_status.start()
            cf.rbxm.uninstallRoblox(studio=True, debug=debug_mode, clearUserData=False)
            cf.submit_status.end()
            if cf.main_os == "Windows": _setup_windows_studio_registry()
            return ts("Roblox Studio has been uninstalled!")
        else:
            cf.submit_status.start()
            cf.rbxm.uninstallRoblox(debug=debug_mode, clearUserData=(fullReset == 5))
            cf.submit_status.end()
            printSuccessMessage(f"Roblox has been uninstalled successfully! However, if you don't have vanilla Roblox installed, then you won't be able to play Roblox until you reopen {obName0()}. Keep a mind at that!")
            input("> ")
            sys.exit(0)
            return ts("Roblox has been uninstalled!")
    if reinstall: return goToReinstall()
    printSystemMessage("--- Roblox Installer Options ---")
    options = [
        {"index": 1, "message": "Reinstall Roblox", "func": lambda: goToReinstall(1)},
        {"index": 2, "message": "Full Reinstall Roblox [No Resetting]", "func": lambda: goToReinstall(2)},
        {"index": 3, "message": "Full Reinstall Roblox [Removes User Data]", "func": lambda: goToReinstall(3)},
        {"index": 4, "message": "Install Vanilla Roblox", "func": lambda: goToReinstall(7)}
    ]
    if cf.main_config.get("EFlagRobloxStudioEnabled"):
        options.append({"index": 5, "message": "Reinstall Roblox Studio", "func": lambda: goToReinstall(6)})
        options.append({"index": 6, "message": "Install Vanilla Roblox Studio", "func": lambda: goToReinstall(8)})
        has_studio = False
        if cf.main_os == "Darwin": has_studio = os.path.exists(os.path.join(cf.pip_class.getInstallableApplicationsFolder(), "RobloxStudio.app"))
        elif cf.main_os == "Windows": has_studio = cf.rbxm.getRobloxInstallFolder(directory=os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "Versions"), studio=True)    
        if has_studio: options.append({"index": 7, "message": "Uninstall Vanilla Roblox Studio", "func": lambda: goToUninstall(8)})
    options.extend([
        {"index": 8, "message": "Uninstall Roblox", "func": lambda: goToUninstall(4)},
        {"index": 9, "message": "Uninstall Roblox [Removes User Data]", "func": lambda: goToUninstall(5)}
    ])
    if cf.rbxm.getCurrentClientVersion(studio=True).get("success"): options.append({"index": 10, "message": "Uninstall Roblox Studio", "func": lambda: goToUninstall(6)})   
    has_vanilla = False
    if cf.main_os == "Darwin": has_vanilla = os.path.exists(os.path.join(cf.pip_class.getInstallableApplicationsFolder(), "Roblox.app"))
    elif cf.main_os == "Windows": has_vanilla = cf.rbxm.getRobloxInstallFolder(directory=os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "Versions"))
    if has_vanilla: options.append({"index": 11, "message": "Uninstall Vanilla Roblox", "func": lambda: goToUninstall(7)})
    for i, opt in enumerate(options, 1): opt["index"] = i
    selection = generateMenuSelection(options, star_option=ts("Exit Options Menu"))
    return selection.get("func")() if selection else ts("Option invalid!")