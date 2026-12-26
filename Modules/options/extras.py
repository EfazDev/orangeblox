# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0o
# 

import os
import sys
import time
import json

import Modules.config as cf
from Modules.printing import *
from Modules.startup import *
from Modules.utils import *

def continueToCredits(): # Credits
    quote = "'"
    printSystemMessage("--- Credits ---")
    printMainMessage(f"1. Made by {cf.terminal.wrap_ansi('@EfazDev 🍊', 202)}")
    printMainMessage(f"2. Old Player Sounds and Cursors were sourced from {cf.terminal.wrap_ansi('Bloxstrap 🎮 (https://github.com/pizzaboxer/bloxstrap)', 165)}")
    printMainMessage(f"3. Avatar Editor Maps were from {cf.terminal.wrap_ansi(f'Mielesgames{quote}s Map Files 🗺️ (https://github.com/Mielesgames/RobloxAvatarEditorMaps)', 197)} slightly edited to be usable for the current version of Roblox (as of the time of writing this)")
    printMainMessage(f"4. The Kliko's Mod Tool Mod Script was edited and made from {cf.terminal.wrap_ansi(f'Kliko{quote}s Mod Tool and Kliko{quote}s modloader 🎮 (https://github.com/klikos-modloader/klikos-modloader)', 196)}")
    printMainMessage("5. Python Module Creators:")
    printMainMessage(f" • {cf.terminal.wrap_ansi('qwertyquerty (pypresence) 🦖 (https://github.com/qwertyquerty/pypresence)', 34)}")
    printMainMessage(f" • {cf.terminal.wrap_ansi('Ronald Oussoren (pyobjc) 🔁 (https://github.com/ronaldoussoren/pyobjc)', 40)}")
    printMainMessage(f" • {cf.terminal.wrap_ansi('Philip Semanchuk (posix-ipc) 🙂 (https://github.com/osvenskan/posix_ipc)', 226)}")
    printMainMessage(f" • {cf.terminal.wrap_ansi('Mark Hammond (pywin32) 🪟 (https://github.com/mhammond/pywin32)', 129)}")
    printMainMessage(f" • {cf.terminal.wrap_ansi('Kivy (plyer) 🧰 (https://github.com/kivy/plyer)', 214)}")
    printMainMessage(f" • {cf.terminal.wrap_ansi('Giampaolo Rodola (psutil) 🔌 (https://github.com/giampaolo/psutil)', 97)}")
    printMainMessage(f" • {cf.terminal.wrap_ansi('sethmlarson (truststore) 🔌 (https://github.com/sethmlarson/truststore)', 226)}")
    printMainMessage(f"Licenses are listed in {'https://github.com/EfazDev/orangeblox/tree/main/Licenses'} or included with your installation in: {os.path.join(cf.cur_path, 'Licenses')}")
    printMainMessage(f"6. The logo of OrangeBlox was made thanks of {cf.terminal.wrap_ansi('@CabledRblx 🦆', 226)}. Thanks :)")
    printMainMessage(f"7. Server Locations are sourced from {cf.terminal.wrap_ansi('freeipapi.com 🌐', 201)}")
    printMainMessage(f"8. Server Uptimes are sourced from {cf.terminal.wrap_ansi('RoValra 🌐', 88)}")
    if cf.main_os == "Darwin": 
        printMainMessage(f'9. macOS App was built using {cf.terminal.wrap_ansi("Nuitka 📦", 226)} and {cf.terminal.wrap_ansi("clang 📦", 226)}. You can recreate and deploy using the following command! Use the README.md for more information.')
        printMainMessage(f"Command: \"{sys.executable}\" Install.py -r -rn -rc")
        printYellowMessage(f"Nuitka requires a C compiler in order to use. For more information, use this manual: https://nuitka.net/user-documentation/user-manual.html")
    elif cf.main_os == "Windows":
        printMainMessage(f'9. Windows App was built using {cf.terminal.wrap_ansi("Pyinstaller 📦", 39)}. You can recreate and deploy using the following command! Use the README.md for more information.')
        printMainMessage(f"Command: \"{sys.executable}\" Install.py -r -rp")
    printDebugMessage(f"Operating System: {cf.main_os}")
