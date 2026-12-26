# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0o
# 

import Modules.config as cf
from Modules.printing import *
from Modules.startup import *
from Modules.utils import *
from Modules.options import *
import os
import sys
import re

RE_VECTOR2 = re.compile(r"^\((-?\d+\.?\d*),\s*(-?\d+\.?\d*)\)$")
RE_HEX_COLOR = re.compile(r'^#(?:[0-9a-fA-F]{3}){1,2}$')
def PARSE_VECTOR2(val: str):
    match = RE_VECTOR2.match(val.strip())
    return (float(match.group(1)), float(match.group(2))) if match else None
GLOBAL_TYPE_PARSERS = {
    "bool": lambda val: isYes(val) is True,
    "string": lambda val: val,
    "BinaryString": lambda val: val,
    "token": int,
    "int": int,
    "int64": int,
    "SecurityCapabilities": int,
    "float": float,
    "Vector2": PARSE_VECTOR2
}

def handleStringBasedSetting(fflag, message, input_prompt):
    printMainMessage(message)
    printMainMessage(f'Current Setting: {(cf.main_config.get(fflag))}')
    d = input("> ")
    if isYes(d) == True:
        printMainMessage(input_prompt)
        cf.main_config[fflag] = input("> ")
        printDebugMessage(f'User selected: {cf.main_config.get(fflag)}')
    elif isRequestClose(d) == True: 
        printMainMessage("Closing settings..")
        return ts("Settings was closed.")
    elif isNo(d) == True:
        cf.main_config[fflag] = None
        printDebugMessage("User selected: None")
def handleBasicSetting(fflag, default, ex=True):
    printMainMessage(f'Current Setting: {(cf.main_config.get(fflag, default)==ex)}')
    d = input("> ")
    if isYes(d) == True:
        cf.main_config[fflag] = True
        printDebugMessage("User selected: True")
    elif isRequestClose(d) == True: printMainMessage("Closing settings.."); return ts("Settings was closed.")
    elif isNo(d) == True:
        cf.main_config[fflag] = False
        printDebugMessage("User selected: False")
def handlePromptedSetting(fflag, prompt, default=False, yellow_warnings=None):
    printMainMessage(prompt)
    if yellow_warnings:
        if isinstance(yellow_warnings, str): printYellowMessage(yellow_warnings)
        else: 
            for w in yellow_warnings: printYellowMessage(w)
    return handleBasicSetting(fflag, default)
def run_all_settings(funcs_with_conditions):
    for condition, func in funcs_with_conditions:
        if condition and func() in ("Settings was closed.", ts("Settings was closed.")): return ts("Settings was closed.")
    return None
