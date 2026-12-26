# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0m
# 

import os
import sys
import time
import shlex
import shutil
from urllib.parse import unquote

import Modules.config as cf
import Modules.roblox.state as rs
from Modules.printing import *
from Modules.utils import *
from Modules.roblox.mods import prepareRobloxClientWithErrorCatcher
from Modules.roblox.integrations import unfriendCheckLoop, setRuntimeIconLoop
from Modules.roblox.events import *

def validateRobloxInstallation(is_studio: bool = False):
    if cf.main_os == "Windows":
        config_key = "EFlagBootstrapRobloxStudioInstallFolderName" if is_studio else "EFlagBootstrapRobloxInstallFolderName"
        default_dir = "com.roblox.robloxstudio" if is_studio else "com.roblox.robloxplayer"
        exe_name = "RobloxStudioBeta.exe" if is_studio else "RobloxPlayerBeta.exe"
        target_install_name = cf.main_config.get(config_key, default_dir)
        base_path = os.path.join(cf.versions_folder, target_install_name)
        if not os.path.exists(base_path): return False
        for v in ("content", "ExtraContent", exe_name, "RobloxVersion.json"): 
            if not os.path.exists(os.path.join(base_path, v)): return False
    elif cf.main_os == "Darwin":
        base_path = rbx.macOS_studioDir if is_studio else rbx.macOS_dir
        if not os.path.exists(base_path): return False
        for i in ("/content", "/ExtraContent", "/RobloxVersion.json"): 
            if not os.path.exists(f"{os.path.join(base_path, 'Contents', 'Resources')}{i}"): return False
    return True
def setChannelRegistryOrPlist(channel_name: str, is_studio: bool):
    if not channel_name or channel_name in ("production", "LIVE"): channel_name = ""
    if cf.main_os == "Darwin":
        plist_name = "com.roblox.RobloxStudioChannel.plist" if is_studio else "com.roblox.RobloxPlayerChannel.plist"
        res = cf.plist_class.writePListFile(os.path.join(cf.user_folder, "Library", "Preferences", plist_name), {"www.roblox.com": channel_name}, binary=True, ns_mode=True)
        printDebugMessage(f"Channel Set Result: {res}")
    elif cf.main_os == "Windows":
        env_path = r"Software\ROBLOX Corporation\Environments\RobloxStudio\Channel" if is_studio else r"Software\ROBLOX Corporation\Environments\RobloxPlayer\Channel"
        try: registry_key = win32api.RegOpenKey(win32con.HKEY_CURRENT_USER, env_path, 0, win32con.KEY_SET_VALUE)
        except Exception: registry_key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, env_path)
        win32api.RegSetValueEx(registry_key, "www.roblox.com", 0, win32con.REG_SZ, channel_name)
        win32api.RegCloseKey(registry_key)
def processUrlChannelLogic(current_roblox_version, is_studio: bool):
    url_channel = None
    try:
        if len(cf.given_args) > 1:
            url = unquote(cf.given_args[1]) if cf.main_os == "Darwin" and unquote(cf.given_args[1]) else cf.given_args[1] if cf.main_os == "Windows" else ""
            target_flag = "-channel" if "-channel " in url else "-RobloxChannel" if "-RobloxChannel " in url else None
            if target_flag:
                s = url.split(" ")
                url_channel = s[s.index(target_flag) + 1]
                cf.given_args = ["Main.py", "orangeblox://run-studio" if is_studio else "orangeblox://continue"]
            elif url.startswith("roblox-studio" if is_studio else "roblox-player:"):
                url_data = cf.rbxm.parseRobloxLauncherURL(url=url)
                if url_data and url_data.get("channel"): url_channel = url_data.get("channel")  
        if cf.main_config.get("EFlagRobloxSecurityCookieUsage") == True and (not url_channel or url_channel == "LIVE"):
            requesting_channel = cf.rbxm.getUserChannel(studio=is_studio, debug=(cf.main_config.get("EFlagEnableDebugMode") == True))
            if requesting_channel.get("success") == True and requesting_channel.get("channel_name") != "LIVE":
                url_channel = requesting_channel.get("channel_name")
                if requesting_channel.get("token"): cf.main_config["EFlagRobloxChannelUpdateToken"] = requesting_channel.get("token")
        elif cf.main_config.get("EFlagRobloxSecurityCookieUsage") != True and cf.main_config.get("EFlagRobloxChannelUpdateToken"): cf.main_config.pop("EFlagRobloxChannelUpdateToken")
        if url_channel:
            printDebugMessage(f"Setting Channel Based on URL: {url_channel}")
            current_roblox_version["channel"] = "LIVE" if url_channel in ("production", "LIVE") else url_channel
            setChannelRegistryOrPlist(url_channel, is_studio)
    except Exception: printDebugMessage(f"Unable to find channel from URL. Exception: \n{trace()}")
    return url_channel
