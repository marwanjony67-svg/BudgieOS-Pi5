#!/bin/bash
set -e
dev=$(findmnt -no SOURCE /)
disk=/dev/$(lsblk -no PKNAME "$dev")
part=$(cat /sys/class/block/$(basename "$dev")/partition)
growpart "$disk" "$part" || true
resize2fs "$dev"
touch /var/lib/budgieos-grown
