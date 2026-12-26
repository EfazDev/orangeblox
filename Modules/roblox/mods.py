# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0o
# 

import os
import shutil
import sys
import subprocess
import py_compile
import ctypes

import Modules.config as cf
from Modules.printing import *
from Modules.utils import *

if cf.main_os == "Windows":
    try:
        import win32com.client as win32client # type: ignore
        import pythoncom # type: ignore
        import win32api # type: ignore
        import win32con # type: ignore
    except ImportError: pass

# Helper Functions
def _runCMD(args):
    out = None if cf.main_config.get("EFlagEnableDebugMode") else subprocess.DEVNULL
    return subprocess.run(args, stdout=out, stderr=out)
def _contentDir(): return cf.content_folder_paths.get(cf.main_os, "")
def _copyFile(src, dest):
    if os.path.exists(src): copyFile(src, dest)
def _applyMacIcons(brand_fold, default_brand_fold=None):
    cf.submit_status.submit(ts("Changing Current App Icon.."), 60)
    icns_src = os.path.join(brand_fold, "AppIcon.icns")
    if not os.path.exists(icns_src) and default_brand_fold: icns_src = os.path.join(default_brand_fold, "AppIcon.icns")
    if not os.path.exists(icns_src): return
    copyFile(icns_src, os.path.join(_contentDir(), "AppIcon.icns"))
    app_name = "RobloxStudio.app" if cf.run_studio else "Roblox.app"
    app_res_path = os.path.join(_contentDir(), "../", "MacOS", app_name, "Contents", "Resources", "AppIcon.icns")
    if os.path.exists(os.path.dirname(app_res_path)): copyFile(icns_src, app_res_path)
    targ_app = os.path.join(_contentDir(), '../../')
    try:
        _runCMD([cf.pip_class.getPathFile("/usr/bin/touch"), targ_app])
        _runCMD(["/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister", "-f", targ_app])
        printSuccessMessage("Successfully changed current app icon! It may take a moment for macOS to identify it!")
    except Exception: printDebugMessage("Something went wrong trying to set icon fully!")
def _applyWindowsIcons(brand_fold, default_brand_fold=None):
    cf.submit_status.submit(ts("Changing App Shortcuts Icon.."), 60)
    ico_src = os.path.join(brand_fold, "AppIcon.ico")
    if not os.path.exists(ico_src) and default_brand_fold: ico_src = os.path.join(default_brand_fold, "AppIcon.ico")
    if not os.path.exists(ico_src): return
    try:
        pythoncom.CoInitialize()
        try:
            shell = win32client.Dispatch('WScript.Shell')
            bootstrap_path = os.path.join(cf.cur_path, "OrangeBlox.exe")
            icon_arg = ico_src if cf.main_config.get("EFlagUseRobloxAppIconAsShortcutIcon") else ""
            desktop = os.path.join(os.environ['USERPROFILE'], 'Desktop')
            start_menu = os.path.join(os.environ['APPDATA'], 'Microsoft', 'Windows', 'Start Menu', 'Programs')
            rbx_start = os.path.join(start_menu, 'Roblox')
            createWindowsShortcut(shell, bootstrap_path, os.path.join(start_menu, "OrangeBlox.lnk"))
            createWindowsShortcut(shell, bootstrap_path, os.path.join(desktop, "OrangeBlox.lnk"))
            if cf.run_studio:
                shortcuts = [
                    (os.path.join(desktop, "Roblox Studio.lnk"), "orangeblox://run-studio"),
                    (os.path.join(start_menu, 'Run Studio.lnk'), "orangeblox://run-studio"),
                    (os.path.join(rbx_start, 'Roblox Studio.lnk'), "orangeblox://run-studio")
                ]
            else:
                shortcuts = [
                    (os.path.join(desktop, "Roblox Player.lnk"), "orangeblox://continue"),
                    (os.path.join(start_menu, 'Play Roblox.lnk'), "orangeblox://continue"),
                    (os.path.join(rbx_start, 'Roblox Player.lnk'), "orangeblox://continue")
                ]
            for path, arg in shortcuts: createWindowsShortcut(shell, bootstrap_path, path, icon_path=icon_arg, arguments=arg)
            printSuccessMessage("Successfully changed current shortcut icons! It may take a moment for Windows to identify it!")
        finally: pythoncom.CoUninitialize()
    except Exception as e: printErrorMessage(f"Unable to create shortcuts: {e}")