def performUpdateCheck(current_roblox_version, is_studio: bool, is_fresh_install: bool = False):
    url_channel = processUrlChannelLogic(current_roblox_version, is_studio=is_studio)
    fallback = cf.main_config.get("EFlagRobloxStudioClientChannel" if is_studio else "EFlagRobloxClientChannel", current_roblox_version.get("channel", "LIVE"))
    latest_version = cf.rbxm.getLatestClientVersion(studio=is_studio, debug=(cf.main_config.get("EFlagEnableDebugMode") == True), channel=url_channel or fallback, token=cf.main_config.get("EFlagRobloxChannelUpdateToken"))
    if latest_version.get("success") != True:
        printErrorMessage("There was an issue while checking for updates.")
        if not is_fresh_install: printDebugMessage(latest_version)
        return
    download_channel = latest_version["attempted_channel"]
    app_name = "Roblox Studio" if is_studio else "Roblox"
    if not is_fresh_install and current_roblox_version.get("client_version") == latest_version.get("client_version"): printMainMessage(f"Running latest version of {app_name}!")
    else:
        if is_fresh_install: printMainMessage(f"Fresh copy was enabled! Therefore, starting {app_name} install!")
        else: printSuccessMessage(f"A new version of {app_name} is available! Versions: {current_roblox_version.get('version')} => {latest_version['hash']}")
        printSystemMessage(f"--- Installing Latest {app_name} Version ---")
        if not is_fresh_install: printMainMessage(f"Please wait while we install a newer version of {app_name} into {obName0()}!")
        cf.submit_status.start()
        res = cf.rbxm.installRoblox(studio=is_studio, forceQuit=not is_studio, debug=(cf.main_config.get("EFlagEnableDebugMode") == True), downloadChannel=download_channel, downloadToken=cf.main_config.get("EFlagRobloxChannelUpdateToken"), verifyInstall=cf.main_config.get("EFlagVerifyRobloxHashAfterInstall")!=False)
        cf.submit_status.end()
        if res and res.get("success") == False:
            printErrorMessage(f"There is an issue while trying to install {app_name}. Please try again by restarting this app!")
            input("> ")
            sys.exit(0)
        if is_fresh_install and cf.main_os != "Windows": time.sleep(3)
        elif cf.main_os == "Darwin":
            target_dir = rbx.macOS_studioDir if is_studio else rbx.macOS_dir
            while not os.path.exists(target_dir): time.sleep(0.1)
        if not is_fresh_install: printSuccessMessage(f"Successfully updated {app_name} to {cf.rbxm.getCurrentClientVersion(studio=is_studio).get('version')}!")
        cf.installed_update = True
        cf.skip_modification_mode = False
        if is_fresh_install and cf.main_os == "Windows": time.sleep(3)
    if download_channel != (url_channel or fallback):
        printDebugMessage(f"Setting Channel Based on Channel Difference: {download_channel}")
        setChannelRegistryOrPlist(download_channel, is_studio)
