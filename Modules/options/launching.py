# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0o
# 

import os
import sys
import time

import Modules.config as cf
from Modules.printing import *
from Modules.startup import *
from Modules.utils import *

def continueToRoblox(studio=False): # Continue to Roblox
    if studio == True:
        printSystemMessage("--- Continue to Roblox Studio ---")
        printMainMessage("Continuing to next stage!")
        cf.run_studio = True
    else:
        printSystemMessage("--- Continue to Roblox ---")
        printMainMessage("Continuing to next stage!")
def connectExistingRobloxWindow(studio=False): # Connect to Existing Roblox
    printSystemMessage(ts("--- Connect to Existing Roblox ---") if studio == False else ts("--- Connect to Existing Roblox Studio ---"))
    if cf.main_config.get("EFlagAllowActivityTracking") != False:
        if cf.rbxm.getIfRobloxIsOpen(studio=studio):
            cf.connect_instead = True
            if studio == True: cf.run_studio = True
            printMainMessage("Continuing to next stage!")
        else:
            printErrorMessage("There's currently no open Roblox Windows to connect to.")
            input("> ")
            sys.exit(0)
    else:
        printErrorMessage("Activity Tracking is not enabled.")
        input("> ")
        sys.exit(0)
def continueToRobloxManager(): # Run Fast Flag Installer
    if cf.main_config.get("EFlagDisableFastFlagInstallAccess") == True:
        printSystemMessage("--- Fast Flags Configurations ---")
        printErrorMessage("Access to editing FFlags settings was disabled by file. Please try again later!")
        input("> ")
        return ts("FFlag Settings was not saved!")
    printSystemMessage("--------------------")
    rbx.main()
    getSettings(updating=True)
    saveSettings()
def continueToEndRobloxInstances(studio=False): # End All Roblox Instances
    printSystemMessage(ts("--- End All Roblox Instances ---") if studio == False else ts("--- End All Roblox Studio Instances ---"))
    printMainMessage("Are you sure you want to end all currently open Roblox instances? (y/n)"if studio == False else "Are you sure you want to end all currently open Roblox Studio instances? (y/n)")
    a = input("> ")
    if isYes(a) == True:
        cf.rbxm.endRoblox(studio=studio)
        return ts("Successfully closed all open Roblox windows!")
    else: return ts("Roblox closing task has been canceled!")  
def urlQuickLaunch(): # URL Quick Launch
    printSystemMessage(ts("--- URL Quick Launch ---"))
    if cf.main_config.get("EFlagEnableURLQuickLaunch") != True:
        printErrorMessage("URL Quick Launch is not enabled.")
        input("> ")
        sys.exit(0)
    quick_launch_file = generateFileKey("URLQuickLaunch")
    try:
        app_lock = PyKits.Lock(quick_launch_file)
        with app_lock:
            cf.skip_modification_mode = True
            cf.avoid_going_to_roblox = True
            printMainMessage("URL Quick Launch is waiting for Roblox to be launched..")
            from Modules.roblox import runRoblox
            cf.pip_class.startThread(runRoblox)
            while cf.roblox_launched == False: time.sleep(0.1)
            printMainMessage("Welcome to URL Quick Launch! Using this option, OrangeBlox will automatically launch Roblox when you attempt to open Roblox from your web browser and try to be as fast as possible to open. In the process, you may see the Roblox window open; just leave it open.")
            while not os.path.exists(os.path.join((cf.orangeblox_library if cf.main_os == "Darwin" else cf.cur_path), "URLLaunchExchange")): time.sleep(0.1)
            urlArgumentExchange()
        if len(cf.given_args) > 1:
            cf.rbxm.endRoblox()
            printSuccessMessage("Received message to open URL!")
            cf.preserve_roblox = True
            cf.restartRoblox()
    except Exception:
        printErrorMessage("Uh oh! A Python exception that causes the script to end has occurred!")
        printErrorMessage(f"Exception: \n{trace()}")
        printErrorMessage(f"Location Code: 12")
        input("> ")
        sys.exit(0 if cf.main_os == "Darwin" else 1) 
