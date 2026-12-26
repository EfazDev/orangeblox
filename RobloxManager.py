# 
# Roblox Manager
# Made by Efaz from efaz.dev
# v2.8.0
# 
# Fulfill your Roblox needs and configuration through Python!
# 

import os
import sys
import json
import time
import PyKits
import typing
import functools
from collections import defaultdict

# Variables
main_os = "Darwin" if sys.platform == "darwin" else ("Windows" if sys.platform == "win32" else sys.platform)
cur_path = os.path.dirname(os.path.abspath(__file__))
_local_appdata = os.getenv('LOCALAPPDATA')
user_folder = (os.path.expanduser("~") if main_os == "Darwin" else _local_appdata)
orangeblox_mode = False
installable_app_folder = None
script_version = "2.8.0"

# Base Functions 1
@functools.lru_cache(maxsize=1)
def getUserFolder(): return os.path.expanduser("~")
@functools.lru_cache(maxsize=1)
def _getMachineArch() -> str:
    import platform
    return platform.machine()
@functools.lru_cache(maxsize=16)
def _which(cmd: str) -> typing.Optional[str]:
    import shutil
    return shutil.which(cmd)
@functools.lru_cache(maxsize=1)
def getLocalAppData():
    if main_os == "Windows": return _local_appdata or os.path.expandvars(r'%LOCALAPPDATA%')
    elif main_os == "Darwin": return f'{getUserFolder()}/Library/'
    else: return f'{getUserFolder()}/'
@functools.lru_cache(maxsize=1)
def getIfLoggedInIsMacOSAdmin():
    if main_os == "Darwin":
        import grp  # type: ignore
        username = os.path.basename(getUserFolder())
        try: return username in grp.getgrnam("admin").gr_mem
        except KeyError: return False
    return False
@functools.lru_cache(maxsize=1)
def getInstallableApplicationsFolder():
    global installable_app_folder
    if installable_app_folder: return installable_app_folder
    if main_os == "Darwin":
        if getIfLoggedInIsMacOSAdmin(): installable_app_folder = os.path.join("/", "Applications")
        else: installable_app_folder = os.path.join(getUserFolder(), "Applications")
    elif main_os == "Windows": installable_app_folder = getLocalAppData()
    return installable_app_folder

# Customizable Variables
macOS_dir = os.path.join(getInstallableApplicationsFolder(), "Roblox.app")  # This is Roblox macOS path
macOS_studioDir = os.path.join(getInstallableApplicationsFolder(), "RobloxStudio.app")  # This is Roblox macOS path
macOS_beforeClientServices = os.path.join("Contents", "MacOS") # This is a partial path for the executables are located for macOS Roblox, do not edit
macOS_installedPath = os.path.join(getInstallableApplicationsFolder()) # This is where Roblox is installed on macOS
windows_dir = os.path.join(_local_appdata if _local_appdata else "", "Roblox") # This is the Roblox folder in Windows App Data
windows_versions_dir = os.path.join(windows_dir, "Versions") # This is the Roblox versions folder path
windows_player_folder_name = "" # This is the version folder name for Roblox Player
windows_studio_folder_name = "" # This is the version folder name for Roblox Studio
submit_status = None # This is a SubmitStatus handler class used for alerting status of functions.

class _LazyRegex:
    __slots__ = ("_pattern", "_ignorecase", "_multiline", "_name")
    def __init__(self, pattern, ignorecase: bool = False, multiline: bool = False):
        self._pattern = pattern
        self._ignorecase = ignorecase
        self._multiline = multiline
        self._name = ""
    def __set_name__(self, owner, name): self._name = name
    def __get__(self, obj, objtype=None):
        import re
        flags = (re.IGNORECASE if self._ignorecase else 0) | (re.MULTILINE if self._multiline else 0)
        compiled = re.compile(self._pattern, flags)
        if objtype is not None and self._name: setattr(objtype, self._name, compiled)
        return compiled

# Typing Literals
if sys.version_info >= (3, 8, 0):
    robloxInstanceTotalLiteralEventNames = typing.Literal[
        "onRobloxExit",
        "onRobloxLog",
        "onRobloxSharedLogLaunch",
        "onRobloxAppStart",
        "onRobloxAppLoginFailed",
        "onRobloxPassedUpdate",
        "onBloxstrapSDK",
        "onLoadedFFlags",
        "onSaveRobloxChannel",
        "onUserLogin",
        "onHttpResponse",
        "onOtherRobloxLog",
        "onRobloxCrash",
        "onRobloxChannel",
        "onRobloxTerminateInstance",
        "onGameStart",
        "onGameLoading",
        "onGameLoadingNormal",
        "onGameLoadingPrivate",
        "onGameLoadingReserved",
        "onGameLoadingParty",
        "onGameUDMUXLoaded",
        "onGameAudioDeviceAvailable",
        "onGameTeleport",
        "onGameTeleportFailed",
        "onGameJoinInfo",
        "onGameJoined",
        "onJoiningTeam",
        "onGameLeaving",
        "onGameDisconnected",
        "onGameLog",
        "onGameError",
        "onGameWarning",
        "onRobloxOutput",
        "onRobloxError",
        "onRobloxWarning",
        "onRobloxVoiceChatMute",
        "onRobloxVoiceChatUnmute",
        "onRobloxVoiceChatStart",
        "onRobloxVoiceChatLeft",
        "onRobloxAudioDeviceStopRecording",
        "onRobloxAudioDeviceStartRecording",
        "onPlayTestStart",
        "onOpeningGame",
        "onExpiredFlag",
        "onApplyingFeature",
        "onPluginLoading",
        "onRobloxPublishing",
        "onRobloxLauncherDestroyed",
        "onPlayTestDisconnected",
        "onTelemetryLog",
        "onClosingGame",
        "onGameLoaded",
        "onLostConnection",
        "onWatchdogReconnection",
        "onTeamCreateConnect",
        "onTeamCreateDisconnect",
        "onCloudPlugins",
        "onPluginUnloading",
        "onRobloxSaved",
        "onNewStudioLaunching",
        "onStudioInstallerLaunched"
    ]
else: robloxInstanceTotalLiteralEventNames = typing.Union[str, bytes]

# Base Functions 2
def ts(mes): return terminal.stdout_translate(mes)
def printMainMessage(mes): terminal.print_main(ts(mes))
def printErrorMessage(mes): terminal.print_error(ts(mes))
def printSuccessMessage(mes): terminal.print_success(ts(mes))
def printWarnMessage(mes): terminal.print_warning(ts(mes))
def printYellowMessage(mes): terminal.print_warning(ts(mes))
def printDebugMessage(debug_mode, mes): 
    if debug_mode == True: terminal.print_warning(f"[RM] [DEBUG]: {ts(mes)}")
def isYes(text): return text.lower() in {"y", "yes", "true", "t"}
def isNo(text): return text.lower() in {"n", "no", "false", "f"}
def isRequestClose(text): return text.lower() in {"exit", "exit()"}
def printLog(mes): 
    if __name__ == "__main__": printMainMessage(mes)
    else: print(ts(mes))
def makedirs(a): os.makedirs(a,exist_ok=True)

# PyKits Classes
pip_class = PyKits.pip()
requests = PyKits.request(throw_exceptions=False)
plist_class = PyKits.plist()
terminal = PyKits.Terminal()

# Lazy Python Packages
_psutil_mod: typing.Any = None
_quartz_cg: typing.Any = None
_win32_mods: typing.Dict[str, typing.Any] = {}
def _getPsutil():
    global _psutil_mod
    if _psutil_mod is not None: return _psutil_mod
    try: import psutil as _m  # type: ignore
    except Exception:
        printWarnMessage("--- Installing Python Modules ---")
        pip_class.debug = True
        pip_class.install(["psutil"])
        import psutil as _m  # type: ignore
    _psutil_mod = _m
    return _psutil_mod
def _getQuartzCG():
    global _quartz_cg
    if _quartz_cg is not None: return _quartz_cg
    try: import Quartz as _q  # type: ignore
    except Exception:
        printWarnMessage("--- Installing Python Modules ---")
        pip_class.debug = True
        pip_class.install(["pyobjc-core", "pyobjc-framework-Quartz"])
        import Quartz as _q  # type: ignore
    _quartz_cg = (_q.CGWindowListCopyWindowInfo, _q.kCGWindowListOptionOnScreenOnly)
    return _quartz_cg
def _getWin32Module(name: str):
    mod = _win32_mods.get(name)
    if mod is not None: return mod
    def _import_win32():
        if name == "win32gui": import win32gui as _m; return _m  # type: ignore
        elif name == "win32process": import win32process as _m; return _m  # type: ignore
        elif name == "win32con": import win32con as _m; return _m  # type: ignore
        elif name == "win32crypt": import win32crypt as _m; return _m  # type: ignore
        elif name == "win32api": import win32api as _m; return _m  # type: ignore
        raise ImportError(name)
    try: mod = _import_win32()
    except Exception:
        printWarnMessage("--- Installing Python Modules ---")
        pip_class.debug = True
        pip_class.install(["pywin32"])
        mod = _import_win32()
    _win32_mods[name] = mod
    return mod