def robloxSettings():
    def set_studio_enabled(): return handlePromptedSetting("EFlagRobloxStudioEnabled", f"Would you like to enable using Roblox Studio with {obName0()}? (y/n)")
    def set_fresh_copy(): return handlePromptedSetting("EFlagFreshCopyRoblox", "Would you like to reinstall a fresh copy of Roblox every launch? (y/n)")
    def set_url_schemes():
        printMainMessage(f"Would you like to set the URL Schemes for the Roblox Client and {obName0()}? [Needed for Link Shortcuts and when Roblox updates] (y/n)")
        return handleBasicSetting("EFlagDisableURLSchemeInstall", False, False)
    def set_player_args(): return handleStringBasedSetting("EFlagRobloxPlayerArguments", ts("Would you like to set start arguments for Roblox Player? (y/n)"), ts("Input the start arguments to use when running Roblox!"))
    def set_studio_args(): return handleStringBasedSetting("EFlagRobloxStudioArguments", ts("Would you like to set start arguments for Roblox Studio? (y/n)"), ts("Input the start arguments to use when running Roblox Studio!"))
    def set_unfriend_checks(): return handlePromptedSetting("EFlagRobloxUnfriendCheckEnabled", "Would you like to enable Roblox Unfriend Checks? (y/n)", yellow_warnings="Warning! This may take way too long time due to Roblox ratelimits.")
    def set_security_cookie(): return handlePromptedSetting("EFlagRobloxSecurityCookieUsage", "Would you like to enable Roblox Security Cookie Usage? (y/n)", yellow_warnings=["This is used for authentication with Roblox APIs such as Beta Programs.", "Warning! This option will look for cookies automatically in your Roblox Data and may bring security issues."])
    def set_url_quick_launch(): return handlePromptedSetting("EFlagEnableURLQuickLaunch", "Would you like to enable URL Quick Launch? (y/n)", yellow_warnings=["This will allow you to launch Roblox with a specific URL.", "Using this option, OrangeBlox will automatically launch Roblox when you attempt to open Roblox from your web browser and try to be as fast as possible to open. \nIn the process, you may see the Roblox window open; just leave it open."])
    def req_int():
        printMainMessage("Please enter your Roblox User ID to detect for unfriends!")
        printMainMessage("If you don't want to enter a specific User ID, enter nothing to detect the current logged in user.")
        re_in = input("> ")
        if safeConvertNumber(re_in): return int(re_in)
        elif re_in == "":
            glob_settings = cf.rbxm.getRobloxAppSettings()
            if glob_settings.get("loggedInUser") and glob_settings.get("loggedInUser").get("id"): return int(glob_settings.get("loggedInUser").get("id"))
            else: return req_int()
        else: return req_int()
    def set_unfriend_user_id():
        if cf.main_config.get("EFlagRobloxUnfriendCheckUserID"):
            printMainMessage("Would you like to change your Roblox User ID for Unfriend Checks? (y/n)")
            printMainMessage(f'Current Setting: {(cf.main_config.get("EFlagRobloxUnfriendCheckUserID"))}')
            d = input("> ")
            if isYes(d) == True:
                cf.main_config["EFlagRobloxUnfriendCheckUserID"] = req_int()
                printDebugMessage("User selected: True")
            elif isRequestClose(d) == True: 
                printMainMessage("Closing settings..")
                return ts("Settings was closed.")
        else: cf.main_config["EFlagRobloxUnfriendCheckUserID"] = req_int()
    def set_skip_mod_mode():
        printMainMessage("Would you like to enable Quick Modification mode? (y/n)")
        printMainMessage("Quick Modification mode is an option to move the preparation process and Mod Script scripts to the background when you load from the webbrowser or when Roblox is currently active.")
        printMainMessage(f'Current Setting: {(cf.main_config.get("EFlagEnableSkipModificationMode")==True)}')
        printYellowMessage("This may allow you to load Roblox faster but may still cause issues.")
        printYellowMessage("This will only apply to Roblox Player and not Roblox Studio.")
        d = input("> ")
        if isYes(d) == True:
            cf.main_config["EFlagEnableSkipModificationMode"] = True
            printDebugMessage("User selected: True")
        elif isRequestClose(d) == True: 
            printMainMessage("Closing settings..")
            return ts("Settings was closed.")
        elif isNo(d) == True:
            cf.main_config["EFlagEnableSkipModificationMode"] = False
            printDebugMessage("User selected: False")
    def set_disable_reopen(): return handlePromptedSetting("EFlagDisableRobloxReopenAfterRestart", "Would you like to disable allowing Roblox to reopen after macOS sleep/restart? (y/n)", yellow_warnings="This will only apply to Roblox Player.")
    def set_disable_reinstall_checks(): return handlePromptedSetting("EFlagDisableRobloxReinstallNeededChecks", "Would you like to disable Roblox Reinstall checks? (y/n)", yellow_warnings="This may ignore when a Roblox reinstall is needed due to signing.")
    def set_limit_api_docs():
        printMainMessage("Would you like to enable limiting Localized Studio Documentations to English (United States)? (Select your Roblox language to English (US) for this) (y/n)")
        printMainMessage(f'Current Setting: {(cf.main_config.get("EFlagLimitAPIDocsLocalization")=="en-us")}')
        d = input("> ")
        if isYes(d) == True:
            cf.main_config["EFlagLimitAPIDocsLocalization"] = "en-us"
            printDebugMessage(f'User selected: {cf.main_config.get("EFlagLimitAPIDocsLocalization")}')
        elif isRequestClose(d) == True: 
            printMainMessage("Closing settings.."); return ts("Settings was closed.")
        elif isNo(d) == True:
            cf.main_config["EFlagLimitAPIDocsLocalization"] = None
            printDebugMessage("User selected: None")
    def set_overwrite_studio_fonts(): return handlePromptedSetting("EFlagOverwriteUnneededStudioFonts", "Would you like to enable deleting localized Studio fonts? (y/n)")
    def go_through_all():
        is_studio_enabled = cf.main_config.get("EFlagRobloxStudioEnabled") == True
        return run_all_settings([
            (True, set_studio_enabled),
            (True, set_fresh_copy),
            (True, set_url_schemes),
            (True, set_player_args),
            (is_studio_enabled, set_studio_args),
            (True, set_unfriend_checks),
            (True, set_security_cookie),
            (True, set_url_quick_launch),
            (cf.main_config.get("EFlagRobloxUnfriendCheckEnabled") == True, set_unfriend_user_id),
            (cf.main_os == "Darwin", set_skip_mod_mode),
            (cf.main_os == "Darwin", set_disable_reopen),
            (True, set_disable_reinstall_checks),
            (is_studio_enabled, set_limit_api_docs),
            (is_studio_enabled, set_overwrite_studio_fonts)
        ])

    # Roblox Settings Loop
    while True:
        generated_ui_options = []
        printSystemMessage("--- Roblox Settings ---")
        generated_ui_options.append({"index": 1, "message": ts("Roblox Studio Integration"), "func": set_studio_enabled, "clear_console": True})
        generated_ui_options.append({"index": 2, "message": ts("Fresh Copy Installation"), "func": set_fresh_copy, "clear_console": True})
        generated_ui_options.append({"index": 3, "message": ts("URL Schemes"), "func": set_url_schemes, "clear_console": True})
        generated_ui_options.append({"index": 4, "message": ts("Roblox Player Arguments"), "func": set_player_args, "clear_console": True})
        ind = 5
        if cf.main_config.get("EFlagRobloxStudioEnabled") == True: generated_ui_options.append({"index": ind, "message": ts("Roblox Studio Arguments"), "func": set_studio_args, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Unfriend Checks"), "func": set_unfriend_checks, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Security Cookie Usage"), "func": set_security_cookie, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("URL Quick Launch"), "func": set_url_quick_launch, "clear_console": True}); ind += 1
        if cf.main_config.get("EFlagRobloxUnfriendCheckEnabled") == True: generated_ui_options.append({"index": ind, "message": ts("Unfriend Check User ID"), "func": set_unfriend_user_id, "clear_console": True}); ind += 1
        if cf.main_os == "Darwin":
            generated_ui_options.append({"index": ind, "message": ts("Quick Modification Mode"), "func": set_skip_mod_mode, "clear_console": True}); ind += 1
        if cf.main_os == "Darwin":
            generated_ui_options.append({"index": ind, "message": ts("Disable Reopen after Restart"), "func": set_disable_reopen, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Disable Reinstall Checks"), "func": set_disable_reinstall_checks, "clear_console": True}); ind += 1
        if cf.main_config.get("EFlagRobloxStudioEnabled") == True:
            generated_ui_options.append({"index": ind, "message": ts("Limit API Docs Localization"), "func": set_limit_api_docs, "clear_console": True}); ind += 1
            generated_ui_options.append({"index": ind, "message": ts("Overwrite Unneeded Studio Fonts"), "func": set_overwrite_studio_fonts, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Go through all settings"), "func": go_through_all, "clear_console": True})
        opt = generateMenuSelection(generated_ui_options, star_option=ts("Back to Main Settings"))
        if opt:
            if opt.get("clear_console") == True: startMessage()
            printSystemMessage(f"--- {opt.get('message')} ---")
            re = opt["func"]()
            if re == "Settings was closed." or re == ts("Settings was closed."): return ts("Settings was closed.")
        else: return
def globalSettings():
    printSystemMessage("--- Global Setting Modifications ---")
    printMainMessage("Welcome to the Roblox Global Settings menu! Select a setting to modify.")
    printYellowMessage("WARNING! There may be issues when setting this and values set may get reset by the client.")
    basic_settings = cf.rbxm.getRobloxGlobalBasicSettings(studio=cf.current_global_setting_type)
    if basic_settings["success"] == True:
        global_settings = basic_settings["data"]
        generated_basic_ui_options = []
        cou = 0
        for i, v in global_settings.items():
            cou += 1
            generated_basic_ui_options.append({
                "index": cou, 
                "message": f"{i} [{v['type']}] [CUR: {v['data']}]",
                "data": [i, v]
            })
        generated_basic_ui_options.append({
            "index": 99999, 
            "message": ts(f"Switch to {'Studio' if cf.current_global_setting_type == False else 'Player'}"),
            "data": 69420
        })
        basic_selected_data = generateMenuSelection(generated_basic_ui_options, star_option=ts("Exit Global Settings Menu"))
        if basic_selected_data:
            if basic_selected_data.get("data") == 69420:
                cf.current_global_setting_type = not cf.current_global_setting_type
                globalSettings()
            else:
                var_data = basic_selected_data.get("data")
                target_type = var_data[1]["type"]
                printMainMessage(f"Enter the value the setting \"{var_data[0]}\" should be:")
                printMainMessage(f"Current Value: {var_data[1]['data']}")
                if target_type == "Vector2": printYellowMessage("For Vector2 values, input in this format: (x,y)")
                try:
                    inputted_val = input("> ")
                    parser = GLOBAL_TYPE_PARSERS.get(target_type)
                    if parser:
                        exported_val = parser(inputted_val)
                        if exported_val is not None:
                            printDebugMessage(f"Saving new value: {exported_val}")
                            var_data[1]["data"] = exported_val
                            global_settings[var_data[0]] = var_data[1]
                            cf.submit_status.start()
                            cf.rbxm.installGlobalBasicSettings(global_settings, debug=cf.main_config.get("EFlagEnableDebugMode")==True, studio=cf.current_global_setting_type, endRobloxInstances=False)
                            cf.submit_status.end()
                        else: printDebugMessage("Parsed value resulted in None. Setting not updated.")
                    else: printDebugMessage(f"No parser available for type: {target_type}")
                    globalSettings()
                except (ValueError, TypeError, Exception):
                    printDebugMessage("Unable to format to a suitable value due to an error.")
                    globalSettings()
        else:
            printMainMessage("Exiting Global Settings Menu..")
            return
    else: printErrorMessage(f"Unable to load current global settings.")
def activityTracking():
    def enable_tracking():
        printMainMessage("Would you like to allow Activity Tracking on the Roblox client? (y/n)")
        printMainMessage("This will allow features like:")
        printMainMessage("- Server Locations")
        printMainMessage("- Multiple Instances")
        printMainMessage("- Discord Presence (+ BloxstrapRPC support)")
        printMainMessage("- Discord Webhooks")
        printMainMessage("- Mod Scripts")
        return handleBasicSetting("EFlagAllowActivityTracking", True)
    def disable_tracking():
        printMainMessage("Are you sure you want to disable Activity Tracking? (y/n)")
        d = input("> ")
        if isYes(d) == True:
            cf.main_config["EFlagAllowActivityTracking"] = False
            printDebugMessage("User selected: False")
            printSuccessMessage("Activity Tracking disabled.")
        elif isRequestClose(d) == True: 
            printMainMessage("Closing settings..")
            return ts("Settings was closed.")
        elif isNo(d) == True: printDebugMessage("User selected: True")
    def set_server_locations(): return handlePromptedSetting("EFlagNotifyServerLocation", "Would you like to enable Server Locations? (y/n)")
    def set_server_uptime(): return handlePromptedSetting("EFlagEnableRoValraServerUptime", "Would you like to enable Server Uptime inside Server Location Notifications? (y/n)", yellow_warnings=["This option uses the RoValra API to get server uptime information.", "Though this option may be inaccurate, it may still give a base."])
    def set_discord_rpc(): return handlePromptedSetting("EFlagEnableDiscordRPC", "Would you like to enable Discord RPC? (y/n)")
    def set_discord_rpc_studio(): return handlePromptedSetting("EFlagEnableDiscordRPCStudio", "Would you like to enable Discord RPC for Roblox Studio? (y/n)")
    def set_rpc_joining(): return handlePromptedSetting("EFlagEnableDiscordRPCJoining", "Would you like to enable joining from your Discord profile? (Everyone will be allowed to join depending on type of server.)")
    def set_rpc_profile_pic(): return handlePromptedSetting("EFlagShowUserProfilePictureInsteadOfLogo", "Would you like to enable showing your account's profile picture on the small image for default?")
    def set_rpc_username(): return handlePromptedSetting("EFlagShowUsernameInSmallImage", "Would you like to enable showing your account's username in the small image for default?")
    def set_bloxstrap_sdk(): return handlePromptedSetting("EFlagAllowBloxstrapSDK", "Would you like to enable games to use the Bloxstrap SDK? (y/n)")
    def set_idling_rpc(): return handlePromptedSetting("EFlagEnableDefaultDiscordRPC", "Would you like to enable Idling Roblox RPC? (y/n)", True)
    def set_game_status_bar(): return handlePromptedSetting("EFlagShowGameNameInStatusBar", "Would you like to enable showing playing game name in Status Bar? (y/n)", yellow_warnings="This option requires pypresence v4.6.0+ to be installed")
    def set_studio_status_bar(): return handlePromptedSetting("EFlagShowStudioGameNameInStatusBar", "Would you like to enable showing Editing Studio Game Name in Status Bar? (y/n)", yellow_warnings="This option requires pypresence v4.6.0+ to be installed")
    def set_bloxstrap_sdk_studio(): return handlePromptedSetting("EFlagAllowBloxstrapStudioSDK", "Would you like to enable Roblox Studio to use the Bloxstrap SDK? (y/n)")
    def set_private_server_joining(): return handlePromptedSetting("EFlagAllowPrivateServerJoining", "Would you like to enable access to private servers you connect to from Discord Presences? (users may be able to join or not) (y/n)")
    def set_discord_webhook():
        printMainMessage("Would you like to use a Discord Webhook? (link required) (y/n)")
        printMainMessage(f'Current Setting: {(cf.main_config.get("EFlagUseDiscordWebhook", False)==True)}')
        d = input("> ")
        if isYes(d) == True:
            cf.main_config["EFlagUseDiscordWebhook"] = True
            printDebugMessage("User selected: True")
            printMainMessage("Please enter your Discord Webhook Link here (https://discord.com/api/webhooks/XXXXXXX/XXXXXXX): ")
            d = input("> ")
            if d.startswith("https://discord.com/api/webhooks/"):
                printDebugMessage("URL passed test.")
                cf.main_config["EFlagDiscordWebhookURL"] = d
            else:
                cf.main_config["EFlagUseDiscordWebhook"] = False
                printErrorMessage("The provided webhook link is not a valid format.")
        elif isRequestClose(d) == True: 
            printMainMessage("Closing settings..")
            return ts("Settings was closed.")
        elif isNo(d) == True:
            cf.main_config["EFlagUseDiscordWebhook"] = False
            printDebugMessage("User selected: False")
    def set_webhook_preferences():
        if cf.main_config.get("EFlagUseDiscordWebhook") == True and cf.main_config.get("EFlagDiscordWebhookURL", "").startswith("https://discord.com/api/webhooks/"):
            printMainMessage("Enter your Discord User ID to ping you when a new notification is made (you will need Discord Developer Mode enabled in order to copy):")
            printMainMessage(f'Current Setting: {(cf.main_config.get("EFlagDiscordWebhookUserId"))}')
            d = input("> ")
            if safeConvertNumber(d): cf.main_config["EFlagDiscordWebhookUserId"] = d
            if safeConvertNumber(cf.main_config.get("EFlagDiscordWebhookUserId", "")):
                prompts = [
                    ("EFlagDiscordWebhookConnect", "Roblox Connecting Information", "When you join a Roblox game (or edit a Roblox Studio game), your webhook gets pinged with information such as Server Location and Joining Link."),
                    ("EFlagDiscordWebhookDisconnect", "Roblox Disconnecting Information", "When you leave a Roblox game (or leave a Roblox Studio session), your webhook gets pinged with information such as Server Location and Joining Link."),
                    ("EFlagDiscordWebhookRobloxAppStart", "Roblox Opening Information", "When you open Roblox (or Roblox Studio), your webhook gets pinged with information such as Process ID and Log File Location."),
                    ("EFlagDiscordWebhookRobloxAppClose", "Roblox Closing Information", "When you close Roblox (or Roblox Studio), your webhook gets pinged with information such as Process ID and Log File Location."),
                    ("EFlagDiscordWebhookRobloxCrash", "Roblox Crashing Information", "When Roblox (or Roblox Studio) crashes, your webhook gets pinged with the console log that shows the cause of the crash."),
                    ("EFlagDiscordWebhookBloxstrapRPC", "BloxstrapRPC Information", "When BloxstrapRPC is triggered (if enabled), your webhook gets pinged with the changes given from the launched game.")
                ]
                if cf.main_config.get("EFlagRobloxStudioEnabled") == True:
                    prompts.extend([
                        ("EFlagDiscordWebhookGamePublished", "Publishing Game Information", "When you publish a game from Roblox Studio, your webhook gets pinged with game information such as Server Location and Editing Link."),
                        ("EFlagDiscordWebhookGameSaved", "Saving Game Information", "When you save a game from Roblox Studio, your webhook gets pinged with game information such as Server Location and Editing Link.")
                    ])
                printMainMessage("What should this Discord Webhook send?")
                max_setti = len(prompts)
                for co, (fflag, title, desc) in enumerate(prompts, 1):
                    printMainMessage(f"[{co}/{max_setti}] {title} (y/n)")
                    printMainMessage(desc)
                    if handleBasicSetting(fflag, False) in ("Settings was closed.", ts("Settings was closed.")): return ts("Settings was closed.")
                printMainMessage("Would you like it to show the pid number in the webhook footer? (y/n)")
                return handleBasicSetting("EFlagDiscordWebhookShowPidInFooter", False)
        else: printErrorMessage("Please configure a valid Discord Webhook first.")
    def set_studio_force_reconnect(): return handlePromptedSetting("EFlagForceReconnectOnStudioLost", "Would you like to enable force reconnection when you disconnect from a Studio server? (y/n)")
    def set_window_title_options():
        printMainMessage("Would you like to enable showing the Account Name in the Roblox title window? (y/n)")
        d = handleBasicSetting("EFlagShowRunningAccountNameInTitle", False)
        if d: return d
        if cf.main_config.get("EFlagShowRunningAccountNameInTitle") != True:
            printMainMessage("Would you like to enable showing the Game Name in the Roblox title window instead? (y/n)")
            d = handleBasicSetting("EFlagShowRunningGameInTitle", False)
            if d: return d
        else:
            printMainMessage("Would you like to like to include the Display Name as apart of the title? (y/n)")
            d = handleBasicSetting("EFlagShowDisplayNameInTitle", False)
            if d: return d
    def go_through_all():
        is_studio_enabled = cf.main_config.get("EFlagRobloxStudioEnabled") == True
        rpc_enabled = cf.main_config.get("EFlagEnableDiscordRPC") == True or cf.main_config.get("EFlagEnableDiscordRPCStudio") == True
        webhook_enabled = cf.main_config.get("EFlagUseDiscordWebhook") == True and cf.main_config.get("EFlagDiscordWebhookURL", "").startswith("https://discord.com/api/webhooks/")
        return run_all_settings([
            (True, set_server_locations),
            (True, set_server_uptime),
            (True, set_discord_rpc),
            (is_studio_enabled, set_discord_rpc_studio),
            (rpc_enabled, set_rpc_joining),
            (rpc_enabled, set_rpc_profile_pic),
            (rpc_enabled, set_rpc_username),
            (rpc_enabled, set_bloxstrap_sdk),
            (rpc_enabled, set_idling_rpc),
            (rpc_enabled, set_game_status_bar),
            (rpc_enabled, set_studio_status_bar),
            (rpc_enabled and is_studio_enabled, set_bloxstrap_sdk_studio),
            (rpc_enabled, set_private_server_joining),
            (True, set_discord_webhook),
            (webhook_enabled, set_webhook_preferences),
            (is_studio_enabled, set_studio_force_reconnect),
            (cf.main_os == "Windows", set_window_title_options)
        ])

    # Main Loop
    while True:
        generated_ui_options = []
        printSystemMessage("--- Activity Tracking ---")
        if cf.main_config.get("EFlagAllowActivityTracking", True) == False:
            printYellowMessage("Activity Tracking is currently disabled.")
            printMainMessage("You must enable it to access these settings.")
            generated_ui_options.append({"index": 1, "message": ts("Enable Activity Tracking"), "func": enable_tracking, "clear_console": True})
            opt = generateMenuSelection(generated_ui_options, star_option=ts("Back to Main Settings"))
            if opt:
                if opt.get("clear_console") == True: startMessage()
                re = opt["func"]()
                if re == "Settings was closed." or re == ts("Settings was closed."): return ts("Settings was closed.")
            else: return
        else:
            ind = 1
            generated_ui_options.append({"index": ind, "message": ts("Server Locations"), "func": set_server_locations, "clear_console": True}); ind += 1
            generated_ui_options.append({"index": ind, "message": ts("Server Uptime"), "func": set_server_uptime, "clear_console": True}); ind += 1
            generated_ui_options.append({"index": ind, "message": ts("Discord RPC"), "func": set_discord_rpc, "clear_console": True}); ind += 1
            if cf.main_config.get("EFlagRobloxStudioEnabled") == True: generated_ui_options.append({"index": ind, "message": ts("Discord RPC for Roblox Studio"), "func": set_discord_rpc_studio, "clear_console": True}); ind += 1
            if cf.main_config.get("EFlagEnableDiscordRPC") == True or cf.main_config.get("EFlagEnableDiscordRPCStudio") == True:
                generated_ui_options.append({"index": ind, "message": ts("Discord RPC Joining"), "func": set_rpc_joining, "clear_console": True}); ind += 1
                generated_ui_options.append({"index": ind, "message": ts("Show Profile Picture"), "func": set_rpc_profile_pic, "clear_console": True}); ind += 1
                generated_ui_options.append({"index": ind, "message": ts("Show Username in RPC"), "func": set_rpc_username, "clear_console": True}); ind += 1
                generated_ui_options.append({"index": ind, "message": ts("Bloxstrap SDK"), "func": set_bloxstrap_sdk, "clear_console": True}); ind += 1
                generated_ui_options.append({"index": ind, "message": ts("Idling Roblox RPC"), "func": set_idling_rpc, "clear_console": True}); ind += 1
                generated_ui_options.append({"index": ind, "message": ts("Game Name in Status Bar"), "func": set_game_status_bar, "clear_console": True}); ind += 1
                generated_ui_options.append({"index": ind, "message": ts("Studio Game Name in Status Bar"), "func": set_studio_status_bar, "clear_console": True}); ind += 1
                if cf.main_config.get("EFlagRobloxStudioEnabled") == True: generated_ui_options.append({"index": ind, "message": ts("Studio Bloxstrap SDK"), "func": set_bloxstrap_sdk_studio, "clear_console": True}); ind += 1
                generated_ui_options.append({"index": ind, "message": ts("Private Server Joining via RPC"), "func": set_private_server_joining, "clear_console": True}); ind += 1
            generated_ui_options.append({"index": ind, "message": ts("Discord Webhook Setup"), "func": set_discord_webhook, "clear_console": True}); ind += 1
            if cf.main_config.get("EFlagUseDiscordWebhook") == True and cf.main_config.get("EFlagDiscordWebhookURL", "").startswith("https://discord.com/api/webhooks/"): generated_ui_options.append({"index": ind, "message": ts("Discord Webhook Ping Preferences"), "func": set_webhook_preferences, "clear_console": True}); ind += 1
            if cf.main_config.get("EFlagRobloxStudioEnabled") == True: generated_ui_options.append({"index": ind, "message": ts("Force Reconnect on Studio Disconnect"), "func": set_studio_force_reconnect, "clear_console": True}); ind += 1
            if cf.main_os == "Windows": generated_ui_options.append({"index": ind, "message": ts("Window Title Options"), "func": set_window_title_options, "clear_console": True}); ind += 1
            generated_ui_options.append({"index": ind, "message": ts("Disable Activity Tracking"), "func": disable_tracking, "clear_console": True}); ind += 1
            generated_ui_options.append({"index": ind, "message": ts("Go through all settings"), "func": go_through_all, "clear_console": True})
            opt = generateMenuSelection(generated_ui_options, star_option=ts("Back to Main Settings"))
            if opt:
                if opt.get("clear_console") == True: startMessage()
                printSystemMessage(f"--- {opt.get('message')} ---")
                re = opt["func"]()
                if re == "Settings was closed." or re == ts("Settings was closed."): return ts("Settings was closed.")
            else: return
def bootstrapSettings():
    def set_language():
        if os.path.exists(os.path.join(cf.cur_path, "Translations")):
            printMainMessage("Select your bootstrap language:")
            langs_sel = []
            co = 0
            for i, v in cf.language_names.items():
                co += 1
                langs_sel.append({
                    "index": co,
                    "message": v,
                    "code": i
                })
            selected_language = generateMenuSelection(langs_sel, before_input=ts(f"Current Language: {cf.language_names[cf.main_config.get('EFlagSelectedBootstrapLanguage', 'en')]}\n[WARNING! All messages are translated using language models and may provide incorrect or malformed information.]"))
            if selected_language:
                cf.main_config["EFlagSelectedBootstrapLanguage"] = selected_language["code"]
                cf.terminal.change_language(end_language=selected_language["code"])
                printMainMessage(f"Successfully set language to {cf.language_names[cf.main_config.get('EFlagSelectedBootstrapLanguage', 'en')]}! All future messages are now translated in this language.")
    def set_rebuilder():
        if cf.main_os == "Windows":
            current_rebuilder = "Pyinstaller" if cf.main_config.get("EFlagRebuildPyinstallerAppFromSourceDuringUpdates") == True else None
            printMainMessage(f"Would you like to enable rebuilding the {obName0()} main loader using Pyinstaller? (y/n)")
            printMainMessage(f'Current Setting: {current_rebuilder}')
            printYellowMessage("In order to use Pyinstaller, the module is needed to be installed.")
            a = input("> ")
            if isYes(a) == True:
                cf.main_config["EFlagRebuildPyinstallerAppFromSourceDuringUpdates"] = True
                cf.main_config["EFlagRebuildNuitkaAppFromSourceDuringUpdates"] = False
            elif isRequestClose(a) == True:
                printMainMessage("Closing settings..")
                return ts("Settings was closed.")
            elif isNo(a) == True:
                cf.main_config["EFlagRebuildPyinstallerAppFromSourceDuringUpdates"] = False
                cf.main_config["EFlagRebuildNuitkaAppFromSourceDuringUpdates"] = False
                printDebugMessage("User selected: False")
            return
        current_rebuilder = None
        if cf.main_config.get("EFlagRebuildPyinstallerAppFromSourceDuringUpdates")==True: current_rebuilder = "Pyinstaller"
        elif cf.main_config.get("EFlagRebuildNuitkaAppFromSourceDuringUpdates")==True: current_rebuilder = "Nuitka"
        printMainMessage(f"Would you like to enable rebuilding the {obName0()} main loader? If so, what builder should it use? (y/n)")
        printMainMessage("[1] = Pyinstaller")
        printMainMessage("[2] = Nuitka [CAN TAKE A WHILE]")
        printMainMessage("[n] = None")
        printMainMessage(f'Current Setting: {current_rebuilder}')
        printYellowMessage("In order to use Pyinstaller, the module is needed to be installed.")
        printYellowMessage("In order to use Nuitka, the module and a C compiler is needed to be installed.")
        if cf.main_os == "Darwin": printYellowMessage("For macOS users, it is suggested to install Xcode Command Line Tools from the official Apple website."); printYellowMessage("https://developer.apple.com/xcode/resources/")
        a = input("> ")
        if a == "1":
            cf.main_config["EFlagRebuildPyinstallerAppFromSourceDuringUpdates"] = True
            cf.main_config["EFlagRebuildNuitkaAppFromSourceDuringUpdates"] = False
        elif a == "2":
            cf.main_config["EFlagRebuildPyinstallerAppFromSourceDuringUpdates"] = False
            cf.main_config["EFlagRebuildNuitkaAppFromSourceDuringUpdates"] = True
        elif isRequestClose(a) == True: 
            printMainMessage("Closing settings..")
            return ts("Settings was closed.")
        elif isNo(a) == True:
            cf.main_config["EFlagRebuildPyinstallerAppFromSourceDuringUpdates"] = False
            cf.main_config["EFlagRebuildNuitkaAppFromSourceDuringUpdates"] = False
            printDebugMessage("User selected: False")
    def set_ecc_ca(): return handlePromptedSetting("EFlagInstallEfazDevECCCertificates", "Would you like to enable installing the latest version of EfazDev ECC Security CA? (y/n)", yellow_warnings="This is apart of code-signing and may affect security.")
    def set_sync_folder():
        printMainMessage("Would you like to change your Sync Folder? (y/n)")
        printMainMessage(f'Current Setting: {cf.main_config.get("EFlagOrangeBloxSyncDir") if checkSyncFolder() else None}')
        printYellowMessage("If you want to create a new sync folder, please use the OrangeBlox Installer option and choose to create installer.")
        printYellowMessage("If you want to use an existing sync folder, use this.")
        a = input("> ")
        if isYes(a) == True:
            custom_path = cf.file_selector.select_folder("Select the sync directory!", initialdir=cf.cur_path)
            if custom_path and custom_path.ok and checkSyncFolder(custom_path.path): 
                cf.main_config["EFlagOrangeBloxSyncDir"] = custom_path.path
                printDebugMessage(f"User selected: {custom_path.path}")
            else: printErrorMessage("The selected folder is not a valid sync folder. Please make sure the folder contains the necessary files and try again.")
        elif isRequestClose(a) == True: 
            printMainMessage("Closing settings..")
            return ts("Settings was closed.")
        elif isNo(a) == True:
            cf.main_config["EFlagOrangeBloxSyncDir"] = None
            printDebugMessage("User selected: None")
    def set_clang_rebuild(): return handlePromptedSetting("EFlagRebuildClangAppFromSourceDuringUpdates", "Would you like to rebuild the Bootstrap Loader, Play Roblox app and Run Studio app based on source code? (y/n)", yellow_warnings="Clang++ is required to be installed on your Mac in order to use.")
    def set_see_more(): return handlePromptedSetting("EFlagEnableSeeMoreAwaiting", "Would you like to enable See More Awaiting on List Selections? (y/n)")
    def set_429_loops(): return handlePromptedSetting("EFlagEnableLoop429Requests", "Would you like to enable 429 Loops when the Roblox server gives a 429 (Too much request) response? (y/n)")
    def set_cpu_memory(): return handlePromptedSetting("EFlagEnableCPUMemoryUsageViewer", "Would you like to enable showing CPU Percentage and Memory Usage? (y/n)", default=True)
    def set_disable_bootstrap_checks(): return handlePromptedSetting("EFlagDisableBootstrapChecks", "Would you like to disable Bootstrap Update Checks? (y/n)")
    def set_disable_python_checks(): return handlePromptedSetting("EFlagDisablePythonUpdateChecks", "Would you like to disable Python Update Checks? (y/n)")
    def set_disable_python_module_checks(): return handlePromptedSetting("EFlagDisablePythonModuleUpdateChecks", "Would you like to disable Python Module Update Checks? (y/n)")
    def set_cursor_start(): return handlePromptedSetting("EFlagBeginMenuCursorAtStart", "Would you like to begin the selection menu cursor at the start of the list instead of at the end? (y/n)")
    def set_silent_python_installs(): return handlePromptedSetting("EFlagEnableSlientPythonInstalls", "Would you like to enable slient Python installs instead of a prompt for python updates? (y/n)", yellow_warnings="For macOS users, admin permission is needed in order to install." if cf.main_os == "Darwin" else None)
    def set_custom_theme():
        printMainMessage(f"Would you like to customize OrangeBlox bootstrap theme? (y/n)")
        printMainMessage(f'Current Setting: {cf.main_config.get("EFlagCustomBootstrapName", "OrangeBlox")}')
        d = input("> ")
        if isYes(d) == True:
            try:
                printMainMessage("Please enter the custom name for OrangeBlox (OrangeBlox will reset to default):")
                printMainMessage(f'Current Name: {cf.main_config.get("EFlagCustomBootstrapName", "OrangeBlox")}')
                k = input("> ")
                if k == "OrangeBlox": raise Exception("reset_theme")
                cf.main_config["EFlagCustomBootstrapName"] = k if k else cf.main_config.get("EFlagCustomBootstrapName", "OrangeBlox")
                if len(cf.main_config["EFlagCustomBootstrapName"].strip()) < 2: raise Exception(ts("Name is too short."))
                printMainMessage(f"Please enter the emoji for {cf.main_config['EFlagCustomBootstrapName']}:")
                printMainMessage(f'Current Emoji: {cf.main_config.get("EFlagCustomBootstrapEmoji", "🍊")}')
                k = input("> ")
                cf.main_config["EFlagCustomBootstrapEmoji"] = k if k else cf.main_config.get("EFlagCustomBootstrapEmoji", "🍊")
                if len(cf.main_config["EFlagCustomBootstrapEmoji"].strip()) != 1: raise Exception(ts("Invalid Emoji format."))
                printMainMessage(f"Please enter the HEX color for {cf.main_config['EFlagCustomBootstrapName']}:")
                printMainMessage("For selecting your color, use this Google link and use the Hex value.")
                printMainMessage("https://www.google.com/search?q=color+picker")
                printMainMessage(f'Current Color: {cf.main_config.get("EFlagCustomBootstrapColor", "#ff4b00")}')
                k = input("> ")
                cf.main_config["EFlagCustomBootstrapColor"] = k if k else cf.main_config.get("EFlagCustomBootstrapColor", "#ff4b00")
                import re as regex
                if not bool(regex.fullmatch(r'#(?:[0-9a-fA-F]{3}){1,2}$', cf.main_config["EFlagCustomBootstrapColor"].strip())): raise Exception(ts("Invalid HEX color format."))
                cf.terminal.hex_to_rgb(cf.main_config["EFlagCustomBootstrapColor"])
                printMainMessage(f"Please enter the internet url of the image file:")
                printYellowMessage("This will be used for places on the internet such as Discord Webhooks. However, the file must be a direct downloadable image link, not a webpage.")
                printMainMessage(f'Current URL: {cf.main_config.get("EFlagCustomBootstrapInternetURL", f"{cf.storage_host}/Images/AppIcon.png")}')
                k = input("> ")
                cf.main_config["EFlagCustomBootstrapInternetURL"] = k if k else cf.main_config.get("EFlagCustomBootstrapInternetURL", f"{cf.storage_host}/Images/AppIcon.png")
                if not cf.main_config["EFlagCustomBootstrapInternetURL"].startswith("https") and not cf.main_config["EFlagCustomBootstrapInternetURL"].startswith("ftp"): raise Exception(ts("The internet URL should be https or ftp."))
                printMainMessage("Would you like to use a local image file or would you like to download this file?")
                printMainMessage(f'Current Image: {cf.main_config.get("EFlagCustomBootstrapIconPath", os.path.join(cf.cur_path, "Images", "AppIcon.png"))}')
                printMainMessage("[1] = Local File")
                printMainMessage("[*] = Download File")
                d = input("> ")
                if d == "1":
                    printMainMessage(f"Please enter the path (or the image file you want to use):")
                    printYellowMessage("Please note that it will have to be a working file in order to be used!")
                    k = input("> ")
                    cf.main_config["EFlagCustomBootstrapIconPath"] = k if k else cf.main_config.get("EFlagCustomBootstrapIconPath", os.path.join(cf.cur_path, "Images", "AppIcon.png"))
                    if not os.path.exists(cf.main_config["EFlagCustomBootstrapIconPath"]): raise Exception(ts("Unable to find local image file."))
                else:
                    printMainMessage("Downloading image file..")
                    path_to_download = generateFileKey("AppIcon", ext=".png")
                    img_download_res = cf.requests.download(cf.main_config["EFlagCustomBootstrapInternetURL"], path_to_download)
                    if img_download_res.ok:
                        cf.main_config["EFlagCustomBootstrapIconPath"] = path_to_download
                        printMainMessage("Successfully downloaded image file!")
                    else:
                        printErrorMessage("Unable to download image file from the internet URL provided.")
                        printMainMessage(f"Please enter the path (or the image file you want to use):")
                        printYellowMessage("Please note that it will have to be a working file in order to be used!")
                        k = input("> ")
                        cf.main_config["EFlagCustomBootstrapIconPath"] = k if k else cf.main_config.get("EFlagCustomBootstrapIconPath", os.path.join(cf.cur_path, "Images", "AppIcon.png"))
                        if not os.path.exists(cf.main_config["EFlagCustomBootstrapIconPath"]): raise Exception(ts("Unable to find local image file."))
                printDebugMessage("User selected: Custom")
                printSuccessMessage(f"Successfully set the theme of OrangeBlox to {cf.main_config['EFlagCustomBootstrapName']}!")
                if cf.main_os == "Darwin":
                    printYellowMessage("Colors that are outside OrangeBlox such as the terminal may be needed to changed manually.")
                    printYellowMessage("This can be done by modifying the OrangeBlox terminal profile.")
                    printYellowMessage("Also, for local files, there may be popups to allow access to the folder those files are in. Allow those popups for the Terminal and OrangeBlox app.")
            except Exception as e:
                if str(e) != "reset_theme": printErrorMessage(f"An error occurred while setting customizations: {str(e)}")
                cf.main_config["EFlagCustomBootstrapName"] = "OrangeBlox"
                cf.main_config["EFlagCustomBootstrapEmoji"] = "🍊"
                cf.main_config["EFlagCustomBootstrapColor"] = "#ff4b00"
                cf.main_config["EFlagCustomBootstrapInternetURL"] = f"{cf.storage_host}/Images/AppIcon.png"
                cf.main_config["EFlagCustomBootstrapIconPath"] = os.path.join(cf.cur_path, "Images", "AppIcon.png")
                printDebugMessage("User selected: Default")
        elif isRequestClose(d) == True: 
            printMainMessage("Closing settings..")
            return ts("Settings was closed.")
        elif isNo(d) == True:
            cf.main_config["EFlagCustomBootstrapName"] = "OrangeBlox"
            cf.main_config["EFlagCustomBootstrapEmoji"] = "🍊"
            cf.main_config["EFlagCustomBootstrapColor"] = "#ff4b00"
            cf.main_config["EFlagCustomBootstrapInternetURL"] = f"{cf.storage_host}/Images/AppIcon.png"
            cf.main_config["EFlagCustomBootstrapIconPath"] = os.path.join(cf.cur_path, "Images", "AppIcon.png")
            printDebugMessage("User selected: Default")
    def set_beta():
        printMainMessage(f"Would you like to enable {obName0()} Beta? (y/n)")
        printMainMessage(f'Current Setting: {cf.main_config.get("EFlagBootstrapUpdateServer") == "https://obxbeta.efaz.dev/Version.json"}')
        printYellowMessage("Betas could contain bugs that could break your Roblox installation!")
        d = input("> ")
        if isYes(d) == True:
            cf.main_config["EFlagBootstrapUpdateServer"] = "https://obxbeta.efaz.dev/Version.json"
            printDebugMessage("User selected: True")
        elif isRequestClose(d) == True: 
            printMainMessage("Closing settings..")
            return ts("Settings was closed.")
        elif isNo(d) == True:
            cf.main_config["EFlagBootstrapUpdateServer"] = "https://obx.efaz.dev/Version.json"
            printDebugMessage("User selected: False")
    def set_disable_autosave(): return handlePromptedSetting("EFlagDisableAutosaveToInstallation", f"Would you like to disable automatically saving your {obName0()} Configuration to your installation folder? (y/n)")
    def set_disable_cooldown(): return handlePromptedSetting("EFlagDisableBootstrapCooldown", "Would you like to disable Bootstrap Cooldowns? (y/n)", yellow_warnings="If your computer is laggy, this may prevent multiple windows opening.")
    def set_virtual_envs(): return handlePromptedSetting("EFlagEnablePythonVirtualEnvironments", f"Would you like to use Python Virtual Environments for {obName0()}? (y/n)")
    def set_python_cache(): return handlePromptedSetting("EFlagBuildPythonCacheOnStart", "Would you like to build Python cache on app start? (y/n)")
    def set_os_specific_options():
        if cf.main_os == "Windows":
            printMainMessage(f"Would you like to make shortcuts for {obName0()}? [Needed for launching through the Desktop and App Menu] (y/n)")
            return handleBasicSetting("EFlagDisableShortcutsInstall", False, False)
        elif cf.main_os == "Darwin":
            printMainMessage("Would you like to enable Dock Bar and System Tray options when right clicking the app icon? (y/n)")
            return handleBasicSetting("EFlagEnableGUIOptionMenus", True)
    def go_through_all():
        is_darwin = cf.main_os == "Darwin"
        is_windows = cf.main_os == "Windows"
        python_checks_enabled = cf.main_config.get("EFlagDisablePythonUpdateChecks", False) == False
        return run_all_settings([
            (True, set_language),
            (True, set_rebuilder),
            (is_windows, set_ecc_ca),
            (True, set_sync_folder),
            (is_darwin, set_clang_rebuild),
            (True, set_see_more),
            (True, set_429_loops),
            (True, set_cpu_memory),
            (True, set_disable_bootstrap_checks),
            (True, set_disable_python_checks),
            (True, set_disable_python_module_checks),
            (True, set_cursor_start),
            (python_checks_enabled, set_silent_python_installs),
            (True, set_custom_theme),
            (True, set_beta),
            (True, set_disable_autosave),
            (is_windows, set_disable_cooldown),
            (True, set_virtual_envs),
            (True, set_python_cache),
            (is_windows or is_darwin, set_os_specific_options)
        ])
    while True:
        generated_ui_options = []
        printSystemMessage("--- Bootstrap Settings ---")
        ind = 1
        generated_ui_options.append({"index": ind, "message": ts("Bootstrap Language"), "func": set_language, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Main Loader Rebuilder"), "func": set_rebuilder, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Install ECC Security CA"), "func": set_ecc_ca, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Sync Folder"), "func": set_sync_folder, "clear_console": True}); ind += 1
        if cf.main_os == "Darwin": generated_ui_options.append({"index": ind, "message": ts("Rebuild OrangeLoader"), "func": set_clang_rebuild, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("See More Awaiting"), "func": set_see_more, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("429 Loops"), "func": set_429_loops, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("CPU/Memory Usage Viewer"), "func": set_cpu_memory, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Disable Bootstrap Update Checks"), "func": set_disable_bootstrap_checks, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Disable Python Update Checks"), "func": set_disable_python_checks, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Disable Python Module Update Checks"), "func": set_disable_python_module_checks, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Menu Cursor Start Location"), "func": set_cursor_start, "clear_console": True}); ind += 1
        if cf.main_config.get("EFlagDisablePythonUpdateChecks", False) == False: generated_ui_options.append({"index": ind, "message": ts("Silent Python Installs"), "func": set_silent_python_installs, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Custom Bootstrap Theme"), "func": set_custom_theme, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts(f"{obName0()} Beta Options"), "func": set_beta, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Disable Autosave to Installation"), "func": set_disable_autosave, "clear_console": True}); ind += 1
        if cf.main_os == "Windows": generated_ui_options.append({"index": ind, "message": ts("Disable Bootstrap Cooldowns"), "func": set_disable_cooldown, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Python Virtual Environments"), "func": set_virtual_envs, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Build Python Cache on Start"), "func": set_python_cache, "clear_console": True}); ind += 1
        if cf.main_os == "Windows": generated_ui_options.append({"index": ind, "message": ts("App Shortcuts"), "func": set_os_specific_options, "clear_console": True}); ind += 1
        elif cf.main_os == "Darwin": generated_ui_options.append({"index": ind, "message": ts("Dock Bar and System Tray Options"), "func": set_os_specific_options, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Go through all settings"), "func": go_through_all, "clear_console": True})
        opt = generateMenuSelection(generated_ui_options, star_option=ts("Back to Main Settings"))
        if opt:
            if opt.get("clear_console") == True: startMessage()
            printSystemMessage(f"--- {opt.get('message')} ---")
            re = opt["func"]()
            if re == "Settings was closed." or re == ts("Settings was closed."): return ts("Settings was closed.")
        else: return
def debugging():
    def handleChannelSetting(is_studio):
        title_type = "Roblox Studio" if is_studio else "Roblox"
        fflag = "EFlagRobloxStudioClientChannel" if is_studio else "EFlagRobloxClientChannel"
        bin_type = ('MacStudio' if cf.main_os == 'Darwin' else 'WindowsStudio') if is_studio else ('MacPlayer' if cf.main_os == 'Darwin' else 'WindowsPlayer')
        printMainMessage(f"Would you like to set a {title_type} client channel? (y/n)")
        printMainMessage(f'Current Setting: {(cf.main_config.get(fflag, "LIVE"))}')
        printYellowMessage(f"This will be used to determine the latest {title_type} version.")
        d = input("> ")
        if isYes(d) == True:
            def t():
                printMainMessage("Please enter the channel in the input selection below! You may also use the link below to determine the channel for your account!")
                printMainMessage(f"https://clientsettings.roblox.com/v2/user-channel?binaryType={bin_type}")
                printMainMessage(f'Additionally, you may enter "A" to automatically determine or "D" to disable {title_type} update checks.')
                channel_inp = input("> ")
                if channel_inp == "A":
                    cf.main_config[fflag] = None
                    cf.main_config["EFlagDisableRobloxUpdateChecks"] = False
                    printSuccessMessage(f"Successfully set {title_type} client channel to automatically determine!")
                elif channel_inp == "D":
                    cf.main_config[fflag] = "LIVE"
                    cf.main_config["EFlagDisableRobloxUpdateChecks"] = True
                    printSuccessMessage(f"Successfully disabled {title_type} Update Checks for launching from {obName0()}.")
                elif isRequestClose(channel_inp) == True:
                    printMainMessage("Closing settings.."); return ts("Settings was closed.")
                elif channel_inp.startswith("version-"):
                    cf.main_config[fflag] = channel_inp
                    cf.main_config["EFlagDisableRobloxUpdateChecks"] = False
                    printSuccessMessage(f"Successfully set {title_type} client installer to version number: {channel_inp}")
                else:
                    try:
                        a = cf.rbxm.getLatestClientVersion(studio=is_studio, debug=cf.main_config.get("EFlagEnableDebugMode"), channel=channel_inp, token=createDownloadToken(is_studio))
                        if a.get("success") == True and a.get("attempted_channel") == channel_inp:
                            cf.main_config[fflag] = channel_inp
                            cf.main_config["EFlagDisableRobloxUpdateChecks"] = False
                            printSuccessMessage(f"Successfully set {title_type} client channel!")
                        else:
                            printErrorMessage("Channel may not exist. Please try again or use LIVE!"); return t()
                    except Exception:
                        printErrorMessage("Something went wrong. Please try again or use LIVE!"); return t()
            return t()
        elif isRequestClose(d) == True:
            printMainMessage("Closing settings.."); return ts("Settings was closed.")
        elif isNo(d) == True:
            cf.main_config[fflag] = "LIVE"
            cf.main_config["EFlagDisableRobloxUpdateChecks"] = False
            printDebugMessage("User selected: False")
    def format_history_entry(ver):
        parts = [ver.get("hash", "Unknown")]
        if ver.get("type"): parts.append(ver["type"])
        datetime_str = f"{ver.get('date', '')} {ver.get('time', '')}".strip()
        if datetime_str: parts.append(datetime_str)
        if ver.get("git_hash"): parts.append(f"Git: {ver['git_hash']}")
        return " | ".join(parts)
    def manageBasicVersions(is_studio):
        title = "Roblox Studio" if is_studio else "Roblox Player"
        fflag = "EFlagTargetRobloxStudioVersion" if is_studio else "EFlagTargetRobloxPlayerVersion"
        
        printSystemMessage(f"--- {title} Version Management ---")
        if not is_studio:
            printYellowMessage("WARNING: Roblox live servers will reject connections (Error 280)")
            printYellowMessage("if the Player version is older than what the server tolerates.")
        printMainMessage(f"Current Target: {cf.main_config.get(fflag, 'Latest (Default)')}")
        
        opt = generateMenuSelection([
            {"index": 1, "message": ts("Enter Version GUID"), "func": lambda: 1},
            {"index": 2, "message": ts("Pick From Deploy History"), "func": lambda: 1},
            {"index": 3, "message": ts("Reset to Latest (Auto-Update)"), "func": lambda: 1}
        ], star_option=ts("Back to Main Settings"))
        if not opt: return
        
        if opt["index"] == 1:
            printMainMessage("Enter version hash (version-xxxx):")
            val = input("> ").strip()
            if val.startswith("version-"):
                cf.main_config[fflag] = val
                cf.main_config["EFlagDisableRobloxUpdateChecks"] = True
                printSuccessMessage(f"{'Studio' if is_studio else 'Player'} locked to {val}. Auto-updates disabled.")
        elif opt["index"] == 2:
            printMainMessage("Fetching DeployHistory.txt from Roblox..")
            history = cf.rbxm.getDeployHistory(studio=is_studio, available=True)
            if not history: printErrorMessage("Failed to load deploy history."); return
            
            def lock_version(v_hash):
                cf.main_config[fflag] = v_hash
                cf.main_config["EFlagDisableRobloxUpdateChecks"] = True
                printSuccessMessage(f"Selected {v_hash}. Auto-updates disabled.")
                
            sel_opt = generateMenuSelection([
                {"index": ind, "message": format_history_entry(ver), "func": lambda v=ver['hash']: lock_version(v)}
                for ind, ver in enumerate(history, 1)
            ], star_option="Cancel")
            if sel_opt and "func" in sel_opt: sel_opt["func"]()
        elif opt["index"] == 3:
            cf.main_config.pop(fflag, None)
            cf.main_config["EFlagDisableRobloxUpdateChecks"] = False
            printSuccessMessage(f"{'Studio' if is_studio else 'Player'} restored to latest track.")
    def set_debug_mode():
        printMainMessage("Would you like to enable Debug Mode? (y/n)")
        printMainMessage(f'Current Setting: {(cf.main_config.get("EFlagEnableDebugMode")==True)}')
        printYellowMessage("[WARNING! This will expose information like login to Roblox.]")
        printYellowMessage("[DO NOT EVER ENABLE IF SOMEONE TOLD YOU SO OR YOU USUALLY RECORD!!]")
        d = input("> ")
        if isYes(d) == True:
            cf.main_config["EFlagEnableDebugMode"] = True
            printDebugMessage("User selected: True")
        elif isRequestClose(d) == True: 
            printMainMessage("Closing settings..")
            return ts("Settings was closed.")
        elif isNo(d) == True:
            cf.main_config["EFlagEnableDebugMode"] = False
            printDebugMessage("User selected: False")
        cf.pip_class.debug = cf.main_config.get("EFlagEnableDebugMode") == True
    def set_full_debug_mode(): return handlePromptedSetting("EFlagAllowFullDebugMode", "Would you like to print unhandled Roblox client events? (y/n)")
    def set_bootstrap_logs(): return handlePromptedSetting("EFlagMakeMainBootstrapLogFiles", "Would you like to enable saving Bootstrap logs? (y/n)")
    def set_hash_verification(): return handlePromptedSetting("EFlagVerifyRobloxHashAfterInstall", "Would you like to enable Hash Verification on Roblox Player and Studio after updates? (y/n)", default=True, yellow_warnings="This is a security measure that be used to validate Roblox in case of insecure downloads.")
    def set_roblox_channel(): return handleChannelSetting(is_studio=False)
    def set_studio_channel(): return handleChannelSetting(is_studio=True)
    def version_management():
        printErrorMessage("Version management is currently disabled at this time due to a Roblox policy change. This feature may be removed in the future.")
        return
        def manage_studio_versions(): return manageBasicVersions(is_studio=True)
        def manage_player_versions(): return manageBasicVersions(is_studio=False)
        while True:
            menu_items = [
            #    {"index": 1, "message": ts("Roblox Studio Version"), "func": manage_studio_versions, "clear_console": True},
            #    {"index": 2, "message": ts("Roblox Player Version"), "func": manage_player_versions, "clear_console": True},
            #    {"index": 3, "message": ts("Roblox Client Channel"), "func": set_roblox_channel, "clear_console": True}
            ]
            if cf.main_config.get("EFlagRobloxStudioEnabled") == True: menu_items.append({"index": 4, "message": ts("Roblox Studio Client Channel"), "func": set_studio_channel, "clear_console": True})
            opt = generateMenuSelection(menu_items, star_option=ts("Back to Main Settings"))
            if opt: opt["func"]()
            else: break
    def go_through_all():
        return run_all_settings([
            (True, set_debug_mode),
            (cf.main_config.get("EFlagEnableDebugMode") == True, set_full_debug_mode),
            (True, set_bootstrap_logs),
            (True, set_roblox_channel),
            (cf.main_config.get("EFlagRobloxStudioEnabled") == True, set_studio_channel),
            (True, version_management),
            (True, set_hash_verification)
        ])
    while True:
        generated_ui_options = []
        printSystemMessage("--- Debugging ---")
        ind = 1
        generated_ui_options.append({"index": ind, "message": ts("Debug Mode"), "func": set_debug_mode, "clear_console": True}); ind += 1
        if cf.main_config.get("EFlagEnableDebugMode") == True: generated_ui_options.append({"index": ind, "message": ts("Print Unhandled Client Events"), "func": set_full_debug_mode, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Save Bootstrap Logs"), "func": set_bootstrap_logs, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Roblox Updates"), "func": version_management, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Hash Verification"), "func": set_hash_verification, "clear_console": True}); ind += 1
        generated_ui_options.append({"index": ind, "message": ts("Go through all settings"), "func": go_through_all, "clear_console": True})
        opt = generateMenuSelection(generated_ui_options, star_option=ts("Back to Main Settings"))
        if opt:
            if opt.get("clear_console") == True: startMessage()
            printSystemMessage(f"--- {opt.get('message')} ---")
            re = opt["func"]()
            if re == "Settings was closed." or re == ts("Settings was closed."): return ts("Settings was closed.")
        else: return
def mainSettings():
    generated_ui_options = []
    printSystemMessage("--- Settings ---")
    generated_ui_options.append({
        "index": 1, 
        "message": ts("Roblox Modifications & Settings"), 
        "func": robloxSettings,
        "clear_console": True
    })
    generated_ui_options.append({
        "index": 1.5, 
        "message": ts("Roblox Fast Flag Configurations"), 
        "func": continueToRobloxManager,
        "clear_console": True
    })
    generated_ui_options.append({
        "index": 2, 
        "message": ts("Global Setting Modifications"), 
        "func": globalSettings,
        "clear_console": True
    })
    generated_ui_options.append({
        "index": 3, 
        "message": ts("Activity Tracking"), 
        "func": activityTracking,
        "clear_console": True
    })
    generated_ui_options.append({
        "index": 4, 
        "message": ts("Bootstrap Settings"), 
        "func": bootstrapSettings,
        "clear_console": True
    })
    generated_ui_options.append({
        "index": 5, 
        "message": ts("Clear Temporary Storage"), 
        "func": continueToClearTemporaryStorage, 
        "go_to_rbx": True, 
        "end_mes": ts("Temporary storage has been removed!"),
        "clear_console": True
    })
    generated_ui_options.append({
        "index": 7, 
        "message": ts("Roblox Installer Options"), 
        "func": continueToInstallRobloxOptions, 
        "go_to_rbx": True, 
        "end_mes": ts("Roblox has been modified!"),
        "clear_console": True
    })
    generated_ui_options.append({
        "index": 8, 
        "message": ts(f"{obName0()} Installer Options"), 
        "func": continueToOrangeBloxInstaller, 
        "go_to_rbx": True,  
        "end_mes": ts(f"{obName0()} has been modified!"),
        "clear_console": True
    })
    generated_ui_options.append({
        "index": 10, 
        "message": ts("Debugging"), 
        "func": debugging,
        "clear_console": True
    })
    if checkSyncFolder():
        generated_ui_options.append({
            "index": 97, 
            "message": ts("Sync to Configuration"),
            "func": syncToFFlagConfiguration, 
            "go_to_rbx": True, 
            "end_mes": ts("Sync finished!"),
            "clear_console": True
        })
        generated_ui_options.append({
            "index": 98, 
            "message": ts("Sync from Configuration"), 
            "func": syncFromFFlagConfiguration, 
            "go_to_rbx": True, 
            "end_mes": ts("Sync finished!"),
            "clear_console": True
        })
    opt = generateMenuSelection(generated_ui_options, star_option=ts("Exit Settings"))
    if opt:
        if opt.get("clear_console") == True: startMessage()
        re = opt["func"]()
        if opt.get("go_to_rbx") == True: 
            saveSettings()
            printSystemMessage(f"{re} Would you like to return to settings or exit it?")
            generated_ui_options = []
            generated_ui_options.append({
                "index": 1,
                "message": ts("Return to Settings"),
                "func": mainSettings,
                "clear_console": True
            })
            opt2 = generateMenuSelection(generated_ui_options, star_option=ts("Exit Settings"))
            if opt2:
                if opt2.get("clear_console") == True: startMessage()
                re = opt2["func"]()
                if re == "Settings was closed." or re == ts("Settings was closed."): return ts("Settings was closed.")
            else:
                saveSettings()
                printSuccessMessage("Successfully saved settings!")
                return ts("Successfully saved settings!")
        else:
            if re == "Settings was closed." or re == ts("Settings was closed."):
                saveSettings()
                printSuccessMessage("Successfully saved Bootstrap Settings!")
                return ts("Successfully saved settings!")
            else: return mainSettings()
    else:
        saveSettings()
        printSuccessMessage("Successfully saved Bootstrap Settings!")
        return ts("Successfully saved settings!")  
def continueToSettings(): # Open Settings
    if cf.main_config.get("EFlagDisableSettingsAccess") == True:
        printSystemMessage("--- Settings ---")
        printErrorMessage("Access to editing Settings was disabled by file. Please try again later!")
        input("> ")
        return ts("Settings was not saved!")
    return mainSettings()

if __name__ == "__main__":
    print("This module is not a runable instance.")
    sys.exit(1)