def checkRoblox():
    if cf.run_studio and cf.main_config.get("EFlagRobloxStudioEnabled") != True:
        printSystemMessage("--- Roblox Studio Permission ---")
        printMainMessage(f"Roblox Studio with {obName0()} is currently disabled right now! Would you like to enable it or would you want to exit? (y/n)")
        if isYes(input("> ")) == True:
            cf.main_config["EFlagRobloxStudioEnabled"] = True
            saveSettings()
        else: sys.exit(0)
    is_studio = bool(cf.run_studio)
    app_name = "Roblox Studio" if is_studio else "Roblox Player"
    installation_valid = validateRobloxInstallation(is_studio=is_studio)
    if is_studio and not installation_valid:
        printSystemMessage(f"--- Installing {app_name} to Bootstrap ---")
        printMainMessage(f"Please wait while we install {app_name} into {obName0()}!")
        cf.submit_status.start()
        res = cf.rbxm.installRoblox(studio=True, debug=cf.main_config.get("EFlagEnableDebugMode"))
        cf.submit_status.end()
        if res and res.get("success") == False:
            printErrorMessage(f"There is an issue while trying to install {app_name}. Please try again by restarting this app!")
            input("> ")
            sys.exit(0)
        if cf.main_os == "Windows":
            folder = cf.main_config.get("EFlagBootstrapRobloxStudioInstallFolderName", "com.roblox.robloxstudio")
            target_folder = os.path.join(cf.versions_folder, folder)
            cf.pip_class.copyTreeWithMetadata(os.path.join(cf.cur_path, "_internal"), os.path.join(target_folder, "_internal"), dirs_exist_ok=True, ignore_if_not_exist=True)
            for item in os.listdir(cf.cur_path):
                if item.endswith((".dll", ".pyd")): shutil.copy2(os.path.join(cf.cur_path, item), os.path.join(target_folder, item))
            shutil.copy(os.path.join(cf.cur_path, "OrangeBlox.exe"), os.path.join(target_folder, "RobloxStudioInstaller.exe"))
            with open(os.path.join(target_folder, "RobloxStudioBetaPlayRobloxRestart.txt"), "w", encoding="utf-8") as f: f.write(cf.cur_path)
        elif cf.main_os == "Darwin":
            for app_src, dest, exe, tgt_dir, rst_file in [
                ("Play Roblox.app", "RobloxPlayerInstaller", "OrangePlayRoblox", rbx.macOS_dir, "RobloxPlayerLauncher"),
                ("Run Studio.app", "RobloxStudioInstaller", "OrangeRunStudio", rbx.macOS_studioDir, "RobloxStudioLauncher")
            ]:
                src_path = os.path.join(cf.macos_app_path, "../", app_src)
                if os.path.exists(src_path) and os.path.exists(tgt_dir):
                    dest_app = os.path.join(tgt_dir, "Contents", "MacOS", f"{dest}.app")
                    cf.pip_class.copyTreeWithMetadata(src_path, dest_app, dirs_exist_ok=True)
                    shutil.copy(os.path.join(src_path, "Contents", "MacOS", exe), os.path.join(dest_app, "Contents", "MacOS", dest))
                    with open(os.path.join(dest_app, "Contents", "Resources", rst_file), "w", encoding="utf-8") as f: f.write(cf.cur_path)
                    with open(os.path.join(dest_app, "Contents", "Resources", "LocatedAppDirectory"), "w", encoding="utf-8") as f: f.write(os.path.join(cf.macos_app_path, "Contents"))
                    createMacOSCodesign(dest_app, cf.main_config.get("EFlagRobloxCodesigningName", "-"))
    if is_studio and cf.connect_instead: return
    target_ver_key = "EFlagTargetRobloxStudioVersion" if is_studio else "EFlagTargetRobloxPlayerVersion"
    target_ver = None #cf.main_config.get(target_ver_key)
    current_ver = cf.rbxm.getCurrentClientVersion(studio=is_studio)
    if target_ver:
        if current_ver.get("client_version") != target_ver:
            printSystemMessage(f"--- Switching {app_name} to {target_ver} ---")
            cf.submit_status.start()
            cf.rbxm.installRoblox(studio=is_studio, forceQuit=not is_studio, version_guid=target_ver, debug=cf.main_config.get("EFlagEnableDebugMode"))
            cf.submit_status.end()
        else: printMainMessage(f"{app_name} is locked to version: {target_ver}")
        return
    if cf.main_config.get("EFlagDisableRobloxUpdateChecks") == True: return
    waitForInternet()
    printSystemMessage(f"--- Checking for {app_name} Updates ---")
    current_ver = cf.rbxm.getCurrentClientVersion(studio=is_studio)
    is_fresh = not is_studio and ((cf.main_config.get("EFlagFreshCopyRoblox") == True and not cf.skip_modification_mode) or not installation_valid)
    if is_fresh or current_ver.get("success") == True: performUpdateCheck(current_ver, is_studio=is_studio, is_fresh_install=is_fresh)
    else: printErrorMessage("There was an issue while checking for updates.")
