# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0o
# 

import Modules.config as cf
from Modules.printing import *
from Modules.roblox import *
from Modules.utils import *
import os
import queue
import json
import datetime
import importlib.util
import re

RESTRICTED_FFLAGS = frozenset(("EFlagDiscordWebhookURL", "EFlagRobloxLinkShortcuts"))
_mod_config_mtimes = {}

# Mod Script Runtime
def setBaseVariables():
    OrangeAPI.cached_information = {}
    OrangeAPI.translators = {}
    OrangeAPI.debug_mode = (cf.main_config.get("EFlagEnableDebugMode")==True)
    OrangeAPI.studio_mode = cf.run_studio==True
    OrangeAPI.launched_from_bootstrap = True
    OrangeAPI.current_version["bootstrap_version"] = cf.current_version["version"]
def loadModScript(sel_mo: str):
    manifest_file = os.path.join(cf.mods_folder, "Mods", sel_mo, "Manifest.json")
    manifest_data = readJSONFile(manifest_file)
    if not manifest_data: return
    cf.rcf.mod_script_jsons[sel_mo] = manifest_data
    printMainMessage(f"Preparing Mod Script ({sel_mo})..")
    mod_manifest = cf.rcf.mods_manifest.get(sel_mo)
    if not mod_manifest or not (mod_manifest.get("mod_script") == True):
        printErrorMessage("Unable to find mod script under manifest.")
        printMainMessage(cf.rcf.mods_manifest)
        return
    py_supported = cf.pip_class.pythonSupported(*map(cf.pip_class._to_int, mod_manifest["python_version"].split(".")[:3]))
    if not (mod_manifest["mod_script_supports"] <= cf.current_version["version"] and mod_manifest["mod_script_end_support"] > cf.current_version["version"] and mod_manifest["mod_script_supports_operating_system"] == True and py_supported):
        printMainMessage("This mod script is no longer support because of the following reasons:")
        if mod_manifest["mod_script_supports"] > cf.current_version["version"]:
            printYellowMessage(f"- This mod script requests a newer version of {obName0()}. Please update to {obName0()} v{mod_manifest['mod_script_supports']}")
        if not py_supported:
            printYellowMessage(f"- This mod script requires a newer version of Python. Please update to {mod_manifest['python_version']}")
        if mod_manifest["mod_script_supports_operating_system"] == False:
            printYellowMessage(f"- This mod script is not supported on {cf.main_os}!")
        if mod_manifest["mod_script_end_support"] <= cf.current_version["version"]:
            printYellowMessage("- This mod script has reached their end support! Creator Note:")
            printYellowMessage(mod_manifest["mod_script_end_support_reasoning"])
        return
    def s(sel_mod):
        nonlocal mod_manifest
        mod_dir = os.path.join(cf.mods_folder, "Mods", sel_mod)
        script_path = os.path.join(mod_dir, "ModScript.py")
        with open(script_path, "r", encoding="utf-8") as f: mod_script_text = f.read()
        mod_script_detail = cf.main_config.get("EFlagSelectedModScripts", {}).get(sel_mod, {})
        approved_items_list = mod_script_detail.get("permissions", [])
        approved_set = set(approved_items_list)
        approved_through_scan = True
        for i, v in rbx.roblox_event_info.items():
            det = v.get("detection")
            if det and det in mod_script_text and i not in approved_set:
                approved_through_scan = False
                break
        if approved_through_scan and mod_manifest.get("permissions"):
            for i in mod_manifest["permissions"]:
                if i not in approved_set:
                    approved_through_scan = False
                    break
        if approved_through_scan and mod_manifest.get("python_modules"):
            for i in mod_manifest["python_modules"]:
                if f"pip_{i}" not in approved_set:
                    approved_through_scan = False
                    break
        if mod_manifest["mod_script_hash"] != mod_script_detail.get("hash", ""):
            approved_through_scan = False
            printDebugMessage(f"Unable to validate hash: {mod_script_detail.get('hash', '')} => {mod_manifest['mod_script_hash']}")
        if approved_through_scan:
            py_mods = mod_manifest.get("python_modules")
            if py_mods:
                printDebugMessage("Validating Installation of Mod Script Modules..")
                if not cf.pip_class.installed(py_mods, boolonly=True): cf.pip_class.install(py_mods)
            printDebugMessage("Initalizing Components..")
            cached_script_path = os.path.join(mod_dir, ".ModScript_cached.py")
            try:
                secret_key = os.urandom(3).hex()
                cf.rcf.generated_secret_keys[sel_mod] = secret_key
                cf.rcf.generated_api_instances[sel_mod] = OrangeAPI.OrangeAPI(OrangeAPI.OrangeAPIDetails(sel_mod, secret_key))
                OrangeAPI.request_queues[sel_mod] = queue.Queue()
                translation_path = os.path.join(mod_dir, "Translations")
                if os.path.exists(translation_path): OrangeAPI.translators[sel_mod] = PyKits.Translator(translation_folder=translation_path, start_language="en", end_language=cf.terminal.translator.end_language, delimiter="\x1f")
                else: OrangeAPI.translators[sel_mod] = cf.terminal.translator
                cf.rcf.orangeapi_modules[sel_mod] = OrangeAPI
                if not os.path.exists(cached_script_path) or os.path.getmtime(cached_script_path) < os.path.getmtime(script_path):
                    ms_contents = RE_ORANGE_IMPORT.sub(r'#\1', mod_script_text)
                    ms_contents = (
                        ms_contents.replace("EfazRobloxBootstrapAPI", "OrangeAPI")
                        .replace("from OrangeAPI import OrangeAPI;", "import OrangeAPI as orange; OrangeAPI = orange.OrangeAPI();")
                        .replace(" = OrangeAPI()", " = OrangeAPI")
                    )
                    ms_contents = REDIRECT_PATTERN.sub(r'\1 OrangeAPI', ms_contents)
                    with open(cached_script_path, "w", encoding="utf-8") as f: f.write(ms_contents)
                spec = importlib.util.spec_from_file_location(f"ModScript_{sel_mod}", cached_script_path)
                mod_module = importlib.util.module_from_spec(spec)
                cf.rcf.mod_script_modules[sel_mod] = mod_module
                setattr(mod_module, "OrangeAPI", OrangeAPI.OrangeAPIProxy(cf.rcf.generated_api_instances[sel_mod]))
                is_studio = cf.run_studio == True
                undefined_func = {
                    "endRoblox": lambda pid="": cf.rbxm.endRoblox(pid=pid, studio=is_studio),
                    "endOppositeRoblox": lambda pid="": cf.rbxm.endRoblox(pid=pid, studio=not is_studio),
                    "getIfRobloxIsOpen": lambda pid="": cf.rbxm.getIfRobloxIsOpen(pid=pid, studio=is_studio),
                    "getInstalledRobloxVersion": lambda: cf.rbxm.getCurrentClientVersion(studio=is_studio),
                    "getOppositeInstalledRobloxVersion": lambda: cf.rbxm.getCurrentClientVersion(studio=not is_studio),
                    "getInstalledRobloxStudioVersion": lambda: cf.rbxm.getCurrentClientVersion(studio=True),
                    "getInstalledRobloxPlayerVersion": lambda: cf.rbxm.getCurrentClientVersion(studio=False),
                    "getRobloxInstallFolder": cf.rbxm.getRobloxInstallFolder,
                    "getLatestRobloxPid": lambda: cf.rbxm.getLatestOpenedRobloxPid(studio=is_studio),
                    "getOpenedRobloxPids": lambda: cf.rbxm.getOpenedRobloxPids(studio=is_studio),
                    "getIfOSSupported": cf.pip_class.osSupported,
                    "getIfPythonSupported": cf.pip_class.pythonSupported,
                    "getIfConnectedToInternet": cf.pip_class.getIfConnectedToInternet,
                    "getIf32BitWindows": cf.pip_class.getIf32BitWindows,
                    "getRequest": cf.requests.get,
                    "postRequest": cf.requests.post,
                    "deleteRequest": cf.requests.delete,
                    "getOrangeBloxName": obName0,
                    "getOrangeBloxEmoji": obName1,
                    "getOrangeBloxColorAnsi": obColorA,
                    "getOrangeBloxColorHex": obColorH,
                }
                func_list = {**defined_func, **undefined_func}
                def handleRequests(selected_mod_scriptt, approved_lis):
                    api_instance = cf.rcf.orangeapi_modules[selected_mod_scriptt]
                    queue_block = api_instance.request_queues[selected_mod_scriptt]
                    expected_secret = cf.rcf.generated_secret_keys[selected_mod_scriptt]
                    RequestCls = api_instance.Request
                    get_func = func_list.get
                    is_undef = undefined_func.__contains__
                    permitted_funcs = set(approved_lis) | {
                        k for k, val in rbx.roblox_event_info.items() if val.get("free") == True
                    }
                    while True:
                        try:
                            v = queue_block.get()
                            if v is None: break
                            try:
                                if not isinstance(v, RequestCls): continue
                                identification = v.id.split("|", 2)
                                if len(identification) < 2 or identification[0] != selected_mod_scriptt: continue
                                mod_id = identification[0]
                                req_secret = identification[1]
                                req_name = v.requested
                                if req_name in permitted_funcs and not v.fulfilled:
                                    if req_secret == expected_secret:
                                        target_fn = get_func(req_name)
                                        if target_fn:
                                            try:
                                                args = v.args
                                                if is_undef(req_name):
                                                    if isinstance(args, list): val = target_fn(*args)
                                                    elif isinstance(args, dict): val = target_fn(**args)
                                                    else: val = target_fn()
                                                else:
                                                    if isinstance(args, list): val = target_fn(mod_id, *args)
                                                    elif isinstance(args, dict): val = target_fn(mod_id, **args)
                                                    else: val = target_fn(mod_id)
                                                v.complete_request(code=0, value=val)
                                            except Exception: v.complete_request(code=1)
                                        else: v.complete_request(code=3)
                                    else: v.complete_request(code=7)
                                else:
                                    v.complete_request(code=2)
                                    printDebugMessage(f"This mod script ({selected_mod_scriptt}) is requesting use of a function ({req_name}) that is not permitted. Please check Manifest.json and verify using the Mod Manager!")
                            except Exception:
                                v.complete_request(code=4)
                                printDebugMessage(f"Something went wrong with pinging the mod script {selected_mod_scriptt}: \n{trace()}")
                            finally: queue_block.task_done()
                        except Exception:
                            printDebugMessage(f"Error from Mod Script module: \n{trace()}")
                            printErrorMessage(f"Ended accepting requests from Mod Scripts ({selected_mod_scriptt}) due to an issue. | Code: 1")
                def setPythonAPIs(selected_mod_scripttt, apr_set):
                    if "grantMaximumAbility" not in apr_set:
                        target_mod = cf.rcf.mod_script_modules[selected_mod_scripttt]
                        def handlePrint(mes): printMainMessage(f"[MOD SCRIPT]: {mes}")
                        def empty_str(*args, **kwargs): return ""
                        def empty(*args, **kwargs): return None
                        def open_config(*args, **kwargs): return getConfiguration(selected_mod_scripttt)
                        setattr(target_mod, "print", handlePrint)
                        setattr(target_mod, "input", empty_str)
                        setattr(target_mod, "write", empty)
                        if "grantFileEditing" not in apr_set and not rbx.roblox_event_info.get("grantFileEditing", {}).get("free"): setattr(target_mod, "open", open_config)
                        setattr(target_mod, "exec", None)
                        setattr(target_mod, "eval", None)
                        setattr(target_mod, "setattr", empty)
                        setattr(target_mod, "__import__", empty)
                setPythonAPIs(sel_mod, approved_set)
                cf.pip_class.startThread(handleRequests, True, sel_mod, list(approved_set))
                printDebugMessage(f"Launched OrangeAPI v{OrangeAPI.current_version['version']}!")
                printDebugMessage("Starting Mod Script..")
                spec.loader.exec_module(mod_module)
                printSuccessMessage("Successfully connected to script!")
            except Exception:
                printDebugMessage(f"Error from Mod Script module: \n{trace()}")
                printErrorMessage("Something went wrong while connecting to the Mod Script script!")
        else:
            if cf.skip_modification_mode: printErrorMessage("Please reverify this mod script in settings in order to continue!")
            else:
                printErrorMessage("Please reverify this mod script in order to continue!")
                from Modules.menu import continueToModsManager
                resb = continueToModsManager(reverify_mod_script=sel_mod)
                if resb == 5: return
                mod_manifest = generateModsManifest().get(sel_mod)
                s(sel_mod)
    s(str(sel_mo))
