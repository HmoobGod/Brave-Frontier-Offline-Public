#!/bin/bash
# Official Ubuntu generic ARM64 kernel, with exact matching module and source.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
mkdir -p /out/ubuntu-kernel/{root,debs} /out/source
cd /out/ubuntu-kernel/debs
# Use the official Ubuntu archive keyring provided by the Ubuntu image.
test -s /usr/share/keyrings/ubuntu-archive-keyring.gpg
dpkg --add-architecture arm64
cat > /etc/apt/sources.list.d/cv26-ports.sources <<'SRC'
Types: deb deb-src
URIs: http://ports.ubuntu.com/ubuntu-ports/
Suites: noble noble-updates noble-security
Components: main universe
Architectures: arm64
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg
SRC
# Retain official source/metadata and do not mix amd64 package architectures.
for f in /etc/apt/sources.list.d/ubuntu.sources; do
 if [ -f "$f" ]; then sed -i '/^Types: deb$/a Architectures: amd64' "$f"; fi
done
apt-get update -qq
apt-get download linux-image-generic-hwe-24.04:arm64
meta="$(find . -name 'linux-image-generic-hwe-24.04_*.deb' -print -quit)"
kernel="$(dpkg-deb -f "$meta" Depends | grep -oE 'linux-image-[0-9][A-Za-z0-9.+~-]*-generic' | head -1)"
test -n "$kernel"
suffix="${kernel#linux-image-}"
apt-get download "linux-image-unsigned-$suffix:arm64" "linux-modules-$suffix:arm64"
extra="linux-modules-extra-$suffix:arm64"
if apt-cache show "$extra" 2>/dev/null | grep -q '^Package:'; then apt-get download "$extra"; fi
for p in *.deb; do dpkg-deb -f "$p" >> ../package-metadata.txt; done
sha256sum *.deb > ../packages.sha256
for p in linux-image-unsigned-*.deb linux-modules-*.deb; do dpkg-deb -x "$p" ../root; done
cfg="$(find ../root/boot -name 'config-*' -print -quit)"
test -s "$cfg"
grep -E 'ANDROID_BINDER|SERIAL_AMBA_PL011|BLK_DEV_INITRD|VIRTIO_BLK|EXT4_FS' "$cfg"
grep -E '^CONFIG_ANDROID_BINDER_IPC=(m|y)
grep -Fx 'CONFIG_ANDROID_BINDERFS=y' "$cfg"
grep -Fx 'CONFIG_SERIAL_AMBA_PL011=y' "$cfg"
grep -Fx 'CONFIG_BLK_DEV_INITRD=y' "$cfg"
module="$(find ../root -name 'binder_linux.ko*' -print -quit)"
if grep -Fxq 'CONFIG_ANDROID_BINDER_IPC=m' "$cfg"; then test -s "$module"; fi
p="$(find . -name "linux-modules-$suffix"'_*.deb' -print -quit)"
test -s "$p"
ver="$(dpkg-deb -f "$p" Version)"
src="$(dpkg-deb -f "$p" Source)"
src_name="$(printf '%s' "$src" | awk '{print $1}')"
[[ "$src_name" =~ ^linux(-hwe-[0-9]+[.][0-9]+)?$ ]]
src_ver="$(printf '%s' "$src" | sed -n 's/^[^ ]* (\(.*\))$/\1/p')"
if [ -z "$src_ver" ]; then src_ver="$ver"; fi
echo "$src_name=$src_ver" > ../source-version.txt
cp /etc/apt/sources.list.d/cv26-ports.sources ../apt-sources.txt
cd /out/source
apt-get source --download-only "$src_name=$src_ver"
 "$cfg"
grep -Fx 'CONFIG_ANDROID_BINDERFS=y' "$cfg"
grep -Fx 'CONFIG_SERIAL_AMBA_PL011=y' "$cfg"
grep -Fx 'CONFIG_BLK_DEV_INITRD=y' "$cfg"
module="$(find ../root -name 'binder_linux.ko*' -print -quit)"
if grep -Fxq 'CONFIG_ANDROID_BINDER_IPC=m' "$cfg"; then test -s "$module"; fi
p="$(find . -name "linux-modules-$suffix"'_*.deb' -print -quit)"
test -s "$p"
ver="$(dpkg-deb -f "$p" Version)"
src="$(dpkg-deb -f "$p" Source)"
test "$src" = linux || [[ "$src" = 'linux ('*')' ]]
echo "linux=$ver" > ../source-version.txt
cp /etc/apt/sources.list.d/cv26-ports.sources ../apt-sources.txt
cd /out/source
apt-get source --download-only "linux=$ver"