def __getattr__(name: str):
    if name == "psutil": return _getPsutil()
    elif name == "Quartz":
        _getQuartzCG()
        import Quartz as _q  # type: ignore
        return _q
    elif name == "CGWindowListCopyWindowInfo": return _getQuartzCG()[0]
    elif name == "kCGWindowListOptionOnScreenOnly": return _getQuartzCG()[1]
    elif name in ("win32gui", "win32process", "win32con", "win32crypt", "win32api"): return _getWin32Module(name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

# Roblox Handling Variables
roblox_player_event_names = [
    "onRobloxExit", 
    "onRobloxLog",
    "onRobloxSharedLogLaunch",
    "onRobloxAppStart", 
    "onRobloxAppLoginFailed", 
    "onRobloxPassedUpdate", 
    "onBloxstrapSDK", 
    "onLoadedFFlags", 
    "onSaveRobloxChannel",
    "onUserLogin",
    "onWebSocketFailing",
    "onHttpResponse", 
    "onOtherRobloxLog",
    "onRobloxCrash",
    "onRobloxChannel",
    "onRobloxTerminateInstance",
    "onGameStart", 
    "onGameLoading", 
    "onGameLoadingNormal", 
    "onGameLoadingPrivate", 
    "onGameLoadingReserved", 
    "onGameLoadingParty", 
    "onGameUDMUXLoaded", 
    "onGameAudioDeviceAvailable",
    "onGameTeleport", 
    "onGameTeleportFailed", 
    "onGameJoinInfo", 
    "onGameJoined", 
    "onGameLeaving", 
    "onGameDisconnected",
    "onGameLog",
    "onGameError",
    "onGameWarning",
    "onRobloxOutput",
    "onRobloxError",
    "onRobloxWarning",
    "onRobloxVoiceChatMute",
    "onRobloxVoiceChatUnmute",
    "onRobloxVoiceChatStart",
    "onRobloxVoiceChatLeft",
    "onRobloxAudioDeviceStopRecording",
    "onRobloxAudioDeviceStartRecording",
    "onWatchdogReconnection",
    "onWatchdogCheckReconnect"
]
roblox_studio_event_names = [
    "onRobloxExit", 
    "onRobloxLog",
    "onLoadedFFlags",
    "onSaveRobloxChannel",
    "onUserLogin",
    "onWebSocketFailing",
    "onPlayTestStart",
    "onOpeningGame",
    "onGameUDMUXLoaded",
    "onGameJoined",
    "onJoiningTeam",
    "onHttpResponse",
    "onExpiredFlag",
    "onApplyingFeature",
    "onRobloxChannel",
    "onGameAudioDeviceAvailable",
    "onPluginLoading",
    "onRobloxPublishing",
    "onRobloxCrash",
    "onBloxstrapSDK",
    "onRobloxAudioDeviceStopRecording",
    "onRobloxAudioDeviceStartRecording",
    "onRobloxLauncherDestroyed",
    "onPlayTestDisconnected",
    "onGameLog",
    "onGameError",
    "onGameWarning",
    "onRobloxOutput",
    "onRobloxError",
    "onRobloxWarning",
    "onTelemetryLog",
    "onRobloxAppStart",
    "onOtherRobloxLog",
    "onClosingGame",
    "onGameLoaded",
    "onLostConnection",
    "onTeamCreateConnect",
    "onTeamCreateDisconnect",
    "onCloudPlugins",
    "onPluginUnloading",
    "onRobloxSaved",
    "onNewStudioLaunching",
    "onStudioInstallerLaunched",
    "onStudioLoginSuccess",
    "onWatchdogReconnection",
    "onWatchdogCheckReconnect"
]
roblox_event_info = {
    # 0 = Safe, 1 = Caution, 2 = Warning, 3 = Dangerous
    "onRobloxExit": {"message": ts("Allow detecting when Roblox closes"), "level": 0, "robloxEvent": True}, 
    "onRobloxLog": {"message": ts("Allow detecting every Roblox event"), "level": 3, "robloxEvent": True},
    "onRobloxSharedLogLaunch": {"message": ts("Allow detecting when Roblox was closed by the module due to a shared launch"), "level": 2, "robloxEvent": True},
    "onRobloxLauncherDestroyed": {"message": ts("Allow detecting when the Roblox Launcher is destroyed"), "level": 0, "robloxEvent": True},
    "onRobloxAppStart": {"message": ts("Allow detecting when Roblox starts"), "level": 0, "robloxEvent": True}, 
    "onRobloxAppLoginFailed": {"message": ts("Allow detecting when Roblox logging in fails"), "level": 0, "robloxEvent": True},
    "onRobloxPassedUpdate": {"message": ts("Allow detecting when Roblox passes update checks"), "level": 0, "robloxEvent": True}, 
    "onBloxstrapSDK": {"message": ts("Allow detecting when BloxstrapRPC is triggered"), "level": 1, "robloxEvent": True}, 
    "onLoadedFFlags": {"message": ts("Allow detecting when FFlags are loaded"), "level": 0, "robloxEvent": True}, 
    "onSaveRobloxChannel": {"message": ts("Allow detecting when Roblox Channel is saved"), "level": 1, "robloxEvent": True},
    "onUserLogin": {"message": ts("Allow detecting when the user is logged on"), "level": 1, "robloxEvent": True},
    "onWebSocketFailing": {"message": ts("Allow detecting when the Roblox websocket is loose and about to disconnect"), "level": 1, "robloxEvent": True},
    "onHttpResponse": {"message": ts("Allow detecting when Roblox HttpResponses are ran"), "level": 2, "robloxEvent": True}, 
    "onOtherRobloxLog": {"message": ts("Allow detecting when Unknown Roblox Handlers are detected"), "level": 3, "robloxEvent": True},
    "onRobloxCrash": {"message": ts("Allow detecting when Roblox crashes"), "level": 1, "robloxEvent": True},
    "onRobloxChannel": {"message": ts("Allow detecting the current Roblox channel"), "level": 0, "robloxEvent": True},
    "onRobloxTerminateInstance": {"message": ts("Allow detecting when Roblox closes an extra window."), "level": 1, "robloxEvent": True},
    "onGameLog": {"message": ts("Allow getting Roblox game log messages"), "level": 2, "robloxEvent": True}, 
    "onGameWarning": {"message": ts("Allow getting Roblox game warning log messages"), "level": 2, "robloxEvent": True}, 
    "onGameError": {"message": ts("Allow getting Roblox game error log messages"), "level": 2, "robloxEvent": True}, 
    "onRobloxOutput": {"message": ts("Allow getting Roblox log messages"), "level": 2, "robloxEvent": True}, 
    "onRobloxWarning": {"message": ts("Allow getting Roblox warning log messages"), "level": 2, "robloxEvent": True}, 
    "onRobloxError": {"message": ts("Allow getting Roblox error log messages"), "level": 2, "robloxEvent": True}, 
    "onGameStart": {"message": ts("Allow getting Job ID, Place ID and Roblox IP"), "level": 2, "robloxEvent": True}, 
    "onGameLoading": {"message": ts("Allow detecting when loading any server"), "level": 1, "robloxEvent": True}, 
    "onGameLoadingNormal": {"message": ts("Allow detecting when loading public server"), "level": 1, "robloxEvent": True}, 
    "onGameLoadingPrivate": {"message": ts("Allow detecting when loading private server"), "level": 2, "robloxEvent": True}, 
    "onGameLoadingReserved": {"message": ts("Allow detecting when loading reserved server"), "level": 2, "robloxEvent": True},
    "onGameLoadingParty": {"message": ts("Allow detecting when loading party"), "level": 1, "robloxEvent": True}, 
    "onRobloxVoiceChatMute": {"message": ts("Detect when you mute your microphone during your Roblox Voice Chat"), "level": 1, "robloxEvent": True}, 
    "onRobloxVoiceChatUnmute": {"message": ts("Detect when you unmute your microphone during your Roblox Voice Chat"), "level": 1, "robloxEvent": True}, 
    "onRobloxVoiceChatStart": {"message": ts("Detect when Voice Chats on the client start"), "level": 1, "robloxEvent": True}, 
    "onRobloxVoiceChatLeft": {"message": ts("Detect when Voice Chats on the client end"), "level": 1, "robloxEvent": True},
    "onRobloxAudioDeviceStartRecording": {"message": ts("Allow detecting when a game audio device starts recording"), "level": 1, "robloxEvent": True},
    "onRobloxAudioDeviceStopRecording": {"message": ts("Allow detecting when a game audio device stops recording"), "level": 1, "robloxEvent": True},
    "onGameAudioDeviceAvailable": {"message": ts("Allow detecting when a new game audio device is available"), "level": 1, "robloxEvent": True},
    "onGameUDMUXLoaded": {"message": ts("Allow detecting when Roblox Server IPs are loaded"), "level": 2, "robloxEvent": True}, 
    "onGameTeleport": {"message": ts("Allow detecting when you teleport places"), "level": 1, "robloxEvent": True}, 
    "onGameTeleportFailed": {"message": ts("Allow detecting when teleporting fails"), "level": 1, "robloxEvent": True}, 
    "onGameJoinInfo": {"message": ts("Allow getting join info for a game"), "level": 2, "robloxEvent": True}, 
    "onGameJoined": {"message": ts("Allow detecting when Roblox loads a game fully"), "level": 0, "robloxEvent": True}, 
    "onGameLeaving": {"message": ts("Allow detecting when you leave a game"), "level": 0, "robloxEvent": True}, 
    "onGameDisconnected": {"message": ts("Allow detecting when you disconnect from a game"), "level": 0, "robloxEvent": True},
    "onWatchdogReconnection": {"message": ts("Allow detecting when watchdog was reconnected"), "level": 0, "robloxEvent": True},
    "onWatchdogCheckReconnect": {"message": ts("Allow detecting when watchdog check is performed"), "level": 0, "robloxEvent": True},
    
    # Roblox Studio Permissions
    "onJoiningTeam": {"message": ts("Allow detecting when you join a team create server"), "level": 1, "robloxEvent": True},
    "onPlayTestStart": {"message": ts("Allow detecting when you started a playtest"), "level": 0, "robloxEvent": True},
    "onStudioLoginSuccess": {"message": ts("Allow detecting when you have logged into studio successfully"), "level": 1, "robloxEvent": True},
    "onOpeningGame": {"message": ts("Allow detecting when you loaded a place/document"), "level": 1, "robloxEvent": True},
    "onExpiredFlag": {"message": ts("Allow detecting when a flag in your studio data has expired"), "level": 1, "robloxEvent": True},
    "onApplyingFeature": {"message": ts("Allow detecting when a feature in your studio data is loading"), "level": 1, "robloxEvent": True},
    "onPluginLoading": {"message": ts("Allow detecting when a plugin is loading"), "level": 1, "robloxEvent": True},
    "onRobloxPublishing": {"message": ts("Allow detecting when you are publishing the game"), "level": 1, "robloxEvent": True},
    "onPlayTestDisconnected": {"message": ts("Allow detecting when you disconnect from playtesting."), "level": 1, "robloxEvent": True},
    "onTelemetryLog": {"message": ts("Allow detecting studio log information."), "level": 2, "robloxEvent": True},
    "onClosingGame": {"message": ts("Allow detecting when you close a place/document"), "level": 1, "robloxEvent": True},
    "onGameLoaded": {"message": ts("Allow detecting when you fully load a game"), "level": 1, "robloxEvent": True},
    "onLostConnection": {"message": ts("Allow detecting when you disconnect due to lost connection in a Studio server"), "level": 1, "robloxEvent": True},
    "onCloudPlugins": {"message": ts("Allow detecting loading plugins from the web."), "level": 1, "robloxEvent": True},
    "onTeamCreateConnect": {"message": ts("Allow detecting when you connect to a team connect server."), "level": 1, "robloxEvent": True},
    "onTeamCreateDisconnect": {"message": ts("Allow detecting when you disconnect to a team connect server."), "level": 1, "robloxEvent": True},
    "onPluginUnloading": {"message": ts("Allow detecting when a plugin is unloading"), "level": 1, "robloxEvent": True},
    "onRobloxSaved": {"message": ts("Allow detecting when Roblox has saved to Roblox"), "level": 1, "robloxEvent": True},
    "onNewStudioLaunching": {"message": ts("Allow detecting when a new Roblox Studio window is created"), "level": 1, "robloxEvent": True}
}
roblox_bundle_files = {
    # This list is from Bloxstrap converted to Python
    "RobloxApp.zip": "/",
    "Libraries.zip": "/",
    "redist.zip": "/",
    "shaders.zip": "/shaders",
    "ssl.zip": "/ssl",
    "WebView2.zip": "/",
    "WebView2RuntimeInstaller.zip": "/WebView2RuntimeInstaller",
    "content-avatar.zip": "/content/avatar",
    "content-configs.zip": "/content/configs",
    "content-fonts.zip": "/content/fonts",
    "content-sky.zip": "/content/sky",
    "content-sounds.zip": "/content/sounds",
    "content-textures2.zip": "/content/textures",
    "content-models.zip": "/content/models",
    "content-textures3.zip": "/PlatformContent/pc/textures",
    "content-terrain.zip": "/PlatformContent/pc/terrain",
    "content-platform-fonts.zip": "/PlatformContent/pc/fonts",
    "content-platform-dictionaries.zip": "/PlatformContent/pc/shared_compression_dictionaries",
    "extracontent-luapackages.zip": "/ExtraContent/LuaPackages",
    "extracontent-translations.zip": "/ExtraContent/translations",
    "extracontent-models.zip": "/ExtraContent/models",
    "extracontent-textures.zip": "/ExtraContent/textures",
    "extracontent-places.zip": "/ExtraContent/places"
}
roblox_studio_bundle_files = {
    # This list is from Bloxstrap converted to Python
    "redist.zip": "/",
    "ApplicationConfig.zip": "/ApplicationConfig",
    "BuiltInPlugins.zip": "/BuiltInPlugins",
    "BuiltInStandalonePlugins.zip": "/BuiltInStandalonePlugins",
    "Plugins.zip": "/Plugins",
    "Qml.zip": "/Qml",
    "StudioFonts.zip": "/StudioFonts",
    "WebView2.zip": "/",
    "WebView2RuntimeInstaller.zip": "/WebView2RuntimeInstaller",
    "RobloxStudio.zip": "/",
    "Libraries.zip": "/",
    "LibrariesQt5.zip": "/",
    "RibbonConfig.zip": "/RibbonConfig",
    "content-avatar.zip": "/content/avatar",
    "content-configs.zip": "/content/configs",
    "content-fonts.zip": "/content/fonts",
    "content-models.zip": "/content/models",
    "content-qt_translations.zip": "/content/qt_translations",
    "content-sky.zip": "/content/sky",
    "content-sounds.zip": "/content/sounds",
    "shaders.zip": "/shaders",
    "ssl.zip": "/ssl",
    "content-textures2.zip": "/content/textures",
    "content-textures3.zip": "/content/textures",
    "content-studio_svg_textures.zip": "/content/studio_svg_textures",
    "content-terrain.zip": "/PlatformContent/pc/terrain",
    "content-platform-fonts.zip": "/PlatformContent/pc/fonts",
    "content-api-docs.zip": "/content/api_docs",
    "extracontent-scripts.zip": "/ExtraContent/scripts",
    "extracontent-luapackages.zip": "/ExtraContent/LuaPackages",
    "extracontent-translations.zip": "/ExtraContent/translations",
    "studiocontent-models.zip": "/StudioContent/models",
    "studiocontent-textures.zip": "/StudioContent/textures",
    "extracontent-models.zip": "/ExtraContent/models",
    "extracontent-textures.zip": "/ExtraContent/textures"
}
roblox_download_locations = {
    "setup.rbxcdn.com": 0
}
disconnect_code_list = {
    "103": "The Roblox experience you are trying to join is currently not available.",
    "256": "Developer has shut down all game servers or game server has shut down for other reasons, please reconnect.",
    "260": "There was a problem receiving data, please reconnect.",
    "261": "Error while receiving data, please reconnect.",
    "262": "There was a problem sending data, please reconnect.",
    "264": "Same account launched experience from different device. Leave the experience from the other device and try again.",
    "266": "Your connection timed out. Check your internet connection and try again.",
    "267": "You were kicked from this experience.",
    "268": "You have been kicked due to unexpected client behavior.",
    "270": "Cannot join game instance because there are no active game instances.",
    "271": "You have been kicked by server, please reconnect.",
    "272": "Lost connection due to an error.",
    "273": "Same account launched experience from different device. Reconnect if you prefer to use this device.",
    "274": "The experience's developer has temporarily shut down the experience server. Please try again.",
    "275": "Roblox has shut down the server for maintenance. Please try again.",
    "276": "Teleport failed due to an unexpected error.",
    "277": "Please check your internet connection and try again.",
    "278": "You were disconnected for being idle 20 minutes.",
    "279": "Failed to connect to the Game. (ID = 17: Connection attempt failed.)",
    "280": "Your version of Roblox may be out of date. Please update Roblox and try again.",
    "282": "Disconnected from game, please reconnect.",
    "284": "A fatal error occurred while running this game.",
    "285": "Client/User issued disconnect.",
    "286": "Your device does not have enough memory to run this experience. Exit back to the app.",
    "287": "Disconnected from server. The server has shut down.",
    "288": "Disconnected from server. The server has shut down.",
    "291": "Player has been removed from the DataModel.",
    "292": "Your device's memory is low. Leaving now will preserve your state and prevent Roblox from crashing.",
    "403": "An error was encountered during authentication. Please try again.",
    "429": "You are making too many requests. Please wait and try again.",
    "517": "This game is currently unavailable. Please try again later.",
    "522": "The user you attempted to join has left the game.",
    "523": "The status of the experience has changed and you no longer have access. Please try again later.",
    "524": "You do not have permission to join this experience.",
    "525": "The server is currently busy. Please try again.",
    "528": "Your party is too large to join this experience. Try joining a different experience.",
    "529": "A Http error has occurred. Please close the client and try again.",
    "533": "Your privacy settings prevent you from joining this server.",
    "600": "You were banned from this experience by the creator.",
    "610": "Unable to join game instance.",
    "769": "Teleport failed. Unknown exception.",
    "770": "Game's root place is not active.",
    "772": "Teleport failed. Server is full.",
    "773": "Teleport failed. Attempted to teleport to a place that is restricted.",
    "774": "Teleport failed. The server is currently unavailable."
}
roblox_player_event_names_set = frozenset(roblox_player_event_names)
roblox_studio_event_names_set = frozenset(roblox_studio_event_names)

# Roblox Handling Classes
class WatchdogLineResponse():
    __slots__ = ("code", "data")
    code: typing.Optional[int]
    data: typing.Any
    def __init__(self, code: typing.Optional[int]=None, data: typing.Any=None): self.code = code; self.data = data
    class EndRoblox():
        __slots__ = ()
        code=0; data=None
    class EndWatchdog():
        __slots__ = ()
        code=1; data=None
    class ReconnectWatchdog():
        __slots__ = ()
        code=2; data=None
    class NormalResponse():
        __slots__ = ()
        code=3; data=None
    class ReconnectOrCloseWatchdog():
        __slots__ = ()
        code=4; data=None
_RESP_NORMAL = WatchdogLineResponse.NormalResponse()
_RESP_RECONNECT = WatchdogLineResponse.ReconnectWatchdog()
_RESP_RECONNECT_OR_CLOSE = WatchdogLineResponse.ReconnectOrCloseWatchdog()
class InvalidRobloxHandlerException(Exception):
    def __init__(self): super().__init__("Please make sure you're providing the RobloxManager.Handler class!")
class RobloxInstance():
    REGEX_JOIN_GAME = _LazyRegex(r"'([a-f0-9-]+)' place (\d+) at (\d+(?:\.\d+\.\d+\.\d+)?)")
    REGEX_TEAM_CREATE = _LazyRegex(r"([a-f0-9-]+) place (\d+) at \((\d+\.\d+\.\d+\.\d+)\):(\d+)")
    REGEX_SAVE_CHANNEL = _LazyRegex(r"\[FLog::Output\] Saved channel '(?P<channel>[^']*)' to '(?P<name>[^']*)' for baseUrl '(?P<baseUrl>[^']*)'")
    REGEX_CLOUD_PLUGINS = _LazyRegex(r'\[([\d,\s]+)\]')
    REGEX_UDMUX = _LazyRegex(r"UDMUX Address = (?P<udmux_address>[^\s]+), Port = (?P<udmux_port>[^\s]+) \| RCC Server Address = (?P<rcc_address>[^\s]+), Port = (?P<rcc_port>[^\s]+)")
    REGEX_CONNECTING = _LazyRegex(r"Connecting to (?P<udmux_address>[^\s]+):(?P<udmux_port>[^\s]+)")
    REGEX_REDUNDANT_FLAG = _LazyRegex(r"Redundant Flag ID:\s+([\w\d_]+)")
    REGEX_OPEN_PLACE_ID = _LazyRegex(r"identifier\s*=\s*(.+?)\)")
    REGEX_OPEN_PLACE_FALLBACK = _LazyRegex(r"(?:[a-zA-Z]:\\|\/)(?:[^\/\\\n]+[\/\\])*[^\/\\\n]+")
    REGEX_HTTP_RESPONSE = _LazyRegex(
        r'(?P<timestamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z),(?P<elapsed_time>\d+\.\d+),(?P<unknown>\w+),'
        r'(?P<unknown2>\d+)\s*\[(?P<log_level>[^\]]+)\]\s*(?P<http_response>HttpResponse\(#\d+ 0x[\da-fA-F]+\))\s*'
        r'time:(?P<response_time>\d+\.\d+)ms\s*\(net:(?P<net_time>\d+\.\d+)ms\s*callback:(?P<callback_time>\d+\.\d+)ms\s*'
        r'timeInRetryQueue:(?P<retry_queue_time>\d+\.\d+)ms\)\s*error:(?P<error_code>\d+)\s*message:(?P<error_message>[^\s]+):\s*'
        r'(?P<error_details>.+)\s*ip:\s*external:(?P<external_ip>\d+)\s*numberOfTimesRetried:(?P<retries>\d+)'
    )
    REGEX_DNS_RESOLVE = _LazyRegex(r'DnsResolve\s+url:\s*\{\s*"(https://[^"]+)"\s*\}')
    REGEX_BETA_FEATURE = _LazyRegex(r"beta feature id (\w+)")
    REGEX_CHANNEL = _LazyRegex(r"\[FLog::ClientRunInfo\] The channel is (?P<channel>[^\s]+)")
    REGEX_AUDIO_DEVICE = _LazyRegex(r"\[FLog::Audio\] InputDevice (?P<device_index>\d+): (?P<device_name>[^()]+)\(\{(?P<device_id>[0-9a-fA-F-]+)\}\) (?P<connections>\d+/\d+/\d+)")
    REGEX_PLUGIN_LOADING = _LazyRegex(r"plugin '([\w\d_]+)'\s+in datamodel (\w+)")
    REGEX_SIGNALR_ERROR = _LazyRegex(r"\[DFLog::SignalRCoreError\] ID: (?P<id_number>[^']*) Disconnected - Websocket error: (?P<error_message_1>[^']*) - err: (?P<error_message_2>[^']*)")
    REGEX_SERVER_ID = _LazyRegex(r'serverId:\s*(\d{1,3}(?:\.\d{1,3}){3})\|(\d+)')
    __slots__ = ("main_handler", "pid", "debug_mode", "allow_other_logs", "created_mutex", "await_log_creation", "one_threaded", "daemon", "clean_logs", "__events__", "log_file", "watchdog_started", "ended_process", "disconnect_cooldown", "end_tracking", "connected_to_game", "validating_disconnect", "loading_existing_logs", "roblox_starter_launched", "is_studio", "await_log_creation_attempts", "audio_focused", "_watchdog_thread", "_await_roblox_closing_thread", "_has_catchall", "_has_audio_dev", "_has_player_nontag", "_has_other_log")

    def __init__(self, main_handler, pid: str="", log_file: str="", debug_mode: bool=False, allow_other_logs: bool=False, await_log_creation: bool=False, created_mutex: bool=False, studio: bool=False, one_threaded: bool=True, daemon: bool=False, start_watchdog: bool=True, clean_logs: bool=False):
        if not isinstance(main_handler, Handler): raise InvalidRobloxHandlerException()
        self.main_handler = main_handler
        self.is_studio = bool(studio)
        self.pid = pid or self.main_handler.getLatestOpenedRobloxPid(studio=self.is_studio)
        self.debug_mode = bool(debug_mode)
        self.allow_other_logs = bool(allow_other_logs)
        self.created_mutex = bool(created_mutex)
        self.await_log_creation = bool(await_log_creation)
        self.one_threaded = bool(one_threaded)
        self.daemon = bool(daemon)
        self.clean_logs = bool(clean_logs)
        self.__events__ = defaultdict(list)
        self.log_file = log_file if log_file and os.path.exists(log_file) else ""
        self.watchdog_started = False
        self.ended_process = False
        self.disconnect_cooldown = False
        self.end_tracking = False
        self.connected_to_game = False
        self.validating_disconnect = False
        self.loading_existing_logs = False
        self.roblox_starter_launched = False
        self.audio_focused = False
        self.await_log_creation_attempts = 0
        self._watchdog_thread = None
        self._await_roblox_closing_thread = None
        self._has_catchall = False
        self._has_audio_dev = False
        self._has_player_nontag = False
        self._has_other_log = False
        if start_watchdog: self.startActivityTracking()
    def _updateListenerFlags(self):
        ev = self.__events__
        self._has_catchall = bool(ev.get("onRobloxLog"))
        self._has_other_log = bool(ev.get("onOtherRobloxLog"))
        self._has_audio_dev = bool(ev.get("onRobloxAudioDeviceStopRecording") or ev.get("onRobloxAudioDeviceStartRecording") or ev.get("onRobloxVoiceChatMute") or ev.get("onRobloxVoiceChatUnmute"))
        self._has_player_nontag = bool(ev.get("onGameLoadingNormal") or ev.get("onGameLoadingPrivate") or ev.get("onGameLoadingReserved") or ev.get("onGameLoadingParty") or ev.get("onGameTeleport") or ev.get("onGameJoinInfo") or ev.get("onRobloxVoiceChatLeft") or ev.get("onRobloxVoiceChatStart") or ev.get("onGameTeleportFailed") or ev.get("onRobloxTerminateInstance"))
    def awaitRobloxClosing(self):
        if not self.pid or not str(self.pid).isdigit():
            self.ended_process = True
            return
        psutil_mod = _getPsutil()
        try: proc = psutil_mod.Process(int(self.pid))
        except (psutil_mod.NoSuchProcess, psutil_mod.AccessDenied, ValueError):
            self.ended_process = True
            return
        while not self.end_tracking and not self.ended_process:
            try:
                proc.wait(timeout=1.0)
                self.ended_process = True
                break
            except psutil_mod.TimeoutExpired: continue
            except (psutil_mod.NoSuchProcess, psutil_mod.AccessDenied, psutil_mod.ZombieProcess):
                self.ended_process = True
                break
        self.ended_process = True
    def _getValidEventSet(self): return roblox_studio_event_names_set if self.is_studio else roblox_player_event_names_set
    def setRobloxEventCallback(self, eventName: robloxInstanceTotalLiteralEventNames, eventCallback: typing.Callable[[typing.Any], None]):
        if not callable(eventCallback) or eventName not in self._getValidEventSet(): return
        self.__events__[eventName] = [eventCallback]
        self._updateListenerFlags()
        if not self.watchdog_started: self.startActivityTracking()
    def addRobloxEventCallback(self, eventName: robloxInstanceTotalLiteralEventNames, eventCallback: typing.Callable[[typing.Any], None]):
        if not callable(eventCallback) or eventName not in self._getValidEventSet(): return
        self.__events__[eventName].append(eventCallback)
        self._updateListenerFlags()
        if not self.watchdog_started: self.startActivityTracking()
    def getWindowsOpened(self) -> typing.List["RobloxWindow"]:
        if not self.pid or not self.pid.isdigit(): return []
        pid_int = int(self.pid)
        try:
            if main_os == "Windows":
                w_gui = _getWin32Module("win32gui")
                w_proc = _getWin32Module("win32process")
                system_windows = []
                def callback(hwnd, _):
                    if w_gui.IsWindowVisible(hwnd):
                        _, window_pid = w_proc.GetWindowThreadProcessId(hwnd)
                        if window_pid == pid_int: system_windows.append(hwnd)
                w_gui.EnumWindows(callback, None)
                return [RobloxWindow(self.pid, hwnd, self.main_handler) for hwnd in system_windows]
            elif main_os == "Darwin":
                copy_fn, opt_screen = _getQuartzCG()
                system_windows = copy_fn(opt_screen, 0)
                return [
                    RobloxWindow(self.pid, win, self.main_handler)
                    for win in system_windows
                    if win and win.get("kCGWindowOwnerPID") == pid_int
                ]
        except Exception: pass
        return []
    def clearRobloxEventCallbacks(self, eventName: robloxInstanceTotalLiteralEventNames=""):
        if not eventName: self.__events__.clear()
        else: self.__events__.pop(eventName, None)
        self._updateListenerFlags()
    def endInstance(self): self.main_handler.endRoblox(pid=self.pid, studio=self.is_studio)
    def parseGameTicket(self, line: str) -> dict:
        url_start = line.find("URL: ") + 5
        body_start = line.find("BODY: ")
        if body_start == -1: body_start = line.find("Body: ")
        url = line[url_start:body_start].strip()
        body_json_str = line[body_start + 6:].strip()
        try: body = json.loads(body_json_str)
        except json.JSONDecodeError: body = None
        return {"url": url, "data": body}
    def parseTeleportTicket(self, ticket: str):
        import urllib.parse
        try: base_cleaned = urllib.parse.unquote(ticket).replace(" ", "").replace("\n", "")
        except Exception: return None
        for suffix in ('', '}', '"}', '""}', ':""}'):
            try:
                ticket_json = json.loads(base_cleaned + suffix)
                if ticket_json:
                    return {
                        "placeId": ticket_json.get("PlaceId"),
                        "jobId": ticket_json.get("GameId"),
                        "username": ticket_json.get("UserName"),
                        "userId": ticket_json.get("UserId"),
                        "displayName": ticket_json.get("DisplayName"),
                        "universeId": ticket_json.get("UniverseId"),
                        "isTeleport": ticket_json.get("IsTeleport"),
                        "followUserId": ticket_json.get("FollowUserId")
                    }
            except Exception: continue
        return None
    def parseUgcExperienceController(self, json_obj: typing.Dict[str, typing.Any]):
        ticket_url = json_obj.get("joinScriptUrl")
        if ticket_url:
            import urllib.parse
            parsed_url = urllib.parse.urlparse(ticket_url)
            query_params = urllib.parse.parse_qs(parsed_url.query)
            ticket = query_params.get("ticket", [None])[0]
            if ticket:
                ticket = ticket.split(',"MatchmakingDecisionId"', 1)[0]
                extracted = self.parseTeleportTicket(ticket)
                if extracted: return extracted
        return {
            "placeId": None,
            "jobId": json_obj.get("jobId"),
            "username": None, "userId": None, "displayName": None,
            "universeId": None, "isTeleport": None, "followUserId": None
        }
    def _newestFileWithCtime(self, path: str):
        target = "Studio" if self.is_studio else "Player"
        best_path = None
        best_ctime = -1.0
        try:
            with os.scandir(path) as entries:
                for entry in entries:
                    if not entry.is_file(): continue
                    if target not in entry.name: continue
                    ct = entry.stat().st_ctime
                    if ct > best_ctime:
                        best_ctime = ct
                        best_path = entry.path
            if best_path: return best_path, best_ctime
        except OSError: pass
        return None, -1.0
    def newestFile(self, path: str): return self._newestFileWithCtime(path)[0]
    def getAvailableEventNames(self): return roblox_studio_event_names if self.is_studio else roblox_player_event_names
    def fileCreatedRecently(self, file_path: str):
        try: return (time.time() - os.path.getctime(file_path)) <= 10
        except OSError: return False
    def getLatestLogFile(self, log_creation_awaiting: bool=False):
        if not log_creation_awaiting: self.await_log_creation_attempts = 0
        if main_os == "Darwin": logs_path = os.path.join(user_folder, "Library", "Logs", "Roblox")
        elif main_os == "Windows": logs_path = os.path.join(windows_dir, "logs")
        else: logs_path = os.path.join(getUserFolder(), "Roblox", "logs")
        makedirs(logs_path)
        rm_log_json = os.path.join(logs_path, "RMLogFiles.json")
        cached_rm_stat = None
        logs_attached = []
        logs_attached_set = set()
        while True:
            main_log, main_ctime = self._newestFileWithCtime(logs_path)
            if not main_log or not main_log.endswith(".log"):
                time.sleep(0.5)
                continue
            if not self.await_log_creation:
                printDebugMessage(self.debug_mode, f"Successfully found log file. Returning with: {main_log}")
                return main_log
            try:
                st = os.stat(rm_log_json)
                sig = (st.st_mtime, st.st_size)
                if sig != cached_rm_stat:
                    with open(rm_log_json, "r", encoding="utf-8") as f: logs_attached = json.load(f)
                    logs_attached_set = set(logs_attached)
                    cached_rm_stat = sig
            except FileNotFoundError:
                if cached_rm_stat is not None:
                    logs_attached = []
                    logs_attached_set = set()
                    cached_rm_stat = None
            except Exception:
                logs_attached = []
                logs_attached_set = set()
                cached_rm_stat = None
            if self.await_log_creation_attempts < 30:
                if main_ctime >= 0.0 and (time.time() - main_ctime) <= 10:
                    if main_log in logs_attached_set:
                        time.sleep(0.5)
                        self.await_log_creation_attempts += 1
                        printDebugMessage(self.debug_mode, f"Log file is already used in an another Roblox Instance ({self.await_log_creation_attempts}/30)")
                        continue
                    logs_attached.append(main_log)
                    with open(rm_log_json, "w", encoding="utf-8") as f: json.dump(logs_attached, f, indent=4)
                    printDebugMessage(self.debug_mode, f"Successfully found log file ({self.await_log_creation_attempts}/30). Returning with: {main_log}")
                    return main_log
                else:
                    time.sleep(0.5)
                    self.await_log_creation_attempts += 1
                    printDebugMessage(self.debug_mode, f"Awaiting Log Creation ({self.await_log_creation_attempts}/30)")
                    continue
            else:
                if main_log not in logs_attached_set:
                    logs_attached.append(main_log)
                    with open(rm_log_json, "w", encoding="utf-8") as f: json.dump(logs_attached, f, indent=4)
                printDebugMessage(self.debug_mode, f"Unable to find a new file within 15 seconds ({self.await_log_creation_attempts}/30). Returning with: {main_log}")
                return main_log
    def cleanLogs(self, log_file: typing.Optional[str]=None):
        if log_file is None: log_file = self.log_file
        if not log_file: return
        printDebugMessage(self.debug_mode, "Cleaning logs from session..")
        tmp_path = log_file + ".tmp"
        try:
            current_log = ""
            with open(log_file, "r", encoding="utf-8", errors="ignore") as src, open(tmp_path, "w", encoding="utf-8", errors="ignore") as dst:
                for line in src:
                    f_index = line.find("[F")
                    if f_index != -1:
                        filtered_line = line[f_index:]
                        if (filtered_line == current_log or
                            "[FLog::WndProcessCheck]" in filtered_line or
                            "Calling mi_collect" in filtered_line or
                            "[FLog::FMOD] FMOD API error" in filtered_line):
                            continue
                        current_log = filtered_line
                    dst.write(line)
            try: os.replace(tmp_path, log_file)
            except OSError:
                with open(tmp_path, "r", encoding="utf-8", errors="ignore") as rf, open(log_file, "w", encoding="utf-8", errors="ignore") as wf: wf.write(rf.read())
                if os.path.exists(tmp_path): os.remove(tmp_path)
        except Exception as e:
            if os.path.exists(tmp_path):
                try: os.remove(tmp_path)
                except OSError: pass
            printDebugMessage(self.debug_mode, f"Failed to clean logs: {e}")
    def handleLogEvent(self, event: "WatchdogLineResponse"):
        if event:
            code = event.code
            if code == 0:
                if self.clean_logs: pip_class.startThread(func=self.cleanLogs)
                return True
            elif code == 1:
                self.ended_process = True
            elif code == 2:
                self.watchdog_started = False
                self.log_file = ""
                self.submitEvent("onWatchdogReconnection", None, isLine=False)
                self.startActivityTracking()
            elif code == 4:
                found_log = self.log_file
                self.watchdog_started = False
                self.log_file = ""
                self.submitEvent("onWatchdogCheckReconnect", None, isLine=False)
                main_log = self.getLatestLogFile() if not self.log_file else self.log_file
                self.log_file = main_log
                if found_log != main_log: self.startActivityTracking()
        return False
    def handleLogLine(self, line: str=""):
        ev = self.__events__
        is_studio = self.is_studio
        want_all = self.debug_mode or self._has_catchall

        # O(1) tag extraction
        tag = ""
        lb = line.find("[")
        if lb != -1:
            rb = line.find("]", lb + 1)
            if rb != -1:
                tag = line[lb + 1:rb]
                if not (tag.startswith("FLog::") or tag.startswith("DFLog::") or tag == "telemetryLog"):
                    f_idx = line.find("[FLog::", rb + 1)
                    d_idx = line.find("[DFLog::", rb + 1)
                    t_idx = line.find("[telemetryLog]", rb + 1)
                    alt = -1
                    for cand in (f_idx, d_idx, t_idx):
                        if cand != -1 and (alt == -1 or cand < alt): alt = cand
                    if alt != -1:
                        alt_rb = line.find("]", alt + 1)
                        if alt_rb != -1: tag = line[alt + 1:alt_rb]

        # Tier 1: Most frequent high-priority tagged categories
        if tag == "FLog::Output":
            if "LoadClientSettingsFromLocal" in line: self.submitEvent("onLoadedFFlags", data=line, isLine=True)
            elif "! Joining game" in line:
                match = self.REGEX_JOIN_GAME.search(line)
                if match:
                    data = {"jobId": match.group(1), "placeId": match.group(2), "ip": match.group(3)}
                    self.submitEvent("onPlayTestStart" if is_studio else "onGameStart", data, isLine=False)
                    if not is_studio: self.connected_to_game = True
            elif "Saved channel" in line:
                match = self.REGEX_SAVE_CHANNEL.search(line)
                if match:
                    data = match.groupdict()
                    if data["channel"] in ("production", ""): data["channel"] = "LIVE"
                    self.submitEvent("onSaveRobloxChannel", data, isLine=False)
                    self.submitEvent("onUserLogin", None, isLine=False)
            elif "About to exit the application, doing cleanup." in line:
                if not self.roblox_starter_launched:
                    self.submitEvent("onRobloxExit", data=line)
                    self.submitEvent("onRobloxSharedLogLaunch", data=line)
                    return _RESP_RECONNECT_OR_CLOSE
                else: self.submitEvent("onRobloxLauncherDestroyed", data=line)
            elif is_studio:
                if "Web returned cloud plugins:" in line:
                    if want_all or ev.get("onCloudPlugins"):
                        match = self.REGEX_CLOUD_PLUGINS.search(line)
                        if match: self.submitEvent("onCloudPlugins", list(map(int, match.group(1).split(','))), isLine=False)
                elif "UpdateUtils::requestInstallerUpdate - Launching Installer for update:" in line: self.submitEvent("onStudioInstallerLaunched", data=line, isLine=True)
                elif "Connecting to " in line:
                    if want_all or ev.get("onGameUDMUXLoaded") or ev.get("onGameJoined"):
                        match = self.REGEX_CONNECTING.search(line)
                        if match:
                            data = match.groupdict()
                            addr = data.get("udmux_address")
                            port = int(data.get("udmux_port"))
                            if addr != "127.0.0.1":
                                self.submitEvent("onGameUDMUXLoaded", {"connected_address": addr, "connected_port": port}, isLine=False)
                                self.submitEvent("onGameJoined", {"ip": addr, "port": port}, isLine=False)
                elif "Calling mi_collect" not in line:
                    if want_all or ev.get("onRobloxOutput"): self.submitEvent("onRobloxOutput", line.rpartition('[FLog::Output] ')[2].strip(), isLine=False)
            elif "Calling mi_collect" not in line:
                if want_all or ev.get("onRobloxOutput"): self.submitEvent("onRobloxOutput", line.rpartition('[FLog::Output] ')[2].strip(), isLine=False)
            return _RESP_NORMAL
        elif tag in ("FLog::CreatorOutput", "FLog::CreatorError", "FLog::CreatorWarning"):
            if tag == "FLog::CreatorOutput":
                if "[BloxstrapRPC]" in line:
                    if want_all or ev.get("onBloxstrapSDK"):
                        json_str = line.rpartition('[BloxstrapRPC] ')[2].strip()
                        try: self.submitEvent("onBloxstrapSDK", json.loads(json_str), isLine=False)
                        except json.JSONDecodeError as e:
                            if is_studio: printDebugMessage(self.debug_mode, str(e))
                elif want_all or ev.get("onGameLog"): self.submitEvent("onGameLog", line.rpartition('[FLog::CreatorOutput] ')[2].strip(), isLine=False)
            elif tag == "FLog::CreatorError":
                if want_all or ev.get("onGameError"): self.submitEvent("onGameError", line.rpartition('[FLog::CreatorError] ')[2].strip(), isLine=False)
            elif tag == "FLog::CreatorWarning":
                if want_all or ev.get("onGameWarning"): self.submitEvent("onGameWarning", line.rpartition('[FLog::CreatorWarning] ')[2].strip(), isLine=False)
            return _RESP_NORMAL
        elif tag == "FLog::Network":
            if "UDMUX Address = " in line:
                if want_all or ev.get("onGameUDMUXLoaded") or (is_studio and ev.get("onGameJoined")):
                    match = self.REGEX_UDMUX.search(line)
                    if match:
                        data = match.groupdict()
                        payload = {
                            "connected_address": data.get("udmux_address"),
                            "connected_port": int(data.get("udmux_port")),
                            "connected_rcc_address": data.get("rcc_address"),
                            "connected_rcc_port": int(data.get("rcc_port"))
                        }
                        self.submitEvent("onGameUDMUXLoaded", payload, isLine=False)
                        if is_studio: self.submitEvent("onGameJoined", {"ip": payload["connected_address"], "port": payload["connected_port"]}, isLine=False)
            elif is_studio and "Client:Disconnect" in line:
                if not self.disconnect_cooldown:
                    self.disconnect_cooldown = True
                    pip_class.delayedThread(func=lambda: setattr(self, 'disconnect_cooldown', False), time=3)
                    self.submitEvent("onPlayTestDisconnected", None, isLine=False)
            elif not is_studio:
                if "serverId:" in line:
                    if want_all or ev.get("onGameJoined"):
                        match = self.REGEX_SERVER_ID.search(line)
                        payload = {"ip": match.group(1), "port": int(match.group(2))} if match else {"ip": "127.0.0.1", "port": 443}
                        self.submitEvent("onGameJoined", payload, isLine=False)
                elif "Sending disconnect with reason" in line or "Time to disconnect replication data:" in line:
                    code = "285" if "Time to disconnect replication data:" in line else line.rpartition(': ')[2].strip()
                    if code.isdigit():
                        main_code = int(code)
                        if not self.disconnect_cooldown:
                            self.disconnect_cooldown = True
                            pip_class.delayedThread(func=lambda: setattr(self, 'disconnect_cooldown', False), time=3)
                            code_message = disconnect_code_list.get(str(main_code), "Unknown")
                            self.submitEvent("onGameDisconnected", {"code": main_code, "message": code_message}, isLine=False)
                            self.connected_to_game = False
                            self.validating_disconnect = True
            return _RESP_NORMAL

        # Tier 2: Audio device substring check (before Error/Warning fallback)
        if (want_all or self._has_audio_dev or self._has_other_log or not tag or tag in ("FLog::Error", "FLog::Warning")) and "RobloxAudioDevice::" in line:
            if "StopRecording" in line: self.submitEvent("onRobloxAudioDeviceStopRecording", data=line, isLine=True)
            elif "StartRecording" in line: self.submitEvent("onRobloxAudioDeviceStartRecording", data=line, isLine=True)
            elif not is_studio:
                if "SetMicrophoneMute true" in line: self.submitEvent("onRobloxVoiceChatMute", data=line, isLine=True)
                elif "SetMicrophoneMute false" in line: self.submitEvent("onRobloxVoiceChatUnmute", data=line, isLine=True)
            return _RESP_NORMAL

        # Tier 3 & 4 & 5: Shared tags + Crash
        if tag == "FLog::ClientRunInfo" and "[FLog::ClientRunInfo] The channel is " in line:
            match = self.REGEX_CHANNEL.search(line)
            if match:
                channel = match.group("channel")
                self.submitEvent("onRobloxChannel", {"channel": "LIVE" if channel == "production" else channel}, isLine=False)
                self.roblox_starter_launched = True
            return _RESP_NORMAL
        elif tag == "FLog::Audio" and "[FLog::Audio] InputDevice" in line:
            if want_all or ev.get("onGameAudioDeviceAvailable"):
                match = self.REGEX_AUDIO_DEVICE.search(line)
                if match:
                    data = match.groupdict()
                    self.submitEvent("onGameAudioDeviceAvailable", {
                        "device_name": data.get("device_name"), "device_uuid": data.get("device_id"),
                        "device_index": int(data.get("device_index")), "connection_divisons": data.get("connections")
                    }, isLine=False)
            return _RESP_NORMAL
        elif tag == "DFLog::HttpTraceError" and "[DFLog::HttpTraceError] HttpResponse(" in line:
            if want_all or ev.get("onHttpResponse"):
                match = self.REGEX_HTTP_RESPONSE.match(line)
                if match:
                    data = match.groupdict()
                    dns_match = self.REGEX_DNS_RESOLVE.search(data.get("error_details") or "")
                    if dns_match:
                        self.submitEvent("onHttpResponse", {
                            "numberOfTimesRetried": data.get("retries"), "url": dns_match.group(1),
                            "error_code": data.get("error_code"), "callback_time": data.get("callback_time"),
                            "response_time": data.get("response_time"), "http_response": data.get("http_response")
                        }, isLine=False)
                    else: self.submitEvent("onHttpResponse", data=line, isLine=True)
                else: self.submitEvent("onHttpResponse", data=line, isLine=True)
            return _RESP_NORMAL
        elif tag == "FLog::WindowsLuaApp" and "[FLog::WindowsLuaApp] Application did receive notification, type(DID_LOG_IN" in line:
            self.submitEvent("onUserLogin", None, isLine=False)
            return _RESP_NORMAL
        elif (tag == "FLog::CrashReportLog" and "[FLog::CrashReportLog] Terminated" in line) or "RBXCRASH:" in line:
            self.submitEvent("onRobloxCrash", data=line, isLine=True)
            if not is_studio: self.connected_to_game = False
            return _RESP_NORMAL
        elif tag == "telemetryLog":
            if is_studio and "TaskNames: " in line and "OpenPlaceSuccess" in line:
                self.submitEvent("onGameLoaded", data=line, isLine=True)
                self.connected_to_game = True
            elif want_all or ev.get("onTelemetryLog"):
                self.submitEvent("onTelemetryLog", data=line.rpartition('[telemetryLog] ')[2].strip(), isLine=False)
            return _RESP_NORMAL
        elif tag == "FLog::RobloxStarter" and "[FLog::RobloxStarter] RobloxStarter destroyed" in line:
            if not self.roblox_starter_launched:
                self.submitEvent("onRobloxExit", data=line)
                self.submitEvent("onRobloxSharedLogLaunch", data=line)
                return _RESP_RECONNECT_OR_CLOSE
            else: self.submitEvent("onRobloxLauncherDestroyed", data=line)
            return _RESP_NORMAL

        # Tier 6: Mode-specific tags
        if is_studio:
            if tag == "FLog::StudioKeyEvents":
                if "open place" in line:
                    if want_all or ev.get("onOpeningGame"):
                        match = self.REGEX_OPEN_PLACE_ID.search(line)
                        if match: self.submitEvent("onOpeningGame", {"place_identifier": match.group(1)}, isLine=False)
                        else:
                            match = self.REGEX_OPEN_PLACE_FALLBACK.findall(line)
                            if match: self.submitEvent("onOpeningGame", {"place_identifier": match[0]}, isLine=False)
                elif "starting Qt main event loop" in line: self.submitEvent("onRobloxAppStart", data=line, isLine=True)
                elif "login [end][success]" in line: self.submitEvent("onStudioLoginSuccess", data=line, isLine=True)
                elif "launching new studio instance" in line: self.submitEvent("onNewStudioLaunching", data=line, isLine=True)
                elif "team create connect (connection accepted)" in line: self.submitEvent("onTeamCreateConnect", data=line, isLine=True)
                elif "team create disconnect" in line: self.submitEvent("onTeamCreateDisconnect", data=line, isLine=True)
            elif tag == "FLog::PluginLoadingEnhanced":
                if "Running plugin" in line:
                    if want_all or ev.get("onPluginLoading"):
                        match = self.REGEX_PLUGIN_LOADING.search(line)
                        if match: self.submitEvent("onPluginLoading", {"plugin_id": match.group(1), "datamodel": match.group(2)}, isLine=False)
                elif "Unloading plugin" in line:
                    if want_all or ev.get("onPluginUnloading"):
                        match = self.REGEX_PLUGIN_LOADING.search(line)
                        if match: self.submitEvent("onPluginUnloading", {"plugin_id": match.group(1), "datamodel": match.group(2)}, isLine=False)
            elif tag == "FLog::StudioTimingLog":
                if "======== Studio Publish Place Times =======" in line: self.submitEvent("onRobloxPublishing", data=line, isLine=True)
                elif "======== Studio Save To Cloud Times =======" in line: self.submitEvent("onRobloxSaved", data=line, isLine=True)
            elif tag == "FLog::TeamCreateJoinPayload" and "[FLog::TeamCreateJoinPayload] Joining game" in line:
                if want_all or ev.get("onJoiningTeam"):
                    match = self.REGEX_TEAM_CREATE.search(line)
                    if match: self.submitEvent("onJoiningTeam", {"jobId": match.group(1), "placeId": match.group(2), "ip": match.group(3), "port": match.group(4)}, isLine=False)
            elif tag == "FLog::Error" and "[FLog::Error] Redundant Flag ID:" in line:
                if want_all or ev.get("onExpiredFlag"):
                    match = self.REGEX_REDUNDANT_FLAG.search(line)
                    if match: self.submitEvent("onExpiredFlag", {"flag_id": match.group(1)}, isLine=False)
            elif tag == "FLog::BetaFeatures" and "[FLog::BetaFeatures] Applying settings for beta feature id" in line:
                if want_all or ev.get("onApplyingFeature"):
                    match = self.REGEX_BETA_FEATURE.search(line)
                    if match: self.submitEvent("onApplyingFeature", {"feature_id": match.group(1)}, isLine=False)
            elif tag == "FLog::RobloxIDEDoc" and "[FLog::RobloxIDEDoc] RobloxIDEDoc::doClose" in line:
                self.submitEvent("onClosingGame", data=line, isLine=True)
                self.connected_to_game = False
            elif tag == "FLog::TeamCreateManager" and "[FLog::TeamCreateManager] Disconnected due to Lost connection" in line:
                self.submitEvent("onLostConnection", data=line, isLine=True)
                self.connected_to_game = False
            elif tag == "FLog::Error" or "[FLog::Error]" in line:
                if want_all or ev.get("onRobloxError"): self.submitEvent("onRobloxError", line.rpartition('[FLog::Error] ')[2].strip(), isLine=False)
            elif (tag == "FLog::Warning" or "[FLog::Warning]" in line) and "WebLogin authentication" not in line and "fetch flag exception" not in line:
                if want_all or ev.get("onRobloxWarning"): self.submitEvent("onRobloxWarning", line.rpartition('[FLog::Warning] ')[2].strip(), isLine=False)
            elif want_all or self._has_other_log: self.submitEvent("onOtherRobloxLog", data=line, isLine=True)
        else:
            check_nontag = want_all or self._has_player_nontag or self._has_other_log or (tag in ("FLog::Error", "FLog::Warning") and bool(ev.get("onRobloxError") or ev.get("onRobloxWarning") or ev.get("onRobloxAppLoginFailed")))
            if check_nontag and "GameJoinUtil::" in line:
                if "initiateTeleportToPlace" in line:
                    res = self.parseGameTicket(line)
                    if res: self.submitEvent("onGameLoadingNormal", res, isLine=False)
                elif "joinGamePostPrivateServer" in line:
                    res = self.parseGameTicket(line)
                    if res: self.submitEvent("onGameLoadingPrivate", res, isLine=False)
                elif "initiateTeleportToReservedServer" in line:
                    res = self.parseGameTicket(line)
                    if res: self.submitEvent("onGameLoadingReserved", res, isLine=False)
            elif tag == "FLog::SingleSurfaceApp":
                if "destroyLuaApp: (stage:LuaApp) blocking:true." in line:
                    if not self.validating_disconnect and not self.audio_focused: return _RESP_RECONNECT
                    self.validating_disconnect = False
                elif "initializeWithAppStarter" in line: self.submitEvent("onRobloxAppStart", data=line, isLine=True)
                elif "launchUGCGameInternal" in line: self.submitEvent("onGameLoading", data=line, isLine=True)
                elif "leaveUGCGameInternal" in line: self.submitEvent("onGameLeaving", data=line, isLine=True)
            elif check_nontag and '"partyId":' in line:
                res = self.parseGameTicket(line)
                if res: self.submitEvent("onGameLoadingParty", res, isLine=False)
            elif tag == "FLog::UgcExperienceController" and "[FLog::UgcExperienceController] UgcExperienceController: doTeleport: joinScriptUrl" in line:
                if want_all or ev.get("onGameTeleport"):
                    ticket_url = line.partition("joinScriptUrl")[2].strip()
                    data = self.parseUgcExperienceController({"joinScriptUrl": ticket_url})
                    self.submitEvent("onGameTeleport", data, isLine=False)
            elif check_nontag and '"jobId":' in line:
                brace_idx = line.find("{")
                json_str = line[brace_idx:] if brace_idx != -1 else line
                json_obj = None
                try: json_obj = json.loads(json_str)
                except ValueError:
                    candidate = json_str + '"}' if json_str.endswith('"') else json_str
                    cleaned = candidate.replace(" ", "").replace("\n", "")
                    try: json_obj = json.loads(cleaned)
                    except ValueError: pass
                if isinstance(json_obj, dict):
                    data = self.parseUgcExperienceController(json_obj)
                    evt = "onGameTeleport" if "joinScriptUrl" in json_obj else "onGameJoinInfo"
                    self.submitEvent(evt, data, isLine=False)
            elif tag == "DFLog::SignalRCoreError" and "[DFLog::SignalRCoreError] ID: " in line and "Disconnected - Websocket error: Failed ws recv" in line:
                if want_all or ev.get("onWebSocketFailing"):
                    match = self.REGEX_SIGNALR_ERROR.search(line)
                    if match and match.group("id_number").isdigit():
                        self.submitEvent("onWebSocketFailing", {
                            "id": int(match.group("id_number")),
                            "err_message_1": match.group("error_message_1"), "err_message_2": match.group("error_message_2")
                        }, isLine=False)
            elif check_nontag and "VoiceChatSession::" in line:
                if "leave" in line and "leaveRequested:1" in line: self.submitEvent("onRobloxVoiceChatLeft", data=line, isLine=True)
                elif "publishStart - JoinProfiling" in line: self.submitEvent("onRobloxVoiceChatStart", data=line, isLine=True)
            elif check_nontag and "raiseTeleportInitFailedEvent" in line: self.submitEvent("onGameTeleportFailed", data=line, isLine=True)
            elif tag == "FLog::UpdateController" and "[FLog::UpdateController] Update check thread: updateRequired FALSE" in line:
                self.submitEvent("onRobloxPassedUpdate", data=line, isLine=True)
            elif check_nontag and "Roblox::terminateWaiter" in line: self.submitEvent("onRobloxTerminateInstance", data=line, isLine=True)
            elif tag == "FLog::AudioFocusManager" and "[FLog::AudioFocusManager] AudioFocusManager::AudioFocusManager() constructor" in line:
                self.audio_focused = True
            elif "[FLog::Warning] WebLogin authentication is failed" in line or "[FLog::Warning] (RobloxPlayerAppDelegate) WebLogin authentication failure" in line or "[FLog::Error] fetch flag exception:" in line:
                self.submitEvent("onRobloxAppLoginFailed", data=line, isLine=True)
            elif (tag == "FLog::Error" or "[FLog::Error]" in line) and "Redundant Flag ID:" not in line:
                if want_all or ev.get("onRobloxError"): self.submitEvent("onRobloxError", line.rpartition('[FLog::Error] ')[2].strip(), isLine=False)
            elif tag == "FLog::Warning" or "[FLog::Warning]" in line:
                if want_all or ev.get("onRobloxWarning"): self.submitEvent("onRobloxWarning", line.rpartition('[FLog::Warning] ')[2].strip(), isLine=False)
            elif want_all or self._has_other_log: self.submitEvent("onOtherRobloxLog", data=line, isLine=True)
        return _RESP_NORMAL
    def submitEvent(self, eventName: str="onUnknownEvent", data: typing.Any=None, isLine: bool=True):
        if eventName != "onRobloxLog":
            if self._has_catchall: self.submitEvent(eventName="onRobloxLog", data={"eventName": eventName, "data": data, "isLine": isLine}, isLine=False)
            if self.debug_mode:
                if isLine:
                    if not (eventName == "onOtherRobloxLog" and not self.allow_other_logs): printDebugMessage(True, f'Event triggered: {eventName}, Line: {data}')
                else:
                    if isinstance(data, str) and (data.startswith("Settings Date timestamp is") or data.startswith("Settings Date header was")):
                        if self.allow_other_logs: printDebugMessage(True, f'Event triggered: {eventName}, Data: {data}')
                    else: printDebugMessage(True, f'Event triggered: {eventName}, Data: {data}')
        callbacks = self.__events__.get(eventName)
        if callbacks:
            for cb in callbacks:
                if self.one_threaded:
                    try: cb(data)
                    except Exception as e: printErrorMessage(e)
                else: pip_class.startThread(cb, self.daemon, data)
    @staticmethod
    def _getCutoffIso(now_ts: float) -> str:
        cutoff_ts = now_ts - 60
        ms = int((cutoff_ts % 1.0) * 1000)
        return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(cutoff_ts)) + f".{ms:03d}"
    @staticmethod
    def _findLogCutoffOffset(file_path: str, cutoff_iso: str) -> int:
        try: size = os.path.getsize(file_path)
        except OSError: return 0
        if size <= 262144: return 0
        cutoff_bytes = cutoff_iso.encode("ascii")
        lo = 0
        hi = size
        with open(file_path, "rb") as bf:
            while lo < hi:
                mid = (lo + hi) // 2
                bf.seek(mid)
                if mid > 0: bf.readline()
                line_start = bf.tell()
                if line_start >= hi:
                    hi = mid
                    continue
                found_ts = None
                for _ in range(8):
                    raw = bf.readline()
                    if not raw: break
                    if len(raw) >= 25 and raw[10] == 84 and raw[23] == 90 and raw[24] == 44:
                        found_ts = raw[:23]
                        break
                if found_ts is None: hi = mid
                elif found_ts <= cutoff_bytes: lo = bf.tell()
                else: hi = mid
        return lo
    def startActivityTracking(self):
        if not self.watchdog_started:
            self.watchdog_started = True
            def watchDog():
                time.sleep(0.5)
                if main_os in ("Darwin", "Windows"):
                    if not self.log_file:
                        self.log_file = self.getLatestLogFile()
                    main_log = self.log_file
                    cutoff_iso = self._getCutoffIso(time.time())
                    start_offset = self._findLogCutoffOffset(main_log, cutoff_iso)
                    with open(main_log, "r", encoding="utf-8", errors="ignore") as file:
                        if start_offset > 0: file.seek(start_offset)
                        self.loading_existing_logs = True
                        for line in file:
                            if self.ended_process:
                                self.submitEvent(eventName="onRobloxExit", data=line)
                                return
                            if len(line) >= 25 and line[24] == "," and line[10] == 'T' and line[23] == 'Z':
                                if line[:23] > cutoff_iso:
                                    res = self.handleLogLine(line)
                                    if self.handleLogEvent(res): break
                            else:
                                res = self.handleLogLine(line)
                                if self.handleLogEvent(res): break
                        if self.clean_logs and not self.ended_process: pip_class.startThread(func=self.cleanLogs)
                        self.loading_existing_logs = False
                        file.seek(0, os.SEEK_END)
                        idle_sleep = 0.01
                        partial = ""
                        while True:
                            try:
                                if self.ended_process:
                                    self.submitEvent(eventName="onRobloxExit", data="")
                                    if self.clean_logs: pip_class.startThread(func=self.cleanLogs)
                                    break
                                chunk = file.read(65536)
                                if not chunk:
                                    time.sleep(idle_sleep)
                                    if idle_sleep < 0.1: idle_sleep = min(0.1, idle_sleep + 0.015)
                                    continue
                                idle_sleep = 0.01
                                if partial:
                                    chunk = partial + chunk
                                    partial = ""
                                if chunk.endswith("\n"): lines = chunk.splitlines(True)
                                else:
                                    lines = chunk.splitlines(True)
                                    partial = lines.pop() if lines else ""
                                stopped = False
                                for line in lines:
                                    if self.ended_process:
                                        self.submitEvent(eventName="onRobloxExit", data=line)
                                        if self.clean_logs: pip_class.startThread(func=self.cleanLogs)
                                        stopped = True
                                        break
                                    res = self.handleLogLine(line)
                                    if self.handleLogEvent(res):
                                        stopped = True
                                        break
                                if stopped: break
                            except Exception: time.sleep(0.5)
            self._watchdog_thread = pip_class.startThread(func=watchDog, daemon=self.daemon)
            self._await_roblox_closing_thread = pip_class.startThread(func=self.awaitRobloxClosing, daemon=self.daemon)
    def requestThreadClosing(self): 
        self.end_tracking = True
        self.ended_process = True
        if self._watchdog_thread and self._watchdog_thread.is_alive(): self._watchdog_thread.join(timeout=1)
        if self._await_roblox_closing_thread and self._await_roblox_closing_thread.is_alive(): self._await_roblox_closing_thread.join(timeout=1)
