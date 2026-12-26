import os
import sys
import json
import shutil
import traceback

cur_path = os.path.dirname(os.path.abspath(__file__))
installed = json.loads(sys.argv[1])
mod_style_json = json.loads(sys.argv[2])
is_studio = sys.argv[3]=="True"
obx_main = sys.argv[4]
sys.path.append(obx_main)
sys.path.append(cur_path)

import PyKits
import mod_generator as mod_gen
terminal = PyKits.Terminal()

def trace():
    _, tb_v, tb_b = sys.exc_info()
    tb_lines = traceback.extract_tb(tb_b)
    lines = []
    lines.append(terminal.foreground("Traceback (most recent call last):", color="Magenta", bright=True))
    for fn, ln, f, tx in tb_lines:
        lines.append(f'  File {terminal.foreground(fn, color="Magenta", bright=True)}, line {terminal.foreground(ln, color="Magenta", bright=True)}, in {terminal.foreground(f, color="Magenta", bright=True)}')
        if tx: lines.append(f'    {tx}')
    exc_t = type(tb_v).__name__
    exc_m = str(tb_v)
    lines.append(f'{terminal.foreground(terminal.bold(f"{exc_t}:"), color="Magenta", bright=True)} {terminal.foreground(exc_m, color="Magenta", bright=False)}')
    return "\n".join(lines)

fold_name = mod_style_json["name"]
if is_studio == True: fold_name = f'{mod_style_json["name"]} [STUDIO]'
try:
    color_config = mod_style_json.get("advanced") if mod_style_json.get("advanced") else mod_style_json["colors"]
    result = mod_gen.run_generator(installed, fold_name, color_config, mod_style_json["angle"], studio=is_studio == True)
    if result.get("success") == True: 
        limits = result.get("limits", {})
        if limits.get("exceeds") == True:
            terminal.print_error(f"Warning: Color Limits of this Mod Configuration exceeds the allowed limit of COLRv0!")
        elif limits.get("estimated_colors", 0) > mod_gen.CPAL_LIMIT*0.75:
            terminal.print_warning(f"Warning: Color Limits of this Mod Configuration is approaching the allowed limit of COLRv0!")
        terminal.print_main(f"Color Usage: {limits.get('estimated_colors', 0)}/{mod_gen.CPAL_LIMIT}")
            
        res_path = result.get("path")
        shutil.copytree(res_path, os.path.join(cur_path, "../../", fold_name), dirs_exist_ok=True)
        with open(os.path.join(cur_path, "../", "Manifest.json"), "r", encoding="utf-8") as f: kliko_modtool_manifest = json.load(f)
        with open(os.path.join(cur_path, "../../", fold_name, "Manifest.json"), "w", encoding="utf-8") as f:
            json.dump({
                "name": fold_name,
                "version": kliko_modtool_manifest.get("version", "1.0.0"),
                "is_studio_mod": is_studio,
                "watermark": "Generated using Kliko Mod Generator (in OrangeBlox)."
            }, f, indent=4)
        shutil.rmtree(res_path, ignore_errors=True)
        terminal.print_success("Successfully created as OrangeBlox mod!")
    else: sys.exit(1)
except Exception as e:
    terminal.print_ansi(f"Unable to generate mods! Exception: \n {trace()}", 196)
    sys.exit(1)