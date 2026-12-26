# 
# Orange API 🍊
# Made by Efaz from efaz.dev
# v3.0.0a
# 
# Provided to Mod Scripts using variable OrangeAPI
# Developers may use the following line to see the full API in Visual Studio Code:
# import OrangeAPI as orange; OrangeAPI = orange.OrangeAPI()
# 

"""
Orange API 🍊 | Made by Efaz from efaz.dev | v3.0.0a
\n
Provided to OrangeBlox Mod Scripts using variable OrangeAPI during runtime.
Developers may use the following line to get the full API notes in Visual Studio Code:
```python
import OrangeAPI as orange; OrangeAPI = orange.OrangeAPI()
```
"""

import os
import platform
import threading
import typing
import json
from urllib.parse import urlparse
import re
from PyKits import Terminal

# Variables
current_version = {"version": "3.0.0a", "bootstrap_version": "3.0.0a"}
request_queues = {}
cached_information = {}
terminal = Terminal()
translators = None
debug_mode = False
studio_mode = False
launched_from_bootstrap = False

# Top Classes
class OrangeAPIDetails():
    def __init__(self, mod_script_name, secret_key):
        self.mod_script_name = mod_script_name
        self.secret_key = secret_key
class InvalidRequested(Exception):
    """Exception for message: You have provided an invalid requested function name!"""
    def __init__(self):            
        super().__init__("You have provided an invalid requested function name!")
class InvalidRequest(Exception):
    """Exception for message: You have provided an invalid request!"""
    def __init__(self):            
        super().__init__("You have provided an invalid request!")
class InvalidOrangeAPI(Exception):
    """Exception for message: You have provided an invalid OrangeAPI handler!"""
    def __init__(self):            
        super().__init__("You have provided an invalid OrangeAPI handler!")
class UnusedAPI(Warning):
    """Warning for message: This API variable/class is no longer usable! Please update your scripts!"""
    def __init__(self):            
        super().__init__("This API variable/class is no longer usable! Please update your scripts!")
class Request:
    def __init__(self, bootstrap_api, orangeapi_details, requested_function: str, args: typing.Dict={}):
        if isinstance(bootstrap_api, OrangeAPI) and isinstance(orangeapi_details, OrangeAPIDetails):
            generated_function_id = f"{orangeapi_details.mod_script_name}|{orangeapi_details.secret_key}|" + os.urandom(3).hex()
            if isinstance(requested_function, str):
                self.requested = requested_function
                if isinstance(args, dict): self.args = args
                elif isinstance(args, list): self.args = args
                else: self.args = {}
                self.id = generated_function_id
                self.success = False
                self.fulfilled = False
                self.timed_out = False
                self.code = None
                self.value = None
                self._completion_event = threading.Event()
                request_queues[orangeapi_details.mod_script_name].put(self)
                timeout_sec = 5.0
                if requested_function in ("reprepareRoblox", "unzipFile", "requestInput"): timeout_sec = None
                is_completed = self._completion_event.wait(timeout=timeout_sec)
                if is_completed: self.success = (self.code == 0)
                else:
                    self.success = False
                    self.code = 5
                    self.value = None
                    self.timed_out = True
            else: raise InvalidRequested()
        else: raise InvalidOrangeAPI()
    def complete_request(self, code: int, value=None):
        self.code = code
        self.value = value
        self.fulfilled = True
        self._completion_event.set()
    def generateResponse(self): return Response(self)
class Response:
    """This is a class used for returning data back in details such as success, code, response data, etc."""
    success = False
    """If the command succeeded through the bootstrap"""
    response = None
    """The response data the bootstrap returned"""
    code = 0
    """This is the response code that may indicate the error or not."""
    timed_out = False
    """If the command timed-out after 5 seconds"""
    command = ""
    """The command used [This may not match with the function name]"""
    def __init__(self, main_req):
        if isinstance(main_req, Request):
            self.success = main_req.success
            self.response = main_req.value
            self.code = main_req.code
            self.timed_out = main_req.timed_out
            self.command = main_req.requested
        else: raise InvalidRequest()