def loadModScripts():
    if cf.main_config.get("EFlagEnableMods") == True:
        if cf.rcf.selected_mod_scripts and cf.main_config.get("EFlagAllowActivityTracking") != False and len(cf.rcf.selected_mod_scripts) > 0:
            setBaseVariables()
            for sel_mo in cf.rcf.selected_mod_scripts: loadModScript(sel_mo)

# Mod Script Functions
def getMainConf(scri: str): return {k: v for k, v in cf.main_config.items() if k not in RESTRICTED_FFLAGS}
def getFF(scri: str):
    key = "EFlagRobloxStudioFlags" if cf.run_studio == True else "EFlagRobloxPlayerFlags"
    return cf.main_config.get(key, {})
def setMainConf(scri: str, js: dict, full=False):
    if not isinstance(js, dict): return
    js = {k: v for k, v in js.items() if k not in RESTRICTED_FFLAGS}
    mod_flags = cf.modified_flags_from_mod_scripts
    mod_flags_set = set(mod_flags)
    if full == True:
        protected_backup = {k: cf.main_config[k] for k in RESTRICTED_FFLAGS if k in cf.main_config}
        before_keys = set(cf.main_config.keys())
        cf.main_config.clear()
        cf.main_config.update(js)
        cf.main_config.update(protected_backup)
        for i in before_keys:
            if not cf.main_config.get(i) and i not in mod_flags_set:
                mod_flags.append(i)
                mod_flags_set.add(i)
    else: cf.main_config.update(js)
    for i in js:
        if i not in mod_flags_set:
            mod_flags.append(i)
            mod_flags_set.add(i)