class RobloxWindow():
    __slots__ = ("pid", "system_handler", "main_handler")
    def __init__(self, pid: str, system_handler: typing.Any, main_handler):
        self.pid = pid
        self.system_handler = system_handler
        self.main_handler: Handler = main_handler
    def focusWindow(self):
        if main_os == "Windows": _getWin32Module("win32gui").SetFocus(self.system_handler)
        elif main_os == "Darwin":
            import subprocess
            subprocess.run(["osascript", "-e", f'tell application "System Events" to set frontmost of (every process whose unix id is {self.pid}) to true'])
    def destroyWindow(self):
        if main_os == "Windows": _getWin32Module("win32gui").DestroyWindow(self.system_handler)
        elif main_os == "Darwin": self.main_handler.endRoblox(pid=str(self.pid))
    def setWindowTitle(self, title: str):
        if main_os == "Windows": _getWin32Module("win32gui").SetWindowText(self.system_handler, title)
        elif main_os == "Darwin": printLog("Setting Window Title is unavailable for macOS.")
    def setWindowIcon(self, icon: str, cache: bool=True):
        if main_os == "Windows":
            if not isinstance(icon, str) or not icon.endswith(".ico"): raise Exception("This icon is not an ico file!")
            if not os.path.exists(icon): raise Exception("This icon doesn't exist!")
            w_gui = _getWin32Module("win32gui")
            w_con = _getWin32Module("win32con")
            cache_key = f"setWindowIcon_{icon}"
            hicon = self.main_handler.image_cache.get(cache_key) if cache else None
            if not hicon:
                hicon = w_gui.LoadImage(
                    None,
                    icon,
                    w_con.IMAGE_ICON,
                    128, 128,
                    w_con.LR_LOADFROMFILE
                )
                if cache: self.main_handler.image_cache[cache_key] = hicon
            current_hicon = w_gui.SendMessage(self.system_handler, w_con.WM_GETICON, w_con.ICON_SMALL, 0)
            if current_hicon == hicon: return
            w_gui.SendMessage(self.system_handler, w_con.WM_SETICON, w_con.ICON_SMALL, hicon)
            w_gui.SendMessage(self.system_handler, w_con.WM_SETICON, w_con.ICON_BIG, hicon)
        elif main_os == "Darwin": printLog("Setting Window Icons is unavailable for macOS.")
    def setWindowPositionAndSize(self, size_x: int, size_y: int, position_x: int, position_y: int):
        if main_os == "Windows":
            w_gui = _getWin32Module("win32gui")
            w_gui.SetWindowPos(self.system_handler, w_gui.HWND_TOP, position_x, position_y, size_x, size_y, w_gui.SWP_SHOWWINDOW)
        elif main_os == "Darwin":
            try:
                import subprocess
                subprocess.run(["osascript", "-e", f'''
                tell application "System Events"
                    set theProcess to (first process whose unix id is {self.pid})
                    if (count of windows of theProcess) > 0 then
                        set theWindow to window 1 of theProcess
                        set position of theWindow to {{{position_x}, {position_y}}}
                        set size of theWindow to {{{size_x}, {size_y}}}
                    end if
                end tell'''])
            except Exception as e: printLog(f"Failed to execute AppleScript: {e}")
    def setWindowPosition(self, position_x: int, position_y: int):
        if main_os == "Windows":
            w_gui = _getWin32Module("win32gui")
            w_con = _getWin32Module("win32con")
            w_gui.SetWindowPos(self.system_handler, w_gui.HWND_TOP, position_x, position_y, 0, 0, w_con.SWP_NOSIZE | w_gui.SWP_SHOWWINDOW)
        elif main_os == "Darwin":
            try:
                import subprocess
                subprocess.run(["osascript", "-e", f'''
                tell application "System Events"
                    set theProcess to (first process whose unix id is {self.pid})
                    if (count of windows of theProcess) > 0 then
                        set theWindow to window 1 of theProcess
                        set position of theWindow to {{{position_x}, {position_y}}}
                    end if
                end tell'''])
            except Exception as e: printLog(f"Failed to execute AppleScript: {e}")
    def setWindowSize(self, size_x: int, size_y: int):
        if main_os == "Windows":
            w_gui = _getWin32Module("win32gui")
            w_con = _getWin32Module("win32con")
            w_gui.SetWindowPos(self.system_handler, w_gui.HWND_TOP, 0, 0, size_x, size_y, w_con.SWP_NOMOVE | w_gui.SWP_SHOWWINDOW)
        elif main_os == "Darwin":
            try:
                import subprocess
                subprocess.run(["osascript", "-e", f'''
                tell application "System Events"
                    set theProcess to (first process whose unix id is {self.pid})
                    if (count of windows of theProcess) > 0 then
                        set theWindow to window 1 of theProcess
                        set size of theWindow to {{{size_x}, {size_y}}}
                    end if
                end tell'''])
            except Exception as e: printLog(f"Failed to execute AppleScript: {e}")
    def getWindowPositionAndSize(self):
        if main_os == "Windows":
            x, y, x1, y1 = _getWin32Module("win32gui").GetWindowRect(self.system_handler)
            return (x, y), (x1 - x, y1 - y)
        elif main_os == "Darwin":
            pid_int = int(self.pid) if str(self.pid).isdigit() else -1
            copy_fn, opt_screen = _getQuartzCG()
            window_list = copy_fn(opt_screen, 0)
            for window in window_list:
                if window.get("kCGWindowOwnerPID") == pid_int:
                    bounds = window.get("kCGWindowBounds")
                    if bounds: return (bounds['X'], bounds['Y']), (bounds['Width'], bounds['Height'])
        return None, None
class CustomizableVariables():
    __slots__ = ("org_macOS_dir", "org_macOS_studioDir", "org_macOS_beforeClientServices", "org_macOS_installedPath", "org_windows_dir", "org_windows_versions_dir", "org_windows_player_folder_name", "org_windows_studio_folder_name")
    def __init__(self, org_macOS_dir, org_macOS_studioDir, org_macOS_beforeClientServices, org_macOS_installedPath, org_windows_dir, org_windows_versions_dir, org_windows_player_folder_name, org_windows_studio_folder_name):
        self.org_macOS_dir = org_macOS_dir
        self.org_macOS_studioDir = org_macOS_studioDir
        self.org_macOS_beforeClientServices = org_macOS_beforeClientServices
        self.org_macOS_installedPath = org_macOS_installedPath
        self.org_windows_dir = org_windows_dir
        self.org_windows_versions_dir = org_windows_versions_dir
        self.org_windows_player_folder_name = org_windows_player_folder_name
        self.org_windows_studio_folder_name = org_windows_studio_folder_name
    def set(self):
        global macOS_dir, macOS_studioDir, macOS_beforeClientServices, macOS_installedPath
        global windows_dir, windows_versions_dir, windows_player_folder_name, windows_studio_folder_name
        macOS_dir = self.org_macOS_dir
        macOS_studioDir = self.org_macOS_studioDir
        macOS_beforeClientServices = self.org_macOS_beforeClientServices
        macOS_installedPath = self.org_macOS_installedPath
        windows_dir = self.org_windows_dir
        windows_versions_dir = self.org_windows_versions_dir
        windows_player_folder_name = self.org_windows_player_folder_name
        windows_studio_folder_name = self.org_windows_studio_folder_name
class SubmitStatus():
    __slots__ = ("current_percentage", "status_text", "callable")
    current_percentage: int
    status_text: str
    callable: typing.Optional[typing.Callable[[int, str], None]]
    def __init__(self):
        self.current_percentage = 0
        self.status_text = ""
        self.callable = None
    def submit(self, status_text: str, percentage: int):
        self.current_percentage = percentage
        self.status_text = status_text
        if self.callable is not None: self.callable(percentage, status_text)

_UNSET = object()

@functools.lru_cache(maxsize=16)
def _getRobloxProcessName(os_name: str, studio: bool=False, installer: bool=False, crash_handler: bool=False) -> str:
    if crash_handler: return "RobloxCrashHandler" if os_name == "Darwin" else "RobloxCrashHandler.exe"
    if os_name == "Darwin":
        base = "RobloxStudio" if studio else "RobloxPlayer"
        return base + ("Installer" if installer else "")
    elif os_name == "Windows":
        base = "RobloxStudioBeta" if studio else "RobloxPlayerBeta"
        return base + ("Installer.exe" if installer else ".exe")
    return ""

@functools.lru_cache(maxsize=8)
def _getSystemBinaryType(os_name: str, studio: bool=False):
    if os_name == "Darwin": return "MacStudio" if studio else "MacPlayer"
    elif os_name == "Windows": return ("WindowsStudio" if pip_class.getIf32BitWindows() else "WindowsStudio64") if studio else "WindowsPlayer"
    return {"success": False, "message": "OS not compatible."}

@functools.lru_cache(maxsize=12)
def _getSystemApplicationType(os_name: str, studio: bool=False, bootstrapper: bool=False):
    if os_name == "Darwin": return ('MacStudioBootstrapper' if bootstrapper else 'MacStudioApp') if studio else ('MacClientBootstrapper' if bootstrapper else 'MacDesktopClient')
    elif os_name == "Windows": return ('PCStudioBootstrapper' if bootstrapper else 'PCStudioApp') if studio else ('PCClientBootstrapper' if bootstrapper else 'PCDesktopClient')
    return {"success": False, "message": "OS not compatible."}

