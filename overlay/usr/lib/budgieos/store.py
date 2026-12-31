#!/usr/bin/python3
"""Budgie Store: a small front end over apt and snap."""
import json, os, subprocess, gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

with open("/usr/share/budgieos/store.json") as f:
    APPS = json.load(f)

def installed(kind, pkg):
    if kind == "snap":
        return os.path.exists(f"/snap/bin/{pkg}")
    r = subprocess.run(["dpkg-query", "-W", "-f=${Status}", pkg], capture_output=True, text=True)
    return "install ok installed" in r.stdout

def command(kind, pkg, remove):
    if kind == "snap":
        act = f"sudo snap {'remove' if remove else 'install'} {pkg}"
    else:
        act = f"sudo apt-get remove {pkg}" if remove else f"sudo apt-get update && sudo apt-get install {pkg}"
    return ["xfce4-terminal", "--disable-server", "-x", "bash", "-c", act + "; read -p 'Press Enter to close.'"]

class Store(Gtk.Window):
    def __init__(self):
        super().__init__(title="Budgie Store")
        self.set_default_size(600, 500); self.set_icon_name("system-software-install")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=14)
        self.search = Gtk.SearchEntry(placeholder_text="Search apps")
        self.search.connect("search-changed", lambda *_: self.list.invalidate_filter())
        self.list = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.list.set_filter_func(self.match)
        s = Gtk.ScrolledWindow(); s.add(self.list)
        box.pack_start(self.search, False, False, 0); box.pack_start(s, True, True, 0)
        self.add(box); self.fill()

    def match(self, row):
        return self.search.get_text().lower() in row.text

    def fill(self):
        for c in self.list.get_children():
            c.destroy()
        for name, desc, kind, pkg in APPS:
            have = installed(kind, pkg)
            row = Gtk.ListBoxRow(); row.text = f"{name} {desc}".lower()
            h = Gtk.Box(spacing=10, margin=8)
            l = Gtk.Label(xalign=0)
            l.set_markup(f"<b>{GLib.markup_escape_text(name)}</b>\n<small>{GLib.markup_escape_text(desc)}</small>")
            b = Gtk.Button(label="Remove" if have else "Install", valign=Gtk.Align.CENTER)
            b.connect("clicked", self.act, kind, pkg, have)
            h.pack_start(l, True, True, 0); h.pack_end(b, False, False, 0)
            row.add(h); self.list.add(row)
        self.list.show_all()

    def act(self, button, kind, pkg, remove):
        button.set_sensitive(False)
        p = subprocess.Popen(command(kind, pkg, remove))
        def poll():
            if p.poll() is None:
                return True
            self.fill(); return False
        GLib.timeout_add_seconds(1, poll)

if __name__ == "__main__":
    w = Store(); w.connect("destroy", Gtk.main_quit); w.show_all(); Gtk.main()
