# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0m
# 

import os
import json

import Modules.config as cf
from Modules.printing import *
from Modules.startup import *
from Modules.utils import *

def syncToFFlagConfiguration(): # Sync to Configuration
    printSystemMessage("--- Sync to Configuration ---")
    printMainMessage(f"Are you sure you want to save your Configuration into the Configuration.json file in your installation folder (y/n)?")
    a = input("> ")
    if isYes(a) == True:
        printMainMessage("Validating Bootstrap Install Directory..")
        if checkSyncFolder():
            if os.path.exists(os.path.join(cf.main_config.get("EFlagOrangeBloxSyncDir"), "Configuration.json")):
                printDebugMessage(f"Saving to {os.path.join(cf.main_config.get('EFlagOrangeBloxSyncDir'), 'Configuration.json')}..")
                sync_config = {k: v for k, v in cf.main_config.items() if cf.flag_types.get(k) != "str_local"}
                with open(os.path.join(cf.main_config.get("EFlagOrangeBloxSyncDir"), "Configuration.json"), "w", encoding="utf-8") as f: json.dump(sync_config, f, indent=4)
                printSuccessMessage("Successfully synced Bootstrap Settings!")
                return ts("Successfully synced settings!")
            else:
                printErrorMessage("Bootstrap Sync is not supported since the original unextracted directory is not found.")
                return ts("Syncing has failed!")
        else:
            printErrorMessage("Bootstrap Sync is not supported since the original unextracted directory is not found.")
            return ts("Syncing has failed!")
    else:
        printDebugMessage("Syncing was rejected by the user!")
        return ts("Syncing was rejected!")
def syncFromFFlagConfiguration(): # Sync from Fast Flag Configuration
    printSystemMessage("--- Sync from Configuration ---")
    printMainMessage(f"Are you sure you want to load your Configuration from the Configuration.json file in your installation folder (y/n)?")
    printErrorMessage("This will override any configuration changes inside this state to this file.")
    a = input("> ")
    if isYes(a) == True:
        printMainMessage("Validating Bootstrap Install Directory..")
        if checkSyncFolder():
            if os.path.exists(os.path.join(cf.main_config.get("EFlagOrangeBloxSyncDir"), "Configuration.json")):
                printDebugMessage(f"Loading from {os.path.join(cf.main_config.get('EFlagOrangeBloxSyncDir'), 'Configuration.json')}..")
                with open(os.path.join(cf.main_config.get("EFlagOrangeBloxSyncDir"), "Configuration.json"), "r", encoding="utf-8") as f: fromFastFlagConfig = json.load(f)
                if len(fromFastFlagConfig) < 10:
                    printYellowMessage(f"This configuration contains less than 10 items. Are you REALLY sure that you want to sync with this file? (y/n)?")
                    printErrorMessage("This can make you lose existing data on this bootstrap which could affect your experience.")
                    if isYes(input("> ")) == False: return ts("Syncing was rejected!")
                fromFastFlagConfig["EFlagOrangeBloxSyncDir"] = cf.main_config.get("EFlagOrangeBloxSyncDir")
                cf.main_config = fromFastFlagConfig
                saveSettings()
                printSuccessMessage("Successfully synced Bootstrap Settings!")
                return ts("Successfully synced settings!")
            else:
                printErrorMessage("Bootstrap Sync is not supported since the original unextracted directory is not found.")
                return ts("Syncing has failed!")
        else:
            printErrorMessage("Bootstrap Sync is not supported since the original unextracted directory is not found.")
            return ts("Syncing has failed!")
    else:
        printDebugMessage("Syncing was rejected by the user!")
        return ts("Syncing was rejected!")
