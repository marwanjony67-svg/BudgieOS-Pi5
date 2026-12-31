#!/bin/bash
# BudgieOS Pi 5 Edition 1.0 image builder.  Run as root on Ubuntu 24.04 (x86_64 or arm64).
#   sudo ./build.sh            all stages
#   sudo ./build.sh image      only one stage: base | packages | customize | image
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
WORK="${WORK:-$SRC/work}"
ROOT="$WORK/rootfs"
OUT="${OUT:-$SRC/out}"
MIRROR="${MIRROR:-http://ports.ubuntu.com/ubuntu-ports}"
SUITE=noble
export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8
[ "$(id -u)" = 0 ] || { echo "Run with sudo"; exit 1; }

mounts_on() {
  mountpoint -q "$ROOT/proc" || mount -t proc proc "$ROOT/proc"
  mountpoint -q "$ROOT/sys"  || mount -t sysfs sys "$ROOT/sys"
  mountpoint -q "$ROOT/dev"  || mount --bind /dev "$ROOT/dev"
  mountpoint -q "$ROOT/dev/pts" || mount --bind /dev/pts "$ROOT/dev/pts"
}
mounts_off() { for m in dev/pts dev sys proc; do mountpoint -q "$ROOT/$m" && umount -l "$ROOT/$m" || true; done; }
trap mounts_off EXIT
in_root() { chroot "$ROOT" /usr/bin/env DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8 "$@"; }

base() {
  mkdir -p "$WORK"
  debootstrap --arch=arm64 --variant=minbase --foreign $SUITE "$ROOT" "$MIRROR"
  if [ "$(uname -m)" != aarch64 ]; then cp /usr/bin/qemu-aarch64-static "$ROOT/usr/bin/"; fi
  chroot "$ROOT" /debootstrap/debootstrap --second-stage
}

packages() {
  cat > "$ROOT/etc/apt/sources.list" <<S
deb $MIRROR $SUITE main restricted universe multiverse
deb $MIRROR $SUITE-updates main restricted universe multiverse
deb $MIRROR $SUITE-security main restricted universe multiverse
S
  printf '#!/bin/sh\nexit 101\n' > "$ROOT/usr/sbin/policy-rc.d"; chmod +x "$ROOT/usr/sbin/policy-rc.d"
  cp /etc/resolv.conf "$ROOT/etc/resolv.conf"
  mounts_on
  in_root apt-get update
  mkdir -p "$ROOT/etc/flash-kernel" "$ROOT/boot/firmware"
  echo "Raspberry Pi 5 Model B Rev 1.0" > "$ROOT/etc/flash-kernel/machine"
  in_root apt-get install -y --no-install-recommends $(cat "$SRC/packages.list")
}

customize() {
  mounts_on
  cp -r --no-preserve=ownership "$SRC/overlay/." "$ROOT/"
  in_root bash /usr/lib/budgieos/configure.sh
}

image() {
  mounts_off
  mkdir -p "$OUT"
  local boot="$WORK/boot" fw="$ROOT/usr/lib/firmware" kver
  kver=$(ls "$ROOT/lib/modules" | sort -V | tail -1)
  rm -rf "$boot"; mkdir -p "$boot/overlays"
  local dtbdir="$ROOT/lib/firmware/$kver/device-tree"
  cp "$ROOT"/usr/lib/linux-firmware-raspi/*.{elf,dat,bin} "$boot/" 2>/dev/null || true
  cp "$dtbdir"/broadcom/bcm27*.dtb "$boot/"
  cp "$dtbdir"/overlays/* "$boot/overlays/"
  cp "$ROOT/boot/vmlinuz-$kver" "$boot/vmlinuz"
  cp "$ROOT/boot/initrd.img-$kver" "$boot/initrd.img"
  cp "$SRC"/boot/{config.txt,cmdline.txt} "$boot/"

  local img="$OUT/BudgieOS-Pi5-1.0.img"
  local boot_mb=512
  local root_mb=$(( $(du -sxm "$ROOT" | cut -f1) * 125 / 100 + 500 ))
  rm -f "$img" "$WORK/boot.vfat" "$WORK/root.ext4"
  truncate -s ${boot_mb}M "$WORK/boot.vfat"
  mkfs.vfat -F 32 -n system-boot "$WORK/boot.vfat" >/dev/null
  mcopy -s -i "$WORK/boot.vfat" "$boot"/* ::/
  rm -f "$ROOT/usr/bin/qemu-aarch64-static" "$ROOT/usr/sbin/policy-rc.d" "$ROOT/etc/flash-kernel/machine" "$ROOT/etc/resolv.conf"
  truncate -s ${root_mb}M "$WORK/root.ext4"
  mkfs.ext4 -q -F -L writable -d "$ROOT" "$WORK/root.ext4"
  truncate -s $(( boot_mb + root_mb + 8 ))M "$img"
  sfdisk -q "$img" <<P
label: dos
start=8192, size=$(( boot_mb * 2048 )), type=c, bootable
start=$(( 8192 + boot_mb * 2048 )), size=$(( root_mb * 2048 )), type=83
P
  dd if="$WORK/boot.vfat" of="$img" bs=1M seek=4 conv=notrunc,sparse status=none
  dd if="$WORK/root.ext4" of="$img" bs=1M seek=$(( 4 + boot_mb )) conv=notrunc,sparse status=none
  echo "Image ready: $img"
}

if [ $# = 0 ]; then base; packages; customize; image; else for s in "$@"; do $s; done; fi
