#
# AppleBlox Virtual Display
# Mod for porting over AppleBlox's Virtual Display to OrangeBlox using Mod Scripts.
# v1.0.0
# 

# Python Modules
import subprocess
import shutil
import sys
import os

# Load Bootstrap API
sys.path.append(os.path.dirname(os.path.abspath(sys.argv[0])))
import OrangeAPI as orange; OrangeAPI = orange.OrangeAPI()
cur_path = os.path.dirname(os.path.abspath(__file__))
debugMode = OrangeAPI.getDebugMode()
current_version = OrangeAPI.getVersion()
virt_display_path = os.path.join(cur_path, "VirtualDisplay")
virt_display_exe_path = os.path.join(virt_display_path, ".build", "virtualdisplay")
currently_in_game = False
process_is_ready = False
marked_process = None

def main():
    global marked_process, currently_in_game, process_is_ready
    OrangeAPI.printGradientMessage(f"\n[AppleBlox Virtual Display]\nMod Script v{current_version}\nMod for porting over AppleBlox's Virtual Display\nto OrangeBlox using Mod Scripts.", ["#FC0000", "#ff007b"], 45)
    if not os.path.exists(virt_display_path): os.makedirs(virt_display_path)
    if not os.path.exists(virt_display_exe_path):
        if (shutil.which("make") is None) and (shutil.which("git") is None):
            OrangeAPI.printErrorMessage("Make and Git are required to build the Virtual Display executable. Please install them and try again!")
            return
        OrangeAPI.printMainMessage("Virtual Display executable not found. Downloading from GitHub..")
        download_res = OrangeAPI.getRequest("https://github.com/AppleBlox/virtualdisplay/archive/refs/heads/main.zip", follow_redirects=True)
        if not download_res.ok:
            OrangeAPI.printErrorMessage(f"Failed to download Virtual Display source code! Error: {download_res.status_code} {download_res.text}")
            return
        os.write(os.open(os.path.join(virt_display_path, "main.zip"), os.O_WRONLY | os.O_CREAT), download_res.raw_data)
        OrangeAPI.printMainMessage("Unzipping Virtual Display source code..")
        unzip_res = OrangeAPI.unzipFile(os.path.join(virt_display_path, "main.zip"), virt_display_path, look_for=["Makefile"])
        if unzip_res.returncode != 0:
            OrangeAPI.printErrorMessage(f"Failed to unzip Virtual Display source code! Code: {unzip_res.returncode}")
            return
        OrangeAPI.printMainMessage("Building Virtual Display..")
        subprocess.run(f"cd {virt_display_path} && make", shell=True)
        if not os.path.exists(virt_display_exe_path):
            OrangeAPI.printErrorMessage("Failed to build Virtual Display executable.")
            return
    OrangeAPI.printMainMessage("Virtual Display is now prepared!")
    process_is_ready = True
    if currently_in_game == True:
        OrangeAPI.printMainMessage("Starting Virtual Display..")
        marked_process = subprocess.Popen([virt_display_exe_path, "--no-menu"], shell=True)
def onGameJoined(info):
    global currently_in_game, marked_process, process_is_ready
    if (not marked_process or marked_process.poll() is None) and process_is_ready:
        OrangeAPI.printMainMessage("Starting Virtual Display..")
        marked_process = subprocess.Popen([virt_display_exe_path, "--no-menu"], shell=True)
    currently_in_game = True
def onGameDisconnected(info):
    global currently_in_game, marked_process
    if marked_process:
        marked_process.terminate()
        marked_process = None
    currently_in_game = False

main()