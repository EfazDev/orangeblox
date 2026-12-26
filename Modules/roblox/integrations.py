# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0n
# 

import os
import json
import time
import datetime

import Modules.config as cf
from Modules.printing import *
from Modules.utils import *
from Modules.discord import Presence

def unfriendCheckLoop():
    alleged_path = generateFileKey("UnfriendCheckLoopLock")
    loop_lock = PyKits.Lock(alleged_path)
    with loop_lock:
        friends_list_cache_file = generateFileKey("CachedFriendsList", ext=".json")
        printDebugMessage("Starting Unfriend Detector Loop..")
        if os.path.exists(friends_list_cache_file):
            with open(friends_list_cache_file, "r", encoding="utf-8") as f: cf.rcf.cached_friends_list = json.load(f)
        while True:
            unfriended_friends = []
            blank_user_ids = 0
            friend_check_id = cf.main_config.get('EFlagRobloxUnfriendCheckUserID', 1)
            try:
                reached_end = False
                friend_list_json = {"data": []}
                query = {"limit": "50", "findFriendsType": "0"}
                while reached_end == False:
                    try:
                        if cf.main_config.get("EFlagUseEfazDevAPI") == True: 
                            query.pop("limit", None)
                            query.pop("findFriendsType", None)
                            friend_list_req = cf.requests.get(f"https://api.efaz.dev/api/roblox/user-friends-find/{friend_check_id}/50" + cf.requests.format_params(query), timeout=5)
                            if friend_list_req and friend_list_req.json: friend_list_req.json = friend_list_req.json.get("response")
                        else: friend_list_req = cf.requests.get(f"https://friends.roblox.com/v1/users/{friend_check_id}/friends/find" + cf.requests.format_params(query), timeout=5, cookies=createCookieHeader())
                        friend_req_json = friend_list_req.json
                        if friend_list_req.ok and friend_req_json.get("PageItems"):
                            friend_list_json["data"] += friend_req_json.get("PageItems")
                            if friend_req_json.get("NextCursor"): query["cursor"] = friend_req_json.get("NextCursor")
                            else: reached_end = True
                        else: reached_end = True
                    except Exception as e:
                        printDebugMessage(f"There was an error on getting friends! Error: {str(e)}")
                        reached_end = True
                    time.sleep(5)
                if friend_list_req.ok:
                    if cf.rcf.cached_friends_list.get(str(friend_check_id)):
                        for i in cf.rcf.cached_friends_list.get(str(friend_check_id)):
                            found_friend = False
                            for e in friend_list_json.get("data"):
                                if e["id"] == i["id"]: found_friend = True; break
                            if found_friend == False: unfriended_friends.append(i)
                        reached_end2 = False
                        if not unfriended_friends: reached_end2 = True
                        while reached_end2 == False:
                            try:
                                user_ids = []
                                for i in unfriended_friends: 
                                    if i.get("id") != -1: user_ids.append(i.get("id"))
                                    else: blank_user_ids += 1
                                if not user_ids:
                                    reached_end2 = True
                                    break
                                if len(user_ids) > 200:
                                    chunked = [user_ids[e:e + 200] for e in range(0, len(user_ids), 200)]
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
                                            time.sleep(1)
                                    reached_end2 = True
                                else:
                                    user_info_req = cf.requests.post(f"https://users.roblox.com/v1/users", {"userIds": user_ids, "excludeBannedUsers": False}, timeout=5, cookies=createCookieHeader())
                                    if user_info_req.ok: unfriended_friends = user_info_req.json.get("data")
                                    reached_end2 = True
                                    time.sleep(1)
                            except Exception: reached_end2 = True
                    cf.rcf.cached_friends_list[str(friend_check_id)] = friend_list_json.get("data")
                    with open(friends_list_cache_file, "w", encoding="utf-8") as f: json.dump(cf.rcf.cached_friends_list, f, indent=4)
            except Exception:
                printDebugMessage(f"Unable to fetch friends list! Exception: \n{trace()}")
                unfriended_friends = []
            if len(unfriended_friends) > 0:
                for i in unfriended_friends:
                    if cf.rcf.roblox_launched_affect_mod_script == True: displayNotification(ts("Unfriend Detected!"), ts(f"Oh! @{i['name']} has unfriended you! ;("))
                    else: displayNotification(ts("Unfriend Detected!"), ts(f"Oh! @{i['name']} has unfriended you while you were away! ;("))
                    printDebugMessage(f"Unable to find friend @{i['name']} in list! User must be unfriended!")
                    time.sleep(1)
            time.sleep(cf.main_config.get("EFlagRobloxUnfriendCheckCooldown", 600))
def setRuntimeIconLoop():
    while True:
        try:
            if cf.run_studio == True: 
                logo_name = cf.main_config.get('EFlagSelectedBrandLogo2')
                if cf.main_config.get("EFlagEnableChangeBrandIcons2") == True and logo_name: brand_fold = os.path.join(cf.mods_folder, "RobloxStudioBrand", logo_name)
                else: brand_fold = os.path.join(cf.mods_folder, "RobloxStudioBrand", "Original")
            else:
                logo_name = cf.main_config.get('EFlagSelectedBrandLogo')
                if cf.main_config.get("EFlagEnableChangeBrandIcons") == True and logo_name: brand_fold = os.path.join(cf.mods_folder, "RobloxBrand", logo_name)
                else: brand_fold = os.path.join(cf.mods_folder, "RobloxBrand", "Original")
            icon = os.path.join(brand_fold, "AppIcon.ico")
            if cf.rcf.connected_roblox_instance and os.path.exists(icon):
                windows = cf.rcf.connected_roblox_instance.getWindowsOpened()
                if windows:
                    for i in windows: i.setWindowIcon(icon)
        except Exception: printDebugMessage(f"Something went wrong with setting the Roblox Runtime Icon: \n{trace()}")
        time.sleep(3)