class Handler:
    REGEX_HASH = _LazyRegex(r'(version-[a-f0-9]+)', ignorecase=True)
    REGEX_TYPE = _LazyRegex(r'([a-zA-Z0-9_]+)\s+version-', ignorecase=True)
    REGEX_DATE = _LazyRegex(r'(\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{1,2}-\d{1,2})')
    REGEX_TIME = _LazyRegex(r'(\d{1,2}:\d{2}:\d{2}(?:\s*[APMamp]{2})?)')
    REGEX_GIT  = _LazyRegex(r'git[\s_]*hash[:\s]*([a-f0-9]+)', ignorecase=True)
    REGEX_MANIFEST_HASH = _LazyRegex(r'[a-fA-F0-9]{32}')
    REGEX_ROBLOSECURITY = _LazyRegex(br'\.ROBLOSECURITY\t([^;]+)')
    _REGEX_LINE_COMMENT = _LazyRegex(r'//.*$', multiline=True)
    _REGEX_XML_REFERENT = _LazyRegex(r'<Item\b[^>]*\breferent="([^"]+)"')
    __slots__ = ("__main_os__", "image_cache", "_api_cache", "last_mfc_studio_version", "optimal_download_location")
    
    # System Functions 
    def __init__(self): 
        self.__main_os__ = main_os
        self.image_cache = {}
        self._api_cache = {}
        self.last_mfc_studio_version = "version-012732894899482c"
        self.optimal_download_location = "setup.rbxcdn.com"
    def clearCache(self):
        self._api_cache.clear()
    def getCachedOrFetch(self, key: tuple, fetch_func: typing.Callable, ttl: float = 120.0):
        now = time.monotonic()
        cached = self._api_cache.get(key)
        if cached and (now - cached[0]) < ttl: return cached[1]
        res = fetch_func()
        if isinstance(res, dict) and res.get("success") is True: self._api_cache[key] = (time.monotonic(), res)
        return res
    def unsupportedFunction(self): printLog("Roblox Manager is only supported for macOS and Windows.")

    # Processes
    def endRoblox(self, studio: bool=False, pid: str=""): self._killProcesses(studio=studio, pid=pid)
    def endRobloxCrashHandler(self, pid: str=""): self._killProcesses(crash_handler=True, pid=pid)
    def getIfRobloxIsOpen(self, studio: bool=False, installer: bool=False, pid: str=""):
        psutil_mod = _getPsutil()
        if pid:
            if not str(pid).isdigit(): return False
            pid_int = int(pid)
            if not psutil_mod.pid_exists(pid_int): return False
            try:
                proc = psutil_mod.Process(pid_int)
                if not proc.is_running(): return False
                if self.__main_os__ == "Windows": return proc.name() == self.getRobloxProcessName(studio, installer)
                return True
            except (psutil_mod.NoSuchProcess, psutil_mod.AccessDenied, psutil_mod.ZombieProcess, ValueError): return False
        if self.__main_os__ not in ("Windows", "Darwin"):
            self.unsupportedFunction()
            return False
        return len(self.getRobloxProcesses(studio=studio, installer=installer, limit_one=True, include_create_time=False)) > 0
    def getRobloxProcesses(self, studio: bool=False, installer: bool=False, crash_handler: bool=False, limit_one: bool=False, include_create_time: bool=True):
        psutil_mod = _getPsutil()
        target_name = self.getRobloxProcessName(studio, installer, crash_handler)
        target_path_mac = f"/MacOS/{target_name}"
        procs = []
        os_name = self.__main_os__
        if os_name == "Darwin":
            check_cmd = crash_handler or installer
            for proc in psutil_mod.process_iter(["name"]):
                try:
                    p_name = proc.info.get("name") or ""
                    if check_cmd:
                        if not p_name.startswith("Roblox"): continue
                        cmd_list = proc.cmdline() or ()
                        if not any(target_path_mac in cmd for cmd in cmd_list): continue
                    else:
                        if p_name != target_name and target_name not in p_name: continue
                        exe_path = proc.exe() or ""
                        if target_path_mac not in exe_path: continue
                    if include_create_time: proc.info["create_time"] = proc.create_time()
                    procs.append(proc)
                    if limit_one: return procs
                except (psutil_mod.NoSuchProcess, psutil_mod.AccessDenied, psutil_mod.ZombieProcess, ValueError): pass
        else:
            attrs = ["name", "create_time"] if include_create_time else ["name"]
            for proc in psutil_mod.process_iter(attrs):
                try:
                    if proc.info.get("name") == target_name:
                        procs.append(proc)
                        if limit_one: return procs
                except (psutil_mod.NoSuchProcess, psutil_mod.AccessDenied, psutil_mod.ZombieProcess, ValueError): pass
        return procs
    def getRobloxProcessName(self, studio: bool=False, installer: bool=False, crash_handler: bool=False) -> str:
        return _getRobloxProcessName(self.__main_os__, studio, installer, crash_handler)
    def getLatestOpenedRobloxPid(self, studio: bool=False) -> typing.Optional[str]:
        try:
            procs = self.getRobloxProcesses(studio)
            if not procs: return None
            latest = max(procs, key=lambda p: p.info.get("create_time", 0))
            return str(latest.pid)
        except Exception as e:
            printErrorMessage(f"Error occurred while getting Roblox Instance: {e}")
            return None
    def getOpenedRobloxPids(self, studio: bool=False) -> typing.Optional[list]:
        try:
            procs = self.getRobloxProcesses(studio, include_create_time=False)
            if not procs: return None
            return [str(p.pid) for p in procs]
        except Exception as e:
            printErrorMessage(f"Error occurred while getting Roblox Instance: {e}")
            return None
    def getAllOpenedRobloxWindows(self, studio: bool=False) -> typing.List["RobloxWindow"]:
        pids = self.getOpenedRobloxPids(studio=studio)
        if not pids: return []
        pid_set = {int(i) for i in pids if str(i).isdigit()}
        if self.__main_os__ == "Windows" and pid_set:
            w_gui = _getWin32Module("win32gui")
            w_proc = _getWin32Module("win32process")
            windows = []
            def callback(hwnd, _):
                if w_gui.IsWindowVisible(hwnd):
                    _, win_pid = w_proc.GetWindowThreadProcessId(hwnd)
                    if win_pid in pid_set: windows.append(RobloxWindow(str(win_pid), hwnd, self))
            w_gui.EnumWindows(callback, None)
            return windows
        elif self.__main_os__ == "Darwin" and pid_set:
            copy_fn, opt_screen = _getQuartzCG()
            windows = []
            for win in copy_fn(opt_screen, 0):
                if win:
                    win_pid = win.get("kCGWindowOwnerPID")
                    if win_pid in pid_set: windows.append(RobloxWindow(str(win_pid), win, self))
            return windows
        return [RobloxWindow(str(i), win, self) for i in pids for win in pip_class.getProcessWindows(i)]
    def getOpenedRobloxWindows(self, pid: str):
        process_windows = pip_class.getProcessWindows(pid)
        if not process_windows: return None
        return RobloxWindow(str(pid), process_windows[-1], self)
    def _killProcessList(self, procs):
        psutil_mod = _getPsutil()
        for proc in procs:
            try: proc.kill()
            except (psutil_mod.NoSuchProcess, psutil_mod.AccessDenied, psutil_mod.ZombieProcess): pass
    def _killProcesses(self, studio: bool=False, installer: bool=False, crash_handler: bool=False, pid: str=""):
        psutil_mod = _getPsutil()
        if pid:
            try: psutil_mod.Process(int(pid)).kill()
            except (psutil_mod.NoSuchProcess, psutil_mod.AccessDenied, ValueError): pass
            return
        self._killProcessList(self.getRobloxProcesses(studio=studio, installer=installer, crash_handler=crash_handler, include_create_time=False))

    # Installer
    def _resolveWorkingStarterUrl(self, download_server: str, client_version: str, channel: str, is_windows: bool, studio: bool, arch_prefix: str = ""):
        candidates = []
        if channel and channel.lower() not in ("live", "production", ""): candidates.append(f"channel/{channel.lower()}/")
        candidates.append("channel/common/")
        candidates.append("")
        for prefix in candidates:
            if is_windows: test_url = f"https://{download_server}/{prefix}{client_version}-rbxPkgManifest.txt"
            else:
                zip_name = f'Roblox{"StudioApp" if studio else "Player"}.zip'
                test_url = f"https://{download_server}/{prefix}mac/{arch_prefix}{client_version}-{zip_name}"
            try:
                res = requests.head(test_url, timeout=3)
                if res.ok: return prefix
            except Exception: continue
        return "channel/common/"
    def getLatestClientVersion(self, studio: bool=False, debug: bool=False, channel: str="LIVE", token: typing.Optional[str]=None, binary_type: str="*"):
        if channel == "production": channel = "LIVE"
        if binary_type == "*": binary_type = self.getSystemBinaryType(studio=studio)
        cache_key = ("latest_version", studio, channel, token, binary_type)
        def _fetch():
            try:
                printDebugMessage(debug, "Sending Request to Roblox Servers..")
                headers = {"Roblox-Channel-Token": token} if token else {}
                url = f"https://clientsettingscdn.roblox.com/v2/client-version/{binary_type}" + (f"/channel/{channel}" if channel else "")
                res = requests.get(url, headers=headers)
                if res.ok:
                    jso = res.json
                    if jso.get("clientVersionUpload") and jso.get("version"):
                        printDebugMessage(debug, f"Called ({res.url}): {res.text}")
                        return {"success": True, "client_version": jso.get("clientVersionUpload"), "hash": jso.get("version"), "attempted_channel": channel or "LIVE"}
                elif channel != "LIVE":
                    printDebugMessage(debug, f"Roblox rejected update check with channel {channel}, retrying as channel LIVE: {res.text}")
                    return self.getLatestClientVersion(studio=studio, debug=debug, channel="LIVE", binary_type=binary_type)
                printDebugMessage(debug, f"Something went wrong ({res.url}): {res.text} | {res.status_code}")
                return {"success": False, "message": "Something went wrong."}
            except Exception as e:
                printDebugMessage(debug, str(e))
                return {"success": False, "message": "There was an error checking. Please check your internet connection!"}
        return self.getCachedOrFetch(cache_key, _fetch)
    def getCurrentClientVersion(self, studio: bool=False):
        if self.__main_os__ == "Darwin":
            tar_dir = macOS_studioDir if studio else macOS_dir
            info_plist_path = os.path.join(tar_dir, "Contents", "Info.plist")
            if os.path.exists(info_plist_path):
                read_plist = plist_class.readPListFile(info_plist_path)
                short_ver = read_plist.get("CFBundleShortVersionString")
                if short_ver:
                    version_channel = "LIVE"
                    try:
                        pref_name = "com.roblox.RobloxStudioChannel.plist" if studio else "com.roblox.RobloxPlayerChannel.plist"
                        pref_path = os.path.join(user_folder, "Library", "Preferences", pref_name)
                        if os.path.exists(pref_path):
                            read_install_plist = plist_class.readPListFile(pref_path)
                            ch = read_install_plist.get("www.roblox.com")
                            if ch: version_channel = ch
                    except Exception: version_channel = "LIVE"
                    client_vers = None
                    vers_js = None
                    ver_json_path = os.path.join(tar_dir, "Contents", "Resources", "RobloxVersion.json")
                    try:
                        with open(ver_json_path, "r", encoding="utf-8") as f: vers_js = json.load(f)
                        client_vers = vers_js.get("ClientVersion")
                    except FileNotFoundError: pass
                    return {"success": True, "client_version": client_vers, "version": vers_js.get("AppVersion") if vers_js else short_ver, "channel": version_channel}
                return {"success": False, "message": "Something went wrong."}
            return {"success": False, "message": "Roblox not installed."}
        elif self.__main_os__ == "Windows":
            res = self.getRobloxInstallFolder(studio=studio)
            if res:
                version_channel = "LIVE"
                try:
                    w_api = _getWin32Module("win32api")
                    w_con = _getWin32Module("win32con")
                    reg_path = r"Software\ROBLOX Corporation\Environments\RobloxStudio\Channel" if studio else r"Software\ROBLOX Corporation\Environments\RobloxPlayer\Channel"
                    registry_key = w_api.RegOpenKey(w_con.HKEY_CURRENT_USER, reg_path, 0, w_con.KEY_READ)
                    value, _ = w_api.RegQueryValueEx(registry_key, "www.roblox.com")
                    w_api.RegCloseKey(registry_key)
                    val_stripped = value.strip()
                    if val_stripped and val_stripped != "production": version_channel = value
                except Exception: version_channel = "LIVE"
                client_vers = os.path.basename(os.path.dirname(res))
                app_vers = None
                ver_json_path = os.path.join(res, "RobloxVersion.json")
                try:
                    with open(ver_json_path, "r", encoding="utf-8") as f: vers_js = json.load(f)
                    client_vers = vers_js.get("ClientVersion")
                    app_vers = vers_js.get("AppVersion")
                except FileNotFoundError: pass
                return {"success": True, "client_version": client_vers, "version": app_vers, "channel": version_channel}
            return {"success": False, "message": "Roblox not installed."}
        else:
            self.unsupportedFunction()
            return {"success": False, "message": "OS not compatible."}
    def getSystemBinaryType(self, studio: bool=False): return _getSystemBinaryType(self.__main_os__, studio)
    def getSystemApplicationType(self, studio: bool=False, bootstrapper: bool=False): return _getSystemApplicationType(self.__main_os__, studio, bootstrapper)
    def getUserChannel(self, studio: bool=False, binary_type: str="*", debug: bool=False):
        if binary_type == "*": binary_type = self.getSystemBinaryType(studio=studio)
        cache_key = ("user_channel", studio, binary_type)
        def _fetch():
            try:
                founded_roblosecurity = self.getRobloxCookieHeader(studio=studio)
                printDebugMessage(debug, "Sending Request to Roblox Servers..")
                res = requests.get(f"https://clientsettings.roblox.com/v2/user-channel?binaryType={binary_type}", cookies=founded_roblosecurity)
                if res.ok:
                    jso = res.json
                    if jso.get("channelName"):
                        printDebugMessage(debug, f"Called ({res.url}): {res.text}")
                        return {"success": True, "channel_name": jso.get("channelName"), "channel_assignment_type": jso.get("channelAssignmentType", 0), "token": jso.get("token")}
                printDebugMessage(debug, f"Something went wrong ({res.url}): {res.text} | {res.status_code}")
                return {"success": False, "message": "Something went wrong."}
            except Exception as e:
                printDebugMessage(debug, str(e))
                return {"success": False, "message": "There was an error checking. Please check your internet connection!"}
        return self.getCachedOrFetch(cache_key, _fetch)
    def getRobloxInstallFolder(self, studio: bool=False, directory: typing.Optional[str]=None):
        if self.__main_os__ == "Windows":
            base_dir = directory or windows_versions_dir
            if not base_dir or not os.path.isdir(base_dir): return None
            proc_name = self.getRobloxProcessName(studio=studio)
            if not proc_name: return None
            latest_folder = None
            latest_mtime = -1.0
            try:
                with os.scandir(base_dir) as entries:
                    for entry in entries:
                        if not entry.is_dir(): continue
                        fold = entry.path
                        if not os.path.exists(os.path.join(fold, proc_name)): continue
                        if not studio and not (os.path.exists(os.path.join(fold, "RobloxPlayerBeta.dll")) and os.path.exists(os.path.join(fold, "RobloxCrashHandler.exe"))): continue
                        mtime = entry.stat().st_mtime
                        if mtime > latest_mtime:
                            latest_mtime = mtime
                            latest_folder = fold
            except OSError: return None
            return latest_folder
        elif self.__main_os__ == "Darwin": return f"{macOS_studioDir}/" if studio else f"{macOS_dir}/"
        else: self.unsupportedFunction()
    def getDeployHistory(self, studio: bool=False, limit: typing.Optional[int]=None, available: bool=False):
        try:
            url = "https://setup.rbxcdn.com/mac/DeployHistory.txt" if self.__main_os__ == "Darwin" else "https://setup.rbxcdn.com/DeployHistory.txt"
            def _fetch_history():
                res = requests.get(url)
                if not res.ok: return {"success": False}
                return {"success": True, "text": res.text}
            raw_res = self.getCachedOrFetch(("deploy_history_raw", url), _fetch_history, ttl=300.0)
            if not raw_res or not raw_res.get("success"): return []
            text = raw_res.get("text") or ""
            if self.__main_os__ == "Darwin": valid_tokens = ("MacStudio", "Studio") if studio else ("MacPlayer", "Client")
            else: valid_tokens = (("Studio64",) if pip_class.getIf32BitWindows() is False else ("Studio",)) if studio else ("Client",)
            is_32bit_studio = (valid_tokens == ("Studio",))
            versions = []
            seen_hashes = set()
            cutoff_date = None
            cutoff_stop = None
            if available:
                import datetime
                cutoff_dt = datetime.datetime(2020, 1, 1) if studio else datetime.datetime.now() - datetime.timedelta(days=90)
                stop_dt = cutoff_dt - datetime.timedelta(days=7)
                cutoff_date = (cutoff_dt.year, cutoff_dt.month, cutoff_dt.day, cutoff_dt.hour, cutoff_dt.minute, cutoff_dt.second)
                cutoff_stop = (stop_dt.year, stop_dt.month, stop_dt.day, stop_dt.hour, stop_dt.minute, stop_dt.second)
            pos = len(text)
            regex_hash = self.REGEX_HASH
            regex_type = self.REGEX_TYPE
            regex_date = self.REGEX_DATE
            regex_time = self.REGEX_TIME
            regex_git = self.REGEX_GIT
            while pos > 0:
                nl = text.rfind("\n", 0, pos)
                line = text[nl + 1:pos]
                if line.endswith("\r"): line = line[:-1]
                pos = nl
                if "version-" not in line: continue
                matched_tok = False
                for tok in valid_tokens:
                    if tok in line:
                        matched_tok = True
                        break
                if not matched_tok: continue
                if is_32bit_studio and ("Studio64" in line or "MacStudio" in line): continue
                hash_match = regex_hash.search(line)
                version_hash = hash_match.group(1) if hash_match else None
                if not version_hash or version_hash == "version-hidden" or version_hash in seen_hashes: continue
                type_match = regex_type.search(line)
                build_type = type_match.group(1) if type_match else valid_tokens[0]
                date_match = regex_date.search(line)
                date_str = date_match.group(1) if date_match else None
                if available and date_str:
                    try:
                        if "/" in date_str:
                            p1, p2, p3 = date_str.split("/")
                            dt_tuple = (int(p3), int(p1), int(p2), 0, 0, 0)
                        else:
                            p1, p2, p3 = date_str.split("-")
                            dt_tuple = (int(p1), int(p2), int(p3), 0, 0, 0)
                        if dt_tuple < cutoff_date:
                            if dt_tuple < cutoff_stop: break
                            continue
                    except ValueError: pass
                time_match = regex_time.search(line)
                time_str = time_match.group(1) if time_match else None
                git_match = regex_git.search(line)
                git_hash = git_match.group(1) if git_match else None
                versions.append({
                    "hash": version_hash,
                    "type": build_type,
                    "date": date_str,
                    "time": time_str,
                    "git_hash": git_hash
                })
                seen_hashes.add(version_hash)
                if limit is not None and len(versions) >= limit: break
            return versions
        except Exception: return []
    def downloadRobloxInstaller(self, studio: bool=False, filePath: str="", channel: str="LIVE", debug: bool=False):
        if self.__main_os__ not in ("Darwin", "Windows"): return self.unsupportedFunction()
        client_label = "Studio" if studio else "Player"
        bootstrapper_settings = self.getLatestRobloxAppSettings(studio=studio, debug=debug, bootstrapper=True, bucket=channel)
        if not bootstrapper_settings["success"]: printDebugMessage(debug, "Unable to fetch install bootstrapper settings from Roblox."); return
        bootstrapper_settings = bootstrapper_settings["application_settings"]
        starter_url = "channel/common/" if bootstrapper_settings.get("FFlagReplaceChannelNameForDownload", True) else f"channel/{channel.lower()}/"
        cur_vers = self.getLatestClientVersion(studio=studio, debug=debug, channel=channel)
        if not cur_vers or not cur_vers.get("success"): printDebugMessage(debug, f"Unable to download Roblox {client_label} installer due to an http error."); return
        if self.__main_os__ == "Darwin":
            import tempfile
            tmp_dir = os.path.join(tempfile.gettempdir(), "RobloxInstallerTmp")
            makedirs(tmp_dir)
            printDebugMessage(debug, f"Downloading Roblox {client_label} DMG from Roblox's servers..")
            cur_vers_down_link = f'https://{self.getBestRobloxDownloadServer()}/{starter_url}mac/{"arm64/" if _getMachineArch() == "arm64" else ""}{cur_vers.get("client_version")}-Roblox{"Studio" if studio else ""}.zip'
            printDebugMessage(debug, f"Downloading from: {cur_vers_down_link}")
            zip_tmp_path = os.path.join(tmp_dir, f"Roblox{client_label}Install.zip")
            down_req = requests.download(cur_vers_down_link, zip_tmp_path, threads=4)
            if down_req.ok:
                zip_extract = pip_class.unzipFile(zip_tmp_path, filePath, ["Contents"])
                if zip_extract.returncode == 0: os.remove(zip_tmp_path)
                else: printDebugMessage(debug, f"Unable to unzip Roblox {client_label} installer due to an error.")
            else: printDebugMessage(debug, f"Unable to download Roblox {client_label} installer due to an error. Code: {down_req.status_code}")
        elif self.__main_os__ == "Windows":
            printDebugMessage(debug, "Downloading Roblox EXE from Roblox's servers..")
            cur_vers_down_link = f'https://{self.getBestRobloxDownloadServer()}/{starter_url}{cur_vers.get("client_version")}-Roblox{client_label}Installer.exe'
            printDebugMessage(debug, f"Downloading from: {cur_vers_down_link}")
            down_req = requests.download(cur_vers_down_link, filePath, threads=4)
            if down_req.ok:
                printDebugMessage(debug, "Successfully downloaded installer!")
                return filePath
            else: printDebugMessage(debug, f"Unable to download Roblox {client_label} installer due to an http error. Code: {down_req.status_code}")
    def installRoblox(self, studio: bool=False, forceQuit: bool=True, debug: bool=False, disableRobloxAutoOpen: bool=True, downloadInstaller: bool=False, downloadChannel: typing.Optional[str]=None, copyRobloxInstallerPath: str="", verifyInstall: bool=True, downloadToken: typing.Optional[str]=None, version_guid: typing.Optional[str]=None):
        self.clearCache()
        client_label = "Studio" if studio else "Player"
        if forceQuit:
            open_procs = self.getRobloxProcesses(studio=studio, include_create_time=False)
            if open_procs:
                if submit_status: submit_status.submit(f"[INSTALL] Ending Roblox {client_label} Instances..", 0)
                self._killProcessList(open_procs)
                printDebugMessage(debug, f"Ending Roblox {client_label} Instances..")
        def resolveChannel():
            if downloadChannel: return downloadChannel
            channel_res = self.getCurrentClientVersion(studio=studio)
            return channel_res.get("channel", "LIVE") if channel_res.get("success") else "LIVE"
        def waitForInstaller():
            if submit_status: submit_status.submit("[INSTALL] Waiting for existing installer..", 10)
            printDebugMessage(debug, "Installer is already opened. Waiting for installation to end..")
            while self.getIfRobloxIsOpen(studio=studio, installer=True): time.sleep(1)
            if disableRobloxAutoOpen: self.closeRobloxAfterInstaller(studio=studio, debug=debug, submit_status=submit_status)
            if submit_status: submit_status.submit("[INSTALL] Roblox is installed!", 100)
            return {"success": True}
        if version_guid:
            active_channel = resolveChannel()
            if self.__main_os__ == "Windows":
                target_path = windows_versions_dir
                if studio and windows_studio_folder_name: target_path = os.path.join(windows_versions_dir, windows_studio_folder_name)
                elif not studio and windows_player_folder_name: target_path = os.path.join(windows_versions_dir, windows_player_folder_name)
                makedirs(target_path)
                return self.installRobloxBundle(studio=studio, installPath=target_path, channel=active_channel, debug=debug, verify=verifyInstall, download_token=downloadToken, version_guid=version_guid)
            elif self.__main_os__ == "Darwin": return self.installRobloxBundle(studio=studio, installPath=macOS_installedPath, appPath=(macOS_studioDir if studio else macOS_dir), channel=active_channel, debug=debug, verify=verifyInstall, download_token=downloadToken, version_guid=version_guid)
        if self.getIfRobloxIsOpen(studio=studio, installer=True): return waitForInstaller()
        if self.__main_os__ == "Darwin":
            if macOS_installedPath == os.path.join(getInstallableApplicationsFolder()):   
                import shutil, subprocess
                try:
                    if copyRobloxInstallerPath:
                        if downloadInstaller:
                            if os.path.exists(copyRobloxInstallerPath):
                                if os.path.isfile(copyRobloxInstallerPath): os.remove(copyRobloxInstallerPath)
                                else: shutil.rmtree(copyRobloxInstallerPath, ignore_errors=True)
                            if submit_status: submit_status.submit("[INSTALL] Fetching Current Version and Channel..", 15)
                            active_channel = resolveChannel()
                            if submit_status: submit_status.submit("[INSTALL] Downloading Roblox Installer..", 20)
                            self.downloadRobloxInstaller(studio=studio, filePath=copyRobloxInstallerPath, channel=active_channel, debug=debug)
                        else:
                            installer_app = os.path.join(macOS_studioDir if studio else macOS_dir, macOS_beforeClientServices, f"Roblox{client_label}Installer.app")
                            if os.path.exists(installer_app):
                                if submit_status: submit_status.submit("[INSTALL] Downloading Roblox Installer..", 30)
                                printDebugMessage(debug, f"Copying Roblox {client_label} installer to path: {copyRobloxInstallerPath}")
                                pip_class.copyTreeWithMetadata(installer_app, copyRobloxInstallerPath, dirs_exist_ok=True)
                            else: printDebugMessage(debug, "There's no version of Roblox installed. Installing from downloaded installer app.")
                        exe_path = os.path.join(copyRobloxInstallerPath, "Contents", "MacOS", f"Roblox{client_label}Installer")
                    else: exe_path = os.path.join(macOS_studioDir if studio else macOS_dir, macOS_beforeClientServices, f"Roblox{client_label}Installer.app", "Contents", "MacOS", f"Roblox{client_label}Installer")
                    if submit_status: submit_status.submit("[INSTALL] Running Roblox Installer..", 50)
                    printDebugMessage(debug, f"Running Roblox{client_label}Installer executable..")
                    insta = subprocess.run([exe_path], check=True, stdout=subprocess.DEVNULL)
                    if insta.returncode == 0:
                        if submit_status: submit_status.submit("[INSTALL] Installer has been run successfully!", 80)
                        printDebugMessage(debug, "Installer has succeeded! Awaiting Roblox closing..")
                        if disableRobloxAutoOpen: self.closeRobloxAfterInstaller(studio=studio, debug=debug, submit_status=submit_status)
                        if submit_status: submit_status.submit("[INSTALL] Roblox is installed!", 100)
                        return {"success": True}
                    else:
                        if submit_status: submit_status.submit("[INSTALL] Installer has failed..", 80)
                        printDebugMessage(debug, f"Installer has failed. Code: {insta.returncode}")
                        return {"success": False}
                except Exception as e:
                    printErrorMessage(f"Something went wrong starting Roblox Installer: {str(e)}")
                    if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Installer couldn't be started!", 15)
                    return {"success": False}
            if submit_status: submit_status.submit("[INSTALL] Fetching current version and channel!", 30)
            active_channel = resolveChannel()
            if submit_status: submit_status.submit("[INSTALL] Getting latest version!", 50)
            latest_vers = self.getLatestClientVersion(studio=studio, debug=debug, channel=active_channel, token=downloadToken)
            if not latest_vers.get("success"):
                if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Latest Version couldn't be fetched!", 50)
                return {"success": False}
            if submit_status: submit_status.submit("[INSTALL] Installing Roblox Bundle!", 80)
            self.endRoblox(studio=studio)
            s = self.installRobloxBundle(studio=studio, installPath=macOS_installedPath, appPath=(macOS_studioDir if studio else macOS_dir), channel=active_channel, debug=debug, verify=verifyInstall, download_token=downloadToken)
            if submit_status: submit_status.submit("[INSTALL] Installed Roblox Bundle!", 100)
            return s
        elif self.__main_os__ == "Windows":
            import shutil, subprocess
            if windows_versions_dir == os.path.join(pip_class.getLocalAppData(), "Roblox", "Versions"):    
                most_recent_roblox_version_dir = self.getRobloxInstallFolder(studio=studio)
                if most_recent_roblox_version_dir:
                    if submit_status: submit_status.submit("[INSTALL] Running Roblox Installer..", 50)
                    printDebugMessage(debug, f"Running Roblox{client_label}Installer executable..")
                    try:
                        subprocess.run([os.path.join(most_recent_roblox_version_dir, f"Roblox{client_label}Installer.exe")], stdout=subprocess.DEVNULL)
                        while self.getIfRobloxIsOpen(studio=studio, installer=True): time.sleep(1)
                        if submit_status: submit_status.submit("[INSTALL] Installer has been run successfully!", 80)
                        printDebugMessage(debug, "Installer has succeeded! Awaiting Roblox closing..")
                        if disableRobloxAutoOpen: self.closeRobloxAfterInstaller(studio=studio, debug=debug, submit_status=submit_status)
                        return {"success": True}
                    except Exception as e:
                        printErrorMessage(f"Something went wrong starting Roblox Installer: {str(e)}")
                        if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Installer has been failed!", 80)
                        return {"success": False}
                if copyRobloxInstallerPath and downloadInstaller:
                    if os.path.exists(copyRobloxInstallerPath):
                        if os.path.isfile(copyRobloxInstallerPath): os.remove(copyRobloxInstallerPath)
                        else: shutil.rmtree(copyRobloxInstallerPath, ignore_errors=True)
                    if submit_status: submit_status.submit("[INSTALL] Fetching Current Version and Channel..", 15)
                    active_channel = resolveChannel()
                    if submit_status: submit_status.submit(f"[INSTALL] Downloading Roblox {client_label} Installer..", 20)
                    self.downloadRobloxInstaller(studio=studio, filePath=copyRobloxInstallerPath, channel=active_channel, debug=debug)
                    if not os.path.exists(copyRobloxInstallerPath):
                        printLog("Roblox Installer couldn't be found.")
                        if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Installer couldn't be found!", 50)
                        return {"success": False}
                    if submit_status: submit_status.submit(f"[INSTALL] Running Roblox {client_label} Installer..", 50)
                    printDebugMessage(debug, f"Running Roblox{client_label}Installer executable..")
                    try:
                        subprocess.run([copyRobloxInstallerPath], stdout=subprocess.DEVNULL)
                        while self.getIfRobloxIsOpen(studio=studio, installer=True): time.sleep(1)
                        if submit_status: submit_status.submit("[INSTALL] Installer has been run successfully!", 80)
                        printDebugMessage(debug, "Installer has succeeded! Awaiting Roblox closing..")
                        if disableRobloxAutoOpen: self.closeRobloxAfterInstaller(studio=studio, debug=debug, submit_status=submit_status)
                        return {"success": True}
                    except Exception as e:
                        printErrorMessage(f"Something went wrong starting Roblox Installer: {str(e)}")
                        if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Installer couldn't be started!", 80)
                        return {"success": False}
                printLog("Roblox Installer couldn't be found.")
                if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Installer couldn't be found!", 15)
                return {"success": False}
            if submit_status: submit_status.submit("[INSTALL] Fetching Current Channel!", 15)
            active_channel = resolveChannel()
            if submit_status: submit_status.submit("[INSTALL] Fetching latest version..", 30)
            latest_vers = self.getLatestClientVersion(studio=studio, debug=debug, channel=active_channel, token=downloadToken)
            if not latest_vers["success"]:
                printLog("Unable to fetch latest version.")
                if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Unable to fetch latest version.", 100)
                return {"success": False}
            self.endRoblox(studio=studio)
            if submit_status: submit_status.submit("[INSTALL] Removing Old Roblox Bundles..", 50)
            if os.path.isdir(windows_versions_dir):
                with os.scandir(windows_versions_dir) as entries:
                    for entry in entries:
                        if entry.is_dir() and os.path.exists(os.path.join(entry.path, f"Roblox{client_label}Beta.exe")): shutil.rmtree(entry.path, ignore_errors=True)
            if submit_status: submit_status.submit(f"[INSTALL] Installing Roblox {client_label} Bundle..", 80)
            target_path = windows_versions_dir
            if studio and windows_studio_folder_name: target_path = os.path.join(windows_versions_dir, windows_studio_folder_name)
            elif not studio and windows_player_folder_name: target_path = os.path.join(windows_versions_dir, windows_player_folder_name)
            makedirs(target_path)
            s = self.installRobloxBundle(studio=studio, installPath=target_path, appPath="", channel=active_channel, debug=debug, verify=verifyInstall, download_token=downloadToken)
            if submit_status: submit_status.submit(f"[INSTALL] Installed Roblox {client_label} Bundle!", 100)
            return s
        else:
            self.unsupportedFunction()
            if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Roblox Manager is only supported for macOS and Windows.", 100)
            return {"success": False}
    def installRobloxBundle(self, studio: bool=False, installPath: str="", appPath: str="", channel: str="LIVE", debug: bool=False, verify: bool=True, lock: bool=True, download_token: typing.Optional[str]=None, version_guid: typing.Optional[str]=None):
        self.clearCache()
        if self.__main_os__ not in ("Darwin", "Windows"):
            self.unsupportedFunction()
            if submit_status: submit_status.submit(f"{submit_status.error()}[BUNDLE] Roblox Manager is only supported for macOS and Windows.", 100)
            return {"success": False}
        import shutil, tempfile
        try:
            client_label = "Studio" if studio else "Player"
            if version_guid:
                client_version = version_guid
                cur_vers = {"client_version": version_guid, "hash": version_guid}
            else:
                if submit_status: submit_status.submit(f"[BUNDLE] Fetching Latest {client_label} Version..", 0)
                cur_vers = self.getLatestClientVersion(studio=studio, debug=debug, channel=channel, token=download_token)
                if not cur_vers or not cur_vers.get("success"): 
                    printDebugMessage(debug, "Unable to fetch Roblox manifest file due to an http error.")
                    if submit_status: submit_status.submit(f"{submit_status.error()}[BUNDLE] Unable to fetch Roblox manifest file!", 100)
                    return {"success": False}
                client_version = cur_vers.get("client_version")
            open_procs = self.getRobloxProcesses(studio=studio, include_create_time=False)
            if open_procs:
                if submit_status: submit_status.submit("[BUNDLE] Closing Roblox..", 5)
                printDebugMessage(debug, "Closing Roblox to prevent issues during download..")
                self._killProcessList(open_procs)
            if submit_status: submit_status.submit("[BUNDLE] Fetching Bootstrap Settings..", 15)
            download_server = self.getBestRobloxDownloadServer()
            is_windows = (self.__main_os__ == "Windows")
            cur_lock = None
            if lock:
                install_path_cleaned = installPath.rstrip("/\\")
                lock_name = f"RMInstall{client_label}BundleLock_{os.path.basename(pip_class.getUserFolder())}"
                cur_lock = PyKits.Lock(os.path.join(install_path_cleaned, lock_name))
                if cur_lock.exists():
                    if submit_status: submit_status.submit("[BUNDLE] There's already an install in progress! Awaiting finish..", 0)
                    while cur_lock.exists():
                        time.sleep(0.5)
                    if os.path.exists(installPath):
                        printDebugMessage(debug, "Install was finished and installed!")
                        if submit_status: submit_status.submit("[BUNDLE] Installed succeeded!", 100)
                        return {"success": True}
                    else:
                        printDebugMessage(debug, "Install was not finished and an error might have occurred!")
                        if submit_status: submit_status.submit(f"{submit_status.error()}[BUNDLE] Install was not finished!", 100)
                        return {"success": False}
                cur_lock.acquire()
            try:
                tmp_dir = os.path.join(tempfile.gettempdir(), "RobloxBundleTmp")
                makedirs(tmp_dir)
                if is_windows:
                    import concurrent.futures, threading
                    starter_url = self._resolveWorkingStarterUrl(download_server, client_version, channel, True, studio)
                    if submit_status: submit_status.submit("[BUNDLE] Fetching Package Manifest..", 30)
                    printDebugMessage(debug, "Fetching Latest Package Manifest from Roblox's servers..")
                    rbx_manifest_link = f'https://{download_server}/{starter_url}{client_version}-rbxPkgManifest.txt'
                    rbx_man_req = requests.get(rbx_manifest_link)
                    if not rbx_man_req.ok:
                        printDebugMessage(debug, f"Unable to download Roblox manifest due to an http error. Code: {rbx_man_req.status_code}")
                        if submit_status: submit_status.submit(f"{submit_status.error()}[BUNDLE] Unable to fetch Roblox manifest file!", 100)
                        if os.path.exists(installPath): shutil.rmtree(installPath, ignore_errors=True)
                        return {"success": False}
                    rbx_lines = rbx_man_req.text.splitlines()
                    marked_install_files = []
                    rbx_hash_dict = {}
                    for i, line in enumerate(rbx_lines):
                        line = line.strip()
                        if line and line != "v0" and not line.isdigit() and not self.REGEX_MANIFEST_HASH.fullmatch(line):
                            marked_install_files.append(line)
                            if i + 1 < len(rbx_lines): rbx_hash_dict[line] = rbx_lines[i + 1].strip()
                    if self.__main_os__ == "Windows" and "WebView2RuntimeInstaller.zip" in marked_install_files:
                        wv2_ver = self._getInstalledWebView2Version()
                        if wv2_ver:
                            marked_install_files.remove("WebView2RuntimeInstaller.zip")
                            printDebugMessage(debug, f"WebView2 (vers: {wv2_ver}) is currently installed!")
                    total_files = len(marked_install_files)
                    if total_files > 0:
                        if submit_status: submit_status.submit("[BUNDLE] Installing Packages..", 40)
                        bundle_map = roblox_studio_bundle_files if studio else roblox_bundle_files
                        progress_lock = threading.Lock()
                        cancel_event = threading.Event()
                        completed_count = 0
                        error_kind = None
                        def process_single_file(file_name):
                            nonlocal completed_count, error_kind
                            if cancel_event.is_set(): return False
                            file_url = f"https://{download_server}/{starter_url}{client_version}-{file_name}"
                            dest_path = os.path.join(tmp_dir, file_name)
                            printDebugMessage(debug, f"Downloading {file_name}..")
                            down_req = requests.download(file_url, dest_path)
                            if not down_req or not down_req.ok:
                                with progress_lock:
                                    if error_kind is None: error_kind = "download"
                                cancel_event.set()
                                return False
                            if cancel_event.is_set(): return False
                            if verify:
                                expected_hash = rbx_hash_dict.get(file_name)
                                if not expected_hash or self.calculateRobloxHash(dest_path) != expected_hash:
                                    with progress_lock:
                                        if error_kind is None: error_kind = "verify"
                                    cancel_event.set()
                                    return False
                            if cancel_event.is_set(): return False
                            export_destination = bundle_map.get(file_name, "/")
                            final_target_dir = f'{installPath}{export_destination}'
                            makedirs(final_target_dir)
                            if file_name.endswith(".zip"):
                                zip_extract = pip_class.unzipFile(dest_path, final_target_dir)
                                if zip_extract.returncode == 0 and os.path.exists(dest_path): os.remove(dest_path)
                            if file_name == "WebView2RuntimeInstaller.zip":
                                self.installWebView2Runtime(os.path.join(final_target_dir, "WebView2RuntimeInstaller", "MicrosoftEdgeWebview2Setup.exe"), debug=debug)
                            with progress_lock:
                                completed_count += 1
                                if submit_status: submit_status.submit(f"[BUNDLE] Installing Packages.. ({completed_count}/{total_files})", 40 + int((completed_count / total_files) * 60))
                            return True
                        max_workers = min(6, total_files)
                        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                            futures = [executor.submit(process_single_file, fn) for fn in marked_install_files]
                            for future in concurrent.futures.as_completed(futures):
                                ok = future.result()
                                if not ok:
                                    cancel_event.set()
                                    for f in futures: f.cancel()
                                    break
                        if error_kind == "download":
                            printErrorMessage("Unable to install Roblox due to a download error.")
                            if submit_status: submit_status.submit(f"{submit_status.error()}[BUNDLE] Unable to install Roblox due to a download error.", 80)
                            if os.path.exists(installPath): shutil.rmtree(installPath, ignore_errors=True)
                            return {"success": False}
                        elif error_kind == "verify":
                            printErrorMessage("Unable to install Roblox due to a verification error.")
                            if submit_status: submit_status.submit(f"{submit_status.error()}[BUNDLE] Unable to install Roblox due to a verification error.", 80)
                            if os.path.exists(installPath): shutil.rmtree(installPath, ignore_errors=True)
                            return {"success": False}
                    with open(os.path.join(installPath, "RobloxVersion.json"), "w", encoding="utf-8") as f: json.dump({"ClientVersion": client_version, "AppVersion": cur_vers.get("hash", "0.000.0.0000000")}, f, indent=4)
                    with open(os.path.join(installPath, "AppSettings.xml"), "w", encoding="utf-8") as f: f.write('<?xml version="1.0" encoding="UTF-8"?><Settings><ContentFolder>content</ContentFolder><BaseUrl>https://www.roblox.com</BaseUrl></Settings>')
                    if submit_status: submit_status.submit(f"[BUNDLE] Successfully installed Roblox {client_label} Bundle!", 100)
                    printDebugMessage(debug, f"Successfully installed Roblox {client_label} to: {installPath} [Client: {client_version}]")
                    return {"success": True}
                else:
                    zip_name = f'Roblox{"StudioApp" if studio else "Player"}.zip'
                    is_arm64 = (_getMachineArch() == "arm64")
                    prefixes = []
                    if channel and channel.lower() not in ("live", "production", ""): prefixes.append(f"channel/{channel.lower()}/")
                    prefixes.extend(["channel/common/", ""])
                    arch_list = ["arm64/", ""] if is_arm64 else [""]
                    base_urls_to_test = []
                    for arch_p in arch_list:
                        for pref in prefixes:
                            label = f"{pref}mac/{arch_p}{client_version}-{zip_name}"
                            base_urls_to_test.append((label, f"https://{download_server}/{label}"))
                    roblox_player_down = None
                    for label, test_url in base_urls_to_test:
                        printDebugMessage(debug, f"Testing Download URL: {test_url}")
                        head_req = requests.head(test_url, timeout=3)
                        if head_req and head_req.ok:
                            roblox_player_down = test_url
                            printDebugMessage(debug, f"Valid download found at: {label}")
                            break
                    if not roblox_player_down:
                        arch_p = "arm64/" if is_arm64 else ""
                        roblox_player_down = f'https://{download_server}/mac/{arch_p}{client_version}-{zip_name}'
                        printDebugMessage(debug, f"Failed to find valid download link, falling back to: {roblox_player_down}")
                    if submit_status: submit_status.submit("[BUNDLE] Downloading Roblox App!", 0)
                    printDebugMessage(debug, f"Downloading {client_label} from Roblox's server: {roblox_player_down}")
                    class download_stat:
                        def submit(self, info):
                            if submit_status: submit_status.submit("[BUNDLE] Downloading Roblox App!", int((info.percent / 10) * 3))
                    zip_dest = os.path.join(tmp_dir, zip_name)
                    down_req = requests.download(roblox_player_down, zip_dest, submit_status=download_stat(), threads=4)
                    if not down_req.ok or not os.path.exists(zip_dest):
                        printDebugMessage(debug, f"Unable to download the Roblox {client_label}.")
                        if submit_status: submit_status.submit(f"{submit_status.error()}[BUNDLE] Failed to download Roblox {client_label}.", 100)
                        if os.path.exists(appPath): shutil.rmtree(appPath, ignore_errors=True)
                        if os.path.exists(zip_dest): os.remove(zip_dest)
                        return {"success": False}
                    old_sub_path = os.path.join(installPath, f"Roblox{client_label}")
                    if os.path.exists(old_sub_path): shutil.rmtree(old_sub_path, ignore_errors=True)
                    if os.path.exists(appPath): shutil.rmtree(appPath, ignore_errors=True)
                    makedirs(appPath)
                    if submit_status: submit_status.submit("[BUNDLE] Extracting Roblox App!", 30)
                    printDebugMessage(debug, f"Extracting Player from Downloaded ZIP: {zip_dest}")
                    def zip_moving(): 
                        if submit_status: submit_status.submit("[BUNDLE] Moving Roblox Files!", 55)
                    zip_extract = pip_class.unzipFile(zip_dest, appPath, ["Contents"], [f"Roblox{client_label}.app/Contents/*"], moving_file_func=zip_moving)
                    if zip_extract.returncode == 0:
                        if submit_status: submit_status.submit(f"[BUNDLE] Cleaning up {client_label}!", 80)
                        os.remove(zip_dest)
                        with open(os.path.join(appPath, "Contents", "Resources", "RobloxVersion.json"), "w", encoding="utf-8") as f: json.dump({"ClientVersion": client_version, "AppVersion": cur_vers.get("hash", "0.000.0.0000000")}, f, indent=4)
                        if submit_status: submit_status.submit(f"[BUNDLE] Successfully installed Roblox {client_label} Bundle!", 100)
                        printDebugMessage(debug, f"Successfully installed Roblox to: {installPath} [Client: {client_version}]")
                        return {"success": True}
                    else:
                        printDebugMessage(debug, f"Unable to extract {client_label} due to an error!")
                        if submit_status: submit_status.submit(f"{submit_status.error()}[BUNDLE] Failed to extract Roblox {client_label}.", 100)
                        if os.path.exists(appPath): shutil.rmtree(appPath, ignore_errors=True)
                        return {"success": False}
            except Exception as e:
                printDebugMessage(debug, f"Unable to download and install Roblox Bundle. Error: {str(e)}")
                if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Unable to download and install Roblox Bundle!", 100)
                tar_path = appPath if self.__main_os__ == "Darwin" else installPath
                if os.path.exists(tar_path): shutil.rmtree(tar_path, ignore_errors=True)
            finally:
                if cur_lock: cur_lock.release()
            return {"success": False}
        except Exception as e:
            printDebugMessage(debug, f"Unable to download and install Roblox Bundle. Error: {str(e)}")
            if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Unable to download and install Roblox Bundle!", 100)
            return {"success": False}
    def uninstallRoblox(self, studio: bool=False, clearUserData: bool=True, debug: bool=False):
        self.clearCache()
        open_procs = self.getRobloxProcesses(studio=studio, include_create_time=False)
        if open_procs:
            self._killProcessList(open_procs)
            printDebugMessage(debug, "Ending Roblox Instances..")
        import shutil
        if self.__main_os__ == "Darwin":
            try:
                target_app = macOS_studioDir if studio else macOS_dir
                if os.path.exists(target_app):
                    if submit_status: submit_status.submit("[UNINSTALL] Removing app..", 0)
                    printDebugMessage(debug, f"Removing {'Roblox Studio' if studio else 'Roblox'} App from Applications..")
                    shutil.rmtree(target_app, ignore_errors=True)
                rbx_lib = os.path.join(user_folder, "Library", "Roblox")
                cleanup_steps = [
                    (os.path.join(rbx_lib, "OTAPatchBackups"), "[UNINSTALL] Removing OTA Patch Backups..", "Removing OTA Patch Backups..", 20),
                    (os.path.join(rbx_lib, "placeIDEState"), "[UNINSTALL] Place IDE States..", "Removing Place IDE States..", 40),
                    (os.path.join(user_folder, "Library", "Logs", "Roblox"), "[UNINSTALL] Removing Logs..", "Removing Roblox Logs..", 60),
                ]
                if clearUserData: cleanup_steps.append((rbx_lib, "[UNINSTALL] Removing Roblox User Data..", "Removing Roblox User Data..", 80))
                for path, status_msg, dbg_msg, pct in cleanup_steps:
                    if os.path.exists(path):
                        if submit_status: submit_status.submit(status_msg, pct)
                        printDebugMessage(debug, dbg_msg)
                        shutil.rmtree(path, ignore_errors=True)
                if submit_status: submit_status.submit("[UNINSTALL] Successfully uninstalled Roblox!", 100)
            except Exception as e: printErrorMessage(f"Something went wrong deleting Roblox: {str(e)}")
        elif self.__main_os__ == "Windows":
            try:
                proc_name = self.getRobloxProcessName(studio=studio)
                if os.path.isdir(windows_versions_dir):
                    with os.scandir(windows_versions_dir) as entries:
                        for entry in entries:
                            if entry.is_dir() and os.path.exists(os.path.join(entry.path, proc_name)):
                                if submit_status: submit_status.submit("[UNINSTALL] Removing app..", 0)
                                printDebugMessage(debug, "Removing Roblox App from System..")
                                shutil.rmtree(entry.path, ignore_errors=True)
                cleanup_steps = [
                    (os.path.join(windows_dir, "OTAPatchBackups"), "[UNINSTALL] Removing OTA Patch Backups..", "Removing OTA Patch Backups..", 45),
                    (os.path.join(windows_dir, "placeIDEState"), "[UNINSTALL] Removing Place IDE States..", "Removing Place IDE States..", 60),
                    (os.path.join(windows_dir, "Downloads", "roblox-player"), "[UNINSTALL] Removing Roblox Downloads..", "Removing Downloads..", 75),
                    (os.path.join(windows_dir, "UniversalApp"), "[UNINSTALL] Removing Universe App..", "Removing Universal App..", 85),
                    (os.path.join(windows_dir, "logs"), "[UNINSTALL] Removing Logs..", "Removing Roblox Logs..", 90),
                ]
                if clearUserData: cleanup_steps.append((windows_dir, "[UNINSTALL] Removing Roblox User Data..", "Removing Roblox User Data..", 95))
                for path, status_msg, dbg_msg, pct in cleanup_steps:
                    if os.path.exists(path):
                        if submit_status: submit_status.submit(status_msg, pct)
                        printDebugMessage(debug, dbg_msg)
                        shutil.rmtree(path, ignore_errors=True)
                if submit_status: submit_status.submit("[UNINSTALL] Successfully uninstalled Roblox!", 100)
            except Exception as e: printErrorMessage(f"Something went wrong starting Roblox Installer: {str(e)}")
        else:
            self.unsupportedFunction()
            if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Roblox Manager is only supported for macOS and Windows.", 100)
    def reinstallRoblox(self, studio: bool=False, debug: bool=False, clearUserData: bool=True, disableRobloxAutoOpen: bool=False, copyRobloxInstallerPath: str="", downloadInstaller: bool=False, downloadToken: typing.Optional[str]=None):
        if self.__main_os__ in ("Darwin", "Windows"):
            client_label = "Studio" if studio else "Player"
            open_procs = self.getRobloxProcesses(studio=studio, include_create_time=False)
            if open_procs:
                self._killProcessList(open_procs)
                printDebugMessage(debug, f"Ending Roblox {client_label} Instances..")
            channel = "LIVE"
            if downloadInstaller:
                channel_res = self.getCurrentClientVersion(studio=studio)
                if channel_res.get("success"): channel = channel_res.get("channel", "LIVE")           
            if submit_status: submit_status.submit(f"Uninstalling Roblox {client_label}", 0)
            self.uninstallRoblox(studio=studio, debug=debug, clearUserData=clearUserData)
            if submit_status: submit_status.submit(f"Installing Roblox {client_label}", 50)
            s = self.installRoblox(studio=studio, debug=debug, disableRobloxAutoOpen=disableRobloxAutoOpen, copyRobloxInstallerPath=copyRobloxInstallerPath, downloadInstaller=downloadInstaller, downloadChannel=channel, downloadToken=downloadToken)
            if submit_status: submit_status.submit(f"Successfully reinstalled Roblox {client_label}!", 100)
            return s
        else:
            self.unsupportedFunction()
            if submit_status: submit_status.submit(f"{submit_status.error()}[INSTALL] Roblox Manager is only supported for macOS and Windows.", 100)
            return {"success": False}
    def temporaryResetCustomizableVariables(self):
        global macOS_dir, macOS_studioDir, macOS_beforeClientServices, macOS_installedPath
        global windows_dir, windows_versions_dir, windows_player_folder_name, windows_studio_folder_name
        org_macOS_dir, org_macOS_studioDir, org_macOS_beforeClientServices, org_macOS_installedPath = macOS_dir, macOS_studioDir, macOS_beforeClientServices, macOS_installedPath
        org_windows_dir, org_windows_versions_dir, org_windows_player_folder_name, org_windows_studio_folder_name = windows_dir, windows_versions_dir, windows_player_folder_name, windows_studio_folder_name
        app_folder = getInstallableApplicationsFolder()
        macOS_dir = os.path.join(app_folder, "Roblox.app")
        macOS_studioDir = os.path.join(app_folder, "RobloxStudio.app")
        macOS_beforeClientServices = os.path.join("Contents", "MacOS")
        macOS_installedPath = os.path.join(app_folder)
        windows_dir = os.path.join(_local_appdata or "", "Roblox")
        windows_versions_dir = os.path.join(windows_dir, "Versions")
        windows_player_folder_name = ""
        windows_studio_folder_name = ""
        return CustomizableVariables(org_macOS_dir, org_macOS_studioDir, org_macOS_beforeClientServices, org_macOS_installedPath, org_windows_dir, org_windows_versions_dir, org_windows_player_folder_name, org_windows_studio_folder_name)
    def calculateRobloxHash(self, file_path: str):
        import hashlib
        try:
            with open(file_path, "rb") as f:
                if hasattr(hashlib, "file_digest"): return hashlib.file_digest(f, "md5").hexdigest()
                hasher = hashlib.md5()
                while True:
                    chunk = f.read(1048576)
                    if not chunk: break
                    hasher.update(chunk)
                return hasher.hexdigest()
        except Exception: return None
    def closeRobloxAfterInstaller(self, studio: bool=False, debug: bool=False, submit_status=None):
        for i in range(15):
            printDebugMessage(debug, f"Waited: {i}/15 seconds")
            if submit_status: submit_status.submit("[INSTALL] Awaiting Roblox to Close..", 90)
            open_procs = self.getRobloxProcesses(studio=studio, include_create_time=False)
            if open_procs:
                self._killProcessList(open_procs)
                break
            time.sleep(1)
    def _getInstalledWebView2Version(self) -> typing.Optional[str]:
        if self.__main_os__ != "Windows": return None
        try:
            w_api = _getWin32Module("win32api")
            w_con = _getWin32Module("win32con")
            if pip_class.getIf32BitWindows():
                reg_sets = [
                    (w_con.HKEY_LOCAL_MACHINE, "SOFTWARE\\Microsoft\\EdgeUpdate\\Clients\\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}", w_con.KEY_WOW64_64KEY),
                    (w_con.HKEY_CURRENT_USER, "Software\\Microsoft\\EdgeUpdate\\Clients\\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}", 0)
                ]
            else:
                reg_sets = [
                    (w_con.HKEY_LOCAL_MACHINE, "SOFTWARE\\WOW6432Node\\Microsoft\\EdgeUpdate\\Clients\\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}", 0),
                    (w_con.HKEY_CURRENT_USER, "Software\\Microsoft\\EdgeUpdate\\Clients\\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}", 0)
                ]
            for hive, path, view in reg_sets:
                try:
                    reg_key = w_api.RegOpenKeyEx(hive, path, 0, w_con.KEY_READ | view)
                    version, _ = w_api.RegQueryValueEx(reg_key, "pv")
                    w_api.RegCloseKey(reg_key)
                    if version: return version
                except Exception: pass
        except Exception: pass
        return None
    def installWebView2Runtime(self, exe_path: str, debug: bool=False):
        if self.__main_os__ != "Windows": return
        vers = self._getInstalledWebView2Version()
        if vers:
            printDebugMessage(debug, f"WebView2 (vers: {vers}) is currently installed!")
            return
        try:
            import subprocess
            web2_res = subprocess.run([exe_path, "/silent", "/install"])
            if web2_res.returncode == 0: printDebugMessage(debug, "WebView2 has been installed successfully!")
            elif web2_res.returncode == 2147747880: printDebugMessage(debug, "WebView2 is currently installed!")
            else: printErrorMessage(f"WebView2 has failed to be installed! Code: {web2_res.returncode}")
        except Exception as e: printErrorMessage(f"WebView2 has failed to be installed! Exception: {str(e)}")
    def getBestRobloxDownloadServer(self): return self.optimal_download_location
    
    # Launcher
    def openRoblox(self, studio: bool=False, forceQuit: bool=False, startData: typing.Union[typing.List[str], str]="", debug: bool=False, attachInstance: bool=False, allowRobloxOtherLogDebug: bool=False, mainLogFile: str="", oneThreadedInstance: bool=True) -> typing.Optional["RobloxInstance"]:
        if self.__main_os__ not in ("Darwin", "Windows"):
            self.unsupportedFunction()
            return
        client_label = "Studio" if studio else "Player"
        if forceQuit:
            open_procs = self.getRobloxProcesses(studio=studio, include_create_time=False)
            if open_procs:
                printDebugMessage(debug, f"Ending {client_label} Instances..")
                self._killProcessList(open_procs)
        printDebugMessage(debug, "Applying App Storage Patch..")
        self.applyAppStoragePatch()
        printDebugMessage(debug, "Preparing for Launch..")
        if not startData: startData = []
        elif isinstance(startData, str):
            import shlex
            startData = shlex.split(startData)
        startData = [item for item in startData if item]
        success = False
        import subprocess
        if self.__main_os__ == "Darwin":
            tar_dir = macOS_studioDir if studio else macOS_dir
            com = ["/usr/bin/open"]
            if studio: com.append("-n")
            com.extend(["-a", tar_dir])
            com.extend(startData)
            printDebugMessage(debug, f"Running macOS command: {com}")
            a = subprocess.run(com, check=True)
            success = (a.returncode == 0)
        elif self.__main_os__ == "Windows":
            roblox_dir = self.getRobloxInstallFolder(studio=studio)
            if not roblox_dir:
                printLog("Roblox couldn't be found.")
                return None
            com = [os.path.join(roblox_dir, f"Roblox{client_label}Beta.exe")] + startData
            printDebugMessage(debug, f"Running Windows command: {com}")
            a = subprocess.Popen(com, stdout=subprocess.DEVNULL, creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
            success = (a.pid is not None)
        if not success or not attachInstance: return None
        time.sleep(1 if self.__main_os__ == "Windows" else 2)
        cur_open_pid = self.getLatestOpenedRobloxPid(studio=studio)
        if not cur_open_pid: return None
        psutil_mod = _getPsutil()
        cur_open_pid_int = int(cur_open_pid) if cur_open_pid.isdigit() else -1
        test_instance = RobloxInstance(
            self, pid=cur_open_pid, studio=studio, debug_mode=False, 
            allow_other_logs=allowRobloxOtherLogDebug, await_log_creation=False, 
            one_threaded=oneThreadedInstance, start_watchdog=False
        )
        start_time = time.time()
        while cur_open_pid_int == -1 or psutil_mod.pid_exists(cur_open_pid_int):
            if len(test_instance.getWindowsOpened()) > 0:
                time.sleep(5)
                if len(test_instance.getWindowsOpened()) > 0: break  
            if time.time() > start_time + 20: break
            time.sleep(0.5)
        final_pid = self.getLatestOpenedRobloxPid(studio=studio)
        if final_pid:
            kwargs = {
                "pid": final_pid, "studio": studio, "log_file": mainLogFile, 
                "debug_mode": debug, "allow_other_logs": allowRobloxOtherLogDebug, 
                "await_log_creation": True, "one_threaded": oneThreadedInstance
            }
            if self.__main_os__ == "Windows": kwargs["created_mutex"] = False 
            return RobloxInstance(self, **kwargs)
    def getServerInformation(self, placeId: int, jobId: str, debug: bool=False):
        "Server information is sourced from RoValra's API."
        try:    
            printDebugMessage(debug, "Sending Request to RoValra Servers..") 
            res = requests.get(f"https://apis.rovalra.com/v1/servers/details?place_id={placeId}&server_ids={jobId}")
            if res.ok:
                jso = res.json
                servers = jso.get("servers")
                if servers:
                    for server in servers:
                        if server.get("server_id") == jobId:
                            printDebugMessage(debug, f"Successfully got server information! URL: ({res.url})")
                            return {"success": True, "server": server}
            printDebugMessage(debug, f"Something went wrong ({res.url}): {res.text} | {res.status_code}")
            return {"success": False, "message": "Something went wrong."}
        except Exception as e:
            printDebugMessage(debug, str(e))
            return {"success": False, "message": "There was an error checking. Please check your internet connection!"}
    def parseRobloxLauncherURL(self, url: str=""): return dict(s.split(':', 1) for s in url.split('+')[1:] if ':' in s)
    def createRobloxLauncherURL(self, url_scheme: str="roblox", data: typing.Optional[typing.Dict[str, str]]=None):
        if not data: data = {}
        return f"{url_scheme}:1+{'+'.join(f'{k}:{v}' for k, v in data.items())}"
        
    # Settings 
    def getRobloxAppSettings(self):
        if self.__main_os__ == "Darwin": p = os.path.join(user_folder, "Library", "Roblox", "LocalStorage", "appStorage.json")
        elif self.__main_os__ == "Windows": p = os.path.join(windows_dir, "LocalStorage", "appStorage.json")
        else:
            self.unsupportedFunction()
            return {"success": False, "message": "OS not compatible."}
        appStorage = {}
        try:
            if os.path.exists(p):
                with open(p, "r", encoding="utf-8") as f: appStorage = json.load(f)
        except Exception: appStorage = {}
        user_id_str = appStorage.get("UserId")
        app_cfg = appStorage.get("AppConfiguration")
        exp_cache = appStorage.get("ExperimentCache")
        pol_resp = appStorage.get("PolicyServiceHttpResponse")
        return {
            "success": True, 
            "loggedInUser": {
                "id": int(user_id_str) if (isinstance(user_id_str, str) and user_id_str.isdigit()) else None,
                "name": appStorage.get("Username"),
                "under13": appStorage.get("IsUnder13") == "true",
                "displayName": appStorage.get("DisplayName"),
                "countryCode": appStorage.get("CountryCode"),
                "membership": appStorage.get("Membership"),
                "membershipActive": appStorage.get("Membership") != "0",
                "theme": appStorage.get("AuthenticatedTheme")
            },
            "outputDeviceGUID": appStorage.get("SelectedOutputDeviceGuid"),
            "robloxLocaleId": appStorage.get("RobloxLocaleId"),
            "browerTrackerId": appStorage.get("BrowserTrackerId"),
            "appConfiguration": json.loads(app_cfg) if app_cfg else {},
            "experimentCache": json.loads(exp_cache) if exp_cache else {},
            "policyServiceResponse": json.loads(pol_resp) if pol_resp else {}
        }
    def applyAppStoragePatch(self):
        try:
            if self.__main_os__ == "Darwin": p = os.path.join(user_folder, "Library", "Roblox", "LocalStorage", "appStorage.json")
            elif self.__main_os__ == "Windows": p = os.path.join(windows_dir, "LocalStorage", "appStorage.json")
            else:
                self.unsupportedFunction()
                return {"success": False, "message": "OS not compatible."}
            if p and os.path.exists(p): 
                with open(p, "r", encoding="utf-8") as f: appStorage = json.load(f)
                if "UpdateControllerCacheJsonPayload" in appStorage or "_UpdateControllerCacheJsonPayload" not in appStorage:
                    appStorage["_UpdateControllerCacheJsonPayload"] = appStorage.pop("UpdateControllerCacheJsonPayload", "")
                    with open(p, "w", encoding="utf-8") as f: json.dump(appStorage, f)
            return {"success": True, "message": "App Storage Patch Success!"}
        except Exception as e: return {"success": False, "message": f"Exception occurred: {str(e)}"}
    def installFastFlags(self, fflags: dict, studio: bool=False, askForPerms: bool=False, merge: bool=True, flat: bool=False, endRobloxInstances: bool=True, debug: bool=False, main: bool=False):
        is_main = __name__ == "__main__" or main is True
        app_name = "Roblox Studio" if studio else "Roblox"
        if self.__main_os__ not in ("Darwin", "Windows"):
            self.unsupportedFunction()
            if not is_main and submit_status: submit_status.submit(f"{submit_status.error()}[FFLAGS] Roblox Manager is only supported for macOS and Windows.", 100)
            return
        if not is_main and askForPerms:
            if submit_status: submit_status.submit("[FFLAGS] Asking for permissions..", 0)
            printLog("Would you like to continue with the Roblox Fast Flag installation? (y/n)")
            printLog("WARNING! This will force-quit any open Roblox windows! Please close them in order to prevent data loss!")
            if input("> ").lower() != "y":
                printLog("Stopped installation..")
                if submit_status: submit_status.submit(f"{submit_status.error()}[FFLAGS] Asking for permissions..", 0)
                return
        if endRobloxInstances:
            msg = ts(f"Closing any open {app_name} windows..")
            if is_main: printMainMessage(msg)
            else:
                if submit_status: submit_status.submit("[FFLAGS] Ending Roblox Windows..", 10)
                printDebugMessage(debug, msg)
            self.endRoblox(studio=studio)
        set_location = None
        if self.__main_os__ == "Darwin":
            base_dir = macOS_studioDir if studio else macOS_dir
            set_location = os.path.join(base_dir, macOS_beforeClientServices, "ClientSettings", "ClientAppSettings.json")
        elif self.__main_os__ == "Windows":
            if is_main: printMainMessage("Finding latest Roblox Version..")
            roblox_dir = self.getRobloxInstallFolder(studio=studio)
            if not roblox_dir and not (orangeblox_mode and not is_main):
                err_msg = ts("Roblox couldn't be found.")
                if is_main: printErrorMessage(err_msg)
                else:
                    printLog(err_msg)
                    if submit_status: submit_status.submit(f"{submit_status.error()}[FFLAGS] {err_msg}", 100)
                return
            if roblox_dir:
                if is_main: printMainMessage(f"Found version: {roblox_dir}")
                set_location = os.path.join(roblox_dir, "ClientSettings", "ClientAppSettings.json")
        if not (orangeblox_mode and is_main) and set_location:
            dir_name = os.path.dirname(set_location)
            if is_main: printMainMessage("Generating ClientSettings Folder..")
            else:
                if submit_status: submit_status.submit("[FFLAGS] Creating ClientSettings Folder..", 25)
                printDebugMessage(debug, ts("Creating ClientSettings folder.."))
            if not os.path.exists(dir_name):
                makedirs(dir_name)
                if is_main: printSuccessMessage(f"Created {dir_name}..")
            elif is_main: printWarnMessage("Client Settings is already created. Skipping Folder Creation..")
        obx_plist_data = None
        obx_plist_path = None
        if merge:
            if is_main: printMainMessage("Reading Previous Configurations..")
            elif submit_status: submit_status.submit("[FFLAGS] Merging Possible Configurations..", 45)
            try:
                merge_json = {}
                flag_key = "EFlagRobloxStudioFlags" if studio else "EFlagRobloxPlayerFlags"
                if is_main and orangeblox_mode and self.__main_os__ == "Darwin":
                    obx_plist_path = os.path.join(getUserFolder(), "Library", "Preferences", "dev.efaz.orangeblox.plist")
                    if os.path.exists(obx_plist_path):
                        obx_plist_data = plist_class.readPListFile(obx_plist_path)
                        merge_json = obx_plist_data.get("Configuration", {})
                    if flag_key not in merge_json: merge_json[flag_key] = {}
                    merge_json[flag_key].update(fflags)
                    fflags = merge_json
                elif is_main and orangeblox_mode and self.__main_os__ in ("Windows",) and os.path.exists(os.path.join(cur_path, "Configuration.json")):
                    with open(os.path.join(cur_path, "Configuration.json"), "rb") as f: raw_data = f.read()
                    try: merge_json = json.loads(raw_data)
                    except Exception:
                        import zlib
                        merge_json = json.loads(zlib.decompress(raw_data))
                    if flag_key not in merge_json: merge_json[flag_key] = {}
                    merge_json[flag_key].update(fflags)
                    fflags = merge_json
                elif set_location and os.path.exists(set_location):
                    with open(set_location, "r", encoding="utf-8") as f: merge_json = json.load(f)
                    merge_json.update(fflags)
                    fflags = merge_json
                    if not is_main: printDebugMessage(debug, "Successfully merged the JSON in the ClientSettings folder with the provided json!")
            except Exception as e:
                err_msg = f"Something went wrong while trying to generate a merged JSON: {str(e)}"
                if is_main: printErrorMessage(err_msg)
                else: printLog(err_msg)
        if is_main: printMainMessage("Writing ClientAppSettings.json")
        elif submit_status: submit_status.submit("[FFLAGS] Saving Configuration..", 50)
        saved_path = set_location
        if is_main and orangeblox_mode and self.__main_os__ == "Darwin":
            pref_path = obx_plist_path or os.path.join(getUserFolder(), "Library", "Preferences", "dev.efaz.orangeblox.plist")
            if obx_plist_data is not None: app_config = obx_plist_data
            else: app_config = plist_class.readPListFile(pref_path) if os.path.exists(pref_path) else {}
            app_config["Configuration"] = fflags
            plist_class.writePListFile(pref_path, app_config, binary=True)
            saved_path = pref_path
        elif is_main and orangeblox_mode and self.__main_os__ in ("Windows",) and os.path.exists(os.path.join(cur_path, "Configuration.json")):
            import zlib
            data_in_string = zlib.compress(json.dumps(fflags).encode('utf-8'))
            saved_path = os.path.join(cur_path, "Configuration.json")
            with open(saved_path, "wb") as f: f.write(data_in_string)
        elif set_location:
            with open(set_location, "w", encoding="utf-8") as f: json.dump(fflags, f, indent=None if flat else 4)
        if not is_main:
            if submit_status: submit_status.submit("[FFLAGS] Saved FFlags!", 100)
            printDebugMessage(debug, "Saved to ClientAppSettings.json successfully!")
        else:
            printSuccessMessage("DONE!")
            if orangeblox_mode:
                printSuccessMessage("Your fast flags were successfully saved into your Fast Flag Settings!")
                printSuccessMessage(f"If you'd like to update your fast flags, go to: {saved_path}")
            else:
                printSuccessMessage(f"Your FFlags have been installed to {app_name}!")
                printSuccessMessage("Please know that you'll have to use this script again after every update/reinstall!")
                printSuccessMessage(f"If you'd like to update your fast flags, go to: {saved_path}")
                printSuccessMessage("Additionally, you may install a Roblox bootstrap on your computer to automatically do this.")
                printMainMessage(f"Would you like to open {app_name}? (y/n)")
                if input("> ").lower() == "y": self.openRoblox(studio=studio)
    def getCurrentFastFlags(self, studio: bool=False, debug: bool=False):
        if self.__main_os__ not in ("Darwin", "Windows"):
            self.unsupportedFunction()
            return {}
        flags_final = {}
        if self.__main_os__ == "Darwin":
            base_dir = macOS_studioDir if studio else macOS_dir
            roblox_dir = os.path.join(base_dir, macOS_beforeClientServices)
        elif self.__main_os__ == "Windows":
            roblox_dir = self.getRobloxInstallFolder(studio=studio)
            if not roblox_dir: return {}
        client_settings_dir = os.path.join(roblox_dir, "ClientSettings") if roblox_dir else None
        settings_file = os.path.join(client_settings_dir, "ClientAppSettings.json") if client_settings_dir else None
        if not orangeblox_mode and client_settings_dir and not os.path.exists(client_settings_dir): makedirs(client_settings_dir)
        if orangeblox_mode:
            try:
                merge_json = {}
                if self.__main_os__ == "Darwin":
                    pref_path = os.path.join(getUserFolder(), "Library", "Preferences", "dev.efaz.orangeblox.plist")
                    if os.path.exists(pref_path):
                        app_configuration = plist_class.readPListFile(pref_path)
                        merge_json = app_configuration.get("Configuration", {})
                elif self.__main_os__ in ("Windows",) and os.path.exists(os.path.join(cur_path, "Configuration.json")):
                    printMainMessage("Reading Previous Configurations..")
                    with open(os.path.join(cur_path, "Configuration.json"), "rb") as f: raw_data = f.read()
                    try: merge_json = json.loads(raw_data)
                    except Exception:
                        import zlib
                        merge_json = json.loads(zlib.decompress(raw_data).decode("utf-8", errors="ignore"))
                flag_key = "EFlagRobloxStudioFlags" if studio else "EFlagRobloxPlayerFlags"
                flags_final = merge_json.get(flag_key, {})
            except Exception as e: printErrorMessage(f"Something went wrong while trying to generate a merged JSON: {str(e)}")
        elif settings_file and os.path.exists(settings_file):
            try:
                printMainMessage("Reading Previous Client App Settings..")
                with open(settings_file, "r", encoding="utf-8") as f: flags_final = json.load(f)
            except Exception as e: printErrorMessage(f"Something went wrong while trying to generate a merged JSON: {str(e)}")
        return flags_final
    def installGlobalBasicSettings(self, globalsettings: dict, studio: bool=False, askForPerms: bool=False, endRobloxInstances: bool=True, flat: bool=False, debug: bool=False):
        if askForPerms:
            if submit_status: submit_status.submit("[GLOBALSETTINGS] Asking for permissions..", 0)
            printLog("Would you like to continue with the Roblox Fast Flag installation? (y/n)")
            printLog("WARNING! This will force-quit any open Roblox windows! Please close them in order to prevent data loss!")
            if input("> ").lower() != "y":
                printLog("Stopped installation..")
                return
        if self.__main_os__ == "Darwin": roblox_app_location = os.path.join(user_folder, "Library", "Roblox")
        elif self.__main_os__ == "Windows": roblox_app_location = windows_dir
        else:
            self.unsupportedFunction()
            if submit_status: submit_status.submit(f"{submit_status.error()}[GLOBALSETTINGS] Roblox Manager is only supported for macOS and Windows.", 0)
            return  
        if endRobloxInstances:
            if submit_status: submit_status.submit("[GLOBALSETTINGS] Ending Roblox Windows..", 10)
            printDebugMessage(debug, f"Closing any open {'Roblox Studio' if studio else 'Roblox'} windows..")
            self.endRoblox(studio=studio)
        if submit_status: submit_status.submit("[GLOBALSETTINGS] Finding Global Basic Settings..", 25)
        target_path = None
        if os.path.isdir(roblox_app_location):
            with os.scandir(roblox_app_location) as entries:
                for entry in entries:
                    if "GlobalBasicSettings" in entry.name:
                        if studio and "_Studio" not in entry.name: continue
                        target_path = entry.path
                        break
        if not target_path:
            if submit_status: submit_status.submit(f"{submit_status.error()}[GLOBALSETTINGS] Unable to find file.", 100)
            printLog("Unable to find settings file.")
            return
        if submit_status: submit_status.submit("[GLOBALSETTINGS] Found Global Basic Settings File!", 25)
        printDebugMessage(debug, f"Founded File Name: {os.path.basename(target_path)}")
        printDebugMessage(debug, "Reading Settings XML..")
        if submit_status: submit_status.submit("[GLOBALSETTINGS] Reading XML File!", 25)
        import xml.etree.ElementTree as ET
        if submit_status: submit_status.submit("[GLOBALSETTINGS] Finding root of file!", 30)
        referent = None
        with open(target_path, "r", encoding="utf-8") as f:
            head_chunk = f.read(4096)
            ref_match = self._REGEX_XML_REFERENT.search(head_chunk)
            if ref_match: referent = ref_match.group(1)
            else:
                xml_original_root = ET.fromstring(head_chunk + f.read())
                item_class = xml_original_root.find(".//Item")
                referent = item_class.get("referent") if item_class is not None else None
        if submit_status: submit_status.submit("[GLOBALSETTINGS] Recreating XML Base!", 45)
        printDebugMessage(debug, "Recreating XML Tree..")
        xml_root = ET.Element("roblox", {
            "xmlns:xmime": "http://www.w3.org/2005/05/xmlmime",
            "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
            "xsi:noNamespaceSchemaLocation": "https://www.roblox.com/roblox.xsd",
            "version": "4"
        })
        item_attrs = {"class": "UserGameSettings"}
        if referent is not None: item_attrs["referent"] = referent
        xml_item = ET.SubElement(xml_root, "Item", item_attrs)
        xml_properties = ET.SubElement(xml_item, "Properties")
        if submit_status: submit_status.submit("[GLOBALSETTINGS] Recreating XML Tree!", 70)
        for key, value in globalsettings.items():
            prop_type = value.get("type")
            prop_value = value.get("data")
            if prop_type == "Vector2":
                vector2_element = ET.SubElement(xml_properties, "Vector2", {"name": key})
                ET.SubElement(vector2_element, "X").text = str(prop_value[0])
                ET.SubElement(vector2_element, "Y").text = str(prop_value[1])
            else: ET.SubElement(xml_properties, prop_type, {"name": key}).text = str(prop_value)
        if submit_status: submit_status.submit("[GLOBALSETTINGS] Finalizing Tree!", 90)
        printDebugMessage(debug, "Finalizing XML Tree..")
        if not flat and hasattr(ET, "indent"): ET.indent(xml_root, space="    ")
        final_xml_contents = ET.tostring(xml_root, encoding="utf-8", xml_declaration=True).decode("utf-8")
        printDebugMessage(debug, "Saving to File..")
        with open(target_path, "w", encoding="utf-8") as f: f.write(final_xml_contents)
        if submit_status: submit_status.submit("[GLOBALSETTINGS] Successfully saved Global Basic Settings!", 100)
        printDebugMessage(debug, "Successfully saved Global Basic Settings!")
    @staticmethod
    def _convertXmlValue(value: typing.Optional[str]):
        if value is None: return None
        low = value.lower()
        if low == "true": return True
        elif low == "false": return False
        try: return float(value) if "." in value else int(value)
        except ValueError: return value
    def getRobloxGlobalBasicSettings(self, studio: bool=False):
        if self.__main_os__ == "Darwin": roblox_app_location = os.path.join(user_folder, "Library", "Roblox")
        elif self.__main_os__ == "Windows": roblox_app_location = windows_dir
        else:
            self.unsupportedFunction()
            return {"success": False, "message": "OS not compatible."}   
        target_path = None
        if os.path.isdir(roblox_app_location):
            with os.scandir(roblox_app_location) as entries:
                for entry in entries:
                    if "GlobalBasicSettings" in entry.name:
                        if studio and "_Studio" not in entry.name: continue
                        target_path = entry.path
                        break
        if target_path:
            import xml.etree.ElementTree as ET
            xml_root = ET.parse(target_path).getroot()
            convert = self._convertXmlValue
            final_settings = {}
            for prop in xml_root.findall(".//Properties/*"):
                prop_key = prop.get("name")
                if prop.tag == "Vector2":
                    x_el = prop.find("X")
                    y_el = prop.find("Y")
                    final_settings[prop_key] = {"type": prop.tag, "data": (convert(x_el.text if x_el is not None else None), convert(y_el.text if y_el is not None else None))}
                else: final_settings[prop_key] = {"type": prop.tag, "data": convert(prop.text)}
            return {"success": True, "data": final_settings}
        return {"success": False, "message": "Unable to find settings file."}
    def getLatestRobloxAppSettings(self, studio: bool=False, debug: bool=False, bootstrapper: bool=False, bucket: str=""):
        # Mac: https://clientsettingscdn.roblox.com/v2/settings/application/MacDesktopClient | MacClientBootstrapper | MacStudioBootstrapper | MacStudioApp
        # Windows: https://clientsettingscdn.roblox.com/v2/settings/application/PCDesktopClient | PCClientBootstrapper | PCStudioBootstrapper | PCStudioApp
        if bucket in ("LIVE", "production"): bucket = ""
        if self.__main_os__ not in ("Darwin", "Windows"): 
            self.unsupportedFunction()
            return {"success": False, "message": "OS not compatible."}
        cache_key = ("app_settings", studio, bootstrapper, bucket)
        def _fetch():
            try:
                printDebugMessage(debug, "Sending Request to Roblox Servers..") 
                app_type = self.getSystemApplicationType(studio=studio, bootstrapper=bootstrapper)
                url = f"https://clientsettingscdn.roblox.com/v2/settings/application/{app_type}" + (f"/bucket/{bucket}" if bucket else "")
                res = requests.get(url)
                if res.ok:
                    jso = res.json
                    if jso.get("applicationSettings"):
                        printDebugMessage(debug, f"Successfully got application settings! URL: ({res.url})")
                        return {"success": True, "application_settings": jso.get("applicationSettings")}
                printDebugMessage(debug, f"Something went wrong ({res.url}): {res.text} | {res.status_code}")
                return {"success": False, "message": "Something went wrong."}
            except Exception as e:
                printDebugMessage(debug, str(e))
                return {"success": False, "message": "There was an error checking. Please check your internet connection!"}
        return self.getCachedOrFetch(cache_key, _fetch)
    def getFastFlagsAllowlist(self, debug: bool=False, bucket: str=""):
        cache_key = ("fflags_allowlist", bucket)
        def _fetch():
            try:
                latest_app_settings = self.getLatestRobloxAppSettings(debug=debug, bucket=bucket)
                if latest_app_settings.get("success") is True:
                    app_settings = latest_app_settings.get("application_settings")
                    if app_settings and app_settings.get("DFStringAllowedPublicFlags"):
                        import base64
                        base64_decoded = base64.b64decode(app_settings.get("DFStringAllowedPublicFlags"))
                        json_final = json.loads(base64_decoded)
                        if json_final and json_final.get("Allowed"): return {"success": True, "allowlist": json_final.get("Allowed")}
                        return {"success": False, "message": "Failed to get fast flags allowlist. Code: 2"}
                    return {"success": False, "message": "Failed to get fast flags allowlist. Code: 1"}
                return {"success": False, "message": "Failed to get latest Roblox app settings."}
            except Exception as e:
                printDebugMessage(debug, str(e))
                return {"success": False, "message": "There was an error checking. Please check your internet connection!"}
        return self.getCachedOrFetch(cache_key, _fetch)
    def parseBinaryCookies(self, bf: typing.BinaryIO, target_name: typing.Optional[str]=None):
        import struct
        bf.seek(0)
        magic = bf.read(4)
        if not magic: raise ValueError("The file is empty.")
        if magic != b"cook": raise ValueError("Invalid binary cookies file.")
        num_pages = struct.unpack(">i", bf.read(4))[0]
        page_sizes_data = bf.read(4 * num_pages)
        page_sizes = struct.unpack(">" + "i" * num_pages, page_sizes_data)
        target_bytes = target_name.encode("utf-8") if target_name is not None else None
        extracted_cookies = []
        for page_size in page_sizes:
            page_bytes = bf.read(page_size)
            if len(page_bytes) < page_size: break
            if target_bytes is not None and target_bytes not in page_bytes: continue
            num_cookies = struct.unpack_from("<i", page_bytes, 4)[0]
            cookie_offsets = struct.unpack_from("<" + "i" * num_cookies, page_bytes, 8)
            for offset in cookie_offsets:
                name_offset, _, value_offset = struct.unpack_from("<iii", page_bytes, offset + 20)
                n_start = offset + name_offset
                n_end = page_bytes.find(b'\0', n_start)
                if target_bytes is not None:
                    raw_name = page_bytes[n_start:n_end] if n_end != -1 else page_bytes[n_start:]
                    if raw_name != target_bytes: continue
                v_start = offset + value_offset
                v_end = page_bytes.find(b'\0', v_start)
                extracted_cookies.append({
                    "name": target_name if target_bytes is not None else page_bytes[n_start:n_end if n_end != -1 else None].decode("utf-8", errors="ignore"),
                    "value": page_bytes[v_start:v_end if v_end != -1 else None].decode("utf-8", errors="ignore")
                })
                if target_bytes is not None: return extracted_cookies
        return extracted_cookies
    def parseRobloxCookieFile(self, file_path: str="", file_index: int=1):
        if not file_path: return None
        if main_os == "Windows":
            if not file_path.endswith(".dat"): return None
            import base64
            with open(file_path, "r", encoding="utf-8") as f: cookie_file = json.load(f)
            encoded_cookies = cookie_file.get("CookiesData")
            if encoded_cookies is None: return None
            base64_downed = base64.b64decode(encoded_cookies)
            cookie_data = _getWin32Module("win32crypt").CryptUnprotectData(base64_downed, None, None, None, 0)[1]
            match = self.REGEX_ROBLOSECURITY.search(cookie_data)
            if match is None: return None
            return match[file_index].decode("utf-8", errors="ignore")
        elif main_os == "Darwin":
            if not file_path.endswith(".binarycookies"): return None
            with open(file_path, "rb") as f: cookies = self.parseBinaryCookies(f, target_name=".ROBLOSECURITY")
            if cookies: return cookies[0].get("value")
        else: self.unsupportedFunction()
    def getRobloxCookieFileLocation(self, studio: bool=False):
        if main_os == "Windows": 
            cookie_path = os.path.join(windows_dir, "LocalStorage", "RobloxCookies.dat")
            if os.path.exists(cookie_path): return cookie_path, 1
            return None, None
        elif main_os == "Darwin":
            cookie_file = "com.roblox.RobloxStudio.binarycookies" if studio else "com.roblox.RobloxPlayer.binarycookies"
            cookie_path = os.path.join(user_folder, "Library", "HTTPStorages", cookie_file)
            if os.path.exists(cookie_path): return cookie_path, -1
        else: self.unsupportedFunction()
        return None, None
    def getRobloxCookieHeader(self, studio: bool=False):
        cookie_path, cookie_index = self.getRobloxCookieFileLocation(studio=studio)
        if not cookie_path: return {}
        founded_roblosecurity = self.parseRobloxCookieFile(cookie_path, cookie_index)
        return {".ROBLOSECURITY": founded_roblosecurity}
    def getLoggedOnUser(self, studio: bool=False):
        try:
            cookie_headers = self.getRobloxCookieHeader(studio=studio)
            logged_on_req = requests.get("https://users.roblox.com/v1/users/authenticated/app-launch-info", cookies=cookie_headers)
            if logged_on_req.ok: return {"success": True, "data": logged_on_req.json}
            return {"success": False, "message": "Unable to get logged on user. User may be logged out."}
        except Exception: return {"success": False, "message": "Unable to get logged on user because something went wrong."}
class FlagGarden:
    __slots__ = ("is_studio", "menu_function", "user_id", "settings")
    DEFAULT_SETTINGS = {
            "FPS Unlocker": {
                "function": "fps_unlocker",
                "fflags": [
                    "FFlagTaskSchedulerLimitTargetFpsTo2402",
                    "DFIntTaskSchedulerTargetFps",
                    "FFlagDebugGraphicsPreferVulkan",
                    "FFlagDebugGraphicsDisableMetal",
                    "FFlagGameBasicSettingsFramerateCap1",
                    "FFlagGameBasicSettingsFramerateCap2",
                    "FFlagGameBasicSettingsFramerateCap3",
                    "FFlagGameBasicSettingsFramerateCap4",
                    "FFlagGameBasicSettingsFramerateCap5",
                    "FFlagGameBasicSettingsFramerateCap6",
                    "FFlagGameBasicSettingsFramerateCap7",
                    "FFlagGameBasicSettingsFramerateCap8",
                    "FFlagGameBasicSettingsFramerateCap9",
                    "FFlagGameBasicSettingsFramerateCap10"
                ],
                "studio_only": False
            },
            "Verified Badge": {
                "function": "verified_badge",
                "fflags": [
                    "FStringWhitelistVerifiedUserId"
                ],
                "studio_only": False
            },
            "Replace Charts": {
                "function": "rename_charts_to_discover",
                "fflags": [
                    "FFlagLuaAppChartsPageRenameIXP"
                ],
                "studio_only": False
            },
            "Enable Developer Tools": {
                "function": "enable_developer_tools",
                "fflags": [
                    "FFlagDebugEnableNewWebView2DevTool"
                ],
                "studio_only": False
            },
            "Display FPS": {
                "function": "display_fps",
                "fflags": [
                    "FFlagDebugDisplayFPS"
                ],
                "studio_only": False
            },
            "Disable Ads": {
                "function": "disable_ads",
                "fflags": [
                    "FFlagAdServiceEnabled"
                ],
                "studio_only": False
            },
            "Increase Max Assets Loading": {
                "function": "increase_max_assets_loading",
                "fflags": [
                    "DFIntNumAssetsMaxToPreload",
                    "DFIntAssetPreloading"
                ],
                "studio_only": False
            },
            "Enable Freecam": {
                "function": "enable_freecam",
                "fflags": [
                    "FFlagLoadFreecamModule"
                ],
                "studio_only": False
            },
            "Enable New Camera Controls": {
                "function": "enable_camera_controls",
                "fflags": [
                    "FFlagNewCameraControls"
                ],
                "studio_only": False
            },
            "Hide Internet Disconnect Message": {
                "function": "hide_internet_disconnect_message",
                "fflags": [
                    "DFFlagDebugDisableTimeoutDisconnect"
                ],
                "studio_only": False
            },
            "Disable In-Game Purchases": {
                "function": "disable_in_game_purchases",
                "fflags": [
                    "DFFlagOrder66"
                ],
                "studio_only": False
            },
            "Disable Voice Chat": {
                "function": "disable_voice_chat",
                "fflags": [
                    "DFFlagVoiceChat4"
                ],
                "studio_only": False
            },
            "Disable In-Game Chat": {
                "function": "disable_chat",
                "fflags": [
                    "FFlagDebugForceChatDisabled"
                ],
                "studio_only": False
            },
            "Disable Full Screen Title Bar": {
                "function": "disable_full_screen_title_bar",
                "fflags": [
                    "FIntFullscreenTitleBarTriggerDelayMillis"
                ],
                "studio_only": False
            },
            "Enable Red Text Font": {
                "function": "enable_red_text_font",
                "fflags": [
                    "FStringDebugHighlightSpecificFont"
                ],
                "studio_only": False
            },
            "Remove Automatically Translated": {
                "function": "remove_automatically_translated",
                "fflags": [
                    "FFlagChatTranslationEnableSystemMessage"
                ],
                "studio_only": False
            },
            "Rendering Mode": {
                "function": "graphics_rendering",
                "fflags": [
                    "FFlagDebugGraphicsPreferMetal",
                    "FFlagDebugGraphicsDisableDirect3D11",
                    "FFlagDebugGraphicsPreferVulkan",
                    "FFlagDebugGraphicsPreferOpenGL",
                    "FFlagDebugGraphicsPreferD3D11FL10",
                    "FFlagDebugGraphicsPreferD3D11"
                ],
                "studio_only": False
            },
            "Lighting Mode": {
                "function": "change_lighting_mode",
                "fflags": [
                    "DFFlagDebugRenderForceTechnologyVoxel",
                    "FFlagDebugForceFutureIsBrightPhase2",
                    "FFlagDebugForceFutureIsBrightPhase3",
                    "FFlagRenderUnifiedLighting10",
                    "FFlagUnifiedLightingBetaFeature"
                ],
                "studio_only": False
            },
            "Texture Quality": {
                "function": "change_texture_quality",
                "fflags": [
                    "DFFlagTextureQualityOverrideEnabled",
                    "DFIntTextureQualityOverride"
                ],
                "studio_only": False
            },
            "Disable Highlights": {
                "function": "disable_highlights",
                "fflags": [
                    "DFFlagRenderHighlightManagerPrepare"
                ],
                "studio_only": False
            },
            "Disable VC Beta Badge": {
                "function": "disable_vc_badge",
                "fflags": [
                    "FFlagVoiceBetaBadge",
                    "FFlagTopBarUseNewBadge",
                    "FFlagEnableBetaBadgeLearnMore",
                    "FFlagBetaBadgeLearnMoreLinkFormview",
                    "FFlagControlBetaBadgeWithGuac"
                ],
                "studio_only": False
            },
            "Stutter Animations Fix": {
                "function": "fix_shutter_animations",
                "fflags": [
                    "DFIntTimestepArbiterThresholdCFLThou"
                ],
                "studio_only": False
            },
            "Disable Wi-Fi Disconnect": {
                "function": "disable_wifi_disconnect",
                "fflags": [
                    "DFFlagDebugDisableTimeoutDisconnect"
                ],
                "studio_only": False
            },
            "Rename Connections to Friends": {
                "function": "rename_connections_to_friends",
                "fflags": [
                    "FFlagLuaAppRenameFriendsToConnectionsEdp",
                    "FFlagRenameFriendsToConnections",
                    "FFlagRenameFriendsToConnectionsAppChat2",
                    "FFlagRenameFriendsToConnectionsCoreUI",
                    "FFlagRenameFriendsToConnectionsFriendsMenu",
                    "FFlagRenameFriendsToConnectionsFriendsPage",
                    "FFlagRenameFriendsToConnectionsPartyLobby",
                    "FFlagRenameFriendsToConnectionsProfile",
                    "FFlagRenameFriendsToConnectionsWebviewHeading"
                ],
                "studio_only": False
            },
            "Increase FPS #1": {
                "function": "increase_fps_1",
                "fflags": [
                    "FFlagDebugDisableTelemetryEphemeralCounter",
                    "FFlagDebugDisableTelemetryEphemeralStat",
                    "FFlagDebugDisableTelemetryEventIngest",
                    "FFlagDebugDisableTelemetryPoint",
                    "FFlagDebugDisableTelemetryV2Counter",
                    "FFlagDebugDisableTelemetryV2Event",
                    "FFlagDebugDisableTelemetryV2Stat"
                ],
                "studio_only": False
            },
            "Increase FPS #2": {
                "function": "increase_fps_2",
                "fflags": [
                    "DFIntCSGLevelOfDetailSwitchingDistance",
                    "DFIntCSGLevelOfDetailSwitchingDistanceL12",
                    "DFIntCSGLevelOfDetailSwitchingDistanceL23",
                    "DFIntCSGLevelOfDetailSwitchingDistanceL34",
                    "DFIntTextureQualityOverride",
                    "FFlagDisablePostFx"
                ],
                "studio_only": False
            },
            "Reduce Ping": {
                "function": "reduce_ping",
                "fflags": [
                    "DFIntConnectionMTUSize",
                    "FIntRakNetResendBufferArrayLength",
                    "FFlagOptimizeNetwork",
                    "FFlagOptimizeNetworkRouting",
                    "FFlagOptimizeNetworkTransport",
                    "FFlagOptimizeServerTickRate",
                    "DFIntServerPhysicsUpdateRate",
                    "DFIntServerTickRate",
                    "DFIntRakNetResendRttMultiple",
                    "DFIntRaknetBandwidthPingSendEveryXSeconds",
                    "DFIntOptimizePingThreshold",
                    "DFIntPlayerNetworkUpdateQueueSize",
                    "DFIntPlayerNetworkUpdateRate",
                    "DFIntNetworkPrediction",
                    "DFIntNetworkLatencyTolerance",
                    "DFIntMinimalNetworkPrediction"
                ],
                "studio_only": False
            },
            "Limit Videos Playing": {
                "function": "limit_videos_playing",
                "fflags": [
                    "DFIntVideoMaxNumberOfVideosPlaying"
                ],
                "studio_only": False
            },
            "Limit Animations Playing": {
                "function": "limit_animations_playing",
                "fflags": [
                    "DFIntMaxActiveAnimationTracks"
                ],
                "studio_only": False
            },
            "Disable Foundation Mode": {
                "function": "disable_foundation_mode",
                "fflags": [
                    "FFlagLuaAppUseUIBloxColorPalettes1",
                    "FFlagUIBloxUseNewThemeColorPalettes",
                    "FFlagLuaAppEnableFoundationColors7"
                ],
                "studio_only": False
            },
            "Custom Disconnect Message": {
                "function": "custom_disconnect_message",
                "fflags": [
                    "FFlagReconnectDisabled",
                    "FStringReconnectDisabledReason"
                ],
                "studio_only": False
            },
            "Hide UI": {
                "function": "ability_to_hide_ui",
                "fflags": [
                    "DFIntCanHideGuiGroupId"
                ],
                "studio_only": False
            },
            "Quick Connect": {
                "function": "quick_connect",
                "fflags": [
                    "FFlagEnableQuickGameLaunch"
                ],
                "studio_only": False
            },
            "Pre-Rendering": {
                "function": "pre_rendering",
                "fflags": [
                    "FFlagMovePrerender"
                ],
                "studio_only": False
            },
            "Default to Select Tool": {
                "function": "default_to_select_tool",
                "fflags": [
                    "FFlagDefaultToSelectTool"
                ],
                "studio_only": True
            },
            "Enable Materials Generator": {
                "function": "materials_generator",
                "fflags": [
                    "FFlagEnableMaterialGenerator"
                ],
                "studio_only": True
            },
            "Enable Ragdoll Death Animation": {
                "function": "enable_ragdoll_death_animation",
                "fflags": [
                    "DFStringDefaultAvatarDeathType"
                ],
                "studio_only": True
            },
            "Enable Assistant Code Generation": {
                "function": "assistant_code_generation",
                "fflags": [
                    "FFlagLuauCodegen"
                ],
                "studio_only": True
            },
            "Enable Multi Select": {
                "function": "enable_multi_select",
                "fflags": [
                    "FFlagMultiSelect"
                ],
                "studio_only": True
            },
            "Enable Old Explorer": {
                "function": "enable_old_explorer",
                "fflags": [
                    "FFlagKillOldExplorer1",
                    "FFlagKillOldExplorer2",
                    "FFlagKillOldExplorer3",
                    "FFlagKillOldExplorer4",
                    "FFlagKillOldExplorer5",
                    "FFlagKillOldExplorer6",
                    "FFlagKillOldExplorer7",
                    "FFlagKillOldExplorer8",
                    "FFlagKillOldExplorer9",
                    "FFlagKillOldExplorer10",
                    "FFlagKillOldExplorer11"
                ],
                "studio_only": True
            }
    }

    def __init__(self, is_studio: bool=False, menu_function: typing.Optional[typing.Callable]=None, user_id: typing.Optional[int]=None):
        self.is_studio = is_studio
        self.menu_function = menu_function
        self.user_id = user_id
        self.settings = {k: v.copy() for k, v in self.DEFAULT_SETTINGS.items()}

    # Handling
    def filter_flags_usable(self, allowed_flags: typing.Iterable, studio: bool=False):
        if studio: return self.settings
        allowed_set = allowed_flags if isinstance(allowed_flags, (set, frozenset)) else set(allowed_flags)
        copy_of_settings = {}
        for setting_name, setting_data in self.settings.items():
            if setting_data.get("studio_only"): continue
            fflags = setting_data.get("fflags", ())
            matched = sum(1 for f in fflags if f in allowed_set)
            entry = setting_data.copy()
            entry["found_flags"] = 2 if matched == len(fflags) else (1 if matched else 0)
            copy_of_settings[setting_name] = entry
        return copy_of_settings
    def menu(self, generated_json: dict, allowed_flags: typing.Iterable):
        filtered_settings = self.filter_flags_usable(allowed_flags, studio=self.is_studio)
        setting_keys = list(filtered_settings.keys())
        total_settings = len(setting_keys)
        usable_tag = terminal.wrap_color("[Usable]", terminal.Green())
        somewhat_tag = terminal.wrap_color("[Somewhat Usable]", terminal.Yellow())
        unusable_tag = terminal.wrap_color("[Not Usable]", terminal.Red())
        while True:
            printWarnMessage("--- Flag Garden ---")
            printMainMessage("Welcome to the Flag Garden! Here you can install Roblox Fast Flags to your Roblox Client.")
            printMainMessage("Please select a setting to install:")
            for i, (setting_name, setting_data) in enumerate(filtered_settings.items(), start=1):
                found_flags = setting_data.get("found_flags", 0)
                if found_flags == 2: status = usable_tag
                elif found_flags == 1: status = somewhat_tag
                else: status = unusable_tag
                printMainMessage(f"[{i}] {setting_name} {status}")
            printMainMessage(f"[{total_settings + 1}] Go through All")
            printMainMessage(f"[{total_settings + 2}] Go through All (Somewhat+)")
            printMainMessage(f"[{total_settings + 3}] Exit")
            choice = input("> ")
            try:
                choice_index = int(choice) - 1
                if choice_index < 0 or choice_index >= total_settings + 3:
                    printErrorMessage("Invalid choice. Please try again.")
                    continue
                if choice_index == total_settings:
                    for setting_data in filtered_settings.values():
                        if getattr(self, setting_data.get("function"))(generated_json) is False: break
                    return
                if choice_index == total_settings + 1:
                    for setting_data in filtered_settings.values():
                        if setting_data.get("found_flags", 0) > 0:
                            if getattr(self, setting_data.get("function"))(generated_json) is False: break
                    return
                if choice_index == total_settings + 2:
                    printMainMessage("Exiting garden..")
                    return
                selected_setting_data = filtered_settings[setting_keys[choice_index]]
                getattr(self, selected_setting_data.get("function"))(generated_json)
                return
            except ValueError:
                printErrorMessage("Invalid input. Please enter a number.")

    # Settings
    def fps_unlocker(self, generated_json: dict):
        printWarnMessage("--- FPS Unlocker ---")
        printMainMessage("Would you like to use an FPS Unlocker? (y/n)")
        installFPSUnlocker = input("> ")
        if isYes(installFPSUnlocker):
            printWarnMessage("- FPS Cap -")
            printMainMessage("Enter the FPS cap to install on your client. (Leave blank for no cap)")
            cap = input("> ")
            fpsCap = cap if cap.isdigit() else None
            printWarnMessage("- Roblox Vulkan Rendering -")
            printMainMessage("Would you like to use Vulkan Rendering? (It will remove the cap fully but may cause issues) (y/n)")
            useVulkan = input("> ")
            generated_json["FFlagTaskSchedulerLimitTargetFpsTo2402"] = "false"
            generated_json["DFIntTaskSchedulerTargetFps"] = "9999" if fpsCap is None else fpsCap
            if isYes(useVulkan):
                generated_json["FFlagDebugGraphicsPreferVulkan"] = "true"
                if main_os == "Darwin": generated_json["FFlagDebugGraphicsDisableMetal"] = "true"
            elif isNo(useVulkan):
                generated_json["FFlagDebugGraphicsPreferVulkan"] = "false"
                if main_os == "Darwin": generated_json["FFlagDebugGraphicsDisableMetal"] = "false"
            elif isRequestClose(useVulkan):
                printMainMessage("Exiting garden..")
                return
        elif isRequestClose(installFPSUnlocker):
            printMainMessage("Exiting garden..")
            return
        elif isNo(installFPSUnlocker):
            generated_json["FFlagDebugGraphicsPreferVulkan"] = "false"
            generated_json["DFIntTaskSchedulerTargetFps"] = 60
            generated_json["FFlagDebugGraphicsDisableMetal"] = "false"
            printWarnMessage("- Roblox FPS Unlocker -")
            printMainMessage("Would you like the Roblox FPS Unlocker in your settings? (This may not work depending on your Roblox client version.) (y/n)")
            robloxFPSUnlocker = input("> ")
            if isYes(robloxFPSUnlocker):
                for ind in range(1, 11): generated_json[f"FFlagGameBasicSettingsFramerateCap{ind}"] = "true"
                generated_json["DFIntTaskSchedulerTargetFps"] = 0
            elif isRequestClose(robloxFPSUnlocker):
                printMainMessage("Exiting garden..")
                return
            elif isNo(robloxFPSUnlocker):
                for ind in range(1, 11): generated_json[f"FFlagGameBasicSettingsFramerateCap{ind}"] = "false"
                generated_json["DFIntTaskSchedulerTargetFps"] = None
    def verified_badge(self, generated_json: dict):
        printWarnMessage("--- Verified Badge ---")
        printMainMessage("Would you like to use a verified badge during Roblox Games? (y/n)")
        installVerifiedBadge = input("> ")
        if isYes(installVerifiedBadge) == True:
            if self.user_id: generated_json["FStringWhitelistVerifiedUserId"] = str(self.user_id)
        elif isRequestClose(installVerifiedBadge) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installVerifiedBadge) == True: generated_json["FStringWhitelistVerifiedUserId"] = None
    def rename_charts_to_discover(self, generated_json: dict):
        printWarnMessage("--- Replace Charts ---")
        printMainMessage("Would you like to rename Charts back to Discover (may work)? (y/n)")
        installRenameCharts = input("> ")
        if isYes(installRenameCharts) == True: generated_json["FFlagLuaAppChartsPageRenameIXP"] = "false"
        elif isRequestClose(installRenameCharts) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installRenameCharts) == True: generated_json["FFlagLuaAppChartsPageRenameIXP"] = "true"
    def enable_developer_tools(self, generated_json: dict):
        printWarnMessage("--- Enable Developer Tools ---")
        printMainMessage("Would you like to enable Developer Tools inside of the Roblox App (when website frame is opened) (Ctrl+Shift+I)? (y/n)")
        installEnableDeveloper = input("> ")
        if isYes(installEnableDeveloper) == True: generated_json["FFlagDebugEnableNewWebView2DevTool"] = "true"
        elif isRequestClose(installEnableDeveloper) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installEnableDeveloper) == True: generated_json["FFlagDebugEnableNewWebView2DevTool"] = "false"
    def display_fps(self, generated_json: dict):
        printWarnMessage("--- Display FPS ---")
        printMainMessage("Would you like your client to display the FPS? (y/n)")
        installFPSViewer = input("> ")
        if isYes(installFPSViewer) == True: generated_json["FFlagDebugDisplayFPS"] = "true"
        elif isRequestClose(installFPSViewer) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installFPSViewer) == True: generated_json["FFlagDebugDisplayFPS"] = "false"
    def disable_ads(self, generated_json: dict):
        printWarnMessage("--- Disable Ads ---")
        printMainMessage("Would you like your client to disable ads? (y/n)")
        installRemoveAds = input("> ")
        if isYes(installRemoveAds) == True: generated_json["FFlagAdServiceEnabled"] = "false"
        elif isRequestClose(installRemoveAds) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installRemoveAds) == True: generated_json["FFlagAdServiceEnabled"] = "true"
    def increase_max_assets_loading(self, generated_json: dict):
        printWarnMessage("--- Increase Max Assets Loading ---")
        printMainMessage("Would you like to increase the limit on Max Assets loading from 100? (this will make loading into games faster depending on your computer) (y/n)")
        printYellowMessage("WARNING! This can crash your Roblox session!")
        installRemoveMaxAssets = input("> ")
        if isYes(installRemoveMaxAssets):
            printMainMessage("Enter the amount of assets you would like to load at the same time:")
            installRemoveMaxAssetsNum = input("> ")
            val = str(int(installRemoveMaxAssetsNum)) if installRemoveMaxAssetsNum.isdigit() else "100"
            if not installRemoveMaxAssetsNum.isdigit(): printYellowMessage("Disabled limit due to invalid prompt.")
            generated_json["DFIntNumAssetsMaxToPreload"] = val
            generated_json["DFIntAssetPreloading"] = val
        elif isRequestClose(installRemoveMaxAssets): printMainMessage("Exiting garden.."); return
        elif isNo(installRemoveMaxAssets):
            generated_json["DFIntNumAssetsMaxToPreload"] = "100"
            generated_json["DFIntAssetPreloading"] = "100"
    def enable_freecam(self, generated_json: dict):
        printWarnMessage("--- Enable Freecam ---")
        printMainMessage("Would you like to enable freecam on the Roblox client (only works if you're a Roblox Developer of a game or a Star Creator)? (y/n)")
        installFreecam = input("> ")
        if isYes(installFreecam) == True: generated_json["FFlagLoadFreecamModule"] = "true"
        elif isRequestClose(installFreecam) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installFreecam) == True: generated_json["FFlagLoadFreecamModule"] = "false"
    def enable_camera_controls(self, generated_json: dict):
        printWarnMessage("--- Enable New Camera Controls ---")
        printMainMessage("Would you like to enable new camera controls? (y/n)")
        installNewCamera = input("> ")
        if isYes(installNewCamera) == True: generated_json["FFlagNewCameraControls"] = "true"
        elif isRequestClose(installNewCamera) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installNewCamera) == True: generated_json["FFlagNewCameraControls"] = "false"
    def hide_internet_disconnect_message(self, generated_json: dict):
        printWarnMessage("--- Hide Internet Disconnect Message ---")
        printMainMessage("Would you like to hide the Internet Disconnect message when you're kicked? (You will still be kicked, jsut the message will not show.) (y/n)")
        installHideDisconnect = input("> ")
        if isYes(installHideDisconnect) == True: generated_json["DFFlagDebugDisableTimeoutDisconnect"] = "true"
        elif isRequestClose(installHideDisconnect) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installHideDisconnect) == True: generated_json["DFFlagDebugDisableTimeoutDisconnect"] = "false"
    def disable_in_game_purchases(self, generated_json: dict):
        printWarnMessage("--- Disable In-Game Purchases ---")
        printMainMessage("Would you like to disable in-game purchases (game-passes, developer products, etc.)? (You will still be kicked, jsut the message will not show.) (y/n)")
        installDisablePurchases = input("> ")
        if isYes(installDisablePurchases) == True: generated_json["DFFlagOrder66"] = "true"
        elif isRequestClose(installDisablePurchases) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installDisablePurchases) == True: generated_json["DFFlagOrder66"] = "false"
    def disable_voice_chat(self, generated_json: dict):
        printWarnMessage("--- Disable Voice Chat ---")
        printMainMessage("Would you like to disable Voice Chat? (y/n)")
        installDisableVoiceChat = input("> ")
        if isYes(installDisableVoiceChat) == True: generated_json["DFFlagVoiceChat4"] = "false"
        elif isRequestClose(installDisableVoiceChat) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installDisableVoiceChat) == True: generated_json["DFFlagVoiceChat4"] = "true"
    def disable_chat(self, generated_json: dict):
        printWarnMessage("--- Disable In-Game Chat ---")
        printMainMessage("Would you like to disable In-Game Chat? (y/n)")
        installDisableGameChat = input("> ")
        if isYes(installDisableGameChat) == True: generated_json["FFlagDebugForceChatDisabled"] = "true"
        elif isRequestClose(installDisableGameChat) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installDisableGameChat) == True: generated_json["FFlagDebugForceChatDisabled"] = "false"
    def disable_full_screen_title_bar(self, generated_json: dict):
        printWarnMessage("--- Disable Full Screen Title Bar ---")
        printMainMessage("Would you like to disable the Title Bar when you go into full screen on the Roblox client? (y/n)")
        installDisableFullScreenTitle = input("> ")
        if isYes(installDisableFullScreenTitle) == True: generated_json["FIntFullscreenTitleBarTriggerDelayMillis"] = "3600000"
        elif isRequestClose(installDisableFullScreenTitle) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installDisableFullScreenTitle) == True: generated_json["FIntFullscreenTitleBarTriggerDelayMillis"] = None
    def enable_red_text_font(self, generated_json: dict):
        printWarnMessage("--- Enable Red Text Font ---")
        printMainMessage("Would you like to enable Red text instead of White text color in the lua app? (y/n)")
        installRedText = input("> ")
        if isYes(installRedText) == True: generated_json["FStringDebugHighlightSpecificFont"] = "rbxasset://fonts/families/BuilderSans.json"
        elif isRequestClose(installRedText) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installRedText) == True: generated_json["FStringDebugHighlightSpecificFont"] = None
    def remove_automatically_translated(self, generated_json: dict):
        printWarnMessage("--- Remove Automatically Translated ---")
        printMainMessage("Would you like to remove the chat automatically translated message in the chat? (y/n)")
        installRemoveAutoTranslate = input("> ")
        if isYes(installRemoveAutoTranslate) == True: generated_json["FFlagChatTranslationEnableSystemMessage"] = "false"
        elif isRequestClose(installRemoveAutoTranslate) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installRemoveAutoTranslate) == True: generated_json["FFlagChatTranslationEnableSystemMessage"] = "true"
    def graphics_rendering(self, generated_json: dict):
        got_modes = ["DirectX 10", "DirectX 11", "OpenGL", "Vulkan (may cause issues)"]
        if main_os == "Darwin": got_modes.append("Metal (for MacOS)")
        got_modes.sort()
        ui_options = {str(ind): mode for ind, mode in enumerate(got_modes, 1)}
        generated_json.update({
            "FFlagDebugGraphicsPreferMetal": None,
            "FFlagDebugGraphicsDisableDirect3D11": None,
            "FFlagDebugGraphicsPreferVulkan": None,
            "FFlagDebugGraphicsPreferOpenGL": None,
            "FFlagDebugGraphicsPreferD3D11FL10": None,
            "FFlagDebugGraphicsPreferD3D11": None
        })
        printWarnMessage("--- Rendering Mode ---")
        printMainMessage("Select a rendering mode to force on the client:")
        terminal.print_ansi(ts("This FFlag was from the LatteFlags GitHub! (https://github.com/espresso-soft/latteflags)"), 215)
        for k, v in ui_options.items(): printMainMessage(f"[{k}] {v}")
        print("[*] None")
        opt = ui_options.get(input("> "))
        if opt == "Metal (for MacOS)": generated_json["FFlagDebugGraphicsPreferMetal"] = "true"
        elif opt == "Vulkan (may cause issues)":
            generated_json["FFlagDebugGraphicsDisableDirect3D11"] = "true"
            generated_json["FFlagDebugGraphicsPreferVulkan"] = "true"
        elif opt == "OpenGL":
            generated_json["FFlagDebugGraphicsDisableDirect3D11"] = "true"
            generated_json["FFlagDebugGraphicsPreferOpenGL"] = "true"
        elif opt == "DirectX 10": generated_json["FFlagDebugGraphicsPreferD3D11FL10"] = "true"
        elif opt == "DirectX 11": generated_json["FFlagDebugGraphicsPreferD3D11"] = "true"
    def change_lighting_mode(self, generated_json: dict):
        got_modes = sorted([
            "Voxel Lighting (Phase 1)",
            "Shadowmap Lighting (Phase 2)",
            "Future Lighting (Phase 3)",
            "Unified Lighting"
        ])
        ui_options = {str(ind): mode for ind, mode in enumerate(got_modes, 1)}
        generated_json.update({
            "DFFlagDebugRenderForceTechnologyVoxel": None,
            "FFlagDebugForceFutureIsBrightPhase2": None,
            "FFlagDebugForceFutureIsBrightPhase3": None,
            "FFlagRenderUnifiedLighting10": None,
            "FFlagUnifiedLightingBetaFeature": None
        })
        printWarnMessage("--- Lighting Mode ---")
        printMainMessage("Select a lighting mode to force on the client:")
        terminal.print_ansi("This FFlag was from the LatteFlags GitHub! (https://github.com/espresso-soft/latteflags)", 215)
        for k, v in ui_options.items(): printMainMessage(f"[{k}] {v}")
        print("[*] None")
        opt = ui_options.get(input("> "))
        if opt == "Voxel Lighting (Phase 1)": generated_json["DFFlagDebugRenderForceTechnologyVoxel"] = "true"
        elif opt == "Shadowmap Lighting (Phase 2)": generated_json["FFlagDebugForceFutureIsBrightPhase2"] = "true"
        elif opt == "Future Lighting (Phase 3)": generated_json["FFlagDebugForceFutureIsBrightPhase3"] = "true"
        elif opt == "Unified Lighting":
            generated_json["FFlagRenderUnifiedLighting10"] = "true"
            generated_json["FFlagUnifiedLightingBetaFeature"] = "true"
    def change_texture_quality(self, generated_json: dict):
        got_modes = [
            "Level 1 (Low Quality)",
            "Level 2 (Medium Quality)",
            "Level 3 (Highest Quality)"
        ]
        ui_options = {str(ind): mode for ind, mode in enumerate(got_modes, 1)}
        generated_json["DFFlagTextureQualityOverrideEnabled"] = None
        generated_json["DFIntTextureQualityOverride"] = None
        printWarnMessage("--- Texture Quality ---")
        printMainMessage("Select a texture quality number to put on the client:")
        for k, v in ui_options.items(): printMainMessage(f"[{k}] {v}")
        print("[*] None")
        choice = input("> ")
        if choice in ("1", "2", "3"):
            generated_json["DFFlagTextureQualityOverrideEnabled"] = "true"
            generated_json["DFIntTextureQualityOverride"] = choice
    def disable_highlights(self, generated_json: dict):
        printWarnMessage("--- Disable Highlights ---")
        printMainMessage("Would you like to disable Highlight rendering on the client? (y/n)")
        terminal.print_ansi("This FFlag was from the LatteFlags GitHub! (https://github.com/espresso-soft/latteflags)", 215)
        installDisableHighLight = input("> ")
        if isYes(installDisableHighLight) == True: generated_json["DFFlagRenderHighlightManagerPrepare"] = "true"
        elif isRequestClose(installDisableHighLight) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installDisableHighLight) == True: generated_json["DFFlagRenderHighlightManagerPrepare"] = "false"
    def disable_vc_badge(self, generated_json: dict):
        printWarnMessage("--- Disable VC Beta Badge ---")
        printMainMessage("Would you like to disable the VC beta badge on the client? (y/n)")
        terminal.print_ansi("This FFlag was from the Dantez GitHub! (https://github.com/Dantezz025/Roblox-Fast-Flags)", 34)
        installVCBadge = input("> ")
        keys = ("FFlagVoiceBetaBadge", "FFlagTopBarUseNewBadge", "FFlagEnableBetaBadgeLearnMore", "FFlagBetaBadgeLearnMoreLinkFormview", "FFlagControlBetaBadgeWithGuac")
        if isYes(installVCBadge):
            for k in keys: generated_json[k] = "false"
        elif isRequestClose(installVCBadge): printMainMessage("Exiting garden.."); return
        elif isNo(installVCBadge):
            for k in keys: generated_json[k] = "true"
    def fix_shutter_animations(self, generated_json: dict):
        printWarnMessage("--- Stutter Animations Fix ---")
        printMainMessage("Would you like to install the stutter animations fix? (y/n)")
        terminal.print_ansi("This FFlag was from the Dantez GitHub! (https://github.com/Dantezz025/Roblox-Fast-Flags)", 34)
        installStutterAnimation = input("> ")
        if isYes(installStutterAnimation) == True:  generated_json["DFIntTimestepArbiterThresholdCFLThou"] = "300"
        elif isRequestClose(installStutterAnimation) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installStutterAnimation) == True: generated_json["DFIntTimestepArbiterThresholdCFLThou"] = None
    def disable_wifi_disconnect(self, generated_json: dict):
        printWarnMessage("--- Disable Wi-Fi Disconnect ---")
        printMainMessage("Would you like to disable disconnecting from servers when wifi is changed on the client? (y/n)")
        terminal.print_ansi("This FFlag was from the Dantez GitHub! (https://github.com/Dantezz025/Roblox-Fast-Flags)", 34)
        installWifiConnect = input("> ")
        if isYes(installWifiConnect) == True:  generated_json["DFFlagDebugDisableTimeoutDisconnect"] = "true"
        elif isRequestClose(installWifiConnect) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installWifiConnect) == True: generated_json["DFFlagDebugDisableTimeoutDisconnect"] = "false"
    def rename_connections_to_friends(self, generated_json: dict):
        printWarnMessage("--- Rename Connections to Friends ---")
        printMainMessage("Would you like to enable renaming Connections back to Friends on the client? (y/n)")
        installConnectionsRename = input("> ")
        keys = (
            "FFlagLuaAppRenameFriendsToConnectionsEdp",
            "FFlagRenameFriendsToConnections",
            "FFlagRenameFriendsToConnectionsAppChat2",
            "FFlagRenameFriendsToConnectionsCoreUI",
            "FFlagRenameFriendsToConnectionsFriendsMenu",
            "FFlagRenameFriendsToConnectionsFriendsPage",
            "FFlagRenameFriendsToConnectionsPartyLobby",
            "FFlagRenameFriendsToConnectionsProfile",
            "FFlagRenameFriendsToConnectionsWebviewHeading"
        )
        if isYes(installConnectionsRename):
            for k in keys: generated_json[k] = "false"
        elif isRequestClose(installConnectionsRename): printMainMessage("Exiting garden.."); return
        elif isNo(installConnectionsRename):
            for k in keys: generated_json[k] = "true"
    def increase_fps_1(self, generated_json: dict):
        printWarnMessage("--- Increase FPS #1 ---")
        printMainMessage("Would you like to enable increasing FPS using pack 1? (y/n)")
        terminal.print_ansi("This FFlag was from the Dantez GitHub! (https://github.com/Dantezz025/Roblox-Fast-Flags)", 34)
        installIncreaseFPS1 = input("> ")
        if isYes(installIncreaseFPS1) == True:  
            generated_json["FFlagDebugDisableTelemetryEphemeralCounter"] = "true"
            generated_json["FFlagDebugDisableTelemetryEphemeralStat"] = "true"
            generated_json["FFlagDebugDisableTelemetryEventIngest"] = "true"
            generated_json["FFlagDebugDisableTelemetryPoint"] = "true"
            generated_json["FFlagDebugDisableTelemetryV2Counter"] = "true"
            generated_json["FFlagDebugDisableTelemetryV2Event"] = "true"
            generated_json["FFlagDebugDisableTelemetryV2Stat"] = "true"
        elif isRequestClose(installIncreaseFPS1) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installIncreaseFPS1) == True:
            generated_json["FFlagDebugDisableTelemetryEphemeralCounter"] = "false"
            generated_json["FFlagDebugDisableTelemetryEphemeralStat"] = "false"
            generated_json["FFlagDebugDisableTelemetryEventIngest"] = "false"
            generated_json["FFlagDebugDisableTelemetryPoint"] = "false"
            generated_json["FFlagDebugDisableTelemetryV2Counter"] = "false"
            generated_json["FFlagDebugDisableTelemetryV2Event"] = "false"
            generated_json["FFlagDebugDisableTelemetryV2Stat"] = "false"
    def increase_fps_2(self, generated_json: dict):
        printWarnMessage("--- Increase FPS #2 ---")
        printMainMessage("Would you like to enable increasing FPS using pack 2 (comfort mode)? (y/n)")
        terminal.print_ansi("This FFlag was from the Dantez GitHub! (https://github.com/Dantezz025/Roblox-Fast-Flags)", 34)
        installIncreaseFPS2 = input("> ")
        if isYes(installIncreaseFPS2) == True:  
            generated_json["DFIntCSGLevelOfDetailSwitchingDistance"] = 250
            generated_json["DFIntCSGLevelOfDetailSwitchingDistanceL12"] = 500
            generated_json["DFIntCSGLevelOfDetailSwitchingDistanceL23"] = 750
            generated_json["DFIntCSGLevelOfDetailSwitchingDistanceL34"] = 1000
            generated_json["DFIntTextureQualityOverride"] = 1
            generated_json["FFlagDisablePostFx"] = "true"
        elif isRequestClose(installIncreaseFPS2) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installIncreaseFPS2) == True:
            generated_json["DFIntCSGLevelOfDetailSwitchingDistance"] = None
            generated_json["DFIntCSGLevelOfDetailSwitchingDistanceL12"] = None
            generated_json["DFIntCSGLevelOfDetailSwitchingDistanceL23"] = None
            generated_json["DFIntCSGLevelOfDetailSwitchingDistanceL34"] = None
            generated_json["DFIntTextureQualityOverride"] = None
            generated_json["FFlagDisablePostFx"] = None
    def reduce_ping(self, generated_json: dict):
        printWarnMessage("--- Reduce Ping ---")
        printMainMessage("Would you like to enable reducing ping flags? (y/n)")
        terminal.print_ansi("This FFlag was from the Dantez GitHub! (https://github.com/Dantezz025/Roblox-Fast-Flags)", 34)
        installReducePing = input("> ")
        if isYes(installReducePing):  
            generated_json.update({
                "DFIntConnectionMTUSize": 900,
                "FIntRakNetResendBufferArrayLength": "128",
                "FFlagOptimizeNetwork": "True",
                "FFlagOptimizeNetworkRouting": "True",
                "FFlagOptimizeNetworkTransport": "True",
                "FFlagOptimizeServerTickRate": "True",
                "DFIntServerPhysicsUpdateRate": "60",
                "DFIntServerTickRate": "60",
                "DFIntRakNetResendRttMultiple": "1",
                "DFIntRaknetBandwidthPingSendEveryXSeconds": "1",
                "DFIntOptimizePingThreshold": "50",
                "DFIntPlayerNetworkUpdateQueueSize": "20",
                "DFIntPlayerNetworkUpdateRate": "60",
                "DFIntNetworkPrediction": "120",
                "DFIntNetworkLatencyTolerance": "1",
                "DFIntMinimalNetworkPrediction": "0.1"
            })
        elif isRequestClose(installReducePing): printMainMessage("Exiting garden.."); return
        elif isNo(installReducePing):
            for k in self.settings["Reduce Ping"]["fflags"]: generated_json[k] = None
    def limit_videos_playing(self, generated_json: dict):
        printWarnMessage("--- Limit Videos Playing ---")
        printMainMessage("Would you like to set a number of Videos that can be played in-game on the client? (y/n)")
        terminal.print_ansi("This FFlag was from the LatteFlags GitHub! (https://github.com/espresso-soft/latteflags)", 215)
        installLimitVideos = input("> ")
        if isYes(installLimitVideos) == True:
            printMainMessage("Input the number of videos you would like to limit:")
            installLimitVideosNum = input("> ")
            if installLimitVideosNum.isdigit(): generated_json["DFIntVideoMaxNumberOfVideosPlaying"] = str(int(installLimitVideosNum))
            else:
                printYellowMessage("Disabled limit due to invalid prompt.")
                generated_json["DFIntVideoMaxNumberOfVideosPlaying"] = None
        elif isRequestClose(installLimitVideos) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installLimitVideos) == True: generated_json["DFIntVideoMaxNumberOfVideosPlaying"] = None
    def limit_animations_playing(self, generated_json: dict):
        printWarnMessage("--- Limit Animations Playing ---")
        printMainMessage("Would you like to set a number of Animations that can be played in-game on the client? (y/n)")
        installLimitAnimations = input("> ")
        if isYes(installLimitAnimations) == True:
            printMainMessage("Input the number of animations you would like to limit:")
            installLimitAnimationsNum = input("> ")
            if installLimitAnimationsNum.isdigit(): generated_json["DFIntMaxActiveAnimationTracks"] = str(int(installLimitAnimationsNum))
            else:
                printYellowMessage("Disabled limit due to invalid prompt.")
                generated_json["DFIntMaxActiveAnimationTracks"] = None
        elif isRequestClose(installLimitAnimations) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installLimitAnimations) == True: generated_json["DFIntMaxActiveAnimationTracks"] = None
    def disable_foundation_mode(self, generated_json: dict):
        printWarnMessage("--- Disable Foundation Mode ---")
        printMainMessage("Would you like to disable Foundation mode on your client? (This is the new layout Roblox added) (y/n)")
        installDisableFoundationMode = input("> ")
        if isYes(installDisableFoundationMode) == True:
            generated_json["FFlagLuaAppUseUIBloxColorPalettes1"] = "true"
            generated_json["FFlagUIBloxUseNewThemeColorPalettes"] = "true"
            generated_json["FFlagLuaAppEnableFoundationColors7"] = "false"
        elif isRequestClose(installDisableFoundationMode) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installDisableFoundationMode) == True:
            generated_json["FFlagLuaAppUseUIBloxColorPalettes1"] = "false"
            generated_json["FFlagUIBloxUseNewThemeColorPalettes"] = "false"
            generated_json["FFlagLuaAppEnableFoundationColors7"] = "true"
    def custom_disconnect_message(self, generated_json: dict):
        printWarnMessage("--- Custom Disconnect Message ---")
        printMainMessage("Would you like to use your own disconnect message? (reconnect button will disappear) (y/n)")
        installCustomDisconnect = input("> ")
        if isYes(installCustomDisconnect) == True:
            generated_json["FFlagReconnectDisabled"] = "true"
            printMainMessage("Enter the Disconnect Message below:")
            generated_json["FStringReconnectDisabledReason"] = input("> ")
        elif isRequestClose(installCustomDisconnect) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installCustomDisconnect) == True:
            generated_json["FFlagReconnectDisabled"] = "false"
            generated_json["FStringReconnectDisabledReason"] = None
    def ability_to_hide_ui(self, generated_json: dict):
        printWarnMessage("--- Hide UI ---")
        printMainMessage("Would you like to enable the ability to hide GUIs? (y/n)")
        installHideUI = input("> ")
        if isYes(installHideUI) == True:
            printMainMessage("Enter a Group ID that you're currently in so this flag can work:")
            generated_json["DFIntCanHideGuiGroupId"] = input("> ")
            if main_os == "Windows":
                printMainMessage("Combinations for hiding:")
                printMainMessage("Ctrl+Shift+B = Toggles BillboardGuis and SurfaceGuis")
                printMainMessage("Ctrl+Shift+C = Toggles PlayerGui")
                printMainMessage("Ctrl+Shift+G = Toggles CoreGui")
                printMainMessage("Ctrl+Shift+N = Toggles GUIs that appear above players")
            elif main_os == "Darwin":
                printMainMessage("Combinations for hiding:")
                printMainMessage("Command+Shift+B = Toggles BillboardGuis and SurfaceGuis")
                printMainMessage("Command+Shift+C = Toggles PlayerGui")
                printMainMessage("Command+Shift+G = Toggles CoreGui")
                printMainMessage("Command+Shift+N = Toggles GUIs that appear above players")
            else:
                printMainMessage("Exiting garden..")
                return False
        elif isRequestClose(installHideUI) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installHideUI) == True: generated_json["DFIntCanHideGuiGroupId"] = None
    def quick_connect(self, generated_json: dict):
        printWarnMessage("--- Quick Connect ---")
        printMainMessage("Would you like to install Quick Connect on your client? (y/n)")
        printErrorMessage("WARNING! This can be buggy and may cause issues on your Roblox experience!!!")
        installQuickConnect = input("> ")
        if isYes(installQuickConnect) == True: generated_json["FFlagEnableQuickGameLaunch"] = "true"
        elif isRequestClose(installQuickConnect) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installQuickConnect) == True: generated_json["FFlagEnableQuickGameLaunch"] = "false"
    def pre_rendering(self, generated_json: dict):
        printWarnMessage("--- Pre-Rendering ---")
        printMainMessage("Would you like to enable Pre-Rendering on the client? (y/n)")
        printYellowMessage("This may conclude a 25% Performance Boost but may cause compatibility issues in games.")
        terminal.print_ansi("This FFlag was from the LatteFlags GitHub! (https://github.com/espresso-soft/latteflags)", 215)
        installPreRendering = input("> ")
        if isYes(installPreRendering) == True: generated_json["FFlagMovePrerender"] = "true"
        elif isRequestClose(installPreRendering) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installPreRendering) == True: generated_json["FFlagMovePrerender"] = "false"

    # Studio Only
    def default_to_select_tool(self, generated_json: dict):
        if not self.is_studio: return
        printWarnMessage("--- Default to Select Tool ---")
        printMainMessage("Would you like to enable defaulting to the Select tool when in a place? (y/n)")
        installSelectTool = input("> ")
        if isYes(installSelectTool) == True: generated_json["FFlagDefaultToSelectTool"] = True
        elif isRequestClose(installSelectTool) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installSelectTool) == True: generated_json["FFlagDefaultToSelectTool"] = False
    def materials_generator(self, generated_json: dict):
        if not self.is_studio: return
        printWarnMessage("--- Enable Materials Generator ---")
        printMainMessage("Would you like to enable materials generator? (y/n)")
        installMaterialsGen = input("> ")
        if isYes(installMaterialsGen) == True: generated_json["FFlagEnableMaterialGenerator"] = True
        elif isRequestClose(installMaterialsGen) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installMaterialsGen) == True: generated_json["FFlagEnableMaterialGenerator"] = False
    def enable_ragdoll_death_animation(self, generated_json: dict):
        if not self.is_studio: return
        printWarnMessage("--- Enable Ragdoll Death Animation ---")
        printMainMessage("Would you like to enable the ragdoll death animation? (y/n)")
        installRagdoll = input("> ")
        if isYes(installRagdoll) == True: generated_json["DFStringDefaultAvatarDeathType"] = "Ragdoll"
        elif isRequestClose(installRagdoll) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installRagdoll) == True: generated_json["DFStringDefaultAvatarDeathType"] = None
    def assistant_code_generation(self, generated_json: dict):
        if not self.is_studio: return
        printWarnMessage("--- Enable Assistant Code Generation ---")
        printMainMessage("Would you like to allow the assistant to generate code? (y/n)")
        installAssistantCode = input("> ")
        if isYes(installAssistantCode) == True: generated_json["FFlagLuauCodegen"] = True
        elif isRequestClose(installAssistantCode) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installAssistantCode) == True: generated_json["FFlagLuauCodegen"] = False
    def enable_multi_select(self, generated_json: dict):
        if not self.is_studio: return
        printWarnMessage("--- Enable Multi Select ---")
        printMainMessage("Would you like to enable multi selecting? (y/n)")
        installMultiSelect = input("> ")
        if isYes(installMultiSelect) == True: generated_json["FFlagMultiSelect"] = True
        elif isRequestClose(installMultiSelect) == True:
            printMainMessage("Exiting garden..")
            return False
        elif isNo(installMultiSelect) == True: generated_json["FFlagMultiSelect"] = False
    def enable_old_explorer(self, generated_json: dict):
        if not self.is_studio: return
        printWarnMessage("--- Enable Old Explorer ---")
        printMainMessage("Would you like to enable the Old Explorer and disable the new explorer? (y/n)")
        installOldExplorer = input("> ")
        if isYes(installOldExplorer):
            for ind in range(1, 12): generated_json[f"FFlagKillOldExplorer{ind}"] = False
        elif isRequestClose(installOldExplorer): printMainMessage("Exiting garden.."); return
        elif isNo(installOldExplorer):
            for ind in range(1, 12): generated_json[f"FFlagKillOldExplorer{ind}"] = True
