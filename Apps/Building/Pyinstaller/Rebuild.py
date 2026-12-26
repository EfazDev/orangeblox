"""
OrangeBlox Pyinstaller Rebuild Module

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
win_tmp_dir = os.path.join(tempfile.gettempdir(), "obx_pyinstaller_output_win")
mac_tmp_dir_arm = os.path.join(tempfile.gettempdir(), "obx_pyinstaller_output_marm")
mac_tmp_dir_intel = os.path.join(tempfile.gettempdir(), "obx_pyinstaller_output_mintel")
mac_st_dir = os.path.join(tempfile.gettempdir(), "obx_pyinstaller_output_mst")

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
def macos_clean_up():
    return [
        [PRINT, "Partial Cleaning.."],
        [RM_DIR, "./build/"],
        [PRINT, "Cleaning Up.."],
        [RUN, REGULAR, ["/bin/rm", "-rf", "./Apps/Building/OrangeBlox.app/", "./Apps/Building/OrangeBlox/", "./Apps/OrangeBloxMac/", "./__pycache__/"]],
    ]

def macos_codesign(): 
    return 4, [
        [RUN, REGULAR, ["/bin/rm", "-rf", "./Apps/Building/OrangeBlox.app/Contents/_CodeSignature/"]],
        [RUN, REGULAR, ["/usr/bin/xattr", "-dr", "com.apple.metadata:_kMDItemUserTags", "./Apps/Building/OrangeBlox.app"]],
        [RUN, REGULAR, ["/usr/bin/xattr", "-dr", "com.apple.FinderInfo", "./Apps/Building/OrangeBlox.app"]],
        [RUN, REGULAR, ["/usr/bin/xattr", "-cr", "./Apps/Building/OrangeBlox.app"]],
        [RUN, REGULAR, ["/usr/bin/codesign", "-s", getArg(0, os.environ.get("OBX_CODESIGN_IDENTITY", "-")), "--force", "--all-architectures", "--timestamp", "--deep", "./Apps/Building/OrangeBlox.app", "--entitlements", "./Apps/Storage/Entitlements.plist"]]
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
def windows_combine_zips(arch):
    zp = os.path.join(cur_path, "Apps", "OrangeBloxWindows.zip")
    arch_dir = os.path.join(win_tmp_dir, "OrangeBloxWindows", arch)
    tmp_zp = zp + ".tmp.zip"
    if os.path.exists(tmp_zp): os.remove(tmp_zp)
    os.makedirs(os.path.dirname(zp), exist_ok=True)
    prefix = f"{arch}/"
    with zipfile.ZipFile(tmp_zp, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        if os.path.exists(zp):
            try:
                with zipfile.ZipFile(zp, "r") as zin:
                    for info in zin.infolist():
                        norm = info.filename.replace("\\", "/")
                        if norm.startswith(prefix) or norm == arch: continue
                        if info.is_dir(): continue
                        zout.writestr(norm, zin.read(info.filename))
            except Exception: pass
        if os.path.isdir(arch_dir):
            for root, _, files in os.walk(arch_dir):
                for fname in files:
                    fpath = os.path.join(root, fname)
                    rel = os.path.relpath(fpath, arch_dir).replace("\\", "/")
                    zout.write(fpath, f"{prefix}{rel}")
    if os.path.exists(tmp_zp):
        os.replace(tmp_zp, zp)
    return []
def windows_rebuild():
    s = []
    if shutil.which("signtool") and os.environ.get("OBX_SKIP_SIGN") != "1":
        signtool = shutil.which("signtool")
        s = [
            [PRINT, "Signing Pyinstaller Package.."],
            [RUN, REGULAR, [signtool, "sign", "/a", "/fd", "SHA256", "/tr", "http://timestamp.digicert.com", "/td", "SHA256", os.path.join(win_tmp_dir, "OrangeBloxWindows", variables["arch"], "OrangeBlox.exe")]],
        ]
    return [
        [FUNCTION, generate_script_hash],
        [PRINT, "Building Pyinstaller Package.."],
        [RUN, PYINSTALLER, ["./Apps/Building/Pyinstaller/OrangeBlox_Windows.spec", "--clean", "--distpath", win_tmp_dir, "--noconfirm"]],
        [MAKE_DIR, os.path.join(win_tmp_dir, "OrangeBloxWindows")],
        [RM_DIR, os.path.join(win_tmp_dir, "OrangeBloxWindows", variables["arch"])],
        [MAKE_DIR, os.path.join(win_tmp_dir, "OrangeBloxWindows", variables["arch"])],
        [MOVE, os.path.join(win_tmp_dir, "OrangeBlox.exe"), os.path.join(win_tmp_dir, "OrangeBloxWindows", variables["arch"], "OrangeBlox.exe")],
        [MOVE, os.path.join(win_tmp_dir, "_internal"), os.path.join(win_tmp_dir, "OrangeBloxWindows", variables["arch"], "_internal")],
        [MOVE, os.path.join(win_tmp_dir, "OrangeBlox", "OrangeBlox.exe"), os.path.join(win_tmp_dir, "OrangeBloxWindows", variables["arch"], "OrangeBlox.exe")],
        [MOVE, os.path.join(win_tmp_dir, "OrangeBlox", "_internal"), os.path.join(win_tmp_dir, "OrangeBloxWindows", variables["arch"], "_internal")],
    ] + s + [
        [PRINT, "Compressing Package.."],
        [FUNCTION, lambda: windows_combine_zips(variables["arch"])],
        [PRINT, "Cleaning up.."],
        [RM_DIR, os.path.join(win_tmp_dir, "OrangeBloxWindows")],
        [RM_DIR, os.path.join(cur_path, "__pycache__")],
        [RM_DIR, os.path.join(win_tmp_dir, "OrangeBlox")],
        [RM_DIR, win_tmp_dir],
        [RM_DIR, os.path.join(cur_path, "build")],
        [RM_DIR, os.path.join(cur_path, "Apps", "Building", "Pyinstaller", "__pycache__")]
    ]

macos = {
    "intel": [
        [FUNCTION, generate_script_hash],
        [PRINT, "Building Pyinstaller Package.."],
        [RUN, PYINSTALLER, ["./Apps/Building/Pyinstaller/OrangeBlox_macOSIntel.spec", "--clean", "--distpath", mac_tmp_dir_intel, "--noconfirm"]],
        [RM_DIR, os.path.join(mac_st_dir, "intel")],
        [MAKE_DIR, os.path.join(mac_st_dir, "intel")],
        [PRINT, "Signing Package.."],
        [LOOP, macos_codesign],
        [PRINT, "Copying Files.."],
        [RUN, REGULAR, ["/bin/cp", "./Apps/Building/Nuitka/Info.plist", mac_tmp_dir_intel + "/OrangeBlox.app/Contents/Info.plist"]],
        [RUN, REGULAR, ["/bin/cp", "-r", mac_tmp_dir_intel + "/OrangeBlox.app", os.path.join(mac_st_dir, "intel", "OrangeBlox.app")]],
        [RUN, REGULAR, ["/bin/cp", "-r", "./Apps/Storage/OrangePlayRoblox.app", os.path.join(mac_st_dir, "intel", "OrangePlayRoblox.app")]],
        [RUN, REGULAR, ["/bin/cp", "-r", "./Apps/Storage/OrangeRunStudio.app", os.path.join(mac_st_dir, "intel", "OrangeRunStudio.app")]],
        [PRINT, "Compressing Package.."],
        [FUNCTION, lambda: macos_combine_zips("intel", "arm64")],
        [FUNCTION, macos_clean_up],
        [RM_DIR, "./Apps/Building/Pyinstaller/__pycache__"],
        [PRINT, "Successfully rebuilt OrangeBlox for Intel macOS!"],
        [PRINT, "Check the Apps folder for the generated ZIP file! File: ./Apps/OrangeBloxMac.zip"]
    ],
    "arm": [
        [FUNCTION, generate_script_hash],
        [PRINT, "Building Pyinstaller Package.."],
        [RUN, PYINSTALLER, ["./Apps/Building/Pyinstaller/OrangeBlox_macOS.spec", "--clean", "--distpath", mac_tmp_dir_arm, "--noconfirm"]],
        [RM_DIR, os.path.join(mac_st_dir, "arm64")],
        [MAKE_DIR, os.path.join(mac_st_dir, "arm64")],
        [PRINT, "Signing Package.."],
        [LOOP, macos_codesign],
        [PRINT, "Copying Files.."],
        [RUN, REGULAR, ["/bin/cp", "./Apps/Building/Nuitka/Info.plist", mac_tmp_dir_arm + "/OrangeBlox.app/Contents/Info.plist"]],
        [RUN, REGULAR, ["/bin/cp", "-r", mac_tmp_dir_arm + "/OrangeBlox.app", os.path.join(mac_st_dir, "arm64", "OrangeBlox.app")]],
        [RUN, REGULAR, ["/bin/cp", "-r", "./Apps/Storage/OrangePlayRoblox.app", os.path.join(mac_st_dir, "arm64", "OrangePlayRoblox.app")]],
        [RUN, REGULAR, ["/bin/cp", "-r", "./Apps/Storage/OrangeRunStudio.app", os.path.join(mac_st_dir, "arm64", "OrangeRunStudio.app")]],
        [PRINT, "Compressing Package.."],
        [FUNCTION, lambda: macos_combine_zips("arm64", "intel")],
        [FUNCTION, macos_clean_up],
        [RM_DIR, "./Apps/Building/Pyinstaller/__pycache__"],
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