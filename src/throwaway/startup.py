"""Opt-in, per-user Windows startup. Only manage our exact launch command."""
import subprocess
import sys
import winreg
from pathlib import Path

KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
NAME = "Throwaway"
COMMAND = subprocess.list2cmdline([str(Path(sys.executable).with_name("pythonw.exe")),
                                   "-I", "-m", "throwaway", "tray"])


def current():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY) as key:
            return winreg.QueryValueEx(key, NAME)[0]
    except FileNotFoundError:
        return None


def enabled():
    try:
        return current() == COMMAND
    except OSError:
        return False


def set_enabled(enabled):
    value = current()
    if value not in (None, COMMAND):
        raise ValueError("Another installation owns this startup entry.")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY) as key:
        if enabled:
            winreg.SetValueEx(key, NAME, 0, winreg.REG_SZ, COMMAND)
        elif value:
            winreg.DeleteValue(key, NAME)