Main = Handler

# Main Script
def getUserId(rbxm):
    app_settings = rbxm.getRobloxAppSettings()
    logged_in = app_settings.get("loggedInUser")
    if logged_in and logged_in.get("id"): return logged_in.get("id")
    while True:
        printMainMessage("Please input your User ID! This can be found on your profile in the URL: https://www.roblox.com/users/XXXXXXXX/profile")
        uid = input("> ")
        if uid.isdigit(): return uid
        elif isRequestClose(uid):
            printMainMessage("Ending installation..")
            return None
        printWarnMessage("Let's try again!")
def getIfStudio():
    while True:
        printMainMessage("Please select the type of Roblox would you like to install to!")
        printMainMessage("[1] = Roblox Player")
        printMainMessage("[2] = Roblox Studio")
        choice = input("> ")
        if choice == "1": return False
        elif choice == "2": return True
def generateMenuSelection(options: typing.List[dict], before_input: str="", star_option: str="", send_input_response: bool=False): 
    main_ui_options = {}
    options = sorted(options, key=lambda x: x["index"])
    for count, item in enumerate(options, 1):
        key = str(count)
        printMainMessage(f"[{key}] {item['message']}")
        main_ui_options[key] = item
    if star_option: printMainMessage(f"[*] {star_option}")
    if before_input: printMainMessage(before_input)
    res = input("> ")
    if send_input_response: return res
    return main_ui_options.get(res)