def _applyFastFlags(js: dict, full: bool):
    is_studio = cf.run_studio == True
    target_key = "EFlagRobloxStudioFlags" if is_studio else "EFlagRobloxPlayerFlags"
    if full == True: cf.main_config[target_key] = js
    else:
        cf.main_config.setdefault("EFlagRobloxPlayerFlags", {})
        cf.main_config.setdefault("EFlagRobloxStudioFlags", {})
        cf.main_config[target_key].update(js)
    raw_flags = cf.main_config.get(target_key) or {}
    filtered_fast_flags = {k: v for k, v in raw_flags.items() if k and not k.startswith("EFlag")}
    cf.rbxm.installFastFlags(
        filtered_fast_flags,
        debug=(cf.main_config.get("EFlagEnableDebugMode") == True),
        endRobloxInstances=False,
        studio=cf.run_studio
    )
    return target_key
def setFF(scri: str, js: dict, full=False):
    if not isinstance(js, dict): return
    target_key = _applyFastFlags(js, full)
    if target_key in cf.modified_flags_from_mod_scripts: return
    cf.modified_flags_from_mod_scripts.append(target_key)
def saveMainConf(scri: str, js: dict, full=False): 
    if not isinstance(js, dict): return
    js = {k: v for k, v in js.items() if k not in RESTRICTED_FFLAGS}
    is_studio = cf.run_studio == True
    target_key = "EFlagRobloxStudioFlags" if is_studio else "EFlagRobloxPlayerFlags"
    if full == True:
        target_dict = {
            "EFlagRobloxPlayerFlags": cf.main_config.get("EFlagRobloxPlayerFlags", {}),
            "EFlagRobloxStudioFlags": cf.main_config.get("EFlagRobloxStudioFlags", {}),
            **{k: cf.main_config[k] for k in RESTRICTED_FFLAGS if k in cf.main_config}
        }
        cf.main_config.clear()
        cf.main_config.update(target_dict)
    else:
        cf.main_config.setdefault("EFlagRobloxPlayerFlags", {})
        cf.main_config.setdefault("EFlagRobloxStudioFlags", {})
    ff_bucket = cf.main_config[target_key]
    for i, v in js.items():
        if "EFlag" not in i: ff_bucket[i] = v
        else: cf.main_config[i] = v
    if target_key in cf.modified_flags_from_mod_scripts: cf.modified_flags_from_mod_scripts.remove(target_key)
    saveSettings()
