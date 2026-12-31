"""Windows notification area adapter. All checks run outside the menu thread."""
import ctypes
import os
import shutil
import sqlite3
import subprocess
import sys
import webbrowser
from pathlib import Path
from threading import Event, Thread

import pyperclip
from PIL import Image, ImageDraw
from pystray import Icon, Menu
from pystray import MenuItem as Item

from . import core, startup


def badge(healthy):
    image = Image.new("RGBA", (64, 64))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((2, 2, 61, 61), radius=15, fill="#103437")
    draw.rounded_rectangle((12, 13, 51, 21), radius=3, fill="#63f5cd")
    draw.rectangle((27, 20, 36, 50), fill="#63f5cd")
    draw.ellipse((40, 40, 63, 63), fill="#52dc86" if healthy else "#ffbf47",
                 outline="#103437", width=3)
    return image


def configure():
    import tkinter as tk
    from tkinter import messagebox, ttk

    root = tk.Tk()
    root.title("Throwaway · Hosted Supabase")
    panel = ttk.Frame(root, padding=20)
    panel.pack()
    try:
        current = core.settings()
    except (OSError, ValueError, TypeError):
        current = {}
    fields = {}
    for name, label in (("url", "Project URL"), ("key", "Publishable key (sb_publishable_ only)"),
                        ("site", "Existing sign-in site (optional HTTPS origin)")):
        ttk.Label(panel, text=label).pack(anchor="w")
        fields[name] = ttk.Entry(panel, width=56)
        fields[name].insert(0, current.get(name, ""))
        fields[name].pack(pady=(4, 12))
    ttk.Label(panel, text="Stored on this computer. Never enter a secret or service key.").pack()

    def save():
        try:
            core.configure(**{name: entry.get().strip() for name, entry in fields.items()})
        except (ValueError, OSError) as error:
            messagebox.showerror("Check settings", str(error))
            return
        root.destroy()

    ttk.Button(panel, text="Save project", command=save).pack(pady=(12, 0))
    root.mainloop()


def open_url(url):
    return lambda: webbrowser.open(url)


def sign_in():
    try:
        site = core.settings().get("site")
    except (ValueError, TypeError, OSError):
        site = None
    webbrowser.open(site or "https://supabase.com/dashboard")


def github_login():
    if shutil.which("gh"):
        subprocess.Popen(["gh", "auth", "login", "--hostname", "github.com", "--web"],
                         creationflags=subprocess.CREATE_NEW_CONSOLE)
    else:
        webbrowser.open("https://cli.github.com/")


def zotero_setup():
    for base in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        if base in os.environ:
            path = Path(os.environ[base]) / "Zotero" / "zotero.exe"
            if path.is_file():
                os.startfile(path)
                return
    webbrowser.open("https://www.zotero.org/download/")


def show_skill(path):
    return lambda: subprocess.Popen(["notepad.exe", str(path)])


class Tray:
    def __init__(self):
        self.states = {}
        self.refresh = Event()
        self.done = Event()
        self.icon = Icon("Throwaway", badge(False), "Throwaway · Checking connections", self.menu())

    def label(self, name):
        def text(item):
            state = self.states.get(name, "Checking…")
            dot = "🟢" if state == "Connected" else "🟠" if state == "Online · desktop not signed in" else "○"
            return f"{dot}  {name}  ·  {state}"
        return text

    def copy(self):
        try:
            pyperclip.copy(core.orientation(self.states.copy()))
            self.icon.notify("Paste into a new coding agent to set up README.md and AGENTS.md.")
        except (OSError, pyperclip.PyperclipException):
            self.icon.notify("Clipboard unavailable. Run throwaway orient instead.")

    def project_dialog(self):
        def edit():
            subprocess.run([Path(sys.executable).with_name("pythonw.exe"), "-I", "-m",
                            "throwaway", "configure"], check=False)
            self.refresh.set()
        Thread(target=edit, daemon=True).start()

    def desktop(self, action):
        def worker():
            from . import cloud
            try:
                result = cloud.run(core.settings(), core.DATA, action)
                self.icon.notify(result)
            except Exception:
                self.icon.notify("Check project settings")
            self.refresh.set()
        Thread(target=worker, daemon=True).start()

    def audit(self):
        def report():
            lines = [f"{name} - {core.probe(check)}" for name, check in core.agent_probes().items()]
            ctypes.windll.user32.MessageBoxW(None, "\n\n".join(lines), "Throwaway agent discovery", 0)
        Thread(target=report, daemon=True).start()

    def toggle_startup(self):
        try:
            startup.set_enabled(startup.current() != startup.COMMAND)
        except (OSError, ValueError):
            self.icon.notify("Cannot change startup. Check your existing Windows startup entry.")

    def menu(self):
        skills = sorted((core.RESOURCES / "skills").glob("*/SKILL.md"))
        sep = Menu.SEPARATOR
        return Menu(
            Item("Copy agent orientation", self.copy, default=True),
            sep,
            Item(self.label("GitHub CLI"), Menu(
                Item("Sign in with GitHub CLI", github_login),
                Item("Open GitHub", open_url("https://github.com/")))),
            Item(self.label("Supabase"), Menu(
                Item("Sign in on this device", lambda: self.desktop("login")),
                Item("Refresh workspace memberships", lambda: self.desktop("sync")),
                Item("Forget desktop credentials", lambda: self.desktop("logout")),
                Item("View or sign in to browser account", sign_in),
                Item("Configure hosted project…", self.project_dialog),
                Item("Dashboard", open_url("https://supabase.com/dashboard")))),
            Item(self.label("Zotero"), Menu(
                Item("Open or download Zotero", zotero_setup),
                Item("Enable local API · Settings → Advanced",
                     open_url("https://www.zotero.org/support/dev/web_api/v3/local_api")))),
            Item("Check connections now", self.refresh.set),
            Item("Check agent skills", self.audit),
            sep,
            Item("Find MCP servers", open_url("https://registry.modelcontextprotocol.io/")),
            Item("Set up MCP in Codex", open_url("https://developers.openai.com/codex/mcp/")),
            Item("Inspect bundled skills", Menu(*(Item(p.parent.name, show_skill(p)) for p in skills))),
            Item("Search skills.sh", open_url("https://skills.sh/")),
            sep,
            Item("Start at sign-in", self.toggle_startup,
                 checked=lambda item: startup.enabled()),
            Item("Quit Throwaway", self.quit),
        )

    def quit(self):
        self.done.set()
        self.refresh.set()
        self.icon.stop()

    def monitor(self):
        while not self.done.is_set():
            self.refresh.clear()
            for name, state in core.checks():
                if self.done.is_set():
                    return
                self.states[name] = state
                try:
                    core.record(name, state)
                except (OSError, sqlite3.Error):
                    pass
                self.icon.update_menu()
            count = sum(v == "Connected" for v in self.states.values())
            self.icon.title = f"Throwaway · {count} connected · Right-click for details"
            self.icon.icon = badge(count == len(core.PROBES))
            self.refresh.wait(6 * 3600)

    def start(self, icon):
        icon.visible = True
        Thread(target=self.monitor, daemon=True).start()


def run():
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.restype = ctypes.c_void_p
    mutex = kernel.CreateMutexW(None, False, "Local\\Throwaway.Tray.v1")
    if not mutex:
        raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error() == 183:
        return
    tray = Tray()
    tray.icon.run(tray.start)
