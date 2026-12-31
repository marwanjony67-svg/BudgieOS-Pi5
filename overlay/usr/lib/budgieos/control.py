#!/usr/bin/python3
"""BudgieOS Settings and Control Panel."""
import os, shutil, subprocess, gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

TERM = ["xfce4-terminal", "-x"]
ITEMS = [
    ("Wi-Fi and Network", "network-wireless", ["nm-connection-editor"]),
    ("Bluetooth", "bluetooth", ["blueman-manager"]),
    ("Sound", "audio-volume-high", ["pavucontrol"]),
    ("Display (HDMI)", "video-display", ["xfce4-display-settings"]),
    ("Appearance", "preferences-desktop-theme", ["xfce4-appearance-settings"]),
    ("Wallpaper", "preferences-desktop-wallpaper", ["xfdesktop-settings"]),
    ("Keyboard", "input-keyboard", ["xfce4-keyboard-settings"]),
    ("Mouse", "input-mouse", ["xfce4-mouse-settings"]),
    ("Power", "battery", ["xfce4-power-manager-settings"]),
    ("Task Manager", "utilities-system-monitor", ["xfce4-taskmanager"]),
    ("Change password", "dialog-password", TERM + ["passwd"]),
    ("Time zone", "preferences-system-time", TERM + ["sudo", "dpkg-reconfigure", "tzdata"]),
    ("Update system", "system-software-update", TERM + ["bash", "-c",
        "sudo apt update && sudo apt full-upgrade; read -p 'Press Enter to close.'"]),
    ("All settings", "preferences-system", ["xfce4-settings-manager"]),
]

def info():
    def read(p):
        try:
            with open(p) as f:
                return f.read().replace("\0", "").strip()
        except OSError:
            return ""
    model = read("/proc/device-tree/model") or "Unknown hardware"
    mem = next((l for l in read("/proc/meminfo").splitlines() if l.startswith("MemTotal")), "")
    gb = int(mem.split()[1]) / 1048576 if mem else 0
    d = shutil.disk_usage("/")
    return (f"BudgieOS Pi 5 Edition 1.0\n{model}  ·  Linux {os.uname().release}\n"
            f"{gb:.1f} GB RAM  ·  {d.free/1e9:.1f} GB free of {d.total/1e9:.1f} GB")

def run(_w, cmd, win):
    try:
        subprocess.Popen(cmd)
    except OSError as e:
        m = Gtk.MessageDialog(transient_for=win, message_type=Gtk.MessageType.ERROR,
                              buttons=Gtk.ButtonsType.OK, text=str(e))
        m.run(); m.destroy()

def main():
    win = Gtk.Window(title="BudgieOS Settings")
    win.set_default_size(660, 540); win.set_icon_name("preferences-system")
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin=18)
    head = Gtk.Label(label=info(), xalign=0)
    box.pack_start(head, False, False, 0)
    grid = Gtk.FlowBox(max_children_per_line=4, min_children_per_line=3,
                       selection_mode=Gtk.SelectionMode.NONE, homogeneous=True)
    for name, icon, cmd in ITEMS:
        b = Gtk.Button()
        v = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, margin=8)
        v.pack_start(Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.DIALOG), False, False, 0)
        v.pack_start(Gtk.Label(label=name), False, False, 0)
        b.add(v); b.connect("clicked", run, cmd, win); grid.add(b)
    s = Gtk.ScrolledWindow(); s.add(grid)
    box.pack_start(s, True, True, 0)
    win.add(box); win.connect("destroy", Gtk.main_quit); win.show_all(); Gtk.main()

if __name__ == "__main__":
    main()