def saveFF(scri: str, js: dict, full=False):
    if not isinstance(js, dict): return
    _applyFastFlags(js, full)
    saveSettings()
def sendBloxstrapRPC(scri: str, info: dict, disableWebhook: bool=True): onBloxstrapMessage(info, disableWebhook)
def getDebugMode(scri: str): return (cf.main_config.get("EFlagEnableDebugMode") == True)
def getConfiguration(scri: str, name: str="*"):
    if not isinstance(name, str): return None
    scri = os.path.basename(scri)
    config_path = os.path.join(cf.mods_folder, "Mods", scri, f"Configuration_{cf.user_folder_name}")
    current_mtime = os.path.getmtime(config_path) if os.path.exists(config_path) else 0.0
    if scri not in cf.mod_script_configs or _mod_config_mtimes.get(scri) != current_mtime:
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                cf.mod_script_configs[scri] = json.load(f)
            _mod_config_mtimes[scri] = current_mtime
        except Exception:
            cf.mod_script_configs[scri] = {}
            _mod_config_mtimes[scri] = 0.0
            printDebugMessage("Invalid mod script configuration, returned blank.")
    return cf.mod_script_configs[scri] if name == "*" else cf.mod_script_configs[scri].get(name)
def _getOpenRobloxWindows():
    inst = cf.rcf.connected_roblox_instance
    if not inst: raise Exception("Connected Roblox Instance is not found!")
    windows_opened = inst.getWindowsOpened()
    if not windows_opened: raise Exception("No Roblox Windows found!")
    return windows_opened
