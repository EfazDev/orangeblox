"""
OrangeBlox Nuitka Rebuild Module

Contains metadata and commands for rebuilding OrangeBlox!
"""

# Modules
import os
import shutil
import subprocess
import zipfile
import tempfile

# Commands
PRINT = 0
RUN = 1
LOOP = 2
FUNCTION = 3
CD = 4
RESET_CD = 5
SET_VAR = 6
MAKE_DIR = 7
RM_DIR = 8
MOVE = 9
RM = 10

# Run Types
REGULAR = 1
PYTHON = 2
PYINSTALLER = 3
NUITKA = 4
CLANGPLUSPLUS = 5

args = []
variables = {}
cur_path = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../", "../", "../"))
cwd = cur_path
prefix_print = "Rebuild OrangeBlox @ "
current_version = {"version": "2.6.0n"}
win_tmp_dir = os.path.join(tempfile.gettempdir(), "obx_nuitka_output_win")
mac_tmp_dir_arm = os.path.join(tempfile.gettempdir(), "obx_nuitka_output_marm")
mac_tmp_dir_intel = os.path.join(tempfile.gettempdir(), "obx_nuitka_output_mintel")
mac_st_dir = os.path.join(tempfile.gettempdir(), "obx_nuitka_output_mst")

split_vers = current_version["version"].split(".")
letter_version = None
if not split_vers[2].isdigit():
    letter_version = split_vers[2][-1]
    split_vers[2] = "".join(filter(str.isdigit, split_vers[2])) or "0"
    formatted_version = f"{split_vers[0]}.{split_vers[1]}.{split_vers[2]}.{ord(letter_version)}"
else:
    formatted_version = f"{split_vers[0]}.{split_vers[1]}.{split_vers[2]}.0"
os.environ["MACOSX_DEPLOYMENT_TARGET"] = "11.0"

def init(*argv):
    global args
    args = argv
def getArg(num, default=None):
    if len(args) > num: return args[num]
    return default
def generate_script_hash():
    return [
        [PRINT, "Generating Script Hashes.."],
        [RUN, PYTHON, ["./Apps/Building/UpdateVersion.py"]]
    ]
def macos_combine_zips(ar, other):
    zp = os.path.join(cur_path, "Apps", "OrangeBloxMac.zip")
    st = mac_st_dir
    if os.path.exists(zp):
        try:
            with zipfile.ZipFile(zp, "r") as zf: has_other = any(x.startswith(other + "/") for x in zf.namelist())
            if has_other: subprocess.run(["/usr/bin/unzip", "-q", "-o", zp, f"{other}/*", "-d", st])
        except Exception: pass
    tmp_zp = zp + ".tmp.zip"
    if os.path.exists(tmp_zp): os.remove(tmp_zp)
    items = [d for d in ("arm64", "intel") if os.path.exists(os.path.join(st, d))]
    subprocess.run(["/usr/bin/zip", "-r", "-y", "-q", tmp_zp, *items], cwd=st)
    if os.path.exists(tmp_zp):
        if os.path.exists(zp): os.remove(zp)
        os.rename(tmp_zp, zp)
    shutil.rmtree(st, ignore_errors=True)
    return []
def macos_compress(ar: str):
    other = "intel" if ar == "arm64" else "arm64"
    return [
        [PRINT, "Compressing Package.."],
        [FUNCTION, lambda: macos_combine_zips(ar, other)],
        [RM_DIR, mac_st_dir]
    ]
def macos_clean_up():
    return [
        [PRINT, "Partial Cleaning.."],
        [RM_DIR, "./build/"],
        [PRINT, "Cleaning Up.."],
        [RUN, REGULAR, ["/bin/rm", "-rf", "./Apps/Building/OrangeBlox.app/", "./Apps/Building/OrangeBlox/", "./Apps/OrangeBloxMac/", "./__pycache__/", "./Apps/Building/OrangeBlox.dist/"]],
    ]