def getStartData():
    config_key = "EFlagRobloxStudioArguments" if cf.run_studio else "EFlagRobloxPlayerArguments"
    user_args_str = cf.main_config.get(config_key, "")
    user_args = shlex.split(user_args_str) if user_args_str else []
    url = cf.given_args[1] if len(cf.given_args) > 1 else ""
    if not url or url.startswith(("efaz-bootstrap:", "orangeblox:")): return ["--args"] + user_args if (cf.main_os == "Darwin" and user_args) else user_args
    base_args = [url]
    if cf.main_os == "Darwin":
        if cf.run_studio or url.startswith("-"): base_args = ["--args", url]
        elif user_args: base_args = [url, "--args"]
    return base_args + user_args
def runRobloxClient():
    cf.rcf.roblox_launched_affect_mod_script = True
    def connectCallEvents(cri):
        if not isinstance(cri, rbx.RobloxInstance):
            printDebugMessage("No RobloxInstance class was registered")
            return
        if cf.run_studio:
            studio_events = [
                ("onOpeningGame", onOpeningGameStudio), ("onRobloxExit", onRobloxExit),
                ("onPlayTestStart", onPlayTestStartStudio), ("onGameJoined", onGameJoinedStudio),
                ("onClosingGame", onClosingGameStudio), ("onRobloxAppStart", onRobloxAppStart),
                ("onGameLoaded", onGameLoadedStudio), ("onLostConnection", onLostConnectionStudio),
                ("onStudioInstallerLaunched", onStudioInstallerLaunchedStudio), ("onRobloxCrash", onRobloxCrash),
                ("onRobloxLog", onAllRobloxEvents), ("onPlayTestDisconnected", onPlayTestDisconnectedStudio),
                ("onRobloxPublishing", onRobloxPublishingStudio), ("onRobloxSaved", onRobloxSavingStudio),
                ("onTeamCreateDisconnect", onTeamCreateDisconnectStudio), ("onTeamCreateConnect", onTeamCreateConnectStudio),
                ("onBloxstrapSDK", onBloxstrapMessage)
            ]
            for event, callback in studio_events: cri.addRobloxEventCallback(event, callback)
            cri.setRobloxEventCallback("onRobloxChannel", onRobloxChannel)
            if not cf.main_config.get("EFlagDisableAutoOpenOrangeBloxFromStudio"): cri.addRobloxEventCallback("onNewStudioLaunching", onNewRobloxStudio)
        else:
            player_events = [
                ("onRobloxAppStart", onRobloxAppStart), ("onRobloxAppLoginFailed", onRobloxAppLoginFailed),
                ("onRobloxExit", onRobloxExit), ("onRobloxCrash", onRobloxCrash),
                ("onRobloxLog", onAllRobloxEvents), ("onBloxstrapSDK", onBloxstrapMessage),
                ("onLoadedFFlags", onLoadedFFlags), ("onGameStart", onGameStart),
                ("onGameJoined", onGameJoined), ("onGameDisconnected", onGameDisconnected),
                ("onGameLoading", onMainServer), ("onGameLoadingNormal", onMainServer),
                ("onGameLoadingPrivate", onPrivateServer), ("onRobloxChannel", onRobloxChannel),
                ("onGameLoadingReserved", onReservedServer), ("onGameLoadingParty", onPartyServer),
                ("onGameTeleport", onTeleport), ("onRobloxVoiceChatMute", onRobloxVoiceChatMute),
                ("onRobloxVoiceChatUnmute", onRobloxVoiceChatUnmute)
            ]
            for event, callback in player_events: cri.setRobloxEventCallback(event, callback)
    if cf.main_config.get("EFlagEnableEndingRobloxCrashHandler") == True: cf.rbxm.endRobloxCrashHandler()
    debug_mode = (cf.main_config.get("EFlagEnableDebugMode") == True)
    full_debug = (cf.main_config.get("EFlagAllowFullDebugMode") == True)
    if cf.connect_instead:
        pid = cf.rbxm.getLatestOpenedRobloxPid(studio=cf.run_studio)
        cf.rcf.connected_roblox_instance = rbx.RobloxInstance(
            cf.rbxm, pid, debug_mode=debug_mode,
            allow_other_logs=full_debug, created_mutex=False,
            studio=cf.run_studio, await_log_creation=False
        )
    else:
        for dest, src in cf.custom_cookies.items():
            if os.path.exists(src): shutil.copy(src, dest, follow_symlinks=False)
        url = cf.given_args[1].strip() if len(cf.given_args) > 1 else ""
        if not url: url = "roblox-studio://" if cf.run_studio else "roblox://"
        if cf.main_os == "Windows" and "'" in url and os.path.exists(url): url = f'"{url}"'
        is_auth = url.startswith("roblox-studio-auth:")
        attach = False if (cf.run_studio and is_auth) else (cf.main_config.get("EFlagAllowActivityTracking") != False)
        force_quit = False
        if (not cf.run_studio) and (not url or not url.startswith(("efaz-bootstrap:", "orangeblox:", "-"))): force_quit = (cf.preserve_roblox == False)
        cf.rcf.connected_roblox_instance = cf.rbxm.openRoblox(
            studio=cf.run_studio,
            forceQuit=force_quit,
            debug=debug_mode,
            startData=getStartData(),
            attachInstance=attach,
            allowRobloxOtherLogDebug=full_debug
        )
        if not cf.main_config.get("EFlagDisableRobloxReinstallNeededChecks"): cf.pip_class.startThread(func=checkIfUpdateWasNeeded)
    if cf.rcf.connected_roblox_instance:
        connectCallEvents(cf.rcf.connected_roblox_instance)
        printSuccessMessage("Connected to Roblox Instance from log file for Activity Tracking!")
        if cf.rcf.connected_roblox_instance.created_mutex and cf.main_os == "Windows": printSuccessMessage("Successfully connected for multi-instancing! Please know that this effect is active until all Roblox windows are closed or this bootstrap window is closed.")
    else: printDebugMessage("No RobloxInstance class was registered")
    cf.roblox_launched = True
