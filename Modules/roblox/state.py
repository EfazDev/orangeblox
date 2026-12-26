# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0m
# 

import os
import importlib.machinery

class RobloxClientData:
    def __init__(self):
        import Modules.config as cf
        from Modules.utils import generateModsManifest, generateModOrder

        # Event Variables
        self.current_place_info = None
        self.is_teleport = False
        self.is_app_login_fail = False
        self.connected_user_info = None
        self.updated_count = 0
        self.set_server_type = 0
        self.connected_to_game = False
        self.is_connection_lost = False
        self.set_current_private_server_key = None
        self.connected_roblox_instance = None
        self.skip_disconnect_notification = False
        self.cached_friends_list = {}

        # Mod Scripts
        self.mod_script_modules: dict[str, importlib.machinery.ModuleSpec] = {}
        self.generated_api_instances = {}
        self.generated_secret_keys = {}
        self.orangeapi_modules = {}
        self.mod_script_jsons = {}
        self.mod_script_locks = {}
        self.roblox_launched_affect_mod_script = False
        self.mods_manifest = generateModsManifest()
        self.mod_order = generateModOrder()
        self.selected_mod_scripts = sorted(
            [i for i, v in cf.main_config.get('EFlagSelectedModScripts', {}).items() if os.path.exists(os.path.join(cf.mods_folder, "Mods", i, "ModScript.py")) and v.get("enabled") == True],
            key=lambda x: self.mod_order.index(x) if x in self.mod_order else len(self.mod_order)
        )
rcf: RobloxClientData = None