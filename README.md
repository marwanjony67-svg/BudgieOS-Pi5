# BudgieOS Pi 5 Edition 1.0

A desktop operating system image for the Raspberry Pi 5 (ARM64). It is built on
Ubuntu 24.04 LTS with the `linux-raspi` kernel, the Xfce desktop and BudgieOS's
own theme, wallpaper, boot logo, Settings app and Budgie Store.

## Install

You need a Raspberry Pi 5, a microSD card of 16 GB or more (32 GB+ recommended),
a good power supply (official 27 W advised), HDMI cable, keyboard and mouse.

1. Open **Raspberry Pi Imager** on another computer.
2. Device: Raspberry Pi 5. OS: **Use custom**, then pick `BudgieOS-Pi5-1.0.img.xz` from this repository's **Releases** page.
3. Choose the SD card. When asked about OS customisation, choose **No**.
4. Write, put the card in the Pi, connect HDMI (port nearest USB-C) and power on.
5. Log in as `budgie`, password `budgie`. **Change the password immediately.**
6. Connect to Wi-Fi with the network icon. Set your time zone in Settings.

The first boot expands the system to fill the card.

## Apps

| App | How it is provided |
|---|---|
| File Boss | Preinstalled (Thunar under a BudgieOS name) |
| BNU Terminal | Preinstalled (Xfce Terminal under a BudgieOS name) |
| Settings / Control Panel | Preinstalled, BudgieOS code (`control.py`) |
| Task Manager | Preinstalled (Xfce Task Manager) |
| Budgie Store | Preinstalled, BudgieOS code (`store.py`), uses apt and snap |
| Firefox | **Downloads on first launch** (official snap, needs internet) |
| Steam | **Downloads on first launch** (arm64 snap, experimental) |

"BNU Terminal" is a name for the terminal. This edition runs the Linux kernel,
not a custom BNU kernel.

## Hardware limitations

* **Not yet tested on a physical Raspberry Pi 5.** The image was booted in the
  QEMU `virt` machine, which checks the system and desktop but not the Pi's
  boot firmware or hardware.
* Untested: Wi-Fi, Bluetooth, HDMI audio, GPU acceleration, USB devices, sleep.
* **Steam:** games made for x86 run through the FEX emulator. The Pi 5 GPU and
  CPU are modest, so many games will be slow or fail. Canonical's Steam snap
  announcement does not name the Pi 5 as a supported device.
* No 3.5 mm audio jack on the Pi 5: use HDMI, USB or Bluetooth audio.
* The Pi has no PC-style BIOS or UEFI. Its EEPROM bootloader reads `config.txt`
  from the first (FAT32) partition and loads the kernel directly.
* If the screen stays black, try the other HDMI port and update the Pi's
  bootloader (Raspberry Pi Imager > Misc utility images > Bootloader).
* If boot fails, a USB serial adapter on the debug connector shows messages.

## Build it yourself

On Ubuntu 24.04 (x86_64 or ARM64), with about 25 GB free:

    sudo apt install debootstrap qemu-user-static binfmt-support dosfstools \
                     mtools e2fsprogs fdisk xz-utils python3-pil fonts-dejavu-core
    python3 tools/make_art.py
    sudo WORK=/var/tmp/budgie-work ./build.sh

The image is written to `out/`. Building under emulation can take an hour or more.

Build stages: `base` (debootstrap), `packages` (apt), `customize` (copies
`overlay/` and runs `configure.sh`), `image` (FAT32 boot partition, ext4 root,
MBR partition table).

## Source layout

    build.sh          image builder
    packages.list     every package installed
    boot/             config.txt and cmdline.txt
    overlay/          files copied into the system (apps, theme, services)
    tools/make_art.py draws the logo, boot logo and wallpaper

## Licences

BudgieOS scripts, apps and artwork are MIT licensed (see `LICENSE`). Ubuntu
packages keep their own licences. The image includes closed-source Raspberry Pi
and wireless firmware. Firefox and Steam are separate products of Mozilla and
Valve. This project is not affiliated with Ubuntu, Raspberry Pi, Mozilla or Valve.
