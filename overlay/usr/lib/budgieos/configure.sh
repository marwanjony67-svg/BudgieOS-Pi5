#!/bin/bash
set -e
echo budgieos > /etc/hostname
printf '127.0.0.1 localhost\n127.0.1.1 budgieos\n' > /etc/hosts
cat > /etc/os-release.budgie <<R
PRETTY_NAME="BudgieOS Pi 5 Edition 1.0"
NAME="BudgieOS"
VERSION_ID="1.0"
VERSION="1.0 (Pi 5 Edition)"
VERSION_CODENAME=noble
UBUNTU_CODENAME=noble
ID=budgieos
ID_LIKE="ubuntu debian"
R
rm -f /etc/os-release; mv /etc/os-release.budgie /etc/os-release
printf 'BudgieOS Pi 5 Edition 1.0 \\n \\l\n\n' > /etc/issue
cat > /etc/fstab <<F
LABEL=writable     /              ext4  defaults,noatime  0 1
LABEL=system-boot  /boot/firmware vfat  defaults          0 1
F
mkdir -p /boot/firmware
locale-gen en_US.UTF-8 >/dev/null && update-locale LANG=en_US.UTF-8
ln -sf /usr/share/zoneinfo/Etc/UTC /etc/localtime
id budgie >/dev/null 2>&1 || useradd -m -s /bin/bash -G sudo,audio,video,render,input,netdev,plugdev,bluetooth budgie
echo 'budgie:budgie' | chpasswd
passwd -l root
chmod 600 /etc/netplan/*.yaml
chmod 755 /usr/bin/budgie-* /usr/lib/budgieos/*.py /usr/lib/budgieos/*.sh
systemctl enable NetworkManager bluetooth lightdm snapd.socket snapd.service budgie-growfs.service
systemctl disable systemd-networkd-wait-online.service 2>/dev/null || true
systemctl set-default graphical.target
# Default wallpaper name used by xfdesktop
ln -sf /usr/share/backgrounds/budgieos/blue.png /usr/share/backgrounds/budgieos/default.png
plymouth-set-default-theme budgieos 2>/dev/null || {
  update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth /usr/share/plymouth/themes/budgieos/budgieos.plymouth 200
  update-alternatives --set default.plymouth /usr/share/plymouth/themes/budgieos/budgieos.plymouth; }
update-initramfs -u -k all
apt-get clean
rm -rf /var/lib/apt/lists/*
: > /etc/machine-id