def _registerMac():
    target_dir = rbx.macOS_studioDir if cf.run_studio else rbx.macOS_dir
    plist_path = os.path.join(target_dir, "Contents", "Info.plist")
    if not os.path.exists(plist_path):
        printErrorMessage("Something went wrong reading Info.plist: Bundle not found")
        return
    plist_data = cf.plist_class.readPListFile(plist_path)
    if not plist_data.get("CFBundleName"):
        printErrorMessage("Something went wrong reading Info.plist: Bundle name not found")
        return
    cf.submit_status.submit(ts(f"Editing {'Roblox Studio' if cf.run_studio else 'Roblox'} Info.plist.."), 15)
    plist_data["CFBundleIconFile"] = "AppIcon.icns"
    plist_data["CFBundleIconName"] = "AppIcon.icns"
    if cf.run_studio:
        plist_data["CFBundleURLTypes"] = []
        plist_data["CFBundleDocumentTypes"] = []
        plist_data["UTExportedTypeDeclarations"] = []
        plist_data["NSDisableAutomaticTermination"] = True
        plist_data["NSPersistentStoreRebuildDisallowed"] = True
        cf.submit_status.submit(ts("Successfully removed all URL Schemes for Roblox Studio.app!"), 20)
    else:
        if not plist_data.get("LSMultipleInstancesProhibited", True):
            plist_data["LSMultipleInstancesProhibited"] = True
            printDebugMessage("Successfully set plist key LSMultipleInstancesProhibited to True!")
        if plist_data.get("CFBundleURLTypes"):
            plist_data["CFBundleURLTypes"] = []
            plist_data["NSDisableAutomaticTermination"] = True
            plist_data["NSPersistentStoreRebuildDisallowed"] = True
            printDebugMessage("Successfully removed all URL Schemes for Roblox.app!")
    s = cf.plist_class.writePListFile(plist_path, plist_data)
    if s.get("success"):
        _runCMD(["/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister", "-f", os.path.join(_contentDir(), '../../')])
        printSuccessMessage("Successfully wrote to Info.plist!")
    else: printErrorMessage(f"Something went wrong saving Info.plist: {s.get('message')}")
    if not cf.run_studio and cf.main_config.get("EFlagDisableRobloxReopenAfterRestart"):
        cf.submit_status.submit(ts("Disabling Roblox Reopen.."), 20)
        _runCMD(["/usr/bin/defaults", "write", "com.roblox.RobloxPlayer", "NSQuitAlwaysKeepsWindows", "-bool", "false"])
    sig_dir = os.path.join(target_dir, "Contents", "_CodeSignature")
    if cf.main_config.get("EFlagRemoveCodeSigningMacOS"):
        cf.submit_status.submit(ts("Checking for Code Signatures.."), 30)
        if os.path.exists(sig_dir):
            shutil.rmtree(sig_dir, ignore_errors=True)
            printSuccessMessage(f"Removed Code-signing on {'Roblox Studio' if cf.run_studio else 'Roblox'}.app!")
        else: printSuccessMessage("Removing Code-signing is not needed because it doesn't exist!")
    cf.submit_status.submit(ts("Validating code-sign.."), 45)
    exe_path = os.path.join(target_dir, "Contents", "MacOS", "RobloxStudio" if cf.run_studio else "RobloxPlayer")
    needs_sign = cf.main_config.get("EFlagRemoveCodeSigningMacOS") or not checkMacOSCodesign(exe_path, silent=cf.main_config.get("EFlagEnableDebugMode", False))
    if needs_sign:
        cf.submit_status.submit(ts(f"Signing {'Roblox Studio' if cf.run_studio else 'Roblox'}.app.."), 50)
        _signMacApp(target_dir, sig_dir)
    else: printSuccessMessage("Code-signing is valid for use!")
def _signMacApp(target_dir, sig_dir, attempt=0):
    entitlements_path = os.path.join(cf.orangeblox_library, "RbxEntitlements.plist")
    cf.plist_class.writePListFile(entitlements_path, {
        "com.apple.security.cs.allow-jit": True,
        "com.apple.security.cs.disable-executable-page-protection": True,
        "com.apple.security.device.audio-input": True,
        "com.apple.security.device.camera": True,
        "com.apple.security.network.client": True
    })
    result = createMacOSCodesign(
        target_dir, 
        cf.main_config.get("EFlagRobloxCodesigningName", "-"), 
        entitlements=entitlements_path, 
        run_only=True, 
        is_roblox=True
    )
    if os.path.exists(entitlements_path): os.remove(entitlements_path)
    printDebugMessage(f"Code Signing Response: {result.returncode}")
    if result.returncode == 0: printSuccessMessage(f"Successfully signed app at {target_dir}!")
    else:
        printErrorMessage(f"Unable to sign app: {result.returncode}")
        if attempt == 0:
            printMainMessage("Attempting Resign! Please wait!")
            if os.path.exists(sig_dir): shutil.rmtree(sig_dir, ignore_errors=True)
            _signMacApp(target_dir, sig_dir, attempt=1)