def macos_codesign(): 
    return 4, [
        [RUN, REGULAR, ["/bin/rm", "-rf", "./Apps/Building/OrangeBlox.app/Contents/_CodeSignature/"]],
        [RUN, REGULAR, ["/usr/bin/xattr", "-dr", "com.apple.metadata:_kMDItemUserTags", "./Apps/Building/OrangeBlox.app"]],
        [RUN, REGULAR, ["/usr/bin/xattr", "-dr", "com.apple.FinderInfo", "./Apps/Building/OrangeBlox.app"]],
        [RUN, REGULAR, ["/usr/bin/xattr", "-cr", "./Apps/Building/OrangeBlox.app"]],
        [RUN, REGULAR, ["/usr/bin/codesign", "-s", getArg(0, os.environ.get("OBX_CODESIGN_IDENTITY", "-")), "--force", "--all-architectures", "--timestamp", "--deep", "./Apps/Building/OrangeBlox.app", "--entitlements", "./Apps/Storage/Entitlements.plist"]]
    ]
def windows_rebuild():
    s = []
    if shutil.which("signtool") and os.environ.get("OBX_SKIP_SIGN") != "1":
        signtool = shutil.which("signtool")
        s = [
            [PRINT, "Signing Nuitka Package.."],
            [RUN, REGULAR, [signtool, "sign", "/a", "/fd", "SHA256", "/tr", "http://timestamp.digicert.com", "/td", "SHA256", os.path.join(variables["building_dir"], "OrangeBloxWindows", variables["arch"], "OrangeBlox.exe")]],
        ]
    powershell = shutil.which("powershell")
    return [
        [FUNCTION, generate_script_hash],
        [PRINT, "Building Nuitka Package.."],
        [RUN, NUITKA, [
            "--standalone",
            "--windows-console-mode=force",
            "--assume-yes-for-downloads",
            "--remove-output",
            "--enable-plugin=pylint-warnings",
            "--nofollow-import-to=unittest,test,distutils,setuptools,tkinter,requests,numpy",
            "--include-data-files=PyKits.py=PyKits.py",
            "--include-data-files=Version.json=Version.json",
            "--msvc=latest",
            "--company-name=EfazDev",
            "--product-name=OrangeBlox",
            f"--file-version={formatted_version}",
            f"--product-version={formatted_version}",
            "--file-description=OrangeBlox",
            "--copyright=Copyright (c) EfazDev",
            f"--output-dir={win_tmp_dir}",
            "--windows-icon-from-ico=./Images/AppIcon.ico",
            "--output-filename=OrangeBlox",
            "./Apps/Building/OrangeBlox.py"
        ]],
        [MAKE_DIR, os.path.join(variables["building_dir"], "OrangeBloxWindows")],
        [RM_DIR, os.path.join(variables["building_dir"], "OrangeBloxWindows", variables["arch"])],
        [MOVE, os.path.join(win_tmp_dir, "OrangeBlox.dist"), os.path.join(variables["building_dir"], "OrangeBloxWindows", variables["arch"])],
        [MOVE, os.path.join(win_tmp_dir, "OrangeBlox.exe"), os.path.join(variables["building_dir"], "OrangeBloxWindows", variables["arch"], "OrangeBlox.exe")]
    ] + s + [
        [PRINT, "Compressing Package.."],
        [RUN, REGULAR, [powershell, "Compress-Archive", "-Path", os.path.join(variables["building_dir"], "OrangeBloxWindows", "*"), "-Update", "-DestinationPath", os.path.join(cur_path, "Apps", "OrangeBloxWindows.zip")]],
        [PRINT, "Cleaning up.."],
        [RM_DIR, os.path.join(variables["building_dir"], "OrangeBloxWindows")],
        [RM_DIR, os.path.join(cur_path, "__pycache__")],
        [RM_DIR, os.path.join(variables["building_dir"], "OrangeBlox.build")],
        [RM_DIR, os.path.join(variables["building_dir"], "OrangeBlox.dist")],
        [RM_DIR, os.path.join(variables["building_dir"], "OrangeBlox.onefile-build")],
        [RM_DIR, os.path.join(variables["building_dir"], "OrangeBlox")],
        [RM_DIR, os.path.join(cur_path, "build")],
        [RM_DIR, os.path.join(cur_path, "Apps", "Scripts", "Nuitka", "__pycache__")],
        [RM_DIR, win_tmp_dir],
        [RM_DIR, os.path.join(win_tmp_dir, "OrangeBlox.dist")],
        [RM_DIR, os.path.join(win_tmp_dir, "OrangeBlox.build")],
        [RM_DIR, os.path.join(win_tmp_dir, "OrangeBlox.onefile-build")]
    ]
