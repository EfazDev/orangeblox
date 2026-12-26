# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0n
# 

import re
import os
import time
import datetime
import subprocess
from urllib.parse import urlparse, quote

import Modules.config as cf
from Modules.printing import *
from Modules.utils import *
from Modules.roblox.integrations import (
    startDiscordRPC, 
    getRobloxThumbnailURL, 
    generateEmbedField, 
    generateDiscordPayload, 
    sendDiscordWebhook
)

LOCATION_CLEANUP_REGEX = re.compile(r'\s*\([^)]*\)')
ASSET_ID_REGEX = re.compile(r'(?:rbxassetid://|id=|^)(\d+)$')
SERVER_TYPES = {0: ts("Public"), 1: ts("Private"), 2: ts("Reserved"), 3: ts("Party")}
SERVER_TYPES_FULL = {0: ts("Server"), 1: ts("Private Server"), 2: ts("Reserved Server"), 3: ts("Party")}

# Helper Functions
def fetchServerLocation(ip_address: str):
    try:
        server_info_res = cf.requests.get(f"https://free.freeipapi.com/api/json/{ip_address}")
        if not server_info_res.ok: return "Unknown Location"
        data = server_info_res.json
        city = LOCATION_CLEANUP_REGEX.sub("", data.get("cityName") if data.get("cityName") else "")
        region = LOCATION_CLEANUP_REGEX.sub("", data.get("regionName") if data.get("regionName") else "")
        country = data.get("countryCode") if data.get("countryCode") else ""
        parts = [p for p in (city, region, country) if p]
        return ", ".join(parts) if parts else "Unknown Location"
    except Exception as e:
        printDebugMessage(f"Failed to get server information: {e}")
        return "Unknown Location"
def applyRoValraServerUptime():
    try:
        if cf.rcf.current_place_info.get("jobId") and cf.rcf.current_place_info.get("placeId"):
            jobId = cf.rcf.current_place_info.get("jobId")
            placeId = cf.rcf.current_place_info.get("placeId")
            uptime_res = cf.rbxm.getServerInformation(placeId, jobId, debug=(cf.main_config.get("EFlagEnableDebugMode") == True))
            if uptime_res and uptime_res.get("success"):
                server_info = uptime_res.get("server")
                if server_info.get("first_seen") != None:
                    first_seen_str = server_info.get("first_seen")
                    first_seen = datetime.datetime.fromisoformat(first_seen_str.replace("Z", "+00:00"))
                    current_time = datetime.datetime.now(datetime.timezone.utc)
                    uptime = current_time - first_seen
                    uptime = max(uptime, datetime.timedelta(seconds=0))
                    days = uptime.days
                    hours, remainder = divmod(uptime.seconds, 3600)
                    minutes, seconds = divmod(remainder, 60)
                    time_parts = []
                    if days > 0: time_parts.append(f"{days} day{'s' if days != 1 else ''}")
                    if hours > 0: time_parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
                    if minutes > 0: time_parts.append(f"{minutes} minute{'s' if minutes != 1 else ''}")
                    if seconds > 0 or not time_parts: time_parts.append(f"{seconds} second{'s' if seconds != 1 else ''}")
                    uptime_str = ", ".join(time_parts)
                    printDebugMessage(f"Roblox Server Uptime: {uptime_str}")
                    if cf.rcf.current_place_info: cf.rcf.current_place_info["server_uptime"] = uptime_str
                else: printDebugMessage("Failed to get server uptime: Uptime information not found in response.")
            else: printDebugMessage("Failed to get server uptime: Request Rejected.")
        else: printDebugMessage(f"Failed to get server uptime: Job/Place ID not found")
    except Exception as e: printDebugMessage(f"Failed to get server uptime: An error occurred while fetching the information. Error: {e}")
def fetchRobloxPlaceData(place_identifier: str, is_studio: bool=False):
    use_efazdev_api = cf.main_config.get("EFlagUseEfazDevAPI")
    loop_opts = {"loop_429": cf.main_config.get("EFlagEnableLoop429Requests")}
    default_icon = f"{cf.storage_host}/Images/AppIconRunStudio.png" if is_studio else getRobloxThumbnailURL()
    def _fetch(efaz_url, rbx_url):
        url = efaz_url if use_efazdev_api else rbx_url
        res = cf.requests.get(url, cookies=None if use_efazdev_api else createCookieHeader(), **loop_opts)
        if res and res.ok and res.json: return res.json.get("response") if use_efazdev_api else res.json
        return None
    if not safeConvertNumber(place_identifier):
        if is_studio:
            return -100, {
                "name": os.path.basename(str(place_identifier or "Local Place")), "id": None, "universeId": -100, "description": "",
                "creator": {"id": 0, "name": "Local File", "type": "User", "isRNVAccount": True, "hasVerifiedBadge": False}
            }, default_icon
        return None, None, None
    uni_res = _fetch(f"https://api.efaz.dev/api/roblox/universeId/{place_identifier}", f"https://apis.roblox.com/universes/v1/places/{place_identifier}/universe")
    if uni_res and uni_res.get("universeId") is not None: universe_id = uni_res.get("universeId")
    else: return None, None, None
    if universe_id == -100:
        return universe_id, {
            "name": os.path.basename(str(place_identifier)), "id": None, "universeId": -100, "description": "",
            "creator": {"id": 0, "name": "Local File", "type": "User", "isRNVAccount": True, "hasVerifiedBadge": False}
        }, default_icon
    thumb_res = _fetch(f"https://api.efaz.dev/api/roblox/game-thumbnail/{universe_id}", f"https://thumbnails.roblox.com/v1/games/icons?universeIds={universe_id}&returnPolicy=PlaceHolder&size=512x512&format=Png&isCircular=false")
    place_res = _fetch(f"https://api.efaz.dev/api/roblox/places-in-universe/{universe_id}", f"https://develop.roblox.com/v1/universes/{universe_id}/places?isUniverseCreation=false&limit=50&sortOrder=Asc")
    uni_info_res = _fetch(f"https://api.efaz.dev/api/roblox/game-info/{universe_id}", f"https://games.roblox.com/v1/games?universeIds={universe_id}")
    thumbnail_url = (thumb_res["data"][0].get("imageUrl") if thumb_res and thumb_res.get("data") else None) or default_icon
    place_info = {}
    if uni_info_res and uni_info_res.get("data"):
        uni_data = dict(uni_info_res["data"][0])
        uni_data["rootPlaceName"] = uni_data.get("name")
        if place_res and place_res.get("data"):
            place_info = next((dict(p) for p in place_res["data"] if str(p.get("id")) == str(place_identifier)), {})
        if place_info:
            for k, v in uni_data.items():
                if k not in ("id", "name", "description", "universeId"): place_info.setdefault(k, v)
        else:
            place_info = uni_data
            place_info["id"] = int(place_identifier)
            place_info["universeId"] = universe_id
    return universe_id, place_info, thumbnail_url