def continueToUnfriendedFriends(): # View Unfriended Friends
    printSystemMessage(f"--- Unfriended Friends ---")
    unfriended_friends = []
    blank_user_ids = 0
    friend_check_id = cf.main_config.get('EFlagRobloxUnfriendCheckUserID', 1)
    try:
        printMainMessage("Fetching Friends! This may take a moment.")
        reached_end = False
        friend_list_json = {"data": []}
        query = {"limit": "50", "findFriendsType": "0"}
        while reached_end == False:
            try:
                if cf.main_config.get("EFlagUseEfazDevAPI") == True: 
                    if query.get("limit"): query.pop("limit")
                    if query.get("findFriendsType"): query.pop("findFriendsType")
                    friend_list_req = cf.requests.get(f"https://api.efaz.dev/api/roblox/user-friends-find/{friend_check_id}/50" + cf.requests.format_params(query), timeout=5)
                    if friend_list_req and friend_list_req.json: friend_list_req.json = friend_list_req.json.get("response")
                else: friend_list_req = cf.requests.get(f"https://friends.roblox.com/v1/users/{friend_check_id}/friends/find" + cf.requests.format_params(query), timeout=5, cookies=createCookieHeader())
                friend_req_json = friend_list_req.json
                printDebugMessage(f"Called ({friend_list_req.url}): {friend_list_req.json}")
                if friend_list_req.ok and friend_req_json.get("PageItems"):
                    friend_list_json["data"] += friend_req_json.get("PageItems")
                    if friend_req_json.get("NextCursor"):  query["cursor"] = friend_req_json.get("NextCursor")
                    else: reached_end = True
                else: reached_end = True
            except Exception: reached_end = True
            time.sleep(1)
        
        last_pinged_friend_list = {}
        if os.path.exists(os.path.join(generateFileKey("CachedFriendsList", ext=".json"))):
            with open(os.path.join(generateFileKey("CachedFriendsList", ext=".json")), "r", encoding="utf-8") as f: last_pinged_friend_list = json.load(f)
        if last_pinged_friend_list.get(str(friend_check_id)):
            for i in last_pinged_friend_list.get(str(friend_check_id)):
                found_friend = False
                for e in friend_list_json.get("data"):
                    if e["id"] == i["id"]: found_friend = True; break
                if found_friend == False: unfriended_friends.append(i)
                else: blank_user_ids += 1
            reached_end2 = False
            if not unfriended_friends: reached_end2 = True
            while reached_end2 == False:
                try:
                    user_ids = []
                    for i in unfriended_friends: 
                        if i.get("id") != -1: user_ids.append(i.get("id"))
                    if not user_ids:
                        reached_end2 = True
                        break
                    if len(user_ids) > 150:
                        chunked = []
                        for e in range(0, len(user_ids), 150): chunked.append(user_ids[e:e + 150])
                        unfriended_friends = []
                        for e in chunked:
                            reached_end3 = False
                            retries = 0
                            while reached_end3 == False:
                                user_info_req = cf.requests.post(f"https://users.roblox.com/v1/users", {"userIds": e, "excludeBannedUsers": False}, timeout=5, cookies=createCookieHeader())
                                if user_info_req.ok: unfriended_friends += user_info_req.json.get("data"); reached_end3 = True
                                else:
                                    retries += 1
                                    if retries >= 3: reached_end3 = True
                                printDebugMessage(f"Called ({user_info_req.url}): {user_info_req.json}")
                                time.sleep(1)
                        reached_end2 = True
                    else:
                        user_info_req = cf.requests.post(f"https://users.roblox.com/v1/users", {"userIds": user_ids, "excludeBannedUsers": False}, timeout=5, cookies=createCookieHeader())
                        if user_info_req.ok: unfriended_friends = user_info_req.json.get("data")
                        reached_end2 = True
                        printDebugMessage(f"Called ({user_info_req.url}): {user_info_req.json}")
                        time.sleep(1)
                except Exception: reached_end2 = True
            last_pinged_friend_list[str(friend_check_id)] = friend_list_json.get("data")
        else: last_pinged_friend_list[str(friend_check_id)] = friend_list_json.get("data")
        with open(os.path.join(generateFileKey("CachedFriendsList", ext=".json")), "w", encoding="utf-8") as f: json.dump(last_pinged_friend_list, f, indent=4)
    except Exception:
        printDebugMessage(f"Unable to fetch friends list! Exception: \n{trace()}")
        unfriended_friends = []
    if len(unfriended_friends) > 0:
        printMainMessage("The following friends have unfriended you from your friends list ;(")
        if blank_user_ids > 0: printYellowMessage("Warning! This could be falsified due to friend restrictions in view of other users!")
        c = 0
        for i in unfriended_friends:
            c += 1
            printMainMessage(f"{c}. @{i['name']} [ID: {i['id']}]")
    else: printMainMessage(f"There's currently no friends that have unfriended you on User ID [{friend_check_id}] since your last view.")