def _registerWindows():
    bootstrap_folder_path = cf.cur_path
    bootstrap_path = os.path.join(bootstrap_folder_path, "OrangeBlox.exe")
    if not cf.main_config.get("EFlagDisableURLSchemeInstall"):
        cf.submit_status.submit(ts("Setting up URL Schemes.."), 20)
        def set_url_scheme(protocol, exe_path):
            try:
                key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, rf"Software\Classes\{protocol}")
                win32api.RegSetValue(key, "", win32con.REG_SZ, f"URL:{protocol}")
                win32api.RegSetValueEx(key, "URL Protocol", 0, win32con.REG_SZ, protocol)
                win32api.RegCloseKey(key)
                key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, rf"Software\Classes\{protocol}\shell\open\command")
                win32api.RegSetValueEx(key, "", 0, win32con.REG_SZ, f'"{exe_path}" "%1"')
                win32api.RegCloseKey(key)
                printDebugMessage(f'URL scheme "{protocol}" has been set for "{exe_path}"')
            except Exception as e: printErrorMessage(f"An error occurred: {e}")
        def set_file_type_reg(extension, exe_path, file_type):
            try:
                ext = extension if extension.startswith('.') else f'.{extension}'
                key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, rf"Software\Classes\{ext}")
                win32api.RegSetValue(key, "", win32con.REG_SZ, file_type)
                win32api.RegCloseKey(key)
                key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, rf"Software\Classes\{file_type}\shell\open\command")
                win32api.RegSetValue(key, "", win32con.REG_SZ, f'"{exe_path}" "%1"')
                win32api.RegCloseKey(key)
                key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, rf"Software\Classes\{file_type}\DefaultIcon")
                win32api.RegSetValue(key, "", win32con.REG_SZ, f"{exe_path},0")
                win32api.RegCloseKey(key)
                ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
                printDebugMessage(f'File Handling "{ext}" has been set for "{exe_path}"')
            except Exception as e: printErrorMessage(f"An error occurred: {e}")
        try:
            for scheme in ["efaz-bootstrap", "orangeblox", "roblox-player", "roblox"]: set_url_scheme(scheme, bootstrap_path)
            if cf.run_studio:
                set_url_scheme("roblox-studio", bootstrap_path)
                set_url_scheme("roblox-studio-auth", os.path.join(cf.content_folder_paths["Windows"], "RobloxStudioBeta.exe"))
            for ext in [".rbxl", ".rbxlx", ".rbx"]: set_file_type_reg(ext, bootstrap_path, "Roblox Place")
            set_file_type_reg(".obx", bootstrap_path, "OrangeBlox Backup")
        except Exception: printErrorMessage(f"Something went wrong setting up URL schemes: \n{trace()}")
    if not cf.main_config.get("EFlagDisableShortcutsInstall"):
        cf.submit_status.submit(ts("Setting up shortcuts.."), 50)
        try:
            pythoncom.CoInitialize()
            try:
                shell = win32client.Dispatch('WScript.Shell')
                start_menu = os.path.join(os.environ['APPDATA'], 'Microsoft', 'Windows', 'Start Menu', 'Programs')
                desktop = os.path.join(os.environ['USERPROFILE'], 'Desktop')
                createWindowsShortcut(shell, bootstrap_path, os.path.join(start_menu, "OrangeBlox.lnk"))
                createWindowsShortcut(shell, bootstrap_path, os.path.join(desktop, "OrangeBlox.lnk"))
            finally: pythoncom.CoUninitialize()
        except Exception: printErrorMessage(f"Something went wrong setting up shortcuts: \n{trace()}")
    cf.submit_status.submit(ts("Marking Program Installation into Windows.."), 75)
    try:
        app_key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, r"Software\OrangeBlox")
        win32api.RegSetValueEx(app_key, "InstallPath", 0, win32con.REG_SZ, bootstrap_folder_path)
        win32api.RegSetValueEx(app_key, "Installed", 0, win32con.REG_DWORD, 1)
        win32api.RegCloseKey(app_key)
        registry_key = win32api.RegCreateKey(win32con.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall\OrangeBlox")
        win32api.RegSetValueEx(registry_key, "UninstallString", 0, win32con.REG_SZ, f'"{sys.executable}" "{os.path.join(bootstrap_folder_path, "Install.py")}" -un')
        win32api.RegSetValueEx(registry_key, "ModifyPath", 0, win32con.REG_SZ, f'"{sys.executable}" "{os.path.join(bootstrap_folder_path, "Install.py")}" -dm')
        win32api.RegSetValueEx(registry_key, "DisplayName", 0, win32con.REG_SZ, obName0())
        win32api.RegSetValueEx(registry_key, "DisplayVersion", 0, win32con.REG_SZ, cf.current_version["version"])
        win32api.RegSetValueEx(registry_key, "DisplayIcon", 0, win32con.REG_SZ, os.path.join(bootstrap_folder_path, "Images", "AppIcon.ico"))
        win32api.RegSetValueEx(registry_key, "HelpLink", 0, win32con.REG_SZ, "https://github.com/efazdev/orangeblox")
        win32api.RegSetValueEx(registry_key, "URLUpdateInfo", 0, win32con.REG_SZ, "https://github.com/efazdev/orangeblox")
        win32api.RegSetValueEx(registry_key, "URLInfoAbout", 0, win32con.REG_SZ, "https://github.com/efazdev/orangeblox")
        win32api.RegSetValueEx(registry_key, "InstallLocation", 0, win32con.REG_SZ, bootstrap_folder_path)
        win32api.RegSetValueEx(registry_key, "Publisher", 0, win32con.REG_SZ, "EfazDev")
        win32api.RegSetValueEx(registry_key, "EstimatedSize", 0, win32con.REG_DWORD, min(getFolderSize(bootstrap_folder_path, formatWithAbbreviation=False) // 1024, 2147483647))
        win32api.RegCloseKey(registry_key)
    except Exception: printErrorMessage(f"Something went wrong setting up registry: \n{trace()}")

# Functions
def prepareRobloxClient():
    printSystemMessage(ts(f"--- Preparing Roblox{' Studio' if cf.run_studio else ''} ---"))
    if cf.main_os == "Windows":
        cf.content_folder_paths["Windows"] = cf.rbxm.getRobloxInstallFolder(studio=cf.run_studio)
        cf.font_folder_paths["Windows"] = os.path.join(cf.content_folder_paths['Windows'], "content", "fonts")
    elif cf.main_os == "Darwin":
        base_dir = rbx.macOS_studioDir if cf.run_studio else rbx.macOS_dir
        cf.content_folder_paths["Darwin"] = os.path.join(base_dir, "Contents", "Resources")
        cf.font_folder_paths["Darwin"] = os.path.join(cf.content_folder_paths['Darwin'], "content", "fonts")
    if not os.path.exists(cf.font_folder_paths.get(cf.main_os, "")):
        printErrorMessage(f"Please restart OrangeBlox in order to reinstall {'Roblox Studio' if cf.run_studio else 'Roblox'}!")
        input("> ")
        sys.exit(0)
        return
    if cf.connect_instead: 
        printMainMessage("Skipping Preparation because you're connecting instead of launching a new window!")
        return
    try:
        printDebugMessage(f"Roblox Resources Location: {_contentDir()}")
        applyRemoveBuilder() # Remove Builder Font
        applyAvatarEditorBG() # Avatar Background
        applyCursors() # Cursors
        applyPlayerSounds() # Player Sounds
        applyAppIcons() # App Icons
        applyInstallerApps() # Installer Apps
        applyStudioDocumentation() # Studio Documentations and Fonts
        applyCustomMods() # Custom Mods
        applyFastFlags() # FFlags
        applyOSRegistration() # Registration
    except Exception:
        printErrorMessage(f"There was a problem applying mods to the Roblox Client!")
        printDebugMessage(f"Error Message: \n{trace()}")
def applyRemoveBuilder():
    cf.submit_status.start()
    font_dir = cf.font_folder_paths.get(cf.main_os, "")
    lock_file = os.path.join(font_dir, "BuilderSansLock")
    font_list = ["BuilderSans-ExtraBold.otf", "BuilderSans-Bold.otf", "BuilderSans-Medium.otf", "BuilderSans-Regular.otf", "BuilderExtended-Bold.otf", "BuilderExtended-SemiBold.otf", "BuilderExtended-Regular.otf", "Montserrat-Black.ttf", "Montserrat-Bold.ttf", "Montserrat-Medium.ttf", "Montserrat-Regular.ttf", "BuilderMono-Regular.otf", "BuilderMono-Light.otf", "BuilderMono-Bold.otf", "Arimo-Regular.ttf", "Arimo-Bold.ttf"]
    is_remove_enabled = cf.main_config.get("EFlagRemoveBuilderFont")
    is_locked = os.path.exists(lock_file)
    if is_remove_enabled:
        cf.submit_status.submit(ts("Changing Font Files.."), 10)
        if not is_locked:
            for i, font_file in enumerate(font_list):
                cf.submit_status.submit(ts(f"Locking font: {font_file}"), 10 + int((i / len(font_list)) * 70))
                src_font = os.path.join(font_dir, font_file)
                if os.path.exists(src_font):
                    name, ext = os.path.splitext(font_file)
                    shutil.move(src_font, os.path.join(font_dir, f"{name}-Locked{ext}"))
            with open(lock_file, "w", encoding="utf-8") as f: f.write("EnabledGothamFontMode")
        cf.submit_status.submit(ts("Successfully prepared change for Builder Sans/Monsterrat files to GothamSSm!"), 100)
    else:
        if is_locked:
            for i, font_file in enumerate(font_list):
                cf.submit_status.submit(ts(f"Reverting font: {font_file}"), 10 + int((i / len(font_list)) * 70))
                name, ext = os.path.splitext(font_file)
                locked_font = os.path.join(font_dir, f"{name}-Locked{ext}")
                if os.path.exists(locked_font): shutil.move(locked_font, os.path.join(font_dir, font_file))
            if os.path.exists(lock_file): os.remove(lock_file)
            cf.submit_status.submit(ts("Successfully reverted fonts!"), 100)
        else: cf.submit_status.submit(ts("Builder Sans is already being used!"), 100)
    cf.submit_status.end()
def applyAvatarEditorBG():
    cf.submit_status.start()
    is_custom = cf.main_config.get("EFlagEnableChangeAvatarEditorBackground")
    avatar_map_name = f"{cf.main_config.get('EFlagAvatarEditorBackground')}.rbxl" if is_custom else "Original.rbxl"
    cf.submit_status.submit(ts(f"Changing Current Avatar Editor to {'Set' if is_custom else 'Original'} Avatar Background.."), 0)
    cf.submit_status.submit(ts("Applying map files..."), 60)
    src_map = os.path.join(cf.mods_folder, "AvatarEditorMaps", avatar_map_name)
    copyFile(src_map, os.path.join(_contentDir(), "ExtraContent", "places", "Mobile.rbxl"))
    copyFile(src_map, os.path.join(_contentDir(), "content", "places", "AvatarEditor.rbxl"))
    cf.submit_status.submit(ts("Successfully changed avatar editor!"), 100)
    cf.submit_status.end()
def applyCursors():
    cf.submit_status.start()
    is_custom = cf.main_config.get("EFlagEnableChangeCursor")
    cursor_type = cf.main_config.get('EFlagSelectedCursor') if is_custom else "Original"
    cf.submit_status.submit(ts(f"Changing Current Cursor to {'Set' if is_custom else 'Original'} Cursor.."), 10)
    cf.submit_status.submit(ts("Copying cursor assets..."), 50)
    src_folder = os.path.join(cf.mods_folder, "Cursors", cursor_type)
    tgt_folder = os.path.join(_contentDir(), "content", "textures", "Cursors", "KeyboardMouse")
    for cur in ["ArrowCursor.png", "ArrowFarCursor.png", "IBeamCursor.png"]: copyFile(os.path.join(src_folder, cur), os.path.join(tgt_folder, cur))
    cf.submit_status.submit(ts("Successfully changed cursors!"), 100)
    cf.submit_status.end()
def applyPlayerSounds():
    cf.submit_status.start()
    is_custom = cf.main_config.get("EFlagEnableChangePlayerSound")
    sound_type = cf.main_config.get('EFlagSelectedPlayerSounds') if is_custom else "Current"
    cf.submit_status.submit(ts(f"Changing Current Player Sounds to {'Set' if is_custom else 'Original'} Sound Files.."), 5)
    src_folder = os.path.join(cf.mods_folder, "PlayerSounds", sound_type)
    default_folder = os.path.join(cf.mods_folder, "PlayerSounds", "Current")
    tgt_folder = os.path.join(_contentDir(), "content", "sounds")
    sound_files = ["ouch.ogg", "action_falling.ogg", "action_footsteps_plastic.mp3", "action_get_up.mp3", "action_jump_land.mp3", "action_jump.mp3", "action_swim.mp3", "impact_explosion_03.mp3", "impact_water.mp3", "volume_slider.ogg"] 
    for i, filename in enumerate(sound_files):
        cf.submit_status.submit(ts(f"Copying {filename}.."), 10 + int((i / len(sound_files)) * 80))
        src_file = os.path.join(src_folder, filename)
        if not os.path.exists(src_file): src_file = os.path.join(default_folder, filename)
        copyFile(src_file, os.path.join(tgt_folder, filename))
    cf.submit_status.submit(ts("Successfully changed player sounds!"), 100)
    cf.submit_status.end()
def applyAppIcons():
    cf.submit_status.start()
    cf.submit_status.submit(ts("Changing Brand Images.."), 10)
    is_custom_icon = cf.main_config.get("EFlagEnableChangeBrandIcons2" if cf.run_studio else "EFlagEnableChangeBrandIcons")
    folder_prefix = "RobloxStudioBrand" if cf.run_studio else "RobloxBrand"
    logo_key = "EFlagSelectedBrandLogo2" if cf.run_studio else "EFlagSelectedBrandLogo"
    brand_fold = os.path.join(cf.mods_folder, folder_prefix, cf.main_config.get(logo_key) if is_custom_icon else "Original")
    default_brand_fold = os.path.join(cf.mods_folder, folder_prefix, "Original")
    if not cf.run_studio:
        cf.submit_status.submit(ts("Copying brand assets.."), 30)
        asset_map = {
            "content/textures/ui/TopBar/coloredlogo.png": "MenuIcon.png",
            "content/textures/ui/TopBar/coloredlogo@2x.png": "MenuIcon@2x.png",
            "content/textures/ui/TopBar/coloredlogo@3x.png": "MenuIcon@3x.png",
            "content/textures/ui/ScreenshotHud/RobloxLogo.png": "RobloxLogo.png",
            "content/textures/ui/ScreenshotHud/RobloxLogo@2x.png": "RobloxLogo@2x.png",
            "content/textures/ui/ScreenshotHud/RobloxLogo@3x.png": "RobloxLogo@3x.png",
            "ExtraContent/textures/ui/LuaApp/graphic/Auth/logo_white_1x.png": "RobloxLogoBanner.png",
            "ExtraContent/textures/ui/LuaApp/graphic/Auth/logo_white_luobu.png": "RobloxLogoBannerLuobu.png",
            "content/textures/ui/RobloxNameIcon.png": "RobloxNameIcon.png",
            "content/textures/ui/icon_admin-16.png": "AdminIcon.png",
            "content/textures/loading/robloxTilt.png": "RobloxTilt.png",
            "content/textures/loading/robloxTiltRed.png": "RobloxTilt.png"
        }
        for target, src_name in asset_map.items():
            src_path = os.path.join(brand_fold, src_name)
            if not os.path.exists(src_path): src_path = os.path.join(default_brand_fold, src_name)
            _copyFile(src_path, os.path.join(_contentDir(), target))
    if cf.main_os == "Darwin": _applyMacIcons(brand_fold, default_brand_fold)
    elif cf.main_os == "Windows": _applyWindowsIcons(brand_fold, default_brand_fold)
    cf.submit_status.submit(ts("Successfully changed brand images!"), 100)
    cf.submit_status.end()
def applyInstallerApps():
    cf.submit_status.start()
    cf.submit_status.submit(ts("Installing Updater Apps.."), 10)
    try:
        if cf.main_os == "Windows":
            cf.submit_status.submit(ts("Deploying Installers.."), 40)
            target_folder = _contentDir()
            cf.pip_class.copyTreeWithMetadata(os.path.join(cf.cur_path, "_internal"), os.path.join(target_folder, "_internal"), dirs_exist_ok=True, ignore_if_not_exist=True)
            for item in os.listdir(cf.cur_path):
                if item.endswith((".dll", ".pyd")): shutil.copy2(os.path.join(cf.cur_path, item), os.path.join(target_folder, item))
            target_exe = "RobloxStudioInstaller.exe" if cf.run_studio else "RobloxPlayerInstaller.exe"
            shutil.copy(os.path.join(cf.cur_path, "OrangeBlox.exe"), os.path.join(target_folder, target_exe))
            restart_file = "RobloxStudioBetaPlayRobloxRestart.txt" if cf.run_studio else "RobloxPlayerBetaPlayRobloxRestart.txt"
            with open(os.path.join(target_folder, restart_file), "w", encoding="utf-8") as f: f.write(cf.cur_path)
        elif cf.main_os == "Darwin":
            backspacing = os.path.join(cf.macos_app_path, "../")
            if not cf.run_studio and os.path.exists(os.path.join(backspacing, "Play Roblox.app")):
                cf.submit_status.submit(ts("Deploying Player Installer.."), 30)
                app_tgt = os.path.join(rbx.macOS_dir, "Contents", "MacOS", "RobloxPlayerInstaller.app")
                cf.pip_class.copyTreeWithMetadata(os.path.join(backspacing, "Play Roblox.app"), app_tgt, dirs_exist_ok=True)
                shutil.copy(os.path.join(backspacing, "Play Roblox.app", "Contents", "MacOS", "OrangePlayRoblox"), os.path.join(app_tgt, "Contents", "MacOS", "RobloxPlayerInstaller"))
                with open(os.path.join(app_tgt, "Contents", "Resources", "RobloxPlayerLauncher"), "w", encoding="utf-8") as f: f.write(cf.cur_path)
                with open(os.path.join(app_tgt, "Contents", "Resources", "LocatedAppDirectory"), "w", encoding="utf-8") as f: f.write(os.path.join(cf.macos_app_path, "Contents"))
                createMacOSCodesign(app_tgt, cf.main_config.get("EFlagRobloxCodesigningName", "-"))
            if cf.run_studio and os.path.exists(rbx.macOS_studioDir) and os.path.exists(os.path.join(backspacing, "Run Studio.app")):
                cf.submit_status.submit(ts("Deploying Studio Installer.."), 60)
                app_tgt = os.path.join(rbx.macOS_studioDir, "Contents", "MacOS", "RobloxStudioInstaller.app")
                cf.pip_class.copyTreeWithMetadata(os.path.join(backspacing, "Run Studio.app"), app_tgt, dirs_exist_ok=True)
                shutil.copy(os.path.join(backspacing, "Run Studio.app", "Contents", "MacOS", "OrangeRunStudio"), os.path.join(app_tgt, "Contents", "MacOS", "RobloxStudioInstaller"))
                with open(os.path.join(app_tgt, "Contents", "Resources", "RobloxStudioLauncher"), "w", encoding="utf-8") as f: f.write(cf.cur_path)
                with open(os.path.join(app_tgt, "Contents", "Resources", "LocatedAppDirectory"), "w", encoding="utf-8") as f: f.write(os.path.join(cf.macos_app_path, "Contents"))
                createMacOSCodesign(app_tgt, cf.main_config.get("EFlagRobloxCodesigningName", "-"))
        cf.submit_status.submit(ts("Successfully installed updater apps!"), 100)
    except Exception: printErrorMessage(f"Unable to update installer apps! Recorded Error: \n{trace()}")
    cf.submit_status.end()
def applyStudioDocumentation():
    cf.submit_status.start()
    try:
        if cf.run_studio:
            api_doc = os.path.join(_contentDir(), "content", "api_docs")
            loc_flag = cf.main_config.get("EFlagLimitAPIDocsLocalization")
            if loc_flag and os.path.exists(api_doc):
                loc_file = f'{loc_flag}.json'
                cf.submit_status.submit(ts(f"Clearing API Docs Localization to {loc_file}"), 30)
                for f in os.listdir(api_doc):
                    if f != loc_file and os.path.isfile(os.path.join(api_doc, f)): os.remove(os.path.join(api_doc, f))   
            studio_fonts = os.path.join(_contentDir(), "StudioFonts")
            if cf.main_config.get("EFlagOverwriteUnneededStudioFonts") and os.path.exists(studio_fonts):
                cf.submit_status.submit(ts("Overwriting Studio Fonts to None.."), 70)
                for f in os.listdir(studio_fonts):
                    if f.startswith("NotoSans") and os.path.isfile(os.path.join(studio_fonts, f)): open(os.path.join(studio_fonts, f), "w").close() 
        cf.submit_status.submit(ts("Finished handling documentation and fonts."), 100)
    except Exception: printErrorMessage(f"Unable to overwrite API Documentation and Studio Fonts. Recorded Error: \n{trace()}")
    cf.submit_status.end()
def applyCustomMods():
    cf.submit_status.start()
    if not cf.main_config.get("EFlagEnableMods"):
        cf.submit_status.end()
        return
    cf.submit_status.submit(ts("Applying Mods.."), 10)
    enabled_mods = cf.main_config.get("EFlagEnabledMods") or {}
    if cf.main_config.get("EFlagRemoveBuilderFont"): enabled_mods["OldFont"] = True
    mod_order = generateModOrder()
    mod_order_map = {m: i for i, m in enumerate(mod_order)}
    fallback_id = len(mod_order)
    sorted_mods = sorted(enabled_mods.items(), key=lambda x: mod_order_map.get(x[0], fallback_id))
    for step, (mod_name, is_enabled) in enumerate(sorted_mods):
        if not is_enabled: continue
        pct = 20 + int((step / max(1, len(sorted_mods))) * 75)
        cf.submit_status.submit(ts(f"Applying Custom Mod: {mod_name}.."), pct)
        try:
            mod_path = os.path.join(cf.mods_folder, "Mods", mod_name)
            if not (os.path.exists(mod_path) and os.path.isdir(mod_path)): continue
            is_studio_mod = os.path.exists(os.path.join(mod_path, "StudioMod"))
            ignore_files = ["ModScript.py", "Manifest.json", "Translations", f"Configuration_{cf.user_folder_name}", "__pycache__"]
            manifest_path = os.path.join(mod_path, "Manifest.json")
            manifest = {}
            if os.path.exists(manifest_path):
                manifest = readJSONFile(manifest_path) or {}
                ignore_files.extend(manifest.get("ignore_transfer_of_files", []))
                if manifest.get("is_studio_mod") or (cf.run_studio and manifest.get("player_studio_support")): is_studio_mod = True
            if is_studio_mod == cf.run_studio:
                def ignore_func(dir, files): return set(ignore_files) & set(files)
                cf.pip_class.copyTreeWithMetadata(mod_path, _contentDir(), dirs_exist_ok=True, ignore=ignore_func)
                for dst_rel, src_rel in (manifest.get("file_aliases") or {}).items():
                    src_abs = os.path.join(mod_path, *src_rel.split("/"))
                    if not os.path.exists(src_abs):
                        src_abs = os.path.join(_contentDir(), *src_rel.split("/"))
                    dst_abs = os.path.join(_contentDir(), *dst_rel.split("/"))
                    if os.path.exists(src_abs): copyFile(src_abs, dst_abs)
                target_script = os.path.join(_contentDir(), "ModScript.py")
                if os.path.exists(target_script): py_compile.compile(target_script, cfile=f"{target_script}c")
                cf.submit_status.submit(ts(f'Successfully applied "{mod_name}" mod!'), pct)
        except Exception: printErrorMessage(f"Unable to apply mod files of {mod_name}. Recorded Error: \n{trace()}")
    cf.submit_status.submit(ts("Successfully applied all enabled mods!"), 100)
    cf.submit_status.end()
def applyFastFlags():
    printMainMessage("Installing Fast Flags..")
    try:
        filtered_flags = {}
        if cf.run_studio and cf.main_config.get("EFlagRobloxStudioFlags"): filtered_flags = {k: v for k, v in cf.main_config.get("EFlagRobloxStudioFlags").items() if k and not k.startswith("EFlag")}
        elif not cf.run_studio and cf.main_config.get("EFlagRobloxPlayerFlags"):
            current_channel = fetchRbxChannel(studio=False)
            allowlist_res = cf.rbxm.getFastFlagsAllowlist(debug=cf.main_config.get("EFlagEnableDebugMode") == True, bucket=current_channel)
            fflag_allowlist = allowlist_res.get("allowlist", [])
            if not fflag_allowlist: 
                printErrorMessage("Unable to get Fast Flags Allowlist! Please check your internet connection and try again!")
                return
            filtered_flags = {k: v for k, v in cf.main_config.get("EFlagRobloxPlayerFlags").items() if k and not k.startswith("EFlag") and k in fflag_allowlist}
        cf.submit_status.start()
        cf.rbxm.installFastFlags(filtered_flags, debug=cf.main_config.get("EFlagEnableDebugMode") == True, endRobloxInstances=False, studio=cf.run_studio, merge=False)
        cf.submit_status.end()
        printSuccessMessage("Successfully installed FFlags to the Roblox files!")
    except Exception: printErrorMessage(f"Unable to install Fast Flags to the client! Recorded Error: \n{trace()}")

def applyOSRegistration():
    cf.submit_status.start()
    try:
        if cf.main_os == "Darwin": _registerMac()
        elif cf.main_os == "Windows" and os.path.exists(os.path.join(cf.cur_path, "OrangeBlox.exe")): _registerWindows()
    except Exception: printErrorMessage(f"Something went wrong during OS registration: \n{trace()}")
    cf.submit_status.submit(ts("OS registration complete."), 100)
    cf.submit_status.end()
def prepareRobloxClientWithErrorCatcher():
    try: prepareRobloxClient()
    except Exception:  printErrorMessage(f"There was an error preparing Roblox: \n{trace()}")