def restartRoblox(request_thread_close: bool=True):
    cf.rcf.current_place_info = None
    if cf.rcf.connected_roblox_instance and request_thread_close: cf.rcf.connected_roblox_instance.requestThreadClosing()
    runRobloxClient()
def checkIfUpdateWasNeeded():
    target_key = "EFlagTargetRobloxStudioVersion" if cf.run_studio else "EFlagTargetRobloxPlayerVersion"
    if cf.main_config.get("EFlagDisableRobloxUpdateChecks"): return #or cf.main_config.get(target_key): return
    cf.rcf.updated_count += 1
    app_name = "Roblox Studio" if cf.run_studio else "Roblox"
    if cf.rcf.updated_count >= 3:
        printErrorMessage(f"Is {app_name} crashing instantly..? Well, ending script here.")
        return
    printMainMessage("Waiting 5 seconds to check if Roblox needs a reinstall..")
    time.sleep(5)
    if cf.rbxm.getIfRobloxIsOpen(studio=cf.run_studio):
        printSuccessMessage(f"{app_name} doesn't require any updates!")
        return
    printMainMessage(f"Uh oh! An fresh reinstall is needed. Downloading a fresh copy of {app_name}!")
    cf.submit_status.start()
    res = cf.rbxm.installRoblox(
        studio=cf.run_studio,
        forceQuit=not cf.run_studio,
        debug=(cf.main_config.get("EFlagEnableDebugMode") == True),
        downloadToken=createDownloadToken(),
        verifyInstall=cf.main_config.get("EFlagVerifyRobloxHashAfterInstall") != False
    )
    cf.submit_status.end()
    if res and res.get("success") == False:
        printErrorMessage(f"There is an issue while trying to install {app_name}. Please try again by restarting this app!")
        input("> ")
        sys.exit(0)
    time.sleep(5)
    cf.skip_modification_mode = False
    cf.installed_update = True
    prepareRobloxClientWithErrorCatcher()
    printSuccessMessage(f"Done! {app_name} is ready!")
    time.sleep(2)
    printSystemMessage(f"--- Running {app_name} ---")
    runRobloxClient()
