#!/usr/bin/python3
import subprocess, gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk
d = Gtk.MessageDialog(message_type=Gtk.MessageType.INFO, text="Welcome to BudgieOS Pi 5 Edition")
d.set_title("Welcome")
d.format_secondary_text("Your password is still the default, 'budgie'. Change it now.\n\n"
    "Then connect to Wi-Fi with the network icon. Firefox and Steam download the first time you open them.")
d.add_button("Later", Gtk.ResponseType.CLOSE)
d.add_button("Change password", Gtk.ResponseType.YES)
if d.run() == Gtk.ResponseType.YES:
    d.hide()
    subprocess.run(["xfce4-terminal", "--disable-server", "-x", "passwd"])