def startDiscordRPC(thumbnail_url: str=None):
    need_new_rpc = True
    try: 
        if cf.discord_rpc and cf.discord_rpc.connected == True: need_new_rpc = False
    except Exception: printDebugMessage(f"There was an error checking Discord RPC: \n{trace()}")
    if need_new_rpc == True:
        if (cf.run_studio == False and cf.main_config.get("EFlagEnableDiscordRPC") == True) or (cf.run_studio == True and cf.main_config.get("EFlagEnableDiscordRPCStudio") == True):
            cf.discord_rpc = Presence("1367683523338698863" if cf.run_studio == True else "1297668920349823026")
            cf.discord_rpc.set_debug_mode(cf.main_config.get("EFlagEnableDebugMode") == True)
            cf.discord_rpc.connect()
            if cf.main_config.get("EFlagEnableDefaultDiscordRPC") != False:
                if not thumbnail_url: thumbnail_url = getRobloxThumbnailURL()
                start_time = int(datetime.datetime.now(tz=datetime.UTC).timestamp())
                if cf.main_config.get("EFlagSetDiscordRPCStart") and (isinstance(cf.main_config.get("EFlagSetDiscordRPCStart"), float) or isinstance(cf.main_config.get("EFlagSetDiscordRPCStart"), int)): start_time = cf.main_config.get("EFlagSetDiscordRPCStart")
                cf.discord_rpc.update(
                    details=f"Idling Roblox{' Studio' if cf.run_studio == True else ''}",
                    start=start_time,
                    large_image=thumbnail_url, 
                    large_url="https://www.roblox.com/",
                    large_text=f"Roblox{' Studio' if cf.run_studio == True else ''}", 
                    small_image=f"{cf.storage_host}/Images/AppIcon{'RunStudio' if cf.run_studio == True else 'PlayRoblox'}Discord.png", 
                    small_url=cf.main_host,
                    small_text=obName0(), 
                    buttons=[
                        {
                            "label": ts("Go to Roblox! 🌐"), 
                            "url": f"https://www.roblox.com/"
                        }
                    ]
                )
                cf.discord_rpc.default_presence = cf.discord_rpc.current_presence
def generateEmbedField(name, value, inline=True): return {"name": name, "value": str(value), "inline": inline}
def generateDiscordPayload(title, color, fields, thumbnail_url): return {"content": f"<@{cf.main_config.get('EFlagDiscordWebhookUserId')}>", "embeds": [{"title": title, "color": color, "fields": fields, "author": { "name": obName0(), "icon_url": cf.main_config.get("EFlagCustomBootstrapInternetURL", f"{cf.storage_host}/Images/DiscordIcon.png") }, "thumbnail": { "url": thumbnail_url }, "footer": { "text": (ts(f"Made by @EfazDev | PID: {cf.rcf.connected_roblox_instance.pid}") if cf.main_config.get("EFlagDiscordWebhookShowPidInFooter") == True and cf.rcf.connected_roblox_instance and cf.rcf.connected_roblox_instance.pid else ts("Made by @EfazDev")) + (" | Custom Theme" if obName0() != "OrangeBlox" or obName1() != "🍊" else ""), "icon_url": "https://cdn.efaz.dev/cdn/png/logo.png" }, "timestamp": datetime.datetime.now(tz=datetime.UTC).strftime('%Y-%m-%dT%H:%M:%S.000Z')}], "attachments": []}
def getRobloxThumbnailURL(studio: bool=None):
    if studio == None: studio = cf.run_studio
    thumbnail_url = f"{cf.storage_host}/Images/RobloxStudioLogo.png" if studio == True else f"{cf.storage_host}/Images/RobloxLogo.png"
    selected_brand = cf.main_config.get(f"EFlagSelectedBrandLogo{'2' if studio == True else ''}", '')
    if selected_brand in cf.special_logo_mods["studio" if studio == True else "reg"]:
        thumbnail_url = f"{cf.main_host}/Mods/Roblox{'Studio' if studio == True else ''}Brand/{selected_brand}/{'AppIcon' if studio == True else 'RobloxTilt'}.png"
    return thumbnail_url
def sendDiscordWebhook(webhook_json, name):
    def sen():
        waitForInternet()
        req = cf.requests.post(cf.main_config.get("EFlagDiscordWebhookURL"), data=webhook_json)
        if req.ok: printDebugMessage(f"Successfully sent webhook! Event: {name}")
        else: printErrorMessage(f"There was an issue sending your webhook message. Status Code: {req.status_code}")
    if cf.pip_class.getIfConnectedToInternet() == True: sen()
    else: cf.pip_class.startThread(func=sen, daemon=True)