def setRobloxWindowTitle(scri: str, title: str):
    if not isinstance(title, str): raise Exception("Provided arguments are invalid!")
    for win in _getOpenRobloxWindows(): win.setWindowTitle(title)
def setRobloxWindowIcon(scri: str, icon: str):
    if not isinstance(icon, str): raise Exception("Provided arguments are invalid!")
    for win in _getOpenRobloxWindows(): win.setWindowIcon(icon)
def focusRobloxWindow(scri: str):
    for win in _getOpenRobloxWindows(): win.focusWindow()
def getIfRobloxLaunched(scri: str): return cf.rcf.roblox_launched_affect_mod_script == True
def getRobloxAppSettings(scri: str):
    a = cf.rbxm.getRobloxAppSettings()
    return {
        "success": a.get("success", False),
        "loggedInUser": a.get("loggedInUser", {}),
        "policyServiceResponse": a.get("policyServiceResponse", {}),
        "outputDeviceGUID": a.get("outputDeviceGUID", None),
        "robloxLocaleId": a.get("robloxLocaleId", "en_us"),
        "appConfiguration": a.get("appConfiguration", {})
    }
def changeRobloxWindowSizeAndPosition(scri: str, size_x: int, size_y: int, position_x: int, position_y: int):
    if not (isinstance(size_x, int) and isinstance(size_y, int) and isinstance(position_x, int) and isinstance(position_y, int)): raise Exception("Provided arguments are invalid!")
    for win in _getOpenRobloxWindows(): win.setWindowPositionAndSize(size_x, size_y, position_x, position_y)