class OrangeAPI:
    """
    The OrangeAPI is an API that Mod Scripts can use for getting or setting data, store configurations, set a Discord presence using the BloxstrapRPC and more! It is automatically added as an variable during runtime as "OrangeAPI" For Visual Studio Code users, you may use the following line of code to get a reference! [You must have it opened to the OrangeBlox folder where it contains Main.py, RobloxManager.py, etc.]
   
    **OrangeAPI is only supported on OrangeBlox v2.0.0+. Any other versions like Efaz's Roblox Bootstrap v1.5.9 or below is unable to use this API.**
    **Please use the Efaz's Roblox Bootstrap API in order to support Efaz's Roblox Bootstrap (EfazRobloxBootstrapAPI) v1.3.0-v1.5.9.**
    **However, the API will no longer be supported by OrangeBlox in v2.4.0+ (in which mod scripts will automatically transform to OrangeAPI)**

    ```python
    import OrangeAPI as orange; OrangeAPI = orange.OrangeAPI()
    ```
    """
    requestedFunctions: typing.Dict = {}
    """
    ## Warning!
    This variable was moved to head in v1.4.1+ for security purposes and now returns an empty array that is not usable for communicating.
    """
    launchedFromBootstrap: bool = False
    """
    This is a boolean variable used to indicate if the module is launched from the bootstrap or not.
    """
    debugMode: bool = False
    """
    This is a boolean variable that is enabled if the user is on debug mode.
    """
    __orangeapi_details__: OrangeAPIDetails = None
    """
    OrangeAPI identification information.
    """

    # Classes
    class Response:
        """
        ## Warning!
        This class was moved to head in v1.4.1+ for security purposes and now returns an empty class that is not usable for communicating. Additionally, most functions will not return this class and will return the response value instead. If you need to check if it's a Response or not, use the OrangeAPI.checkIfResponseClass(suspected) definition.
        """
        success = False
        """If the command succeeded through the bootstrap"""
        response = None
        """The response data the bootstrap returned"""
        code = 0
        """This is the response code that may indicate the error or not."""
        timed_out = False
        """If the command timed-out after 5 seconds"""
        command = ""
        """The command used [This may not match with the function name]"""
        def __init__(self, main_req):
            raise UnusedAPI()
    class Request:
        """
        ## Warning!
        This class was moved to head in v1.4.1+ for security purposes and now returns an empty class that is not usable for communicating.
        """
        requested = ""
        success = False
        fulfilled = False
        timed_out = False
        code = None
        value = None
        args = {}
        id = None

        def __init__(self, bootstrap_api, requested_function: str, args: typing.Dict={}):
            raise UnusedAPI()
        def generateResponse(self):
            raise UnusedAPI()
    class BloxstrapRichPresence:
        """This is a class used for generating data in a BloxstrapRPC compatible format (aka JSON string)"""
        details=None
        """The details value of the Discord Presence."""
        state=None
        """The state value of the Discord Presence."""
        timeStart=None
        """The time started value of the Discord Presence."""
        timeEnd=None
        """The time ended value of the Discord Presence."""
        largeImage=None
        """The large image link value of the Discord Presence."""
        smallImage=None
        """The small image link value of the Discord Presence."""
        def __init__(self, details: str=None, state: str=None, timeStart: float=None, timeEnd: float=None, largeImage: typing.Dict=None, smallImage: typing.Dict=None):
            if isinstance(details, str): self.details = details
            if isinstance(state, str): self.state = state
            if isinstance(timeStart, float) or isinstance(timeStart, int): self.timeStart = timeStart
            if isinstance(timeEnd, float) or isinstance(timeEnd, int): self.timeEnd = timeEnd
            if isinstance(largeImage, dict):
                generated_large_image = {
                    "assetId": None,
                    "hoverText": None,
                    "clear": False,
                    "reset": False
                }
                if isinstance(largeImage.get("assetId"), int): generated_large_image["assetId"] = largeImage.get("assetId")
                elif isinstance(largeImage.get("assetId"), str):
                    try:
                        parsed_link = urlparse(largeImage.get("assetId"))
                        if parsed_link.netloc.endswith("roblox.com") or parsed_link.netloc.endswith("rbxcdn.com"): generated_large_image["assetId"] = largeImage.get("assetId")
                        else: generated_large_image["assetId"] = None
                    except Exception as e: generated_large_image["assetId"] = None
                if isinstance(largeImage.get("hoverText"), str): generated_large_image["hoverText"] = largeImage.get("hoverText")
                if isinstance(largeImage.get("clear"), bool): generated_large_image["clear"] = largeImage.get("clear")
                if isinstance(largeImage.get("reset"), bool): generated_large_image["reset"] = largeImage.get("reset")
                if generated_large_image["assetId"] == None and generated_large_image["hoverText"] == None: generated_large_image = None
                self.largeImage = generated_large_image
            if isinstance(smallImage, dict):
                generated_small_image = {
                    "assetId": None,
                    "hoverText": None,
                    "clear": False,
                    "reset": False
                }
                if isinstance(smallImage.get("assetId"), int): generated_small_image["assetId"] = smallImage.get("assetId")
                elif isinstance(smallImage.get("assetId"), str):
                    try:
                        parsed_link = urlparse(smallImage.get("assetId"))
                        if parsed_link.netloc.endswith("roblox.com") or parsed_link.netloc.endswith("rbxcdn.com"): generated_small_image["assetId"] = smallImage.get("assetId")
                        else: generated_small_image["assetId"] = None
                    except Exception as e: generated_small_image["assetId"] = None
                if isinstance(smallImage.get("hoverText"), str): generated_small_image["hoverText"] = smallImage.get("hoverText")
                if isinstance(smallImage.get("clear"), bool): generated_small_image["clear"] = smallImage.get("clear")
                if isinstance(smallImage.get("reset"), bool): generated_small_image["reset"] = smallImage.get("reset")
                if generated_small_image["assetId"] == None and generated_small_image["hoverText"] == None: generated_small_image = None
                self.smallImage = generated_small_image
        def generate_json(self):
            """Generate a usable BloxstrapRPC JSON based on details, state, images and time."""
            generated_rpc_data = {}
            if self.details: generated_rpc_data["details"] = self.details
            if self.state: generated_rpc_data["state"] = self.state
            if self.largeImage: generated_rpc_data["largeImage"] = self.largeImage
            if self.smallImage: generated_rpc_data["smallImage"] = self.smallImage
            if self.timeStart: generated_rpc_data["timeStart"] = self.timeStart
            if self.timeEnd: generated_rpc_data["timeEnd"] = self.timeEnd
            return generated_rpc_data
    class DiscordWebhookField:
        """
        This is a class used to represent a Discord Webhook field!
        """
        name = ""
        """This is the field name"""
        value = ""
        """This is the field value"""
        inline = False
        """This is if the field is inline or not."""
        def __init__(self, name: str, value: str, inline: bool=False): self.name = name; self.value = value; self.inline = inline
        def convert(self): """This converts the class into a usable JSON table!"""; return {"name": str(self.name), "value": str(self.value), "inline": self.inline==True}
    class UnzipResponse:
        """
        This is the response class used after using the unzipFile function.
        """
        returncode = 0
        """This is the return code of the unzipping process."""
        path = ""
        """This is the path of the exported folder."""

    # Functions
    def __init__(self, orangeapi_details: OrangeAPIDetails=None): self.__orangeapi_details__ = orangeapi_details
    def getMainConfiguration(self) -> typing.Optional[typing.Dict[str, typing.Any]]: # Permission: getMainConfiguration
        """
        Get the current user's bootstrap configuration data.

        Permission: getMainConfiguration | Level: 1 [Warning]

        **The following keys are not shown due to security: EFlagDiscordWebhookURL, EFlagRobloxLinkShortcuts**

        ```python
        main_config = OrangeAPI.getMainConfiguration()
        print(main_config) # --> {"EFlagBlahBlah": True}
        ```
        """
        return Request(self, self.__orangeapi_details__, "getMainConfiguration").generateResponse().response
    def setMainConfiguration(self, configuration: typing.Dict, full: bool=False) -> typing.Optional[Response]: # Permission: setMainConfiguration
        """
        Set the current user's bootstrap configuration data in the CURRENT running bootstrap window. This will not affect the Configuration.json file. The full argument means it will overwrite the full configuration if true, it will not manually add keys one at a time
        
        Permission: setMainConfiguration | Level: 3 [Dangerous]

        ```python
        response = OrangeAPI.setMainConfiguration({"EFlagDiscordWebhookRobloxAppStart": True}, False) # -> Response class
        ```
        """
        return Request(self, self.__orangeapi_details__, "setMainConfiguration", [configuration, full]).generateResponse()
    def saveMainConfiguration(self, configuration: typing.Dict, full: bool=False) -> typing.Optional[Response]: # Permission: saveMainConfiguration
        """
        Set the current user's bootstrap configuration data through the current window AND the Configuration.json file. The full argument means it will overwrite the full configuration if true, it will not manually add keys one at a time
        
        Permission: saveMainConfiguration | Level: 2 [Caution]

        **Unless the user has recovery tools, data overwritten by this function is non-recoverable. Therefore, please check your code and make validation checks if needed!**
        ```python
        response = OrangeAPI.saveMainConfiguration({"EFlagDiscordWebhookRobloxAppStart": True}, False) # -> Response class
        ```
        """
        return Request(self, self.__orangeapi_details__, "saveMainConfiguration", [configuration, full]).generateResponse()
    def getFastFlagConfiguration(self) -> typing.Optional[typing.Dict[str, typing.Any]]: # Permission: getFastFlagConfiguration
        """
        Get the current user's Roblox Player or Studio flags.

        Permission: getFastFlagConfiguration | Level: 1 [Warning]

        ```python
        fflag_config = OrangeAPI.getFastFlagConfiguration()
        print(fflag_config) # --> {"FFlagBlahBlah": "something"}
        ```
        """
        return Request(self, self.__orangeapi_details__, "getFastFlagConfiguration").generateResponse().response
    def setFastFlagConfiguration(self, configuration: typing.Optional[typing.Dict[str, typing.Any]], full: bool=False) -> typing.Optional[Response]: # Permission: setFastFlagConfiguration
        """
        Set the current user's Roblox Player or Studio flags.
        
        Permission: setFastFlagConfiguration | Level: 2 [Caution]

        ```python
        response = OrangeAPI.setFastFlagConfiguration({"FFlagFlag": True}, False) # -> Response class
        ```
        """
        return Request(self, self.__orangeapi_details__, "setFastFlagConfiguration", [configuration, full]).generateResponse()
    def saveFastFlagConfiguration(self, configuration: typing.Optional[typing.Dict[str, typing.Any]], full: bool=False) -> typing.Optional[Response]: # Permission: saveFastFlagConfiguration
        """
        Set the current user's Roblox Player or Studio flags and save it into Configuration.json. The full argument means it will overwrite the full configuration if true, it will not manually add keys one at a time
        
        Permission: saveFastFlagConfiguration | Level: 2 [Caution]

        ```python
        response = OrangeAPI.saveFastFlagConfiguration({"FFlagFlag": True}, False) # -> Response class
        ```
        """
        return Request(self, self.__orangeapi_details__, "saveFastFlagConfiguration", [configuration, full]).generateResponse()
    def getVersion(self) -> typing.Optional[str]:
        """
        Get the version of mod script from Manifest file!
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.3.1+**

        ```python
        current_version = OrangeAPI.getVersion() # -> "1.0.0"
        ```
        """
        return Request(self, self.__orangeapi_details__, "getVersion").generateResponse().response
    def getName(self) -> typing.Optional[str]:
        """
        Get the name of mod script from Manifest file!
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.3.1+**

        ```python
        mod_script_name = OrangeAPI.getName() # -> "Template Mod!"
        ```
        """
        return Request(self, self.__orangeapi_details__, "getName").generateResponse().response
    def getModScriptId(self) -> typing.Optional[str]:
        """
        Get the id of mod script used!
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.3.1+**

        ```python
        mod_script_id = OrangeAPI.getModScriptId() # -> "Template"
        ```
        """
        return Request(self, self.__orangeapi_details__, "getModScriptId").generateResponse().response
    def getOrangeBloxName(self) -> typing.Optional[str]:
        """
        Get the name of OrangeBlox set!
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.4.5g+**

        ```python
        obx_name = OrangeAPI.getOrangeBloxName() # -> "OrangeBlox"
        ```
        """
        return Request(self, self.__orangeapi_details__, "getOrangeBloxName").generateResponse().response
    def getOrangeBloxEmoji(self) -> typing.Optional[str]:
        """
        Get the emoji set for OrangeBlox!
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.4.5g+**

        ```python
        obx_emoji = OrangeAPI.getOrangeBloxEmoji() # -> "🍊"
        ```
        """
        return Request(self, self.__orangeapi_details__, "getOrangeBloxEmoji").generateResponse().response
    def getOrangeBloxColorAnsi(self) -> typing.Optional[int]:
        """
        Get the ANSI color set for OrangeBlox!
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.4.5g+**

        ```python
        obx_color_ansi = OrangeAPI.getOrangeBloxColorAnsi() # -> 202
        ```
        """
        return Request(self, self.__orangeapi_details__, "getOrangeBloxColorAnsi").generateResponse().response
    def getOrangeBloxColorHex(self) -> typing.Optional[str]:
        """
        Get the HEX color set for OrangeBlox!
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.4.5g+**

        ```python
        obx_color_hex = OrangeAPI.getOrangeBloxColorHex() # -> "#ff4b00"
        ```
        """
        return Request(self, self.__orangeapi_details__, "getOrangeBloxColorHex").generateResponse().response
    def displayNotification(self, title: str="Mod Script", message: str="A mod script message!") -> typing.Optional[Response]: # Permission: displayNotification
        """
        This sends a notification through the bootstrap into the current user's computer depending on the OS.
        
        Permission: displayNotification | Level: 1 [Warning]

        ```python
        response = OrangeAPI.displayNotification("Hi!", "Hello Mod Mode User!") # -> Response class
        ```
        """
        return Request(self, self.__orangeapi_details__, "displayNotification", {"title": title, "message": message}).generateResponse()
    def generateModsManifest(self) -> typing.Optional[typing.Dict[str, typing.Dict[str, typing.Any]]]: # Permission: generateModsManifest
        """
        Get information about all the user's installed mods!
        
        Permission: generateModsManifest | Level: 0 [Normal]

        ```python
        mods = OrangeAPI.generateModsManifest() # -> 
        # {
        #     "Template": {
        #         "name": "My Very Own Mod!",
        #         "id": "Template",
        #         "version": "1.0.0",
        #         "mod_script": True,
        #         "mod_script_path": "/Applications/OrangeBlox.app/Contents/Resources/Mods/Template/ModScript.py",
        #         "manifest_path": "/Applications/OrangeBlox.app/Contents/Resources/Mods/Template/Manifest.py",
        #         "enabled": True,
        #         "permissions": ["onGameDisconnected", "sendBloxstrapRPC"],
        #         "python_modules": ["requests"],
        #         "mod_script_supports": "1.3.0",
        #         "mod_script_end_support": "1.5.0",
        #         "mod_script_end_support_reasoning": "Bugs were unable to be fixed and maintained.",
        #         "mod_script_supports_operating_system": True,
        #         "both_supported": False,
        #         "is_studio_mod": False,
        #         "list_in_normal_mods": True
        #     }
        # }
        ```
        """
        return Request(self, self.__orangeapi_details__, "generateModsManifest").generateResponse().response
    def generateModOrder(self) -> typing.Optional[typing.List[str]]: # Permission: generateModOrder
        """
        Get the order in which the user's mods are installed!

        Permission: generateModOrder | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.5.0+**

        ```python
        mods = OrangeAPI.generateModOrder() # -> 
        # [
        #     "Template",
        #     "Another Mod",
        #     "Yet Another Mod"
        # ]
        ```
        """
        return Request(self, self.__orangeapi_details__, "generateModOrder").generateResponse().response
    def enableMod(self, mod_name: str) -> typing.Optional[Response]: # Permission: enableMod
        """
        Enable a currently installed mod that hasn't been enabled yet!
        
        Permission: enableMod | Level: 2 [Caution]

        **This function is only available in OrangeAPI v2.3.0+**

        ```python
        response = OrangeAPI.enableMod("EfazDev Mod!") # -> Response
        ```
        """
        return Request(self, self.__orangeapi_details__, "enableMod", {"mod_name": mod_name}).generateResponse()
    def disableMod(self, mod_name: str) -> typing.Optional[Response]: # Permission: disableMod
        """
        Disable a currently installed mod that is enabled!
        
        Permission: disableMod | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.3.0+**

        ```python
        response = OrangeAPI.disableMod("EfazDev Mod!") # -> Response
        ```
        """
        return Request(self, self.__orangeapi_details__, "disableMod", {"mod_name": mod_name}).generateResponse()
    def getIfModIsEnabled(self, mod_name: str) -> typing.Optional[bool]: # Permission: getIfModIsEnabled
        """
        Get if a mod is currently enabled or not!
        
        Permission: getIfModIsEnabled | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.3.0+**

        ```python
        response = OrangeAPI.getIfModIsEnabled("EfazDev Mod!") # -> True
        ```
        """
        return Request(self, self.__orangeapi_details__, "getIfModIsEnabled", {"mod_name": mod_name}).generateResponse().response
    def sendBloxstrapRPC(self, command: str="SetRichPresence", data: typing.Union[BloxstrapRichPresence, typing.Dict, str]={}, disableWebhook: bool=True) -> typing.Optional[Response]: # Permission: sendBloxstrapRPC
        """
        This changes the current Discord Presence if found using BloxstrapRPC. If disableWebhook is enabled, the Discord webhook notification is disabled. [Original Example from Bloxstrap in Roblox Lua](https://github.com/bloxstraplabs/bloxstrap/wiki/Integrating-Bloxstrap-functionality-into-your-game#function-setrichpresence)
        
        Permission: sendBloxstrapRPC | Level: 2 [Caution]

        ```python
        response = OrangeAPI.sendBloxstrapRPC("SetRichPresence", {
            "details": "Example details value",
            "state": "Example state value",
            "largeImage": {
                "assetId": 10630555127,
                "hoverText": "Example hover text"
            },
            "smallImage": {
                "assetId": 13409122839,
                "hoverText": "Example hover text"
            }
        }) # -> Response class
        ```
        """
        if isinstance(data, OrangeAPI.BloxstrapRichPresence): generated_rpc_data = data.generate_json()
        elif isinstance(data, dict) or isinstance(data, str): generated_rpc_data = data
        else: generated_rpc_data = {}
        return Request(self, self.__orangeapi_details__, "sendBloxstrapRPC", [{"command": command, "data": generated_rpc_data}, (disableWebhook == True)]).generateResponse()
    def getRobloxLogFolderSize(self, static: bool=False) -> typing.Optional[typing.Tuple[int, str]]: # Permission: getRobloxLogFolderSize
        """
        Get the current size of the Roblox Logs folder. If static mode is enabled, it will return the size of the Logs folder in bytes. Idk why would this be useful lol.

        Permission: getRobloxLogFolderSize | Level: 0 [Normal]

        ```python
        roblox_logs_size = OrangeAPI.getRobloxLogFolderSize() # -> "1 KB"
        roblox_logs_size_static = OrangeAPI.getRobloxLogFolderSize(static=True) # -> 1000
        ```
        """
        return Request(self, self.__orangeapi_details__, "getRobloxLogFolderSize", {"static": static}).generateResponse().response   
    def getLatestRobloxVersion(self, channel: str="*", binary_type: str="*") -> typing.Optional[typing.Dict[str, typing.Any]]: # Permission: getLatestRobloxVersion
        """
        This pings the Roblox servers to get what's the latest Roblox version in a channel.

        Permission: getLatestRobloxVersion | Level: 1 [Warning]

        ```python
        latest_roblox_version = OrangeAPI.getLatestRobloxVersion() # -> 
        # {
        #     "success": True, 
        #     "client_version": "version-56269cdb46a44048", 
        #     "hash": "6470717", 
        #     "channel": "LIVE"
        # }
        ```
        """
        return Request(self, self.__orangeapi_details__, "getLatestRobloxVersion", {"channel": channel, "binary_type": binary_type}).generateResponse().response 
    def getInstalledRobloxVersion(self) -> typing.Optional[typing.Dict[str, typing.Any]]: # Permission: getInstalledRobloxVersion
        """
        This gets the current Roblox version installed including the channel the user is connected to.

        Permission: getInstalledRobloxVersion | Level: 1 [Warning]

        ```python
        current_roblox_version = OrangeAPI.getInstalledRobloxVersion() # -> 
        # {
        #     "success": True, 
        #     "client_version": "version-56269cdb46a44048",
        #     "version": "0.666.0.5566444", 
        #     "channel": "LIVE"
        # }
        ```
        """
        return Request(self, self.__orangeapi_details__, "getInstalledRobloxVersion").generateResponse().response
    def getLatestOppositeRobloxVersion(self, channel: str="*") -> typing.Optional[typing.Dict[str, typing.Any]]: # Permission: getLatestOppositeRobloxVersion
        """
        Get the latest version of the opposite application (Roblox Player -> Studio, Studio -> Player)

        Permission: getLatestOppositeRobloxVersion | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.0.0+**

        ```python
        latest_opposite_roblox_version = OrangeAPI.getLatestOppositeRobloxVersion() # -> 
        # {
        #     "success": True, 
        #     "client_version": "version-56269cdb46a44048", 
        #     "hash": "6470717", 
        #     "channel": "LIVE"
        # }
        ```
        """
        return Request(self, self.__orangeapi_details__, "getLatestOppositeRobloxVersion", {"channel": channel}).generateResponse().response 
    def getOppositeInstalledRobloxVersion(self) -> typing.Optional[typing.Dict[str, typing.Any]]: # Permission: getOppositeInstalledRobloxVersion
        """
        Get the current version of the opposite application (Roblox Player -> Studio, Studio -> Player)

        Permission: getOppositeInstalledRobloxVersion | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.0.0+**

        ```python
        current_opposite_roblox_version = OrangeAPI.getOppositeInstalledRobloxVersion() # -> 
        # {
        #     "success": True, 
        #     "client_version": "version-56269cdb46a44048",
        #     "version": "0.666.0.5566444", 
        #     "channel": "LIVE"
        # }
        ```
        """
        return Request(self, self.__orangeapi_details__, "getOppositeInstalledRobloxVersion").generateResponse().response
    def getLatestRobloxStudioVersion(self, channel: str="*") -> typing.Optional[typing.Dict[str, typing.Any]]: # Permission: getLatestRobloxStudioVersion
        """
        Get the latest version of Roblox Studio.

        Permission: getLatestRobloxStudioVersion | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.5.0+**

        ```python
        latest_roblox_studio_version = OrangeAPI.getLatestRobloxStudioVersion() # -> 
        # {
        #     "success": True, 
        #     "client_version": "version-82814734c7d04ac2", 
        #     "hash": "7130910", 
        #     "channel": "LIVE"
        # }
        ```
        """
        return Request(self, self.__orangeapi_details__, "getLatestRobloxStudioVersion", {"channel": channel}).generateResponse().response 
    def getInstalledRobloxStudioVersion(self) -> typing.Optional[typing.Dict[str, typing.Any]]: # Permission: getInstalledRobloxStudioVersion
        """
        Get the current version of Roblox Studio.

        Permission: getInstalledRobloxStudioVersion | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.5.0+**

        ```python
        current_roblox_studio_version = OrangeAPI.getInstalledRobloxStudioVersion() # -> 
        # {
        #     "success": True, 
        #     "client_version": "version-82814734c7d04ac2",
        #     "version": "0.713.0.7130910", 
        #     "channel": "LIVE"
        # }
        ```
        """
        return Request(self, self.__orangeapi_details__, "getInstalledRobloxStudioVersion").generateResponse().response
    def getLatestRobloxPlayerVersion(self, channel: str="*") -> typing.Optional[typing.Dict[str, typing.Any]]: # Permission: getLatestRobloxPlayerVersion
        """
        Get the latest version of Roblox Player.

        Permission: getLatestRobloxPlayerVersion | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.5.0+**

        ```python
        latest_roblox_player_version = OrangeAPI.getLatestRobloxPlayerVersion() # -> 
        # {
        #     "success": True, 
        #     "client_version": "version-0b2afd6436e74a1f", 
        #     "hash": "7130910", 
        #     "channel": "LIVE"
        # }
        ```
        """
        return Request(self, self.__orangeapi_details__, "getLatestRobloxPlayerVersion", {"channel": channel}).generateResponse().response 
    def getInstalledRobloxPlayerVersion(self) -> typing.Optional[typing.Dict[str, typing.Any]]: # Permission: getInstalledRobloxPlayerVersion
        """
        Get the current version of Roblox Player.

        Permission: getInstalledRobloxPlayerVersion | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.5.0+**

        ```python
        current_roblox_player_version = OrangeAPI.getInstalledRobloxPlayerVersion() # -> 
        # {
        #     "success": True, 
        #     "client_version": "version-0b2afd6436e74a1f,
        #     "version": "0.713.0.7130910", 
        #     "channel": "LIVE"
        # }
        ```
        """
        return Request(self, self.__orangeapi_details__, "getInstalledRobloxPlayerVersion").generateResponse().response
    def getRobloxInstallFolder(self) -> typing.Optional[str]: # Permission: getRobloxInstallFolder
        """
        This gets where Roblox is installed at. This may change between versions or operating systems.

        Permission: getRobloxInstallationFolder | Level: 2 [Caution]

        ```python
        current_roblox_location = OrangeAPI.getRobloxInstallFolder() # -> "/Applications/Roblox.app/"
        ```
        """
        return Request(self, self.__orangeapi_details__, "getRobloxInstallFolder").generateResponse().response   
    def getIfRobloxIsOpen(self, pid: str="") -> typing.Optional[bool]: # Permission: getIfRobloxIsOpen
        """
        This gets if Roblox is currently open using the following PID provided if got or using the latest open Roblox window.

        Permission: getIfRobloxIsOpen | Level: 1 [Warning]

        ```python
        is_roblox_opened = OrangeAPI.getIfRobloxIsOpen() # -> True
        ```
        """
        return Request(self, self.__orangeapi_details__, "getIfRobloxIsOpen", {"pid": pid}).generateResponse().response
    def getLatestRobloxPid(self) -> typing.Optional[str]: # Permission: getLatestRobloxPid
        """
        Get the latest Roblox window PID opened

        Permission: getLatestRobloxPid | Level: 1 [Warning]

        ```python
        roblox_pid = OrangeAPI.getLatestRobloxPid() # -> "6969"
        ```
        """
        return Request(self, self.__orangeapi_details__, "getLatestRobloxPid").generateResponse().response
    def getOpenedRobloxPids(self) -> typing.Optional[typing.List[str]]: # Permission: getOpenedRobloxPids
        """
        Get all the currently opened Roblox PIDs

        Permission: getOpenedRobloxPids | Level: 1 [Warning]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.4.1+**

        ```python
        roblox_pids = OrangeAPI.getOpenedRobloxPids() # -> ["6969", "1234"]
        ```
        """
        return Request(self, self.__orangeapi_details__, "getOpenedRobloxPids").generateResponse().response
    def getCurrentRobloxPid(self) -> typing.Optional[str]: # Permission: getCurrentRobloxPid
        """
        Get the current connected Roblox Pid

        Permission: getCurrentRobloxPid | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.4.0+**

        ```python
        roblox_pid = OrangeAPI.getCurrentRobloxPid() # -> "6969"
        ```
        """
        return Request(self, self.__orangeapi_details__, "getCurrentRobloxPid").generateResponse().response
    def changeRobloxWindowSizeAndPosition(self, size_x: int, size_y: int, position_x: int, position_y: int) -> typing.Optional[Response]: # Permission: changeRobloxWindowSizeAndPosition
        """
        Change the Roblox Window Size and Position

        Permission: changeRobloxWindowSizeAndPosition | Level: 2 [Caution]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.4.6+**

        ```python
        response = OrangeAPI.changeRobloxWindowSizeAndPosition(400, 300, 0, 0) # -> Response
        ```
        """
        return Request(self, self.__orangeapi_details__, "changeRobloxWindowSizeAndPosition", {"size_x": size_x, "size_y": size_y, "position_x": position_x, "position_y": position_y}).generateResponse()
    def setRobloxWindowTitle(self, title: str) -> typing.Optional[Response]: # Permission: setRobloxWindowTitle
        """
        Set the Roblox Window Title [Windows Only]

        Permission: setRobloxWindowTitle | Level: 1 [Warning]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.4.6+**

        ```python
        response = OrangeAPI.setRobloxWindowTitle("Roblox - Playing GUESTY") # -> Response
        ```
        """
        return Request(self, self.__orangeapi_details__, "setRobloxWindowTitle", {"title": title}).generateResponse()
    def setRobloxWindowIcon(self, icon: str) -> typing.Optional[Response]: # Permission: setRobloxWindowIcon
        """
        Set the Roblox Window Icon [Windows Only]

        Permission: setRobloxWindowIcon | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.0.0+**

        ```python
        response = OrangeAPI.setRobloxWindowIcon("C:\\Users\\EfazDev\\AppData\\Local\\OrangeBlox\\Mods\\Template\\PingingRoblox.ico") # -> Response
        ```
        """
        return Request(self, self.__orangeapi_details__, "setRobloxWindowIcon", {"icon": icon}).generateResponse()
    def focusRobloxWindow(self) -> typing.Optional[Response]: # Permission: focusRobloxWindow
        """
        Focus the Roblox Window to the top window

        Permission: focusRobloxWindow | Level: 2 [Caution]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.4.6+**

        ```python
        response = OrangeAPI.focusRobloxWindow() # -> Response
        ```
        """
        return Request(self, self.__orangeapi_details__, "focusRobloxWindow").generateResponse()
    def reprepareRoblox(self) -> typing.Optional[Response]: # Permission: reprepareRoblox
        """
        Reprepare Roblox again if not opened. It is useful if your script has changed the user's mods.

        Permission: reprepareRoblox | Level: 2 [Caution]

        **This function is only available in OrangeAPI v2.0.0+**

        ```python
        response = OrangeAPI.reprepareRoblox() # -> Response
        ```
        """
        return Request(self, self.__orangeapi_details__, "reprepareRoblox").generateResponse()
    def restartRoblox(self) -> typing.Optional[Response]: # Permission: restartRoblox
        """
        Restart the Roblox Instance

        Permission: restartRoblox | Level: 2 [Caution]

        **This function is only available in OrangeAPI v2.5.0+**

        ```python
        response = OrangeAPI.restartRoblox() # -> bool
        ```
        """
        return Request(self, self.__orangeapi_details__, "restartRoblox").generateResponse().response
    def joinRobloxGame(self, place_id: int, game_instance_id: str=None, launch_data: str="") -> typing.Optional[Response]: # Permission: joinRobloxGame
        """
        Join a Roblox Game based on a Place ID! [Roblox Player Only]

        Permission: joinRobloxGame | Level: 2 [Caution]

        **This function is only available in OrangeAPI v2.5.0+**

        ```python
        response = OrangeAPI.joinRobloxGame(place_id=4842364293, game_instance_id="e27f4a91-49a7-4dbf-be48-9b4c7b556c44") # -> bool
        ```
        """
        return Request(self, self.__orangeapi_details__, "joinRobloxGame", {"place_id": place_id, "game_instance_id": game_instance_id, "launch_data": launch_data}).generateResponse().response
    def endRoblox(self, pid: str="") -> typing.Optional[Response]: # Permission: endRoblox
        """
        End Roblox instances using a pid. [Warning, this may end the mod script after]

        Permission: endRoblox | Level: 2 [Caution]

        **This function is only available in OrangeAPI v2.4.0+**

        ```python
        ended_roblox = OrangeAPI.endRoblox() # -> Response
        ```
        """
        return Request(self, self.__orangeapi_details__, "endRoblox", {"pid": pid}).generateResponse()
    def endOppositeRoblox(self, pid: str="") -> typing.Optional[Response]: # Permission: endRoblox
        """
        End the opposite Roblox instances using a pid.

        Permission: endOppositeRoblox | Level: 2 [Caution]

        **This function is only available in OrangeAPI v2.4.0+**

        ```python
        ended_opposite_roblox = OrangeAPI.endOppositeRoblox() # -> Response
        ```
        """
        return Request(self, self.__orangeapi_details__, "endOppositeRoblox", {"pid": pid}).generateResponse()
    def getRobloxThumbnailURL(self, studio: bool=None) -> typing.Optional[str]: # Permission: getRobloxThumbnailURL
        """
        Get the Roblox Tilt Logo based on the User's Special Mods Settings

        Permission: getRobloxThumbnailURL | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.4.0+**

        ```python
        roblox_thumb_url = OrangeAPI.getRobloxThumbnailURL() # -> "https://obx.efaz.dev/Mods/RobloxBrand/Original/AppIcon.png"
        ```
        """
        if studio == None: studio = self.getStudioMode()
        return Request(self, self.__orangeapi_details__, "getRobloxThumbnailURL", {"studio": studio}).generateResponse().response
    def sendDiscordWebhookMessage(self, title: str="Message from Mod Script", description: str=None, color: int=0, fields: list[DiscordWebhookField]=[], image: str="https://obxstore.efaz.dev/Images/DiscordIcon.png") -> typing.Optional[Response]: # Permission: sendDiscordWebhookMessage
        """
        Send a Discord Webhook message to the user's Discord webhook!

        Permission: sendDiscordWebhookMessage | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.0.0+**

        ```python
        response = OrangeAPI.sendDiscordWebhookMessage("Hello!", "How are you today?", 65280, [OrangeAPI.DiscordWebhookField("Doing great?", "True")], "https://cdn.efaz.dev/cdn/png/logo.png") # -> Response
        ```
        """
        return Request(self, self.__orangeapi_details__, "sendDiscordWebhookMessage", {"title": title, "description": description, "color": color, "fields": fields, "image": image}).generateResponse()
    def getRobloxAppSettings(self) -> typing.Optional[typing.Dict[str, typing.Any]]: # Permission: getRobloxAppSettings
        """
        Get information about the Roblox client such as the logged in user, accessible polciies and settings.
        
        Permission: getRobloxAppSettings | Level: 2 [Caution]

        **This function is only available in OrangeAPI v2.0.0+**

        ```python
        app_settings = OrangeAPI.getRobloxAppSettings() # -> {
        #    "success": True, 
        #    "loggedInUser": {
        #        "id": 1078332491, 
        #        "name": "Efaazz", 
        #        "under13": False, 
        #        "displayName": "Efaz", 
        #        "countryCode": "US", 
        #        "membership": "4", 
        #        "membershipActive": True, 
        #        "theme": "dark"
        #    }, 
        #    "policyServiceResponse": {}, 
        #    "appConfiguration": {}, 
        #    "outputDeviceGUID": "", 
        #    "robloxLocaleId": "en_us"
        #}
        ```
        """
        return Request(self, self.__orangeapi_details__, "getRobloxAppSettings").generateResponse().response
    def getIfOSSupported(self, windows_build: int=0, macos_version: tuple=(0,0,0)) -> typing.Optional[bool]: # Permission: getIfOSSupported
        """
        Get if your operating system version is within a certain version.
        
        Permission: getIfOSSupported | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.1.0+**

        ```python
        is_supported = OrangeAPI.getIfOSSupported(windows_build=17763, macos_version=(10,15,0)) # -> True
        ```
        """
        return Request(self, self.__orangeapi_details__, "getIfOSSupported", {"windows_build": windows_build, "macos_version": macos_version}).generateResponse().response
    def getIfPythonSupported(self, major: int=3, minor: int=13, patch: int=2) -> typing.Optional[bool]: # Permission: getIfPythonSupported
        """
        Get if the running Python executable is supported within a version number.
        
        Permission: getIfPythonSupported | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.1.0+**

        ```python
        # Python 3.13.4
        is_supported = OrangeAPI.getIfPythonSupported(3, 13, 0) # -> True

        # Python 3.12.1
        is_supported = OrangeAPI.getIfPythonSupported(3, 13, 0) # -> False
        ```
        """
        return Request(self, self.__orangeapi_details__, "getIfPythonSupported", {"major": major, "minor": minor, "patch": patch}).generateResponse().response
    def getIfConnectedToInternet(self) -> typing.Optional[bool]: # Permission: getIfConnectedToInternet
        """
        Get if the user is connected to the internet.
        
        Permission: getIfConnectedToInternet | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.1.0+**

        ```python
        connected_to_internet = OrangeAPI.getIfConnectedToInternet() # -> True
        ```
        """
        return Request(self, self.__orangeapi_details__, "getIfConnectedToInternet").generateResponse().response
    def unzipFile(self, path: str, output: str, look_for: list=[], export_out: list=[], either: bool=False, check: bool=True) -> UnzipResponse: # Permission: unzipFile
        """
        Unzip a ZIP file into a specific directory
        
        Permission: unzipFile | Level: 2 [Caution]

        **This function is only available in OrangeAPI v2.1.0+**

        ```python
        unzip_res = OrangeAPI.unzipFile("./packed.zip", "./resources") # -> OrangeAPI.UnzipResponse
        ```
        """
        response = Request(self, self.__orangeapi_details__, "unzipFile", {"path": path, "output": output, "look_for": look_for, "export_out": export_out, "either": either, "check": check}).generateResponse().response
        new_unzip_response = self.UnzipResponse()
        if response: new_unzip_response.path = response.path; new_unzip_response.returncode = response.returncode
        return new_unzip_response
    def getRequest(self, url: str, headers: typing.Dict[str, str]={}, cookies: typing.Union[typing.Dict[str, str], str]={}, auth: typing.List[str]=[], timeout: float=30.0, follow_redirects: bool=False): # Permission: getRequest
        """
        Make a GET request to any website and retrieve data from it.
        
        Permission: getRequest | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.1.0+**

        ```python
        get_request = OrangeAPI.getRequest("https://api.efaz.dev").json # -> {"success": True, "message": "OK", "code": 200}
        ```
        """
        return Request(self, self.__orangeapi_details__, "getRequest", {"url": url, "headers": headers, "cookies": cookies, "auth": auth, "timeout": timeout, "follow_redirects": follow_redirects}).generateResponse().response
    def postRequest(self, url: str, data: typing.Union[typing.Dict[str, typing.Any], typing.List[typing.Any], str], headers: typing.Dict[str, str]={}, cookies: typing.Union[typing.Dict[str, str], str]={}, auth: typing.List[str]=[], timeout: float=30.0, follow_redirects: bool=False): # Permission: postRequest
        """
        Make a POST request to any website and send data to it.
        
        Permission: postRequest | Level: 2 [Caution]

        **This function is only available in OrangeAPI v2.1.0+**

        ```python
        post_request = OrangeAPI.postRequest("https://api.efaz.dev/api/hello/welcome", "{}").json # -> 
        # {
        #     "success": true, 
        #     "message": "Welcome!", 
        #     "method": "POST", 
        #     "ip-address": "###.###.###.###", 
        #     "x-efazdev-api": "#######-####-####-####-############", 
        #     "code": 200
        # }
        ```
        """
        return Request(self, self.__orangeapi_details__, "postRequest", {"url": url, "data": data, "headers": headers, "cookies": cookies, "auth": auth, "timeout": timeout, "follow_redirects": follow_redirects}).generateResponse().response
    def deleteRequest(self, url: str, headers: typing.Dict[str, str]={}, cookies: typing.Union[typing.Dict[str, str], str]={}, auth: typing.List[str]=[], timeout: float=30.0, follow_redirects: bool=False): # Permission: deleteRequest
        """
        Make a DELETE request to any website and delete data from it.
        
        Permission: deleteRequest | Level: 2 [Caution]

        **This function is only available in OrangeAPI v2.1.0+**

        ```python
        delete_request = OrangeAPI.deleteRequest("https://api.efaz.dev/api/hello/bye").json # -> 
        # {
        #     "success": true, 
        #     "message": "Bye!", 
        #     "method": "DELETE", 
        #     "ip-address": "###.###.###.###", 
        #     "x-efazdev-api": "#######-####-####-####-############", 
        #     "code": 200
        # }
        ```
        """
        return Request(self, self.__orangeapi_details__, "deleteRequest", {"url": url, "headers": headers, "cookies": cookies, "auth": auth, "timeout": timeout, "follow_redirects": follow_redirects}).generateResponse().response
    def getConnectedUserInfo(self) -> typing.Optional[typing.Dict]: # Permission: getConnectedUserInfo
        """
        Get game user information from OrangeBlox

        Permission: getConnectedUserInfo | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.4.0+**

        ```python
        response = OrangeAPI.getConnectedUserInfo() # -> dict
        ```
        """
        return Request(self, self.__orangeapi_details__, "getConnectedUserInfo").generateResponse().response
    def getIfConnectedToGame(self) -> typing.Optional[bool]: # Permission: getIfConnectedToGame
        """
        Get if you connected to a Roblox game

        Permission: getIfConnectedToGame | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.4.0+**

        ```python
        response = OrangeAPI.getIfConnectedToGame() # -> bool
        ```
        """
        return Request(self, self.__orangeapi_details__, "getIfConnectedToGame").generateResponse().response
    def getCurrentPlaceInfo(self) -> typing.Optional[typing.Dict]: # Permission: getCurrentPlaceInfo
        """
        Get game information from internal OrangeBlox

        Permission: getCurrentPlaceInfo | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.4.0+**

        ```python
        response = OrangeAPI.getCurrentPlaceInfo() # -> dict
        ```
        """
        return Request(self, self.__orangeapi_details__, "getCurrentPlaceInfo").generateResponse().response
    def createAppLock(self, name: str="ScriptLock") -> typing.Optional[bool]: # Permission: createAppLock
        """
        Create an app lock to use between mod script instances (where, if true, script take control, otherwise, other script instance takes control)

        Permission: createAppLock | Level: 1 [Warning]

        **This function is only available in OrangeAPI v2.4.0+**

        ```python
        app_lock = OrangeAPI.createAppLock("MainScriptHandling") # -> bool
        ```
        """
        return Request(self, self.__orangeapi_details__, "createAppLock", {"name": name}).generateResponse().response
    def getPlatform(self, static: bool=False) -> str: # No Permission Needed
        """
        Get the current running platform name. It may return Windows or macOS for when static is disabled. If it enabled, it will return platform.system()
        
        Permission: No Permission Needed | Level: 0 [Normal]

        ```python
        platform = OrangeAPI.getPlatform(static=False)
        if platform == "macOS":
            print("User is running macOS!")
        elif platform == "Windows":
            print("User is running Windows!")
        else:
            print("This is not supported by the bootstrap. How?")
        ```
        """
        s = platform.system()
        if static == True:
            return s
        else:
            if s == "Windows":
                return "Windows"
            elif s == "Darwin":
                return "macOS"
            else:
                return s
    def getDebugMode(self) -> bool: # No Permission Needed
        """
        Get if the bootstrap is in Debug Mode
        
        Permission: No Permission Needed | Level: 0 [Normal]

        ```python
        debug_mode = OrangeAPI.getDebugMode() # -> True
        ```
        """
        return debug_mode == True
    def getStudioMode(self) -> bool: # No Permission Needed
        """
        Get if the user launched Roblox Studio
        
        Permission: No Permission Needed | Level: 0 [Normal]

        ```python
        studio_mode = OrangeAPI.getStudioMode() # -> True
        ```
        """
        return studio_mode == True
    def checkIfResponseClass(self, suspected: typing.Optional[Response]) -> bool: # No Permission Needed
        """
        Check if the value you got is an Response class or just the value.

        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.4.1+**

        ```python
        true_res = OrangeAPI.checkIfResponseClass(OrangeAPI.getLatestRobloxPid()) # -> True
        false_res = OrangeAPI.checkIfResponseClass({"a": "b"}) # -> False
        ```
        """
        if isinstance(suspected, Response):
            return True
        else:
            return False
    def requestInput(self, question: str, prompt: str="> ") -> typing.Optional[str]: # No Permission Needed
        """
        Request an input from the user with a question [Takes effect if Roblox is not launched.]
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.5.0+**

        ```python
        response = OrangeAPI.requestInput("What's your favorite ice cream?", "> ") # -> typing.Optional[str]
        ```
        """
        if Request(self, self.__orangeapi_details__, "getIfRobloxLaunched").generateResponse().response == False:
            terminal.print_main(f"[MOD SCRIPT]: {question}")
            return input(prompt)
        else:
            return None
    def getIf32BitWindows(self) -> typing.Optional[bool]: # No Permission Needed
        """
        Get if the user is running the bootstrap on a 32 bit copy of Python for Windows.
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.1.0+**

        ```python
        32_bit_windows = OrangeAPI.getIf32BitWindows() # -> False
        ```
        """
        return Request(self, self.__orangeapi_details__, "getIf32BitWindows").generateResponse().response
    def getIfRobloxLaunched(self) -> typing.Optional[bool]: # No Permission Needed
        """
        Get if Roblox was launched by the bootstrap yet. [Useful for determining before interrupting the main loop]
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.5.0+**

        ```python
        is_roblox_launched = OrangeAPI.getIfRobloxLaunched() # -> False
        ```
        """
        return Request(self, self.__orangeapi_details__, "getIfRobloxLaunched").generateResponse().response
    def printMainMessage(self, mes: str) -> None: # No Permission Needed
        """
        Print a message on the python console using the bootstrap.

        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.3.6+**

        ```python
        OrangeAPI.printMainMessage("Hello World!") # -> None
        ```
        """
        terminal.print_main(f"[MOD SCRIPT]: {self.translate(mes)}")
    def printColoredMessage(self, mes: str, ansi: int) -> None: # No Permission Needed
        """
        Print a message on the python console using an ANSI 256 bit color number.

        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.0.0+**

        ```python
        OrangeAPI.printColoredMessage("Hello World!", 202) # -> None
        ```
        """
        if isinstance(ansi, int): terminal.print_ansi(f"[MOD SCRIPT]: {self.translate(mes)}", ansi)
    def printGradientMessage(self, mes: str, color_stops: typing.List[str], angle: int=0) -> None: # No Permission Needed
        """
        Print a message on the python console using color stops (HEX values) and an angle (useful for messages with newlines).

        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v3.0.0+**

        ```python
        OrangeAPI.printGradientMessage("Hello!\nWorld,\nEveryone!", ["#ff0000", "#00ff00", "#0000ff"], 45) # -> None
        ```
        """
        terminal.print_gradient(f"[MOD SCRIPT]: {self.translate(mes)}", color_stops, angle)
    def printErrorMessage(self, mes: str) -> None: # No Permission Needed
        """
        Print a red message on the python console using the bootstrap. [Indicates error]

        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.3.6+**

        ```python
        OrangeAPI.printErrorMessage("Uh oh!") # -> None
        ```
        """
        terminal.print_error(f"[MOD SCRIPT]: {self.translate(mes)}")
    def printSuccessMessage(self, mes: str) -> None: # No Permission Needed
        """
        Print a green message on the python console using the bootstrap. [Indicates success]

        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.3.6+**

        ```python
        OrangeAPI.printSuccessMessage("Woo!") # -> None
        ```
        """
        terminal.print_success(f"[MOD SCRIPT]: {self.translate(mes)}")
    def printWarnMessage(self, mes: str) -> None: # No Permission Needed
        """
        Print a yellow message on the python console using the bootstrap. [Indicates warning]
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.4.0+. For v1.3.6 Users, use OrangeAPI.printYellowMessage(mes: str)**

        ```python
        OrangeAPI.printWarnMessage("Wait!") # -> None
        ```
        """
        terminal.print_warning(f"[MOD SCRIPT]: {self.translate(mes)}")
    def printYellowMessage(self, mes: str) -> None: # No Permission Needed
        """
        Print a yellow message on the python console using the bootstrap. [Indicates warning]
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.3.6+**

        ```python
        OrangeAPI.printWarnMessage("Wait!") # -> None
        ```
        """
        return self.printWarnMessage(mes)
    def printDebugMessage(self, mes: str) -> None: # No Permission Needed
        """
        Print a yellow message on the python console using the bootstrap IF debug mode is enabled.
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI/Efaz's Roblox Bootstrap API v1.4.0+**

        ```python
        OrangeAPI.printDebugMessage("Wait!") # -> None
        ```
        """
        if debug_mode == True: terminal.print_warning(f"[MOD SCRIPT]: {self.translate(mes)}")
    def translate(self, mes: str) -> str: # No Permission Needed
        """
        Translate a message to the current user's selected language using a localization set. If no localization set is found, it will return the original message.
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.2.0+**

        ```python
        translated_message = OrangeAPI.translate("Hello!") # -> "¡Hola!"
        ```
        """
        mes = str(mes)
        if translators.get(self.__orangeapi_details__.mod_script_name): mes = translators.get(self.__orangeapi_details__.mod_script_name).translate(mes)
        return mes
    def getConfiguration(self, name: str="*") -> typing.Optional[typing.Dict[str, typing.Any]]: # No Permission Needed
        """
        Get all configurations from name "*" or one configuration from name if existing.

        Permission: No Permission Needed | Level: 0 [Normal]

        ```python
        all_configurations = OrangeAPI.getConfiguration("*") # -> {"existing": "Woah"}
        existing_configuration = OrangeAPI.getConfiguration("existing") # -> "Woah"
        non_existing_configuration = OrangeAPI.getConfiguration("non_existing") # -> None
        ```
        """
        if isinstance(name, str):
            return Request(self, self.__orangeapi_details__, "getConfiguration", {"name": name}).generateResponse().response
        else:
            return None
    def setConfiguration(self, name: str="*", data: typing.Union[None, str, typing.Dict[str, typing.Any], bool, int, float, typing.List[typing.Any]]=None) -> typing.Optional[Response]: # No Permission Needed
        """
        Set a configuration in a name. Values must be usable in a JSON format. If the name is a "*", the data provided must be in a dictionary like {"existing": "Woah"} for example.

        Permission: No Permission Needed | Level: 0 [Normal]

        ```python
        response = OrangeAPI.setConfiguration("existing", "Woah") # -> Response
        ```
        """
        if (data == None) or (isinstance(data, str)) or (isinstance(data, dict)) or (isinstance(data, bool)) or (isinstance(data, int)) or (isinstance(data, float)) or (isinstance(data, list)):
            try:
                a = json.dumps(data)
                return Request(self, self.__orangeapi_details__, "setConfiguration", {"name": name, "data": data}).generateResponse()
            except Exception as e: raise InvalidRequest()
        else: raise InvalidRequest()
    def about(self) -> typing.Optional[typing.Dict[str, typing.Any]]: # No Permission Needed
        """
        Get basic info about the bootstrap such as version of both API and bootstrap itself!
        
        Permission: No Permission Needed | Level: 0 [Normal]

        ```python
        response = OrangeAPI.about() # -> 
        # {
        #     "bootstrap_version": "1.3.0",
        #     "api_version": "1.3.0",
        # }
        ```
        """
        if cached_information.get("about"):
            return cached_information.get("about")
        else:
            cached_information["about"] = {"bootstrap_version": current_version["bootstrap_version"], "api_version": current_version["version"]}
            return {"bootstrap_version": current_version["bootstrap_version"], "api_version": current_version["version"]}
    def getIfBootstrapSupported(self, needed_version: str) -> bool: # No Permission Needed
        """
        Get if the provided bootstrap version number is supported within the bootstrap (Provided <= Bootstrap)!
        
        Permission: No Permission Needed | Level: 0 [Normal]

        **This function is only available in OrangeAPI v2.0.2+**

        ```python
        # Current Version: v2.0.2
        supported = OrangeAPI.getIfBootstrapSupported("2.0.1") # -> True
        not_supported = OrangeAPI.getIfBootstrapSupported("3.0.0") # -> False
        ```
        """
        about = self.about()
        bootstrap_version = about["bootstrap_version"]
        parse_ver = lambda v: tuple((0, int(x)) if x.isdigit() else (1, x) for x in re.findall(r"\d+|\w+", str(v)))
        return parse_ver(needed_version) <= parse_ver(bootstrap_version)
class OrangeAPIProxy:
    def __init__(self, api_ins: OrangeAPI): object.__setattr__(self, '_proxied_api', api_ins)
    def __getattr__(self, name): return getattr(self._proxied_api, name)
    def __setattr__(self, name, value): raise PermissionError(f"Modification of OrangeAPI is blocked.")
    def __delattr__(self, name): raise PermissionError(f"Modification of OrangeAPI is blocked.")