def sendGameWebhook(title, color, event_type, place_info_dict=None, extra_fields=None, is_studio: bool=False):
    if not cf.main_config.get("EFlagUseDiscordWebhook") or not cf.main_config.get("EFlagDiscordWebhookURL"): return
    p_dict = place_info_dict or cf.rcf.current_place_info or {}
    start_time = p_dict.get("start_time", 0)
    server_location = p_dict.get("server_location", ts("Unknown Location"))
    p_data = p_dict.get("place_info") or {"name": "???"}
    thumbnail_url = p_dict.get("thumbnail_url") or cf.main_config.get("EFlagCustomBootstrapInternetURL", f"{cf.storage_host}/Images/DiscordIcon.png")
    user_text = ts("Unknown User")
    if cf.rcf.connected_user_info: user_text = f'[@{cf.rcf.connected_user_info["name"]} [{cf.rcf.connected_user_info["id"]}]](https://www.roblox.com/users/{cf.rcf.connected_user_info["id"]}/profile)'
    if is_studio:
        if p_dict.get("universeId") == -100:
            buttons = [
                generateEmbedField(ts("Is Local File"), "True"),
                generateEmbedField(ts("Local File Path"), f"{p_dict.get('place_identifier')}")
            ]
        else:
            buttons = [
                generateEmbedField(ts("Is Local File"), "False"),
                generateEmbedField(ts("Game"), f"[{p_data.get('name', '???')}](https://www.roblox.com/games/{p_dict.get('placeId')})"),
                generateEmbedField(ts("Edit Link"), f"[{ts('Edit Now!')}](https://rbx.efaz.dev/studio?info=1+task:EditPlace+placeId:{p_dict.get('placeId')}+universeId:{p_dict.get('universeId')})")
            ]
    else:
        buttons = [
            generateEmbedField(ts("Game"), f"[{p_data.get('name', '???')}](https://www.roblox.com/games/{p_dict.get('placeId')})")
        ]
    fields = buttons + [
        generateEmbedField(ts("Started"), f"<t:{int(start_time)}:R>"),
        generateEmbedField(ts("User Connected"), user_text),
        generateEmbedField(ts("Server Location"), f"{server_location}")
    ]
    if extra_fields: fields.extend(extra_fields)
    payload = generateDiscordPayload(title, color, fields, thumbnail_url)
    try: sendDiscordWebhook(payload, event_type)
    except Exception: printDebugMessage(f"Webhook issue: \n{trace()}")