def setConfiguration(scri: str, name: str="*", data=None):
    if not isinstance(name, str): return None
    scri = os.path.basename(scri)
    mod_dir = os.path.join(cf.mods_folder, "Mods", scri)
    config_path = os.path.join(mod_dir, f"Configuration_{cf.user_folder_name}")
    lock = PyKits.Lock(generateFileKey(f"ModCfgLock_{scri}", dire=mod_dir))
    lock.acquire(timeout=1.0)
    try:
        getConfiguration(scri)
        if name == "*":
            if isinstance(data, dict): cf.mod_script_configs[scri].update(data)
        else: cf.mod_script_configs[scri][name] = data
        tmp_path = f"{config_path}.{os.getpid()}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f: json.dump(cf.mod_script_configs[scri], f, indent=4)
        os.replace(tmp_path, config_path)
        _mod_config_mtimes[scri] = os.path.getmtime(config_path)
    except Exception: printDebugMessage(f"Something went wrong saving Mod Script Configuration requested by mod script {scri}.")
    finally:
        if hasattr(lock, "release"): lock.release()
def unzipFile(scri: str, path: str, output: str, look_for: list=[], export_out: list=[], either: bool=False, check: bool=True):
    base_dir = os.path.abspath(os.path.join(cf.mods_folder, "Mods", scri))
    clean_path = os.path.abspath(os.path.join(base_dir, str(path).replace("../", "").replace("..\\", "")))
    clean_out = os.path.abspath(os.path.join(base_dir, str(output).replace("../", "").replace("..\\", "")))
    if not clean_path.startswith(base_dir) or not clean_out.startswith(base_dir): return
    return cf.pip_class.unzipFile(clean_path, clean_out, look_for=look_for, export_out=export_out, either=either, check=check)
def sendDiscordWebhookMessage(scri: str, title: str="Message from Mod Script", description: str=None, color: int=0, fields: list=[], image=f"{cf.storage_host}/Images/DiscordIcon.png"):
    if not (cf.main_config.get("EFlagUseDiscordWebhook") == True): return
    api_inst = cf.rcf.generated_api_instances.get(scri)
    if not api_inst: return False
    field_cls = api_inst.DiscordWebhookField
    for i in fields:
        if not isinstance(i, field_cls): return False
    webhook_url = cf.main_config.get("EFlagDiscordWebhookURL")
    if webhook_url:
        inst = cf.rcf.connected_roblox_instance
        show_pid = cf.main_config.get("EFlagDiscordWebhookShowPidInFooter") == True and inst and inst.pid
        footer_base = ts(f"Made by @EfazDev | PID: {inst.pid}") if show_pid else ts("Made by @EfazDev")
        if obName0() != "OrangeBlox" or obName1() != "🍊": footer_base += " | Custom Theme"
        generated_body = {
            "content": f"<@{cf.main_config.get('EFlagDiscordWebhookUserId')}>",
            "embeds": [
                {
                    "title": title,
                    "description": description or "",
                    "color": color,
                    "fields": [i.convert() for i in fields],
                    "author": {"name": obName0(), "icon_url": cf.main_config.get("EFlagCustomBootstrapInternetURL", f"{cf.storage_host}/Images/DiscordIcon.png")},
                    "thumbnail": {"url": image},
                    "footer": {"text": footer_base, "icon_url": "https://cdn.efaz.dev/cdn/png/logo.png"},
                    "timestamp": datetime.datetime.now(tz=datetime.UTC).strftime('%Y-%m-%dT%H:%M:%S.000Z')
                }
            ],
            "attachments": []
        }
        try:
            def sen():
                waitForInternet()
                req = cf.requests.post(webhook_url, data=generated_body)
                if req.ok: printDebugMessage("Successfully sent webhook! Event: onModScript")
                else: printErrorMessage(f"There was an issue sending your webhook message. Status Code: {req.status_code}")
            if cf.pip_class.getIfConnectedToInternet() == True: sen()
            else: cf.pip_class.startThread(func=sen, daemon=True)
        except Exception: printDebugMessage(f"There was an issue sending your webhook message. Exception: \n{trace()}")
def startPrepareRoblox(scri: str): 
    if cf.rcf.roblox_launched_affect_mod_script != True: prepareRobloxClient()
def current_ver_func(scri: str): return cf.current_version
def _getManifestEntry(mod_id: str):
    manifest = getattr(cf.rcf, "mods_manifest", None)
    if not manifest or mod_id not in manifest:
        manifest = generateModsManifest()
        cf.rcf.mods_manifest = manifest
    return manifest.get(mod_id)
