#!/bin/bash
flag="$HOME/.config/budgieos-welcomed"
[ -e "$flag" ] && exit 0
mkdir -p "$HOME/.config"; touch "$flag"
exec /usr/lib/budgieos/welcome.py
