# 
# OrangeBlox 🍊
# Made by Efaz from efaz.dev
# v2.6.0n
# 

import sys
import traceback
import logging
import Modules.config as cf

def ts(mes: str): return cf.terminal.translate(mes)
def trace():
    _, tb_v, tb_b = sys.exc_info()
    tb_lines = traceback.extract_tb(tb_b)
    lines = []
    lines.append(cf.terminal.foreground("Traceback (most recent call last):", color="Magenta", bright=True))
    for fn, ln, f, tx in tb_lines:
        lines.append(f'  File {cf.terminal.foreground(fn, color="Magenta", bright=True)}, line {cf.terminal.foreground(ln, color="Magenta", bright=True)}, in {cf.terminal.foreground(f, color="Magenta", bright=True)}')
        if tx: lines.append(f'    {tx}')
    exc_t = type(tb_v).__name__
    exc_m = str(tb_v)
    lines.append(f'{cf.terminal.foreground(cf.terminal.bold(f"{exc_t}:"), color="Magenta", bright=True)} {cf.terminal.foreground(exc_m, color="Magenta", bright=False)}')
    return "\n".join(lines)
def obName0(): return str(cf.main_config.get("EFlagCustomBootstrapName", "OrangeBlox")).strip()
def obName1(): return str(cf.main_config.get("EFlagCustomBootstrapEmoji", "🍊")).strip()
def obColorA(): return cf.terminal.hex_to_ansi(cf.main_config.get("EFlagCustomBootstrapColor", "#ff4b00"))
def obColorH(): return str(cf.main_config.get("EFlagCustomBootstrapColor", "#ff4b00"))
def printMainMessage(mes): cf.terminal.print_main(ts(mes))
def printErrorMessage(mes): cf.terminal.print_error(ts(mes))
def printSuccessMessage(mes): cf.terminal.print_success(ts(mes))
def printWarnMessage(mes): cf.terminal.print_ansi(ts(mes), 202)
def printSystemMessage(mes): cf.terminal.print_ansi(ts(mes), obColorA())
def printYellowMessage(mes): cf.terminal.print_warning(ts(mes))
def printDebugMessage(mes): 
    if cf.main_config.get("EFlagEnableDebugMode"): 
        cf.terminal.print_warning(f"[DEBUG]: {ts(mes)}")
        if getattr(cf.terminal, "logger", None): cf.terminal.logger.debug(mes)

if __name__ == "__main__":
    print("This module is not a runable instance.")
    sys.exit(1)