def modScriptName(scri: str):
    entry = _getManifestEntry(scri)
    return entry.get("name") if entry and entry.get("name") else None
def modScriptId(scri: str): return scri
def modScriptVersion(scri: str):
    entry = _getManifestEntry(scri)
    return entry.get("version") if entry and entry.get("version") else None
def getConnectedUserInfo(scri: str): return cf.rcf.connected_user_info
def getIfConnectedToGame(scri: str): return cf.rcf.connected_to_game
def getCurrentPlaceInfo(scri: str): return cf.rcf.current_place_info
def createAppLock(scri: str, name: str="ScriptLock"):
    name = os.path.basename(name)
    if name == "Configuration" or name.startswith("Configuration"): return
    script_lock_key = generateFileKey(name, dire=os.path.join(cf.mods_folder, "Mods", scri))
    app_lock = PyKits.Lock(script_lock_key)
    if app_lock.exists(): return False
    if app_lock.acquire(timeout=0.1):
        cf.rcf.mod_script_locks[script_lock_key] = app_lock
        return True
    else: return False
def getIfModIsEnabled(scri: str, mod_name: str):
    entry = _getManifestEntry(mod_name)
    return bool(entry and entry.get("enabled") == True)
def _setModEnabledState(mod_name: str, state: bool):
    entry = _getManifestEntry(mod_name)
    if not isinstance(cf.main_config.get("EFlagEnabledMods"), dict): cf.main_config["EFlagEnabledMods"] = {}
    if entry:
        cf.main_config["EFlagEnabledMods"][mod_name] = state
        entry["enabled"] = state
    saveSettings()
def enableMod(scri: str, mod_name: str): _setModEnabledState(mod_name, True)
def disableMod(scri: str, mod_name: str): _setModEnabledState(mod_name, False)
def getCurrentRobloxPid(scri: str): 
    return cf.rcf.connected_roblox_instance and cf.rcf.connected_roblox_instance.pid
def getRbxChannel(studio: bool=False, binary_type: str="*"):
    if cf.main_config.get("EFlagRobloxSecurityCookieUsage") == True:
        requesting_channel = cf.rbxm.getUserChannel(studio=studio, debug=(cf.main_config.get("EFlagEnableDebugMode") == True), binary_type=binary_type)
        if requesting_channel.get("success") == True and requesting_channel.get("channel_name") != "LIVE": return requesting_channel.get("channel_name")
    if binary_type == "*":
        r = cf.rbxm.getCurrentClientVersion(studio=studio)
        if r and r["success"] == True: return r["channel"]
        else: return "LIVE"
    else: return "LIVE"
def _fetchLatestVersion(is_studio: bool, channel: str="*", binary_type: str="*"):
    if channel == "*": channel = getRbxChannel(studio=is_studio, binary_type=binary_type)
    kwargs = {"studio": is_studio, "channel": channel, "token": createDownloadToken(is_studio, binary_type=binary_type)}
    if binary_type != "*": kwargs["binary_type"] = binary_type
    res = cf.rbxm.getLatestClientVersion(**kwargs)
    if res and res.get("attempted_channel"): res["channel"] = res.pop("attempted_channel")
    return res
def getLatestRobloxVersion(scri: str, channel: str="*", binary_type: str="*"): return _fetchLatestVersion(cf.run_studio == True, channel, binary_type)
def getLatestOppositeRobloxVersion(scri: str, channel: str="*"): return _fetchLatestVersion(cf.run_studio != True, channel)
def getLatestRobloxPlayerVersion(scri: str, channel: str="*"): return _fetchLatestVersion(False, channel)
def getLatestRobloxStudioVersion(scri: str, channel: str="*"): return _fetchLatestVersion(True, channel)
def getRobloxThumbnailURLl(scri: str, studio: bool=None): return getRobloxThumbnailURL(studio)
def restartRbx(scri: str):
    if not cf.rcf.connected_roblox_instance: return False
    printDebugMessage(f"Mod script \"{scri}\" has requested to restart Roblox.")
    cf.rbxm.endRoblox(studio=cf.run_studio)
    cf.preserve_roblox = True
    cf.pip_class.startThread(cf.restartRoblox, True)
    return True