def handleDiscordRPC(place_dict, is_studio: bool=False):
    try:
        if not place_dict: return
        if not cf.discord_rpc: startDiscordRPC(getRobloxThumbnailURL())
        if not cf.discord_rpc: return
        loop_key = cf.discord_rpc.generate_loop_key()
        err_count = 0
        show_pfp = cf.main_config.get("EFlagShowUserProfilePictureInsteadOfLogo")
        show_username_small = cf.main_config.get("EFlagShowUsernameInSmallImage")
        show_game_status = cf.main_config.get("EFlagShowStudioGameNameInStatusBar" if is_studio else "EFlagShowGameNameInStatusBar")
        user_info = cf.rcf.connected_user_info or {}
        place_info = place_dict.get('place_info') or {}
        creator = place_info.get('creator') or {}
        playing_game_name = place_info.get('name', 'Unknown')
        if place_info.get("rootPlaceId") and place_info.get("id") and place_info.get("rootPlaceId") != place_info.get("id"): playing_game_name = f"{playing_game_name} ({place_info.get('rootPlaceName', '')})"
        if creator.get('name') == "Local File" and creator.get('id') == 0: creator_name = ts("Opened as Local File!")
        else:
            creator_name = ts(f"Made by {'@' if creator.get('type') == 'User' else ''}{creator.get('name', '')}").replace("✅", "")
            creator_name += " ✅!" if creator.get("hasVerifiedBadge") else "!"
        base_buttons = []
        if show_username_small and user_info.get("display"): base_buttons.append({"label": ts("Open User Page 🌐"), "url": f"https://www.roblox.com/users/{user_info.get('id')}/profile"})
        if creator.get("id", 0) != 0: base_buttons.append({"label": ts("Open Game Page 🕹️"), "url": f"https://www.roblox.com/games/{place_dict.get('placeId')}"})
        static_state_url = f"https://www.roblox.com/{'users' if creator.get('type') == 'User' else 'groups'}/{creator['id']}" if creator.get("id", 0) != 0 else None
        default_details = ts(f"Editing {playing_game_name}") if is_studio else ts(f"Playing {playing_game_name}")
        default_small_image = (
            user_info.get("thumbnail") if (show_pfp and user_info.get("thumbnail"))
            else (f"{cf.storage_host}/Images/AppIconRunStudioDiscord.png" if is_studio else getRobloxThumbnailURL())
        )
        if show_username_small and user_info.get("display"): default_small_text = ts(f"{'Opened Studio' if is_studio else 'Playing'} as {user_info['display']} (@{user_info.get('name')})!")
        else: default_small_text = obName0()
        default_app_name = "Roblox Studio 🔨" if is_studio else "Roblox"
        while True:
            if not cf.rcf.connected_to_game or not cf.discord_rpc or not cf.discord_rpc.connected or cf.discord_rpc.current_loop_id != loop_key: break
            r_info = cf.discord_rpc_info or {}
            stop_val = r_info.get("stop")
            formatted_info = {
                "details": r_info.get("details") or default_details,
                "state": r_info.get("state") or creator_name,
                "start": r_info.get("start") or place_dict.get("start_time"),
                "stop": stop_val if isinstance(stop_val, (int, float)) and stop_val > 1000 else None,
                "large_image": r_info.get("large_image") or place_dict.get("thumbnail_url"),
                "large_text": r_info.get("large_text") or playing_game_name,
                "large_image_url": f"https://www.roblox.com/games/{place_dict.get('placeId')}" if creator.get("id", 0) != 0 else "https://www.roblox.com",
                "small_image": r_info.get("small_image") or default_small_image,
                "small_image_url": f"{cf.main_host}/",
                "small_text": r_info.get("small_text") or default_small_text,
                "state_url": static_state_url if (r_info.get("state") or creator_name) == creator_name else None,
                "launch_data": r_info.get("launch_data", "")
            }
            cur_time = int(datetime.datetime.now(tz=datetime.UTC).timestamp())
            if formatted_info["stop"] and formatted_info["stop"] < cur_time: formatted_info["stop"], formatted_info["start"] = None, None
            if formatted_info["start"] and formatted_info["start"] > cur_time: formatted_info["start"], formatted_info["stop"] = None, None
            current_buttons = list(base_buttons)
            if not is_studio and cf.main_config.get("EFlagEnableDiscordRPCJoining") and place_dict.get("placeId"):
                join_url = f"https://rbx.efaz.dev/join?placeId={place_dict['placeId']}"
                if place_dict.get("jobId"): join_url += f"&gameInstanceId={place_dict['jobId']}"
                if cf.rcf.set_server_type in (1, 2, 3) and cf.main_config.get("EFlagAllowPrivateServerJoining") and cf.rcf.set_current_private_server_key: join_url += f"&accessCode={cf.rcf.set_current_private_server_key}"
                if formatted_info["launch_data"]: join_url += f"&launchData={quote(str(formatted_info['launch_data']))}"
                join_btn = {"label": ts("Join Server! 🚀"), "url": join_url}
                if len(current_buttons) >= 2: current_buttons[-1] = join_btn
                else: current_buttons.append(join_btn)
            try:
                req = cf.discord_rpc.update(
                    loop_key=loop_key, 
                    details=formatted_info["details"], 
                    state=formatted_info["state"], 
                    start=formatted_info["start"], 
                    end=formatted_info["stop"], 
                    large_image=formatted_info["large_image"], 
                    large_url=formatted_info["large_image_url"],
                    large_text=formatted_info["large_text"], 
                    state_url=formatted_info["state_url"],
                    instance=bool(formatted_info["start"] and formatted_info["stop"]), 
                    small_image=formatted_info["small_image"], 
                    small_url=formatted_info["small_image_url"],
                    small_text=formatted_info["small_text"], 
                    name=playing_game_name if show_game_status else default_app_name,
                    buttons=current_buttons[:2]
                )
                if req and req.get("code") == 2: break
            except Exception:
                if err_count > 9: break
                err_count += 1
            time.sleep(0.1)
    except Exception: printDebugMessage(f"RPC Error: \n{trace()}")
