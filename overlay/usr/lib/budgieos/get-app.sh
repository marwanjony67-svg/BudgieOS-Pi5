#!/bin/bash
app="$1"
echo "BudgieOS needs to download $app from the Snap Store (internet required)."
if [ "$app" = steam ]; then
  echo
  echo "WARNING: Steam on Raspberry Pi 5 is experimental and untested."
  echo "x86 games run through emulation; many will be slow or will not start."
fi
read -rp "Install now? [y/N] " a
[[ $a == [yY]* ]] || exit 0
if sudo snap install "$app"; then
  echo "Done. Starting $app..."; setsid /snap/bin/$app >/dev/null 2>&1 &
  sleep 3
else
  echo "Install failed. Check your internet connection and try again."
  read -rp "Press Enter to close."
fi