def runRoblox():
    try:
        # Check for Permissions
        checkRoblox()

        # Prepare Roblox
        if cf.main_config.get("EFlagEnableSkipModificationMode") == True and cf.main_os == "Darwin" and cf.rbxm.getIfRobloxIsOpen(studio=cf.run_studio): cf.skip_modification_mode = True
        if cf.skip_modification_mode == False: prepareRobloxClientWithErrorCatcher()
        else: cf.pip_class.startThread(func=prepareRobloxClientWithErrorCatcher, daemon=True)

        # Prepare Client Data and Mod Scripts
        cf.rcf = rs.RobloxClientData()
        if cf.main_config.get("EFlagDisableModScriptsAccess", False) != True:
            from Modules.modscripts import loadModScripts 
            mod_script_thread = cf.pip_class.startThread(func=loadModScripts, daemon=True)
            if cf.skip_modification_mode == False: mod_script_thread.join()
        if cf.main_config.get("EFlagRobloxUnfriendCheckEnabled") == True: cf.pip_class.startThread(func=unfriendCheckLoop, daemon=True)
        if cf.main_config.get("EFlagReplaceRobloxRuntimeIconWithModIcon") == True and cf.main_os == "Windows": cf.pip_class.startThread(func=setRuntimeIconLoop, daemon=True)

        # Roblox Ready Message
        if cf.run_studio == True:
            printSuccessMessage("Done! Roblox Studio is ready!")
            printSystemMessage("--- Running Roblox Studio ---")
        else:
            printSuccessMessage("Done! Roblox is ready!")
            printSystemMessage("--- Running Roblox ---")
        if waitForInternet() == True: printSystemMessage("-----------")
        
        # Launch Roblox Client
        runRobloxClient()
        
        # End Script
        sys.exit(0)
    except (KeyboardInterrupt, Exception) as e:
        printErrorMessage("Uh oh! A Python exception that causes the script to end has occurred!")
        printErrorMessage(f"Exception: \n{trace()}")
        printErrorMessage(f"Location Code: 3")
        input("> ")
        sys.exit(0 if cf.main_os == "Darwin" else 1)
cf.restartRoblox = restartRoblox