def updateRobloxWindowTitle(is_studio: bool, place_info: dict):
    try:
        if cf.main_os != "Windows" or not cf.rcf.connected_roblox_instance: return
        prefix = "Roblox Studio - Opened" if is_studio else "Roblox - Playing"
        windows_opened = cf.rcf.connected_roblox_instance.getWindowsOpened()
        for win in windows_opened:
            if cf.main_config.get("EFlagShowRunningAccountNameInTitle") and cf.rcf.connected_user_info:
                name = cf.rcf.connected_user_info.get('name', 'Unknown')
                uid = cf.rcf.connected_user_info.get('id', 'Unknown')
                if cf.main_config.get("EFlagShowDisplayNameInTitle"):
                    display = cf.rcf.connected_user_info.get('display', 'Unknown')
                    win.setWindowTitle(ts(f"{prefix} @{name} [ID: {uid}] as {display}!"))
                else: win.setWindowTitle(ts(f"{prefix} @{name} [ID: {uid}]!"))
            elif cf.main_config.get("EFlagShowRunningGameInTitle"):
                game_name = place_info.get('name', 'Unknown') if place_info else 'Unknown'
                win.setWindowTitle(ts(f"{prefix} {game_name}"))
    except Exception: printDebugMessage(f"Window Title Error: \n{trace()}")
def fetchUserThumbnail(user_id):
    res = cf.requests.get(
        f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user_id}&size=100x100&format=Png&isCircular=false",
        loop_429=cf.main_config.get("EFlagEnableLoop429Requests"),
        cookies=createCookieHeader()
    )
    if res.ok and res.json and res.json.get("data"): return res.json["data"][0].get("imageUrl")
    return None
def getImageUrlFromAsset(asset_id):
    res = cf.requests.get(
        f"https://thumbnails.roblox.com/v1/assets?assetIds={asset_id}&returnPolicy=PlaceHolder&size=420x420&format=Png&isCircular=false",
        loop_429=cf.main_config.get("EFlagEnableLoop429Requests"),
        cookies=createCookieHeader()
    )
    if res.ok and res.json and res.json.get("data"): return res.json["data"][0].get("imageUrl")
    return None
def handleGameJoin(info, is_studio: bool):
    cf.rcf.connected_to_game = True
    cf.rcf.is_connection_lost = False
    ip = info.get("ip")
    generated_location = fetchServerLocation(ip) if ip else "Unknown Location"
    if ip:
        printDebugMessage(f"Roblox IP Address Detected! IP: {ip}")
        if not is_studio and cf.main_config.get("EFlagEnableRoValraServerUptime") and cf.rcf.current_place_info: applyRoValraServerUptime()
        if cf.main_config.get("EFlagNotifyServerLocation"):
            uptime_text = ts(f"\nThe server has been up for: {cf.rcf.current_place_info.get('server_uptime')}.") if (not is_studio and cf.rcf.current_place_info and cf.rcf.current_place_info.get("server_uptime")) else ""
            server_type = "Studio Server" if is_studio else SERVER_TYPES_FULL.get(cf.rcf.set_server_type, ts("Server"))
            printSuccessMessage(f"Roblox is currently connecting to a {server_type.lower()} in: {generated_location} [{ip}]!")
            displayNotification(ts(f"Joining {server_type}"), ts(f"You have connected to a {server_type.lower()} from {generated_location}!") + uptime_text)
            printDebugMessage("Sent Notification to Bootstrap for Notification Center shipping!")
    logged_in_user = cf.rbxm.getRobloxAppSettings().get("loggedInUser", {})
    if logged_in_user.get("name") and logged_in_user.get("id"): cf.rcf.connected_user_info = {"name": logged_in_user.get("name"), "id": logged_in_user.get("id"), "display": logged_in_user.get("displayName")}
    if not cf.rcf.current_place_info: return
    cf.rcf.current_place_info["server_location"] = generated_location
    place_id = safeConvertNumber(cf.rcf.current_place_info.get('placeId' if not is_studio else 'place_identifier'))
    if place_id:
        cf.rcf.current_place_info["placeId"] = int(place_id)
        uni_id, p_info, thumb_url = fetchRobloxPlaceData(place_id, is_studio=is_studio)
        if uni_id is not None: cf.rcf.current_place_info.update({"universeId": uni_id, "place_info": p_info, "thumbnail_url": thumb_url})
        else: cf.rcf.current_place_info = None
    else:
        if is_studio:
            cf.rcf.current_place_info.update({"placeId": None, "universeId": -100})
            _, p_info, thumb_url = fetchRobloxPlaceData(cf.rcf.current_place_info.get('place_identifier'), is_studio=True)
            cf.rcf.current_place_info.update({"place_info": p_info, "thumbnail_url": thumb_url})
        else: cf.rcf.current_place_info = None
    if not cf.rcf.current_place_info: return
    updateRobloxWindowTitle(is_studio, cf.rcf.current_place_info.get("place_info"))
    cf.rcf.current_place_info["start_time"] = cf.main_config.get("EFlagSetDiscordRPCStart") or int(datetime.datetime.now(tz=datetime.UTC).timestamp())
    rpc_flag = "EFlagEnableDiscordRPCStudio" if is_studio else "EFlagEnableDiscordRPC"
    if cf.main_config.get(rpc_flag):
        if cf.rcf.connected_user_info and cf.main_config.get("EFlagShowUserProfilePictureInsteadOfLogo"): cf.rcf.connected_user_info["thumbnail"] = fetchUserThumbnail(cf.rcf.connected_user_info.get('id'))
        place_snapshot = dict(cf.rcf.current_place_info)
        cf.pip_class.startThread(func=lambda: handleDiscordRPC(place_snapshot, is_studio=is_studio), daemon=True)
    if cf.main_config.get("EFlagDiscordWebhookConnect"):
        if is_studio: sendGameWebhook(ts("Joined Studio Server!"), 65280, "onGameJoined", is_studio=True)
        else:
            server_type_title = SERVER_TYPES.get(cf.rcf.set_server_type, ts("Public"))
            title = ts(f"Joined {server_type_title} Server!")
            color = 5570815 if cf.rcf.set_server_type == 3 else 65280
            launch_data = f'&gameInstanceId={cf.rcf.current_place_info.get("jobId", "")}'
            if cf.rcf.set_server_type in [1, 2, 3] and cf.main_config.get("EFlagAllowPrivateServerJoining") and cf.rcf.set_current_private_server_key: launch_data += f'&accessCode={cf.rcf.set_current_private_server_key}'
            extra_fields = [generateEmbedField(ts("Join Link"), f"[{ts('Join Now!')}](https://rbx.efaz.dev/join?placeId={cf.rcf.current_place_info.get('placeId')}{launch_data})")]
            if cf.rcf.current_place_info.get("server_uptime"): extra_fields.append(generateEmbedField(ts("Server Uptime"), cf.rcf.current_place_info["server_uptime"]))
            sendGameWebhook(title, color, "onGameJoined", extra_fields=extra_fields, is_studio=False)
