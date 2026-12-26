# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0o
# 

import os
import sys
import time
import shutil
import re
import subprocess

import Modules.config as cf
from Modules.printing import *
from Modules.startup import *
from Modules.utils import *

from .launching import continueToRoblox

def continueToLinkShortcuts(url_scheme=None): # Link Shortcuts
    from Modules.menu import optionSelection
    pending_writes = False
    printSystemMessage("--- Link Shortcuts ---")
    if cf.main_config.get("EFlagDisableLinkShortcutsAccess") == True:
        printErrorMessage("Access to using Link Shortcuts was disabled by file. Please try again later!")
        input("> ")
        optionSelection(mes="Link Shortcuts was not used!")
        return
    if isinstance(url_scheme, str) and url_scheme not in ("efaz-bootstrap://shortcuts/?quick-action=true", "orangeblox://shortcuts/?quick-action=true"):
        if '://' in url_scheme: path = url_scheme.split('://', 1)[1]
        else: path = url_scheme.split(':', 1)[1]
        generated_shortcut_id = path.replace("shortcuts/", "").replace("?quick-action=true", "")
        if isinstance(cf.main_config.get("EFlagRobloxLinkShortcuts"), dict):
            if cf.main_config.get("EFlagRobloxLinkShortcuts").get(generated_shortcut_id):
                shortcut_info = cf.main_config.get("EFlagRobloxLinkShortcuts").get(generated_shortcut_id)
                running = False
                if isinstance(shortcut_info.get("url"), str) and (shortcut_info.get("url").startswith("roblox:") or shortcut_info.get("url").startswith("roblox-player:") or shortcut_info.get("url").startswith("roblox-studio:") or shortcut_info.get("url").startswith("roblox-studio-auth:")):
                    cf.given_args = ["Main.py", shortcut_info["url"]]
                    if shortcut_info["url"].startswith("roblox-studio"): cf.run_studio = True
                    running = True
                if isinstance(shortcut_info.get("cookie_paths"), dict):
                    for i, v in shortcut_info.get("cookie_paths").items():
                        if cf.main_os == "Darwin" and (i.startswith(os.path.join(cf.pip_class.getLocalAppData(), "HTTPStorages", "com.roblox.")) and v.startswith(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "RBXCookies"))): cf.custom_cookies[i] = v
                        elif cf.main_os == "Windows" and (i == os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "RobloxCookies.dat") and v.startswith(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "RBXCookies"))): cf.custom_cookies[i] = v
                    running = True
                if running == True: printSuccessMessage(f'Starting shortcut "{shortcut_info.get("name")}"!'); continueToRoblox()
                else:
                    printErrorMessage(f'You were redirected to a link shortcut with id "{generated_shortcut_id}" but it doesn\'t exist under your settings.')
                    input("> ")
                    continueToLinkShortcuts()
            else:
                printErrorMessage(f'You were redirected to a link shortcut with id "{generated_shortcut_id}" but it doesn\'t exist under your settings.')
                input("> ")
                continueToLinkShortcuts()
        else:
            printErrorMessage(f'You were redirected to a link shortcut with id "{generated_shortcut_id}" but it doesn\'t exist under your settings.')
            input("> ")
            continueToLinkShortcuts()
    else:
        def linkLoop():
            nonlocal pending_writes
            generated_ui_options = []
            has_cookies = False
            if isinstance(cf.main_config.get("EFlagRobloxLinkShortcuts"), dict):
                for i, v in cf.main_config.get("EFlagRobloxLinkShortcuts").items():
                    if v and v.get("name") and v.get("id"): 
                        approved = False
                        cookie_added_str = ""
                        if v.get("cookie_paths"):
                            for c, k in v.get("cookie_paths").items():
                                if os.path.exists(k): approved = True; cookie_added_str = f" [User: @{v.get('cookie_user')}]"; has_cookies = True
                        if v.get("linked_computer") and v.get("linked_computer") != cf.main_config.get("EFlagLinkedComputerID"): cookie_added_str += " [Linked]"
                        if v.get("url") or approved == True: generated_ui_options.append({"index": 1, "message": f"{v.get('name')} [{i}]{cookie_added_str}", "shortcut_info": v})
            generated_ui_options.append({"index": 1000000, "message": ts("Create a new shortcut")})
            generated_ui_options.append({"index": 1000001, "message": ts("Create a new user shortcut")})
            generated_ui_options.append({"index": 1000002, "message": ts("Generate a new shortcut app")})
            generated_ui_options.append({"index": 1000003, "message": ts("Run a shortcut in a new instance")})
            if has_cookies == True and cf.main_config.get("EFlagRobloxSecurityCookieUsage") == True: generated_ui_options.append({"index": 1000004, "message": ts("Validate cookie shortcuts")})
            generated_ui_options.append({"index": 1000005, "message": ts("Delete a shortcut")})
            generated_ui_options = sorted(generated_ui_options, key=lambda x: x["index"])
            opt = generateMenuSelection(generated_ui_options, star_option=ts("Exit Link Shortcuts Menu"))
            if opt:
                if opt["index"] == 1000000:
                    def loo():
                        nonlocal pending_writes
                        printMainMessage("Enter the name to use for the shortcut: ")
                        name = input("> ")
                        printMainMessage("Enter the url to use for the shortcut (starts with \"roblox:\" or \"roblox-player:\" or \"roblox-studio:\" or \"roblox-studio-auth:\"): ")
                        printMainMessage("Use this guide to help create it: https://github.com/bloxstraplabs/bloxstrap/wiki/A-deep-dive-on-how-the-Roblox-bootstrapper-works#starting-roblox")
                        def urll():
                            ura = input("> ")
                            if ura.startswith("roblox:") or ura.startswith("roblox-player:") or ura.startswith("roblox-studio:") or ura.startswith("roblox-studio-auth:"): return ura
                            else:
                                printErrorMessage("This is not a valid Roblox URL Scheme. Please try again!")
                                return urll()
                        ur = urll()
                        printMainMessage("Enter the key to be defined for this shortcut, this will be used for a url scheme: ")
                        key = input("> ") 
                        key = re.sub(r'[^A-Za-z0-9_\-]', '', key)
                        printMainMessage("Confirm the shortcut below? (y/n)")
                        printMainMessage(f"Name: {name}")
                        printMainMessage(f"URL: {ur}")
                        printMainMessage(f"Key: {key}")
                        if isYes(input("> ")) == True:
                            if cf.main_config.get("EFlagRobloxLinkShortcuts"): cf.main_config.get("EFlagRobloxLinkShortcuts")[key] = {"url": ur, "name": name, "id": key}
                            else:
                                cf.main_config["EFlagRobloxLinkShortcuts"] = {}
                                cf.main_config["EFlagRobloxLinkShortcuts"][key] = {"url": ur, "name": name, "id": key, "linked_computer": cf.main_config.get("EFlagLinkedComputerID")}
                            pending_writes = True
                            printSuccessMessage(f'Successfully created shortcut "{name}"! You may use this link using your browser or go through the main menu to use this shortcut: orangeblox://shortcuts/{key}')
                        if pending_writes:
                            saveSettings()
                            pending_writes = False
                        printMainMessage("Would you like to create an another shortcut? (y/n)")
                        if isYes(input("> ")) == True: loo()
                    loo()
                    linkLoop()
                elif opt["index"] == 1000001:
                    printYellowMessage("Important Notes:")
                    printYellowMessage("This option will automatically fetch your cookies and save them into the Roblox folder so you can login quicker.")
                    printYellowMessage(f"This option cannot be backed up to an another computer using {obName0()} installer due to cookie locations are saved.")
                    printYellowMessage("Launching Roblox from the web will automatically log out the user. Please know that.")
                    printYellowMessage("Log into the account you want to save as a shortcut before you continue.")
                    if not cf.rbxm.getIfRobloxIsOpen():
                        printMainMessage("Would you like to open Roblox without user data in order to login and create a cookie? (y/n)")
                        printYellowMessage("Warning! The cookies before this may be brought back after setup.")
                        printYellowMessage("But, it may be best to prevent the log out issue.")
                        if isYes(input("> ")) == True:
                            if cf.main_os == "Darwin":
                                httpStorages = os.path.join(cf.pip_class.getLocalAppData(), "HTTPStorages")
                                if os.path.exists(os.path.join(httpStorages, "com.roblox.RobloxPlayer.binarycookies")): 
                                    shutil.copy(os.path.join(httpStorages, "com.roblox.RobloxPlayer.binarycookies"), os.path.join(httpStorages, "dev.efaz.temp.RobloxPlayer.binarycookies"))
                                    os.remove(os.path.join(httpStorages, "com.roblox.RobloxPlayer.binarycookies"))
                            elif cf.main_os == "Windows":
                                if os.path.exists(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "RobloxCookies.dat")): 
                                    shutil.copy(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "RobloxCookies.dat"), os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "TempRobloxCookies.dat")); 
                                    os.remove(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "RobloxCookies.dat"))
                            s = cf.rbxm.openRoblox(forceQuit=True, attachInstance=True)
                            def endRbx(log): 
                                while True: 
                                    if cf.main_os == "Darwin":
                                        if os.path.exists(os.path.join(httpStorages, "com.roblox.RobloxPlayer.binarycookies")): 
                                            with open(os.path.join(httpStorages, "com.roblox.RobloxPlayer.binarycookies"), "rb") as f: cookie_data = f.read()
                                            if "Sharing-this-will-allow-someone-to-log-in".encode("utf-8") in cookie_data: break
                                    else:
                                        if os.path.exists(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "RobloxCookies.dat")):
                                            with open(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "RobloxCookies.dat"), "r", encoding="utf-8") as f: cookie_data = f.read()
                                            if "CookiesData" in cookie_data: break
                                    time.sleep(1)
                                s.endInstance()
                            s.addRobloxEventCallback("onUserLogin", endRbx)
                            printMainMessage("Login to the Roblox account you would like to use!")
                            printMainMessage("(The windows may automatically close once the login is successful.)")
                            s.awaitRobloxClosing()
                    user_info = cf.rbxm.getRobloxAppSettings().get("loggedInUser", {})
                    if user_info.get("id") and user_info.get("name"):
                        printMainMessage("Enter the name to use for the shortcut: ")
                        name = input("> ")
                        printMainMessage("Enter the url to use for the shortcut (starts with \"roblox:\" or \"roblox-player:\" or \"roblox-studio:\" or \"roblox-studio-auth:\"): ")
                        printMainMessage("Use this guide to help create it: https://github.com/bloxstraplabs/bloxstrap/wiki/A-deep-dive-on-how-the-Roblox-bootstrapper-works#starting-roblox")
                        printMainMessage("For no url needing, enter nothing and continue.")
                        def urll():
                            ura = input("> ")
                            if ura.startswith("roblox:") or ura.startswith("roblox-player:") or ura.startswith("roblox-studio:") or ura.startswith("roblox-studio-auth:"): return ura
                            elif ura == "": return ura
                            else:
                                printErrorMessage("This is not a valid Roblox URL Scheme. Please try again!")
                                return urll()
                        ur = urll()
                        printMainMessage("Enter the key to be defined for this shortcut, this will be used for a url scheme: ")
                        key = input("> ") 
                        key = re.sub(r'[^A-Za-z0-9_\-]', '', key)
                        printMainMessage("Confirm the shortcut below? (y/n)")
                        printMainMessage(f"Name: {name}")
                        if ur != "": printMainMessage(f"URL: {ur}")
                        printMainMessage(f"User: @{user_info.get('name')} [{user_info.get('id')}]")
                        printMainMessage(f"Key: {key}")
                        if isYes(input("> ")) == True:
                            paths_generated = {}
                            if cf.main_os == "Darwin":
                                makedirs(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "RBXCookies", key))
                                httpStorages = os.path.join(cf.pip_class.getLocalAppData(), "HTTPStorages")
                                if os.path.exists(os.path.join(httpStorages, "com.roblox.RobloxPlayer.binarycookies")):
                                    t = os.path.join(httpStorages, "com.roblox.RobloxPlayer.binarycookies")
                                    paths_generated[t] = os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "RBXCookies", key, "com.roblox.RobloxPlayer.binarycookies")
                                    shutil.copy(t, paths_generated[t], follow_symlinks=False)
                                if os.path.exists(os.path.join(httpStorages, "com.roblox.RobloxStudio.binarycookies")):
                                    t = os.path.join(httpStorages, "com.roblox.RobloxStudio.binarycookies")
                                    paths_generated[t] = os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "RBXCookies", key, "com.roblox.RobloxStudio.binarycookies")
                                    shutil.copy(t, paths_generated[t], follow_symlinks=False)
                            elif cf.main_os == "Windows":
                                makedirs(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "RBXCookies", key))
                                if os.path.exists(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "RobloxCookies.dat")):
                                    t = os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "RobloxCookies.dat")
                                    paths_generated[t] = os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "RBXCookies", key, "RobloxCookies.dat")
                                    shutil.copy(t, paths_generated[t], follow_symlinks=False)
                            if cf.main_config.get("EFlagRobloxLinkShortcuts"): cf.main_config.get("EFlagRobloxLinkShortcuts")[key] = {"cookie_paths": paths_generated, "cookie_id": user_info.get("id"), "cookie_user": user_info.get("name"), "url": ur if ur != "" else None, "name": name, "id": key}
                            else:
                                cf.main_config["EFlagRobloxLinkShortcuts"] = {}
                                cf.main_config["EFlagRobloxLinkShortcuts"][key] = {"cookie_paths": paths_generated, "cookie_id": user_info.get("id"), "cookie_user": user_info.get("name"), "url": ur if ur != "" else None, "name": name, "id": key, "linked_computer": cf.main_config.get("EFlagLinkedComputerID")}
                            pending_writes = True
                            printSuccessMessage(f'Successfully created shortcut "{name}"! You may use this link using your browser or go through the main menu to use this shortcut: orangeblox://shortcuts/{key}')
                            if pending_writes:
                                saveSettings()
                                pending_writes = False
                        if cf.main_os == "Darwin":
                            httpStorages = os.path.join(cf.pip_class.getLocalAppData(), "HTTPStorages")
                            if os.path.exists(os.path.join(httpStorages, "dev.efaz.temp.RobloxPlayer.binarycookies")): 
                                shutil.copy(os.path.join(httpStorages, "dev.efaz.temp.RobloxPlayer.binarycookies"), os.path.join(httpStorages, "com.roblox.RobloxPlayer.binarycookies"))
                                os.remove(os.path.join(httpStorages, "dev.efaz.temp.RobloxPlayer.binarycookies"))
                        elif cf.main_os == "Windows":
                            if os.path.exists(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "TempRobloxCookies.dat")): 
                                shutil.copy(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "TempRobloxCookies.dat"), os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "RobloxCookies.dat")); 
                                os.remove(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "TempRobloxCookies.dat"))
                    else: printErrorMessage("Log in was not detected in the client!")
                    linkLoop()
                elif opt["index"] == 1000002:
                    if isinstance(cf.main_config.get("EFlagRobloxLinkShortcuts"), dict):
                        def loo():
                            nonlocal pending_writes
                            if isinstance(cf.main_config.get("EFlagRobloxLinkShortcuts"), dict):
                                generated_ui_options = []
                                printSystemMessage("--- Select Link Shortcut ---")
                                for i, v in cf.main_config.get("EFlagRobloxLinkShortcuts").items():
                                    if v and v.get("name") and v.get("id"): 
                                        approved = False
                                        cookie_added_str = ""
                                        if v.get("cookie_paths"):
                                            for c, k in v.get("cookie_paths").items():
                                                if os.path.exists(k): approved = True; cookie_added_str = f" [User: @{v.get('cookie_user')}]"
                                        if v.get("url") or approved == True: generated_ui_options.append({"message": f"{v.get('name')} [{i}]{cookie_added_str}", "index": 1, "id": i})
                                key = generateMenuSelection(generated_ui_options, star_option=ts("Exit Selection"))
                                if key:
                                    key = key["id"]
                                    info = cf.main_config.get("EFlagRobloxLinkShortcuts")[key]
                                    printMainMessage("Confirm the shortcut below? (y/n)")
                                    printMainMessage(f"Name: {info['name']}")
                                    printMainMessage(f"URL: {info['url']}")
                                    if info.get("cookie_id"): printMainMessage(f"User: @{info.get('cookie_user')} [{info.get('cookie_id')}]")
                                    printMainMessage(f"Key: {key}")
                                    if isYes(input("> ")) == True: 
                                        info['name'] = info['name'].replace("../", "").replace("./", "")
                                        printMainMessage("Generating Shortcut App..")
                                        if cf.main_os == "Windows":
                                            try:
                                                import win32com.client as win32client # type: ignore
                                                import pythoncom # type: ignore
                                                pythoncom.CoInitialize()
                                                try:
                                                    shell = win32client.Dispatch('WScript.Shell')
                                                    def create_shortcut(target_path, shortcut_path, working_directory=None, icon_path=None, arguments=None):
                                                        if not os.path.exists(os.path.dirname(shortcut_path)): os.makedirs(os.path.dirname(shortcut_path)); os.chmod(os.path.dirname(shortcut_path), 0o755)
                                                        shortcut = shell.CreateShortcut(shortcut_path)
                                                        shortcut.TargetPath = target_path
                                                        if arguments: shortcut.Arguments = arguments
                                                        if working_directory: shortcut.WorkingDirectory = working_directory
                                                        if icon_path: shortcut.IconLocation = icon_path
                                                        shortcut.Save()
                                                        del shortcut
                                                    create_shortcut(os.path.join(cf.cur_path, "OrangeBlox.exe"), os.path.join(os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop'), f"{info['name']}.lnk"), arguments=f"orangeblox://shortcuts/{key}")
                                                    create_shortcut(os.path.join(cf.cur_path, "OrangeBlox.exe"), os.path.join(os.path.join(os.path.join(os.environ['APPDATA']), 'Microsoft', 'Windows', 'Start Menu', 'Programs'), f"{info['name']}.lnk"), arguments=f"orangeblox://shortcuts/{key}", icon_path=os.path.join(cf.cur_path, "Images", "AppIconRunStudio.ico"))
                                                    create_shortcut(os.path.join(cf.cur_path, "OrangeBlox.exe"), os.path.join(os.path.join(os.path.join(os.environ['APPDATA']), 'Microsoft', 'Windows', 'Start Menu', 'Programs', 'Roblox'), f"{info['name']}.lnk"), arguments=f"orangeblox://shortcuts/{key}", icon_path=os.path.join(cf.cur_path, "Images", "AppIconRunStudio.ico"))     
                                                    printSuccessMessage("Generated Shortcut App!")
                                                    del shell
                                                finally: pythoncom.CoUninitialize()
                                            except Exception as e: printErrorMessage(f"Unable to create shortcuts: {str(e)}")
                                        elif cf.main_os == "Darwin":
                                            if os.path.exists(os.path.join(cf.macos_app_path, "../", "Play Roblox.app")):
                                                if not (os.path.exists(os.path.join(cf.pip_class.getInstallableApplicationsFolder(), f"{info['name']}.app")) and not os.path.exists(os.path.join(cf.pip_class.getInstallableApplicationsFolder(), f"{info['name']}.app", "Contents", "Resources", "AlternativeLink"))):
                                                    cf.pip_class.copyTreeWithMetadata(os.path.join(cf.macos_app_path, "../", "Play Roblox.app"), os.path.join(cf.pip_class.getInstallableApplicationsFolder(), f"{info['name']}.app"), dirs_exist_ok=True)
                                                    with open(os.path.join(cf.pip_class.getInstallableApplicationsFolder(), f"{info['name']}.app", "Contents", "Resources", "AlternativeLink"), "w", encoding="utf-8") as f: f.write(f"orangeblox://shortcuts/{key}")
                                                    for i in generateCodesignCommand(os.path.join(cf.pip_class.getInstallableApplicationsFolder(), f"{info['name']}.app"), cf.main_config.get("EFlagRobloxCodesigningName", "-")): 
                                                        if i[0] == "/usr/bin/xattr": subprocess.run(i, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                                                        else: subprocess.Popen(i, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                                                    printSuccessMessage("Generated Shortcut App!")
                                                else: printErrorMessage(f"Unable to generate a shortcut app because this path for the shortcut is non-{obName0()} and exists!")
                                            else: printErrorMessage("Unable to generate a shortcut app because Play Roblox app is not available!")
                                    if pending_writes:
                                        saveSettings()
                                        pending_writes = False
                                    printMainMessage("Would you like to generate an another shortcut app? (y/n)")
                                    if isYes(input("> ")) == True: loo()
                        loo()
                    else: printErrorMessage("You have no shortcuts created!")
                    linkLoop()
                elif opt["index"] == 1000003:
                    if isinstance(cf.main_config.get("EFlagRobloxLinkShortcuts"), dict):
                        generated_ui_options = []
                        printSystemMessage("--- Select Link Shortcut ---")
                        for i, v in cf.main_config.get("EFlagRobloxLinkShortcuts").items():
                            if v and v.get("name") and v.get("id"): 
                                approved = False
                                cookie_added_str = ""
                                if v.get("cookie_paths"):
                                    for c, k in v.get("cookie_paths").items():
                                        if os.path.exists(k): approved = True; cookie_added_str = f" [User: @{v.get('cookie_user')}]"
                                if v.get("url") or approved == True: generated_ui_options.append({"message": f"{v.get('name')} [{i}]{cookie_added_str}", "index": 1, "id": i})
                        key = generateMenuSelection(generated_ui_options, star_option=ts("Exit Selection"))
                        if key:
                            key = key["id"]
                            if cf.main_os == "Darwin": subprocess.run([cf.pip_class.getPathFile("/usr/bin/open"), f"orangeblox://shortcuts/{key}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=cf.cur_path)
                            else: subprocess.run(["start", f"orangeblox://shortcuts/{key}"], shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=cf.cur_path)
                            printSuccessMessage("Successfully called to open a new instance! Please wait for Roblox to open and run a game before continuing the next account!")
                        else: printErrorMessage("Shortcut not found!")
                    else: printErrorMessage("You have no shortcuts created!")
                    linkLoop()
                elif opt["index"] == 1000004:
                    printMainMessage("Validating cookies of cookie user shortcuts..")
                    failed = []
                    try:
                        if isinstance(cf.main_config.get("EFlagRobloxLinkShortcuts"), dict):
                            for i, v in cf.main_config.get("EFlagRobloxLinkShortcuts").items():
                                if v and v.get("name") and v.get("id"): 
                                    approved = False
                                    if v.get("cookie_paths"):
                                        parsed_cookie = None
                                        parsed_studio_cookie = None
                                        for path, k in v.get("cookie_paths").items():
                                            if cf.main_os == "Windows" and "RobloxCookies.dat" in k:
                                                parsed_cookie = cf.rbxm.parseRobloxCookieFile(k)
                                                parsed_studio_cookie = cf.rbxm.parseRobloxCookieFile(k)
                                            elif cf.main_os == "Darwin" and "RobloxStudio.binarycookies" in path:
                                                parsed_studio_cookie = cf.rbxm.parseRobloxCookieFile(k)
                                            elif cf.main_os == "Darwin" and "RobloxPlayer.binarycookies" in path:
                                                parsed_cookie = cf.rbxm.parseRobloxCookieFile(k)
                                        try:
                                            if parsed_cookie:
                                                cookie_req = cf.requests.get("https://users.roblox.com/v1/users/authenticated", cookies={".ROBLOSECURITY": parsed_cookie})
                                                if cookie_req.status_code in (403, 401): failed.append((1, v.get("id"), v.get("name"), v.get('cookie_user')))
                                            if parsed_studio_cookie:
                                                cookie_req = cf.requests.get("https://users.roblox.com/v1/users/authenticated", cookies={".ROBLOSECURITY": parsed_studio_cookie})
                                                if cookie_req.status_code in (403, 401): failed.append((2, v.get("id"), v.get("name"), v.get('cookie_user')))
                                        except Exception: printErrorMessage(f"Unable to validate shortcut {v.get('name')} due to an Python exception: \n{trace()}")
                        printSystemMessage("--- Final Results! ---")
                        if len(failed) > 0:
                            printYellowMessage("The following shortcuts no longer have valid cookies:")
                            printMainMessage(", ".join([f"{shortcut_name} [{shortcut_id}] [@{cookie_user}]{'' if client == 1 else ' [STUDIO]'}" for client, shortcut_id, shortcut_name, cookie_user in failed]))
                        else: printMainMessage("Your shortcuts are valid and don't contain invalid cookies. :D")
                    except Exception: printErrorMessage(f"Unable to validate due to an Python exception: \n{trace()}")
                    printSystemMessage("--- Link Shortcuts ---")
                    linkLoop()
                elif opt["index"] == 1000005:
                    if isinstance(cf.main_config.get("EFlagRobloxLinkShortcuts"), dict):
                        def loo():
                            nonlocal pending_writes
                            if isinstance(cf.main_config.get("EFlagRobloxLinkShortcuts"), dict):
                                generated_ui_options = []
                                printSystemMessage("--- Select Link Shortcut ---")
                                for i, v in cf.main_config.get("EFlagRobloxLinkShortcuts").items():
                                    if v and v.get("name") and v.get("id"): 
                                        approved = False
                                        cookie_added_str = ""
                                        if v.get("cookie_paths"):
                                            for c, k in v.get("cookie_paths").items():
                                                if os.path.exists(k): approved = True; cookie_added_str = f" [User: @{v.get('cookie_user')}]"
                                        if v.get("url") or approved == True: generated_ui_options.append({"message": f"{v.get('name')} [{i}]{cookie_added_str}", "index": 1, "id": i})
                                key = generateMenuSelection(generated_ui_options, star_option=ts("Exit Selection"))
                                if key:
                                    key = key["id"]
                                    info = cf.main_config.get("EFlagRobloxLinkShortcuts")[key]
                                    printMainMessage("Confirm the shortcut below? (y/n)")
                                    printMainMessage(f"Name: {info['name']}")
                                    printMainMessage(f"URL: {info['url']}")
                                    if info.get("cookie_id"): printMainMessage(f"User: @{info.get('cookie_user')} [{info.get('cookie_id')}]")
                                    printMainMessage(f"Key: {key}")
                                    if isYes(input("> ")) == True: 
                                        cf.main_config["EFlagRobloxLinkShortcuts"].pop(key)
                                        pending_writes = True
                                    if pending_writes:
                                        saveSettings()
                                        pending_writes = False
                                    printMainMessage("Would you like to delete an another shortcut? (y/n)")
                                    if isYes(input("> ")) == True: loo()
                                else: printErrorMessage("Shortcut not found!")
                        loo()
                    else: printErrorMessage("You have no shortcuts created!")
                    linkLoop()
                else:
                    running = False
                    if isinstance(opt["shortcut_info"].get("cookie_paths"), dict):
                        for i, v in opt["shortcut_info"].get("cookie_paths").items():
                            if cf.main_os == "Darwin" and (i.startswith(os.path.join(cf.pip_class.getLocalAppData(), "HTTPStorages", "com.roblox.")) and v.startswith(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "RBXCookies"))): cf.custom_cookies[i] = v
                            elif cf.main_os == "Windows" and (i == os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "RobloxCookies.dat") and v.startswith(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "RBXCookies"))): cf.custom_cookies[i] = v
                        running = True
                    if isinstance(opt["shortcut_info"].get("url"), str) and (opt["shortcut_info"].get("url").startswith("roblox:") or opt["shortcut_info"].get("url").startswith("roblox-player:") or opt["shortcut_info"].get("url").startswith("roblox-studio:") or opt["shortcut_info"].get("url").startswith("roblox-studio-auth:")):
                        cf.given_args = ["Main.py", opt["shortcut_info"]["url"]]
                        if opt["shortcut_info"]["url"].startswith("roblox-studio"): cf.run_studio = True
                        running = True
                    if running == True: printSuccessMessage(f"Starting shortcut \"{opt['shortcut_info']['name']}\"!"); continueToRoblox()
                    else: sys.exit(0)
            else:
                if not url_scheme or not ("?quick-action=true" in url_scheme): optionSelection(mes="Link Shortcuts has closed!")
                else: sys.exit(0)
        linkLoop()