def joinGame(scri: str, place_id: int, game_instance_id: str=None, launch_data: str=""):
    if not cf.rcf.connected_roblox_instance: return False
    if cf.run_studio == True: return False
    if cf.main_config.get("EFlagUseEfazDevAPI") == True: 
        generated_universe_id_res = cf.requests.get(f"https://api.efaz.dev/api/roblox/universeId/{place_id}", loop_429=cf.main_config.get("EFlagEnableLoop429Requests")==True)
        if generated_universe_id_res and generated_universe_id_res.json: generated_universe_id_res.json = generated_universe_id_res.json.get("response")
    else: generated_universe_id_res = cf.requests.get(f"https://apis.roblox.com/universes/v1/places/{place_id}/universe", loop_429=cf.main_config.get("EFlagEnableLoop429Requests")==True, cookies=createCookieHeader())
    universe_id = None
    if generated_universe_id_res.ok:
        generated_universe_id_json = generated_universe_id_res.json
        if generated_universe_id_json and generated_universe_id_json.get("universeId") != None:
            universe_id = generated_universe_id_json.get("universeId")
    if not universe_id: return False
    url = f"roblox://experiences/start?placeId={place_id}&universeId={universe_id}"
    if game_instance_id: url += f"&gameInstanceId={game_instance_id}"
    if launch_data: url += f"&{launch_data}"
    cf.given_args = ["Main.py", url]
    printDebugMessage(f"Mod script \"{scri}\" has requested to join a Roblox game: {place_id}.")
    cf.preserve_roblox = True
    cf.pip_class.startThread(cf.restartRoblox, True, False)
    return True

defined_func = {
    "generateModsManifest": generateModsManifest,
    "generateModOrder": generateModOrder,
    "displayNotification": displayNotification,
    "getRobloxLogFolderSize": getRobloxLogFolderSize,
    "sendBloxstrapRPC": sendBloxstrapRPC,
    "unzipFile": unzipFile,
    "restartRoblox": restartRbx,
    "joinRobloxGame": joinGame,
    "changeRobloxWindowSizeAndPosition": changeRobloxWindowSizeAndPosition,
    "setRobloxWindowTitle": setRobloxWindowTitle,
    "setRobloxWindowIcon": setRobloxWindowIcon,
    "getRobloxAppSettings": getRobloxAppSettings,
    "focusRobloxWindow": focusRobloxWindow,
    "getIfRobloxLaunched": getIfRobloxLaunched,
    "sendDiscordWebhookMessage": sendDiscordWebhookMessage,
    "getLatestOppositeRobloxVersion": getLatestOppositeRobloxVersion,
    "getLatestRobloxVersion": getLatestRobloxVersion,
    "getLatestRobloxPlayerVersion": getLatestRobloxPlayerVersion,
    "getLatestRobloxStudioVersion": getLatestRobloxStudioVersion,
    "reprepareRoblox": startPrepareRoblox,
    "enableMod": enableMod,
    "disableMod": disableMod,
    "getIfModIsEnabled": getIfModIsEnabled,
    "getFastFlagConfiguration": getFF,
    "setFastFlagConfiguration": setFF,
    "saveFastFlagConfiguration": saveFF,
    "getMainConfiguration": getMainConf,
    "setMainConfiguration": setMainConf,
    "saveMainConfiguration": saveMainConf,
    "getDebugMode": getDebugMode,
    "getConfiguration": getConfiguration,
    "setConfiguration": setConfiguration,
    "getModScriptId": modScriptId,
    "getName": modScriptName,
    "getVersion": modScriptVersion,
    "getConnectedUserInfo": getConnectedUserInfo,
    "getIfConnectedToGame": getIfConnectedToGame,
    "getCurrentPlaceInfo": getCurrentPlaceInfo,
    "createAppLock": createAppLock,
    "getCurrentRobloxPid": getCurrentRobloxPid,
    "getRobloxThumbnailURL": getRobloxThumbnailURLl,
    "about": current_ver_func
}

if __name__ == "__main__":
    print("This module is not a runable instance.")
    sys.exit(1)