def findAndSetCookies(shortcuts: typing.Dict, sid: str):
    if not isinstance(shortcuts, dict) or not sid: return
    for v in shortcuts.values():
        if not isinstance(v.get("cookie_paths"), dict) or v.get("cookie_id") != sid: continue
        for d, k in v.get("cookie_paths").items():
            is_mac = cf.main_os == "Darwin" and d.startswith(os.path.join(cf.pip_class.getLocalAppData(), "HTTPStorages", "com.roblox.")) and k.startswith(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "RBXCookies"))
            is_win = cf.main_os == "Windows" and d == os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "LocalStorage", "RobloxCookies.dat") and k.startswith(os.path.join(cf.pip_class.getLocalAppData(), "Roblox", "RBXCookies"))
            if is_mac or is_win: cf.custom_cookies[d] = k

# Events
def onGameJoinedStudio(info): return handleGameJoin(info, is_studio=True)
def onOpeningGameStudio(info):
    if not cf.rcf.current_place_info: cf.rcf.current_place_info = info
    elif info.get("placeId") and info.get("jobId"): 
        for i, v in info.items(): cf.rcf.current_place_info[i] = v
def onGameLoadedStudio(info):
    if cf.rcf.connected_to_game == False: onGameJoinedStudio({})
def onLostConnectionStudio(info):
    cf.rcf.is_connection_lost = True
    if not (cf.main_config.get("EFlagForceReconnectOnStudioLost") == True and cf.rcf.connected_roblox_instance.loading_existing_logs == False): return
    placeId = cf.rcf.current_place_info and cf.rcf.current_place_info.get('place_identifier')
    universeId = cf.rcf.current_place_info and cf.rcf.current_place_info.get('universeId')
    if not (placeId and universeId): return
    cf.rcf.connected_roblox_instance.endInstance()
    url = f"roblox-studio:1+task:EditPlace+placeId:{placeId}+universeId:{universeId}"
    if cf.main_os == "Darwin": subprocess.run([cf.pip_class.getPathFile("/usr/bin/open"), url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=cf.cur_path)
    else: subprocess.run(f"start {url}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=cf.cur_path)
def onClosingGameStudio(info):
    synced_place_info = dict(cf.rcf.current_place_info) if cf.rcf.current_place_info else None
    cf.rcf.connected_to_game = False
    cf.rcf.current_place_info = None
    printErrorMessage("User has disconnected from the server!")
    try:
        if cf.main_os == "Windows" and cf.rcf.connected_roblox_instance and cf.main_config.get("EFlagShowRunningGameInTitle") == True:
            windows_opened = cf.rcf.connected_roblox_instance.getWindowsOpened()
            for i in windows_opened: i.setWindowTitle(ts(f"Roblox Studio"))
    except Exception: printDebugMessage(f"Something went wrong setting the Window Title: \n{trace()}")
    if cf.main_config.get("EFlagUseDiscordWebhook") == True and cf.main_config.get("EFlagDiscordWebhookDisconnect") == True:
        is_lost = (cf.rcf.is_connection_lost == True)
        title = ts("Lost Connection from Studio Server!") if is_lost else ts("Disconnected from Studio Server!")
        color = 16776960 if is_lost else 16711680
        sendGameWebhook(title, color, "onGameDisconnected", place_info_dict=synced_place_info)
    if cf.main_config.get("EFlagEnableDiscordRPCStudio") == True:
        try: 
            if cf.discord_rpc: cf.discord_rpc.clear()
        except Exception: printDebugMessage(f"There was an error clearing Discord RPC: \n{trace()}")
        cf.discord_rpc_info = None
    if cf.main_config.get("EFlagEndStudioPlaceWhenDisconnected") == True and cf.rcf.connected_roblox_instance and cf.rbxm.getIfRobloxIsOpen(studio=cf.run_studio, pid=cf.rcf.connected_roblox_instance.pid): cf.rcf.connected_roblox_instance.endInstance()
def onRobloxPublishingStudio(info):
    printSuccessMessage("Roblox Game has been successfully published to Roblox!")
    if cf.main_config.get("EFlagDiscordWebhookGamePublished"): sendGameWebhook(ts("Roblox Game Published!"), 16748547, "onRobloxPublishing")
def onRobloxSavingStudio(info):
    printSuccessMessage("Roblox Game has been successfully saved to Roblox!")
    if cf.main_config.get("EFlagDiscordWebhookGameSaved"): sendGameWebhook(ts("Roblox Game Saved!"), 16745942, "onRobloxSaving")
def onPlayTestStartStudio(info):
    if not cf.rcf.current_place_info: cf.rcf.current_place_info = info
    elif info.get("placeId") and info.get("jobId"): 
        for i, v in info.items(): cf.rcf.current_place_info[i] = v
def onNewRobloxStudio(info):
    if cf.main_os == "Darwin": subprocess.run([cf.pip_class.getPathFile("/usr/bin/open"), "orangeblox://reconnect-studio"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=cf.cur_path)
    else: subprocess.run("start orangeblox://reconnect-studio", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=cf.cur_path)
def onStudioInstallerLaunchedStudio(info): cf.rcf.connected_roblox_instance.endInstance()
def onPlayTestDisconnectedStudio(info): pass
def onTeamCreateConnectStudio(info): pass
def onTeamCreateDisconnectStudio(info): pass

def onGameJoined(info): return handleGameJoin(info, is_studio=False)
def onGameDisconnected(info):
    it_is_teleport = cf.rcf.is_teleport
    synced_place = dict(cf.rcf.current_place_info) if cf.rcf.current_place_info else None
    cf.rcf.connected_to_game = False
    cf.rcf.current_place_info = None
    cf.rcf.is_teleport = False
    if cf.rcf.skip_disconnect_notification: 
        cf.rcf.skip_disconnect_notification = False
        return
    printYellowMessage("User has been teleported!") if it_is_teleport else printErrorMessage("User has disconnected from the server!")
    try:
        if cf.main_os == "Windows" and cf.rcf.connected_roblox_instance and cf.main_config.get("EFlagShowRunningGameInTitle"):
            for i in cf.rcf.connected_roblox_instance.getWindowsOpened(): i.setWindowTitle(ts("Roblox"))
    except Exception: pass
    if cf.main_config.get("EFlagDiscordWebhookDisconnect"):
        server_type = SERVER_TYPES.get(cf.rcf.set_server_type, ts("Public Server"))
        title = f"{ts('Teleported to' if it_is_teleport else 'Disconnected from')} {server_type}!"
        color = 16776960 if it_is_teleport else 16711680
        extra = [generateEmbedField(ts("Closing Reason"), f"{info.get('message')} (Code: {info.get('code')})")]
        sendGameWebhook(title, color, "onGameDisconnected", place_info_dict=synced_place, extra_fields=extra)
    if cf.main_config.get("EFlagEnableDiscordRPC"):
        try: 
            if cf.discord_rpc: cf.discord_rpc.clear()
        except Exception: pass
        cf.discord_rpc_info = None
def onGameStart(info):
    if cf.rcf.current_place_info: onGameDisconnected({"code": "285", "message": "Client/User issued disconnect."}); cf.rcf.skip_disconnect_notification = True
    if info.get("placeId") and info.get("jobId"): cf.rcf.current_place_info = info
def onTeleport(consoleLine): cf.rcf.is_teleport = True
def onRobloxAppLoginFailed(consoleLine): cf.rcf.is_app_login_fail = True
def onCustomServer(id: int, data):
    cf.rcf.set_server_type = id
    if data and data.get("data"): cf.rcf.set_current_private_server_key = data["data"].get("accessCode")
    else: cf.rcf.set_current_private_server_key = None
def onPrivateServer(data): onCustomServer(1, data)
def onReservedServer(data): onCustomServer(2, data)
def onPartyServer(data): onCustomServer(3, data)
def onMainServer(consoleLine):
    cf.rcf.set_server_type = 0
    cf.rcf.set_current_private_server_key = None
def onLoadedFFlags(data): printSuccessMessage("Roblox client has successfully loaded FFlags from local file!")
def onRobloxVoiceChatMute(data): printDebugMessage("Voice Chat microphone has been muted!")
def onRobloxVoiceChatUnmute(data): printDebugMessage("Voice Chat microphone has been unmuted!")
def onRobloxAppStart(consoleLine):
    thumbnail_url = getRobloxThumbnailURL()
    startDiscordRPC(thumbnail_url)
    if cf.main_config.get("EFlagUseDiscordWebhook") and cf.main_config.get("EFlagDiscordWebhookRobloxAppStart") and cf.main_config.get("EFlagDiscordWebhookURL"):
        embed_fields = [
            generateEmbedField(ts("Connected PID"), cf.rcf.connected_roblox_instance.pid),
            generateEmbedField(ts("Log Location"), cf.rcf.connected_roblox_instance.log_file)
        ]
        title, color = (ts("Roblox Studio Started!"), 65535) if cf.run_studio else (ts("Roblox Started!"), 6225823)
        try: sendDiscordWebhook(generateDiscordPayload(title, color, embed_fields, thumbnail_url), "onRobloxStart")
        except Exception: printDebugMessage(f"There was an issue sending your webhook message. Exception: \n{trace()}")
def onRobloxCrash(consoleLine):
    cf.rcf.connected_to_game, cf.rcf.updated_count = False, 999
    try: 
        if cf.discord_rpc: cf.discord_rpc.close()
    except Exception: printDebugMessage(f"There was an error closing Discord RPC: \n{trace()}")
    cf.discord_rpc, cf.discord_rpc_info = None, None
    printErrorMessage(f"There was an error inside the {'RobloxStudio' if cf.run_studio else 'RobloxPlayer'} that has caused it to crash! Sorry!")
    printDebugMessage(f"Crashed Data: {consoleLine}")
    if cf.main_config.get("EFlagUseDiscordWebhook") and cf.main_config.get("EFlagDiscordWebhookRobloxCrash") and cf.main_config.get("EFlagDiscordWebhookURL"):
        title = ts("Uh oh! Roblox Studio Crashed!") if cf.run_studio else ts("Uh oh! Roblox Crashed!")
        payload = generateDiscordPayload(title, 0, [generateEmbedField(ts("Console Log"), consoleLine)], getRobloxThumbnailURL())
        try: sendDiscordWebhook(payload, "onRobloxCrash")
        except Exception: printDebugMessage(f"There was an issue sending your webhook message. Exception: \n{trace()}")
def onRobloxExit(consoleLine):
    if cf.rcf:
        cf.rcf.generated_api_instances.clear()
        cf.rcf.orangeapi_modules.clear()
        cf.rcf.mod_script_locks.clear()
    if cf.rcf.is_app_login_fail: printDebugMessage(f"Roblox{' Studio' if cf.run_studio else ''} failed to launch login!")
    else: printDebugMessage(f"User has closed the Roblox{' Studio' if cf.run_studio else ''} window!")
    if cf.rcf.connected_roblox_instance and cf.rcf.connected_roblox_instance.created_mutex: printYellowMessage("This process is handling multi-instance for all open Roblox windows. If you close this window, all Roblox windows may close.")
    else: printErrorMessage(f"Roblox{' Studio' if cf.run_studio else ''} window was closed! Closing Bootstrap App..")
    if (not cf.run_studio and cf.main_config.get("EFlagEnableDiscordRPC")) or (cf.run_studio and cf.main_config.get("EFlagEnableDiscordRPCStudio")):
        try: 
            if cf.discord_rpc: cf.discord_rpc.close()
        except Exception: printDebugMessage(f"There was an error closing Discord RPC: \n{trace()}")
        cf.discord_rpc, cf.discord_rpc_info = None, None
    if not cf.run_studio and not cf.preserve_roblox and cf.main_config.get("EFlagEnableMultiAutoReconnect") and cf.rcf.current_place_info and cf.rcf.current_place_info.get("placeId"):
        printYellowMessage("Reconnecting Roblox..")
        uid = cf.rcf.connected_user_info.get("id") if cf.rcf.connected_user_info else None
        findAndSetCookies(cf.main_config.get("EFlagRobloxLinkShortcuts"), uid)
        launch_data = f'&accessCode={cf.rcf.set_current_private_server_key}' if cf.rcf.set_server_type in (1, 2, 3) and cf.rcf.set_current_private_server_key else ""
        cf.given_args = ["Main.py", f"roblox://experiences/start?placeId={cf.rcf.current_place_info.get('placeId')}&universeId={cf.rcf.current_place_info.get('universeId')}&gameInstanceId={cf.rcf.current_place_info.get('jobId', '')}{launch_data}"]
        return cf.restartRoblox()
    cf.rcf.current_place_info = None
    if cf.main_config.get("EFlagUseDiscordWebhook") and cf.main_config.get("EFlagDiscordWebhookRobloxAppClose") and cf.rcf.connected_roblox_instance and cf.rcf.connected_roblox_instance.log_file and cf.main_config.get("EFlagDiscordWebhookURL"):
        title = ts("Roblox Studio Closed!") if cf.run_studio else ts("Roblox Closed!")
        color = 12076614 if cf.run_studio else 16735838
        if cf.rcf.is_app_login_fail: title, color = ts("Roblox Failed Login!"), 13172807
        embed_fields = [
            generateEmbedField(ts("Disconnected PID"), cf.rcf.connected_roblox_instance.pid),
            generateEmbedField(ts("Log Location"), cf.rcf.connected_roblox_instance.log_file)
        ]
        generated_body = generateDiscordPayload(title, color, embed_fields, getRobloxThumbnailURL())
        try: sendDiscordWebhook(generated_body, "onRobloxExit")
        except Exception: printDebugMessage(f"There was an issue sending your webhook message. Exception: \n{trace()}")
def onBloxstrapMessage(info, disableWebhook=False):
    allow_studio = cf.run_studio and cf.main_config.get("EFlagAllowBloxstrapStudioSDK")
    allow_player = not cf.run_studio and cf.main_config.get("EFlagAllowBloxstrapSDK")
    if not (allow_studio or allow_player): return
    if not info.get("command"): return
    if not cf.discord_rpc: return
    went_through = False
    passed_data = {}
    if cf.discord_rpc_info is None: cf.discord_rpc_info = {}
    before_data = dict(cf.discord_rpc_info)
    command = info["command"]
    data = info.get("data")
    if command == "SetRichPresence" and isinstance(data, dict):
        if data.get("clear") or data.get("reset"): cf.discord_rpc_info.clear()
        if isinstance(data.get("details"), str) or data.get("details") is None: cf.discord_rpc_info["details"] = passed_data[ts("Details")] = data.get("details")
        if isinstance(data.get("state"), str) or data.get("state") is None: cf.discord_rpc_info["state"] = passed_data[ts("State")] = data.get("state")
        if "timeStart" in data:
            cf.discord_rpc_info["start"] = data.get("timeStart")
            passed_data[ts("Round Starting")] = f'<t:{int(data["timeStart"])}:R>' if data["timeStart"] else 'None'
        if "timeEnd" in data:
            cf.discord_rpc_info["stop"] = data.get("timeEnd")
            passed_data[ts("Round Ending")] = f'<t:{int(data["timeEnd"])}:R>' if data["timeEnd"] else 'None'
        def process_image(img_data, key_prefix, display_name):
            if img_data is None:
                cf.discord_rpc_info[f"{key_prefix}_image"] = None
                cf.discord_rpc_info[f"{key_prefix}_text"] = None
                passed_data[display_name] = 'None'
                return
            if not isinstance(img_data, dict): return
            if img_data.get("clear") or img_data.get("reset"):
                cf.discord_rpc_info[f"{key_prefix}_image"] = None
                cf.discord_rpc_info[f"{key_prefix}_text"] = None
                passed_data[display_name] = 'None'
                return
            link = img_data.get("assetId")
            approved_image = None
            if isinstance(link, int):
                approved_image = getImageUrlFromAsset(link)
                link_str = f"[Image]({approved_image})" if approved_image else "None"
            elif isinstance(link, str):
                try:
                    parsed_link = urlparse(link)
                    if parsed_link.netloc.endswith(("roblox.com", "rbxcdn.com")):
                        approved_image = link
                        link_str = f"[Image]({link})"
                    else: link_str = "None"
                except Exception: link_str = "None"
            else: link_str = "None"
            if approved_image: cf.discord_rpc_info[f"{key_prefix}_image"] = approved_image
            if isinstance(img_data.get("hoverText"), str): cf.discord_rpc_info[f"{key_prefix}_text"] = img_data["hoverText"]
            passed_data[display_name] = f'{img_data.get("hoverText", "None")} | {link_str}'
        if "largeImage" in data: process_image(data.get("largeImage"), "large", ts("Large Image"))
        if "smallImage" in data: process_image(data.get("smallImage"), "small", ts("Small Image"))
        went_through = True
    elif command == "SetLaunchData" and isinstance(data, str):
        cf.discord_rpc_info["launch_data"] = passed_data[ts("URL Launch Data")] = data
        went_through = True
    if went_through and not disableWebhook and cf.main_config.get("EFlagDiscordWebhookBloxstrapRPC") and cf.main_config.get("EFlagDiscordWebhookURL"):
        if before_data == cf.discord_rpc_info: return
        embed_fields = [generateEmbedField(ts("Requested Command"), command)]
        embed_fields.extend([generateEmbedField(k, v) for k, v in passed_data.items()])
        payload = generateDiscordPayload(ts("Bloxstrap RPC Changed"), 12517631, embed_fields, f"{cf.storage_host}/Images/Corestrap.png")
        try: sendDiscordWebhook(payload, "onBloxstrapMessage")
        except Exception: printDebugMessage(f"Webhook issue: \n{trace()}")
def onAllRobloxEvents(data):
    if cf.main_config.get("EFlagEnableMods") == True and cf.main_config.get("EFlagSelectedModScripts"):
        scripts = cf.rcf.selected_mod_scripts
        if len(scripts) == 0: return 
        event_name = data.get("eventName")
        for s in scripts:
            manifest_path = os.path.join(cf.mods_folder, "Mods", s, "Manifest.json")
            if not os.path.exists(manifest_path): continue
            manifest = cf.rcf.mods_manifest.get(s, {})
            mod_module = cf.rcf.mod_script_modules.get(s)
            if manifest.get("mod_script") == True and mod_module:
                try:
                    perms = manifest.get("permissions", [])
                    if "onRobloxLog" in perms and hasattr(mod_module, "onRobloxLog"): cf.pip_class.startThread(getattr(mod_module, "onRobloxLog"), True, data)
                    if event_name in perms and hasattr(mod_module, event_name): cf.pip_class.startThread(getattr(mod_module, event_name), True, data["data"])
                except Exception: printDebugMessage(f"Something went wrong with pinging the Mod Script script: \n{trace()}")
def onRobloxChannel(data):
    url_channel = "" if data.get("channel") in ("production", "LIVE") else data.get("channel", "")
    printDebugMessage(f"Setting Channel Based on Client: {'production' if not url_channel else url_channel}")
    if cf.main_os == "Darwin":
        plist_file = "com.roblox.RobloxStudioChannel.plist" if cf.run_studio else "com.roblox.RobloxPlayerChannel.plist"
        res = cf.plist_class.writePListFile(os.path.join(cf.user_folder, "Library", "Preferences", plist_file), {"www.roblox.com": url_channel}, binary=True, ns_mode=True)
        printDebugMessage(f"Channel Set Result: {res}")
    elif cf.main_os == "Windows":
        reg = r"Software\ROBLOX Corporation\Environments\RobloxStudio\Channel" if cf.run_studio else r"Software\ROBLOX Corporation\Environments\RobloxPlayer\Channel"
        try: registry_key = win32api.RegOpenKey(win32con.HKEY_CURRENT_USER, reg, 0, win32con.KEY_SET_VALUE)
        except Exception: registry_key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, reg)
        win32api.RegSetValueEx(registry_key, "www.roblox.com", 0, win32con.REG_SZ, url_channel)
        win32api.RegCloseKey(registry_key)