def continueToClearTemporaryStorage(): # Clear Temporary Storage
    obx_log_path = os.path.join(cf.cur_path, "Logs")
    if cf.main_os == "Darwin": obx_log_path = os.path.join(cf.pip_class.getLocalAppData(), "Logs", "OrangeBlox")
    cache_detected, locks_detected, resources_detected, unneeded_detected, roblox_files_detected = [], [], [], [], []
    installer_paths = [os.path.join(cf.cur_path, 'RobloxPlayerInstaller.exe'), os.path.join(cf.cur_path, 'RobloxStudioInstaller.exe'), os.path.join(cf.orangeblox_library, 'RobloxPlayerInstaller.app'), os.path.join(cf.orangeblox_library, 'RobloxStudioInstaller.app')]
    bootstrap_image_needed_files = {"AppIcon.icns", "AppIcon.ico", "AppIcon.png", "AppIconPlayRoblox.ico", "AppIconRunStudio.ico", "AppIcon64.png"}
    for dirpath, dirnames, filenames in os.walk(cf.cur_path):
        if "__pycache__" in dirnames: cache_detected.append(os.path.join(dirpath, "__pycache__"))
        for f in filenames:
            file_path = os.path.join(dirpath, f)
            if dirpath == cf.cur_path:
                if f.endswith(f"_{cf.user_folder_name}") or f.startswith("Terminal_") or f == "BootstrapCooldown": locks_detected.append(file_path)
            if dirpath == os.path.join(cf.cur_path, "Images") and f not in bootstrap_image_needed_files: resources_detected.append(file_path)
            if dirpath == os.path.join(cf.cur_path, "Translations") and f.endswith(".json"): resources_detected.append(file_path)
            if dirpath == os.path.join(cf.cur_path, "Modules") and f in ("options.py", "roblox.py"): resources_detected.append(file_path)
    if os.path.exists(os.path.join(cf.mods_folder, "Mods")):
        for i in os.listdir(os.path.join(cf.mods_folder, "Mods")):
            if os.path.isfile(os.path.join(cf.mods_folder, "Mods", i)) or i == "GothamFont": unneeded_detected.append(os.path.join(cf.mods_folder, "Mods", i))
    if os.path.exists(cf.versions_folder):
        for i in os.listdir(cf.versions_folder):
            if i.endswith(".zip"): roblox_files_detected.append(os.path.join(cf.versions_folder, i))
    if cf.main_os == "Darwin" and os.path.exists(os.path.join(cf.cur_path, "Versions")): roblox_files_detected.append(os.path.join(cf.cur_path, "Versions"))
    rbx_log_folder_size = getRobloxLogFolderSize(static=True)
    obx_log_folder_size = getFolderSize(obx_log_path, formatWithAbbreviation=False)
    installer_path_sizes = getFileSize(installer_paths, formatWithAbbreviation=False)
    cached_filed_sizes = getFileSize(cache_detected, formatWithAbbreviation=False)
    resources_detected_sizes = getFileSize(resources_detected, formatWithAbbreviation=False)
    unneeded_detected_sizes = getFileSize(unneeded_detected, formatWithAbbreviation=False)
    rbx_files_detected_sizes = getFileSize(roblox_files_detected, formatWithAbbreviation=False)
    app_lock_sizes = getFileSize(locks_detected, formatWithAbbreviation=False)
    total_sizes = rbx_log_folder_size + obx_log_folder_size + installer_path_sizes + cached_filed_sizes + resources_detected_sizes + unneeded_detected_sizes + app_lock_sizes + rbx_files_detected_sizes
    
    def continueToClearLogs(clearAll=False): # Clear All Roblox Logs
        printSystemMessage("--- Clear All Roblox Logs ---")
        if cf.rbxm.getIfRobloxIsOpen() == True:
            printErrorMessage("We can't clear logs if Roblox is currently open! Please close it before trying again!")
            input("> ")
            return ts("Clearing Logs failed.")
        else:
            printMainMessage(f"Are you sure you want to clear all Roblox logs ({getRobloxLogFolderSize()}) (y/n)?")
            if clearAll == True or isYes(input("> ")) == True:
                if cf.rbxm.getIfRobloxIsOpen() == True:
                    printErrorMessage("We can't clear logs if Roblox is currently open! Please close it before trying again!")
                    input("> ")
                    return ts("Clearing Logs failed.")
                else:
                    if cf.main_os == "Darwin":
                        log_path = os.path.join(os.path.expanduser("~"), "Library", "Logs", "Roblox")
                    elif cf.main_os == "Windows":
                        log_path = os.path.join(rbx.windows_dir, "logs")
                    else:
                        return ts("Clearing Logs failed.")
                        
                    if os.path.exists(log_path):
                        for item in os.listdir(log_path):
                            item_path = os.path.join(log_path, item)
                            try:
                                if os.path.isfile(item_path) or os.path.islink(item_path): os.unlink(item_path)
                                elif os.path.isdir(item_path): shutil.rmtree(item_path)
                            except Exception as e: print(f"Error deleting {item_path}: {e}")
                        return ts("Roblox logs has been cleared!")
                    else: return ts("Clearing Logs failed.")
            else: return ts("Clearing Logs canceled.")
    def continueToClearBootstrapLogs(clearAll=False): # Clear All OrangeBlox Logs
        printSystemMessage(f"--- Clear All {obName0()} Logs ---")
        if not os.path.exists(obx_log_path): return ts(f"Successfully cleared {obName0()} logs!")
        printMainMessage(f"Are you sure you want to clear all {obName0()} logs ({getFolderSize(obx_log_path)}) (y/n)?")
        if clearAll == True or isYes(input("> ")) == True:
            if os.path.exists(obx_log_path):
                for i in os.listdir(obx_log_path):
                    try:
                        if os.path.isfile(os.path.join(obx_log_path, i)): os.remove(os.path.join(obx_log_path, i))
                    except Exception: printDebugMessage(f"Unable to remove log: {i}")
            return ts(f"Successfully cleared {obName0()} logs!")
        else: return ts("Clearing Logs canceled.")
    def continueToClearPyCache(clearAll=False): # Clear Python Cache
        printSystemMessage("--- Clear Python Cache ---")
        printMainMessage(f"Are you sure you want to clear Python cache ({formatSize(cached_filed_sizes)}) (y/n)?")
        if clearAll == True or isYes(input("> ")) == True:
            for i in cache_detected:
                if os.path.exists(i): 
                    if os.path.isdir(i): printDebugMessage(f"Removing {i}.."); shutil.rmtree(i, ignore_errors=True)
                    else: printDebugMessage(f"Removing {i}.."); os.remove(i)
            return ts("Successfully cleared Python cache!")
        else: return ts("Clearing cache canceled.")
    def continueToClearRobloxInstallers(clearAll=False): # Clear Roblox Installers
        printSystemMessage("--- Clear Roblox Installers ---")
        printMainMessage(f"Are you sure you want to clear Roblox Installers ({formatSize(installer_path_sizes)}) (y/n)?")
        if clearAll == True or isYes(input("> ")) == True:
            for i in installer_paths:
                if os.path.exists(i):
                    if os.path.isdir(i): printDebugMessage(f"Removing {i}.."); shutil.rmtree(i, ignore_errors=True)
                    else: printDebugMessage(f"Removing {i}.."); os.remove(i)
            return ts("Successfully cleared Roblox Installers!")
        else: return ts("Clearing installers canceled.")
    def continueToCleanBootstrapResources(clearAll=False): # Clean Bootstrap Resources
        printSystemMessage("--- Clean Bootstrap Resources ---")
        printMainMessage(f"Are you sure you want to clean Bootstrap resources ({formatSize(resources_detected_sizes)}) (y/n)?")
        if clearAll == True or isYes(input("> ")) == True:
            for i in resources_detected:
                if os.path.exists(i): 
                    if os.path.isdir(i): printDebugMessage(f"Removing {i}.."); shutil.rmtree(i, ignore_errors=True)
                    else: printDebugMessage(f"Removing {i}.."); os.remove(i)
            return ts("Successfully cleaned Bootstrap Resources!")
        else: return ts("Clearing bootstrap resources canceled.")
    def continueToClearDownloadedRobloxFiles(clearAll=False): # Clear Downloaded Roblox Files
        printSystemMessage("--- Clear Downloaded Roblox Files ---")
        printMainMessage(f"Are you sure you want to clear downloaded Roblox files from {obName0()} ({formatSize(rbx_files_detected_sizes)}) (y/n)?")
        if clearAll == True or isYes(input("> ")) == True:
            for i in roblox_files_detected:
                if os.path.exists(i): 
                    if os.path.isdir(i): printDebugMessage(f"Removing {i}.."); shutil.rmtree(i, ignore_errors=True)
                    else: printDebugMessage(f"Removing {i}.."); os.remove(i)
            return ts(f"Successfully cleared Downloaded Roblox Files from {obName0()}!")
        else: return ts("Clearing files canceled.")
    def continueToClearUnneededMods(clearAll=False): # Clear Unneeded Mods
        printSystemMessage("--- Clear Unneeded Mods ---")
        printMainMessage(f"Are you sure you want to clear unneeded mods ({formatSize(unneeded_detected_sizes)}) (y/n)?")
        if clearAll == True or isYes(input("> ")) == True:
            for i in unneeded_detected:
                if os.path.exists(i): 
                    if os.path.isdir(i): printDebugMessage(f"Removing {i}.."); shutil.rmtree(i, ignore_errors=True)
                    else: printDebugMessage(f"Removing {i}.."); os.remove(i)
            return ts("Successfully cleared unneeded mods!")
        else: return ts("Clearing mods canceled.")
    def continueToClearAppLocks(clearAll=False): # Clear App Locks
        printSystemMessage("--- Clear App Locks ---")
        printMainMessage(f"Are you sure you want to clear app locks ({formatSize(app_lock_sizes)}) (y/n)?")
        if clearAll == True or isYes(input("> ")) == True:
            for i in locks_detected:
                if os.path.exists(i): 
                    if os.path.isdir(i): printDebugMessage(f"Removing {i}.."); shutil.rmtree(i, ignore_errors=True)
                    else: printDebugMessage(f"Removing {i}.."); os.remove(i)
            return ts("Successfully cleared app locks!")
        else: return ts("Clearing app locks canceled.")
    def continueToClearAllUnneededFiles():
        printSystemMessage("--- Clear All Unneeded Files ---")
        printMainMessage(f"Are you sure you want to clear all unneeded files ({formatSize(total_sizes)}) (y/n)?")
        printYellowMessage("This just runs all the clear options at once.")
        if isYes(input("> ")) == True:
            continueToClearLogs(clearAll=True)
            continueToClearBootstrapLogs(clearAll=True)
            continueToClearPyCache(clearAll=True)
            continueToClearRobloxInstallers(clearAll=True)
            continueToClearDownloadedRobloxFiles(clearAll=True)
            continueToClearAppLocks(clearAll=True)
            continueToClearUnneededMods(clearAll=True)
            continueToCleanBootstrapResources(clearAll=True)
    printSystemMessage("--- Clear Temporary Storage ---")
    printMainMessage(f"Select which option you would like to do! (Total Size of Clearable Files: {formatSize(total_sizes)})")
    generated_ui_options = []
    generated_ui_options.append({
        "index": 1, 
        "message": ts(f"Clear Roblox Logs ({formatSize(rbx_log_folder_size)})"), 
        "func": continueToClearLogs,
    })
    generated_ui_options.append({
        "index": 2, 
        "message": ts(f"Clear {obName0()} Logs ({formatSize(obx_log_folder_size)})"), 
        "func": continueToClearBootstrapLogs,
    })
    generated_ui_options.append({
        "index": 3, 
        "message": ts(f"Clear Python Cache ({formatSize(cached_filed_sizes)})"), 
        "func": continueToClearPyCache,
    })
    generated_ui_options.append({
        "index": 4, 
        "message": ts(f"Clear Roblox Installers ({formatSize(installer_path_sizes)})"), 
        "func": continueToClearRobloxInstallers,
    })
    generated_ui_options.append({
        "index": 5, 
        "message": ts(f"Clear Downloaded Roblox Files ({formatSize(rbx_files_detected_sizes)})"), 
        "func": continueToClearDownloadedRobloxFiles,
    })
    generated_ui_options.append({
        "index": 6, 
        "message": ts(f"Clear App Locks ({formatSize(app_lock_sizes)})"), 
        "func": continueToClearAppLocks,
    })
    generated_ui_options.append({
        "index": 7, 
        "message": ts(f"Clear Unneeded Mods ({formatSize(unneeded_detected_sizes)})"), 
        "func": continueToClearUnneededMods,
    })
    generated_ui_options.append({
        "index": 8, 
        "message": ts(f"Clean Bootstrap Resources ({formatSize(resources_detected_sizes)})"), 
        "func": continueToCleanBootstrapResources,
    })
    generated_ui_options.append({
        "index": 9, 
        "message": ts(f"Clear All Unneeded Files"), 
        "func": continueToClearAllUnneededFiles,
    })
    d = generateMenuSelection(generated_ui_options, star_option=ts("Exit Storage Management"))
    if d: d["func"](); return continueToClearTemporaryStorage()
    else: return ts("Temporary storage has been cleared!")