def main():
    rbxm = Handler()
    if not orangeblox_mode:
        terminal.clear()
        if main_os in ("Windows", "Darwin"):
            printWarnMessage("-----------")
            printWarnMessage("Welcome to Roblox Manager!")
        else:
            printErrorMessage("Please run this script on macOS or Windows.")
            return
        printWarnMessage("Made by Efaz from efaz.dev!")
        printWarnMessage(f"v{script_version}")
        printWarnMessage("-----------")
        if not pip_class.getIfConnectedToInternet():
            printWarnMessage("--- Waiting for Internet ---")
            printMainMessage("Please connect to your internet in order to continue! If you're connecting to a VPN, try reconnecting.")
            while not pip_class.getIfConnectedToInternet(): time.sleep(0.5)
            printWarnMessage("-----------")
        import platform
        if main_os == "Windows": printMainMessage(f"System OS: {main_os} ({platform.version()})")
        elif main_os == "Darwin": printMainMessage(f"System OS: {main_os} (macOS {platform.mac_ver()[0]})")
        if not pip_class.osSupported(windows_build=17763, macos_version=(11,0,0)):
            if main_os == "Windows": printErrorMessage("Roblox Manager is only supported for Windows 10.0.17763 (October 2018) or higher. Please update your operating system in order to continue!")
            elif main_os == "Darwin": printErrorMessage("Roblox Manager is only supported for macOS 11.0 (Big Sur) or higher. Please update your operating system in order to continue!")
            input("> ")
            return
        printMainMessage(f"Python Version: {pip_class.getCurrentPythonVersion()}{pip_class.getIfPythonVersionIsBeta() and ' (BETA)' or ''}")
        if not pip_class.pythonSupported(3, 11, 0):
            if not pip_class.pythonSupported(3, 6, 0):
                printErrorMessage("Please update your current installation of Python above 3.11.0")
                input("> ")
                return
            latest_python = pip_class.getLatestPythonVersion()
            printWarnMessage("--- Python Update Required ---")
            printMainMessage("Hello! In order to use Roblox Manager, you'll need to install Python 3.11 or higher in order to continue. ")
            printMainMessage(f"If you wish, you may install Python {latest_python} by typing \"y\" and continue.")
            printMainMessage("Otherwise, you may close the app by just continuing without typing.")
            if isYes(input("> ")):
                pip_class.pythonInstall(latest_python)
                printSuccessMessage(f"If installed correctly, Python {latest_python} should be available to be used!")
                printSuccessMessage("Please restart the script to install!")
                input("> ")
            return
        if main_os == "Windows":
            if not os.path.exists(windows_dir):
                printErrorMessage("The Roblox Website App Path doesn't exist. Please install Roblox from your web browser in order to use!")
                return
        elif main_os == "Darwin":
            if not os.path.exists(macOS_dir):
                printErrorMessage("The Roblox Website App Path doesn't exist. Please install Roblox from your web browser in order to use!")
                return
            installed_roblox_version = rbxm.getCurrentClientVersion()
            if installed_roblox_version["success"]: printMainMessage(f"Current Roblox Version: {installed_roblox_version['version']}")
            else:
                printErrorMessage("Something went wrong trying to determine your current Roblox version.")
                input("> ")
                return
        printWarnMessage("-----------")
    else:
        if main_os in ("Windows", "Darwin"): printWarnMessage(f"Starting Roblox Manager v{script_version}!")
        else:
            printErrorMessage("Please run this script on macOS or Windows.")
            return
        printWarnMessage("--------------------")
    user_id = getUserId(rbxm)
    if not user_id: return
    is_studio = getIfStudio()
    generated_json = rbxm.getCurrentFastFlags(studio=is_studio)
    allowed_flags = set(rbxm.getFastFlagsAllowlist().get("allowlist", ())) if not is_studio else set()
    toggled_viewing_unallowed = False
    printWarnMessage("--- Important Information ---")
    printMainMessage("October 5th, 2025 - v2.4.5")
    printMainMessage("Due to some updates by Roblox, a lot of the flags that are used below will no longer work because Roblox decided to do a whitelist on the flags you can use.\nIf you want to, you can still select them below just in case they're allowed back by Roblox.")
    printMainMessage("Please know this only applies to Roblox Player and not Roblox Studio.")
    printWarnMessage("--- Setup Information ---")
    printMainMessage(f"Roblox User ID: {user_id}")
    printMainMessage(f"Install to Studio: {bool(is_studio)}")
    def parseFormattedFlagValue(user_input: str):
        if "|" not in user_input: return user_input
        input_split, final_value = user_input.split("|", 1)
        try:
            if input_split == "int": return int(final_value)
            elif input_split == "float": return float(final_value)
            elif input_split in ("null", "None"): return None
            elif input_split == "bool": return final_value.lower() == "true"
        except ValueError: return None
        return user_input
    def handle_saving():
        if not orangeblox_mode:
            printWarnMessage("--- Installation Mode ---")
            printMainMessage("[y/yes] = Install/Reinstall Flags")
            printMainMessage("[n/no/(*)] = Cancel Install")
            printMainMessage("[j/json] = Get JSON Settings")
            printMainMessage("[nm/no-merge] = Don't Merge Settings with Previous Settings")
            printMainMessage("[f/flat] = Flat JSON Install")
            printMainMessage("[fnm/flat-no-merge] = Flat-No-Merge Install")
            printMainMessage("[r/reset] = Reset Settings")
            select_mode = input("> ").lower()
            if isYes(select_mode): printMainMessage("Selected Mode: Install/Reinstall Flags")
            elif select_mode in ("j", "json"): printMainMessage("Selected Mode: Get JSON Settings")
            elif select_mode in ("nm", "no-merge"): printMainMessage("Selected Mode: Don't Merge Settings with Previous Settings")
            elif select_mode in ("f", "flat"): printMainMessage("Selected Mode: Flat JSON Install")
            elif select_mode in ("fnm", "flat-no-merge"): printMainMessage("Selected Mode: Flat-No-Merge Install")
            elif select_mode in ("r", "reset"): printMainMessage("Selected Mode: Reset Settings")
            else: printMainMessage("Ending installation.."); return

            printWarnMessage("--- Installation Ready! ---")
            printMainMessage("Settings are now finished and now ready for setup!")
            printMainMessage("Would you like to continue with the fast flag installation? (y/n)")
            printErrorMessage("WARNING! This will force-quit any open Roblox windows! Please close them now before continuing in order to prevent data loss!")
            if isYes(input("> ")):
                if isYes(select_mode): rbxm.installFastFlags(generated_json, studio=is_studio, main=True)
                elif select_mode in ("j", "json"):
                    printMainMessage("Generated JSON:")
                    printMainMessage(json.dumps(generated_json))
                elif select_mode in ("nm", "no-merge"): rbxm.installFastFlags(generated_json, merge=False, studio=is_studio, main=True)
                elif select_mode in ("f", "flat"): rbxm.installFastFlags(generated_json, flat=True, studio=is_studio, main=True)
                elif select_mode in ("fnm", "flat-no-merge"): rbxm.installFastFlags(generated_json, merge=False, flat=True, studio=is_studio, main=True)
                elif select_mode in ("r", "reset"): rbxm.installFastFlags({}, studio=is_studio, main=True)
                else: printMainMessage("Ending installation..")
            else: printMainMessage("Ending installation..")
        else:
            printWarnMessage("--- Saving Ready! ---")
            printMainMessage("Are you sure you would like to save these FFlags in the bootstrap system? (y/n)")
            if not isNo(input("> ")): rbxm.installFastFlags(generated_json, endRobloxInstances=False, studio=is_studio, main=True)
    def menu():
        nonlocal generated_json, toggled_viewing_unallowed
        while True:
            printWarnMessage("--- Current Fast Flags ---")
            generating_list = [
                {"index": 1, "message": f"{i} = {v} [{type(v).__name__}]", "i": i, "v": v}
                for i, v in generated_json.items()
                if not allowed_flags or i in allowed_flags or toggled_viewing_unallowed
            ]
            generating_list.extend([
                {"index": 2, "message": ts("Add New Flags")},
                {"index": 3, "message": ts("Go to Flag Garden")},
                {"index": 4, "message": ts("Hide Unallowed Flags") if toggled_viewing_unallowed else ts("View Unallowed Flags")},
                {"index": 5, "message": ts("Clear All Fast Flags")},
                {"index": 6, "message": ts("Exit without Saving")}
            ])
            result = generateMenuSelection(generating_list, star_option=ts("Save & Exit"))
            if not result: return handle_saving()
            ind = result.get("index")
            if ind == 1:
                key = result.get('i')
                value = result.get('v')
                printWarnMessage(f"--- Editing Flag: {key} ---")
                printMainMessage(f"Current Value: {value} [{type(value).__name__}]")
                printMainMessage("Please enter the new value for this flag! (Type \"delete\" to remove the flag, or type \"back\" to go back!)")
                printMainMessage("You may also format the value but separating the actual value using |. For example:")
                printMainMessage("int|1234 = Will set value to integer 1234")
                printMainMessage("float|123.45 = Will set value to floating point number 123.45")
                printMainMessage("null| = Will set value to null or None")
                printMainMessage("bool|true = Will set value to boolean true")
                try:
                    user_input = input("> ")
                    if "|" in user_input:
                        user_input = parseFormattedFlagValue(user_input)
                    elif user_input.lower() == "delete":
                        generated_json.pop(key, None)
                        printSuccessMessage(f"Successfully deleted flag: {key}!")
                        continue
                    elif user_input.lower() == "back":
                        printMainMessage("Returning to menu..")
                        continue
                    generated_json[key] = user_input
                    printSuccessMessage(f"Successfully edited flag: {key} to value: {user_input} [{type(user_input).__name__}]!")
                except KeyboardInterrupt: printMainMessage("Returning to menu..")
                except Exception as e: printErrorMessage(f"Unable to edit value.. Exception: {str(e)}")
            elif ind == 2:
                pre_generating_list = [
                    {"index": 1, "message": "Add Manually"},
                    {"index": 2, "message": "Add using JSON"}
                ]
                printWarnMessage("--- Select Adding Method ---")
                printErrorMessage("Please check what the flags actually do!! You will be responsible for what flags are enabled through this option.")
                printErrorMessage("Any flag that'll cause you to get banned is solely on your decisions.")
                pre_result = generateMenuSelection(pre_generating_list, star_option="Return to menu")
                if pre_result:
                    try:
                        if pre_result.get("index") == 1:
                            printWarnMessage("--- Add Manually ---")
                            printMainMessage("Please enter the flag to add to the list:")
                            adding_key = input("> ")
                            printWarnMessage(f"--- Adding Flag: {adding_key} ---")
                            printMainMessage("Please enter the value for this flag! (Type \"back\" to go back!)")
                            printMainMessage("You may also format the value but separating the actual value using |. For example:")
                            printMainMessage("int|1234 = Will set value to integer 1234")
                            printMainMessage("float|123.45 = Will set value to floating point number 123.45")
                            printMainMessage("null| = Will set value to null or None")
                            printMainMessage("bool|true = Will set value to boolean true")
                            user_input = input("> ")
                            if "|" in user_input:
                                user_input = parseFormattedFlagValue(user_input)
                            elif user_input.lower() == "back":
                                printMainMessage("Returning to menu..")
                                continue
                            generated_json[adding_key] = user_input
                            printSuccessMessage(f"Successfully added flag: {adding_key} to value: {user_input} [{type(user_input).__name__}]!")
                        elif pre_result.get("index") == 2:
                            printMainMessage("Please input the JSON text below:")
                            printErrorMessage("FLAGS MAY BREAK YOUR ROBLOX INSTALLATION. PLEASE MAKE SURE TO BE CAREFUL OF WHAT YOU PUT HERE!")
                            js = json.loads(input("> "))
                            if not isinstance(js, dict): raise Exception("Not dictionary")
                            printMainMessage("Are you sure you would like to use this fast flag JSON?")
                            for i, v in js.items(): printMainMessage(f"[{i}] {v} [{type(v).__name__}]")
                            if not isYes(input("> ")):
                                printMainMessage("Returning to menu..")
                                continue
                            generated_json.update(js)
                    except KeyboardInterrupt: printMainMessage("Returning to menu..")
                    except Exception as e: printErrorMessage(f"Unable to add flag. Exception: {str(e)}")
                else: printMainMessage("Returning to menu..")
            elif ind == 3:
                flag_garden = FlagGarden(is_studio=is_studio, menu_function=menu, user_id=user_id)
                flag_garden.menu(generated_json, allowed_flags)
            elif ind == 4: toggled_viewing_unallowed = not toggled_viewing_unallowed
            elif ind == 5:
                printWarnMessage("--- Clear Fast Flags ---")
                printMainMessage("Are you sure you want to want to clear your fast flag configuration? (y/n)")
                printMainMessage("Data can be recovered if chose not to save.")
                if isYes(input("> ")):
                    generated_json = {}
                    printMainMessage("Fast Flag Configuration has been cleared!")
            elif ind == 6:
                printWarnMessage("--- Exit without saving ---")
                printMainMessage("Are you sure you want to want to exit Fast Flags Installer without saving? (y/n)")
                printMainMessage("Data cannot be recovered after this.")
                if isYes(input("> ")): return
            else: return handle_saving()
    menu()
if __name__ == "__main__": main()