macos = {
    "intel": [
        [FUNCTION, generate_script_hash],
        [PRINT, "Building Nuitka Package.."],
        [RUN, NUITKA, [
            "--standalone", 
            "--macos-create-app-bundle", 
            "--disable-ccache",
            "--include-data-files=PyKits.py=PyKits.py", 
            "--include-data-files=Version.json=Version.json", 
            "--macos-target-arch=x86_64",
            "--macos-app-macos-min-version=11.0",
            f"--output-dir={mac_tmp_dir_intel}", 
            "--include-package-data=objc,AppKit,Cocoa,Quartz,truststore", 
            "--nofollow-import-to=cryptography,OpenSSL,urllib3,requests,plyer", 
            "--macos-app-icon=./Images/AppIcon.icns", 
            "--disable-plugin=tk-inter", 
            "--clang",
            "--remove-output", 
            "--output-filename=OrangeBlox", 
            "./Apps/Building/OrangeBlox.py"
        ]],
        [RUN, REGULAR, ["/bin/cp", "./Apps/Building/Nuitka/Info.plist", mac_tmp_dir_intel + "/OrangeBlox.app/Contents/Info.plist"]],
        [RUN, REGULAR, ["/usr/bin/strip", "-S",  mac_tmp_dir_intel + "/OrangeBlox.app/Contents/MacOS/OrangeBlox"]],
        [RUN, REGULAR, ["/usr/bin/strip", "-S", mac_tmp_dir_intel + "/OrangeBlox.app/Contents/MacOS/Python"]],
        [RUN, REGULAR, ["/bin/cp", "-r", mac_tmp_dir_intel + "/OrangeBlox.app", "./Apps/Building/OrangeBlox.app"]],
        [RUN, REGULAR, 'find "./Apps/Building/OrangeBlox.app" -type f \\( -name "*.so" -o -name "*.dylib" \\) -exec strip -S {} + 2>/dev/null'],
        [PRINT, "Signing Package.."],
        [LOOP, macos_codesign],
        [RM_DIR, os.path.join(mac_st_dir, "intel")],
        [MAKE_DIR, os.path.join(mac_st_dir, "intel")],
        [RUN, REGULAR, ["/bin/cp", "-r", "./Apps/Building/OrangeBlox.app", os.path.join(mac_st_dir, "intel", "OrangeBlox.app")]],
        [RUN, REGULAR, ["/bin/cp", "-r", "./Apps/Storage/OrangePlayRoblox.app", os.path.join(mac_st_dir, "intel", "OrangePlayRoblox.app")]],
        [RUN, REGULAR, ["/bin/cp", "-r", "./Apps/Storage/OrangeRunStudio.app", os.path.join(mac_st_dir, "intel", "OrangeRunStudio.app")]],
        [PRINT, "Compressing Package.."],
        [FUNCTION, lambda: macos_combine_zips("intel", "arm64")],
        [FUNCTION, macos_clean_up],
        [RM_DIR, "./Apps/Building/Nuitka/__pycache__"],
        [PRINT, "Successfully rebuilt OrangeBlox for Intel macOS!"],
        [PRINT, "Check the Apps folder for the generated ZIP file! File: ./Apps/OrangeBloxMac.zip"]
    ],
    "arm": [
        [FUNCTION, generate_script_hash],
        [PRINT, "Building Nuitka Package.."],
        [RUN, NUITKA, [
            "--standalone", 
            "--macos-create-app-bundle", 
            "--disable-ccache",
            "--include-data-files=PyKits.py=PyKits.py", 
            "--include-data-files=Version.json=Version.json", 
            "--macos-target-arch=arm64",
            "--macos-app-macos-min-version=11.0",
            f"--output-dir={mac_tmp_dir_arm}", 
            "--include-package-data=objc,Cocoa,AppKit,Quartz,truststore", 
            "--nofollow-import-to=cryptography,OpenSSL,urllib3,requests,plyer", 
            "--macos-app-icon=./Images/AppIcon.icns", 
            "--disable-plugin=tk-inter", 
            "--clang",
            "--remove-output", 
            "--output-filename=OrangeBlox", 
            "./Apps/Building/OrangeBlox.py"
        ]],
        [RUN, REGULAR, ["/bin/cp", "./Apps/Building/Nuitka/Info.plist", mac_tmp_dir_arm + "/OrangeBlox.app/Contents/Info.plist"]],
        [RUN, REGULAR, ["/usr/bin/strip", "-S", mac_tmp_dir_arm + "/OrangeBlox.app/Contents/MacOS/OrangeBlox"]],
        [RUN, REGULAR, ["/usr/bin/strip", "-S", mac_tmp_dir_arm + "/OrangeBlox.app/Contents/MacOS/Python"]],
        [RUN, REGULAR, ["/bin/cp", "-r", mac_tmp_dir_arm + "/OrangeBlox.app", "./Apps/Building/OrangeBlox.app"]],
        [RUN, REGULAR, 'find "./Apps/Building/OrangeBlox.app" -type f \\( -name "*.so" -o -name "*.dylib" \\) -exec strip -S {} + 2>/dev/null'],
        [PRINT, "Signing Package.."],
        [LOOP, macos_codesign],
        [RM_DIR, os.path.join(mac_st_dir, "arm64")],
        [MAKE_DIR, os.path.join(mac_st_dir, "arm64")],
        [RUN, REGULAR, ["/bin/cp", "-r", "./Apps/Building/OrangeBlox.app", os.path.join(mac_st_dir, "arm64", "OrangeBlox.app")]],
        [RUN, REGULAR, ["/bin/cp", "-r", "./Apps/Storage/OrangePlayRoblox.app", os.path.join(mac_st_dir, "arm64", "OrangePlayRoblox.app")]],
        [RUN, REGULAR, ["/bin/cp", "-r", "./Apps/Storage/OrangeRunStudio.app", os.path.join(mac_st_dir, "arm64", "OrangeRunStudio.app")]],
        [PRINT, "Compressing Package.."],
        [FUNCTION, lambda: macos_combine_zips("arm64", "intel")],
        [FUNCTION, macos_clean_up],
        [RM_DIR, "./Apps/Building/Nuitka/__pycache__"],
        [PRINT, "Successfully rebuilt OrangeBlox for arm64 macOS!"],
        [PRINT, "Check the Apps folder for the generated ZIP file! File: ./Apps/OrangeBloxMac.zip"]
    ]
}
windows = {
    "x64": [
        [SET_VAR, "arch", "x64"],
        [SET_VAR, "building_dir", os.path.join(cur_path, "Apps", "Building")],
        [FUNCTION, windows_rebuild],
        [PRINT, "Successfully rebuilt OrangeBlox for x64!"],
        [PRINT, "Check the Apps folder for the generated ZIP file! File: ./Apps/OrangeBloxWindows.zip"]
    ],
    "x86": [
        [SET_VAR, "arch", "x86"],
        [SET_VAR, "building_dir", os.path.join(cur_path, "Apps", "Building")],
        [FUNCTION, windows_rebuild],
        [PRINT, "Successfully rebuilt OrangeBlox for x86!"],
        [PRINT, "Check the Apps folder for the generated ZIP file! File: ./Apps/OrangeBloxWindows.zip"]
    ],
    "arm": [
        [SET_VAR, "arch", "arm64"],
        [SET_VAR, "building_dir", os.path.join(cur_path, "Apps", "Building")],
        [FUNCTION, windows_rebuild],
        [PRINT, "Successfully rebuilt OrangeBlox for arm64!"],
        [PRINT, "Check the Apps folder for the generated ZIP file! File: ./Apps/OrangeBloxWindows.zip"]
    ]
}

if __name__ == "__main__": raise Exception("Please don't run this script! This is only rebuild metadata!")