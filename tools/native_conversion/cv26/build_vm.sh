#!/bin/bash
# Run in the exact Debian amd64 container recorded by CI. Only official Debian
# packages; no APK, Android proprietary files, Google SDK or player data.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
S=/src
O=/out
K="$O/kit"
W=/tmp/cv26
mkdir -p "$W"/{debs,guest,init} "$K"/{bin,lib,modules,share,guest,provenance} "$O/source"
dpkg --add-architecture arm64
sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/debian.sources
apt-get update -qq
apt-get install -y --no-install-recommends cpio kmod gzip xz-utils zstd binutils gcc-aarch64-linux-gnu libc6-dev-arm64-cross ca-certificates python3 file
cd "$W/debs"
apt-get download busybox-static:arm64
bb="$(find . -name 'busybox-static_*.deb' -print -quit)"
test -s "$bb"
sha256sum *.deb > "$K/provenance/guest-busybox.sha256"
dpkg-deb -f "$bb" > "$K/provenance/guest-busybox.txt"
test -d "$O/ubuntu-kernel/root"
cp -a "$O/ubuntu-kernel/root/." "$W/guest/"
cp "$O/ubuntu-kernel/"{package-metadata.txt,packages.sha256,source-version.txt,apt-sources.txt} "$K/provenance/"
dpkg-deb -x "$bb" "$W/guest"
cfg="$(find "$W/guest/boot" -name 'config-*' -print -quit)"
vmlinuz="$(find "$W/guest/boot" -name 'vmlinuz-*' -print -quit)"
test -s "$cfg"; test -s "$vmlinuz"
cp "$cfg" "$K/guest/kernel.config"
grep -E '^CONFIG_ANDROID_BINDER_IPC=(m|y)$' "$cfg"
grep -E '^CONFIG_ANDROID_BINDERFS=(m|y)$' "$cfg"
grep -Fx 'CONFIG_BLK_DEV_INITRD=y' "$cfg"
if gzip -t "$vmlinuz" 2>/dev/null; then gzip -dc "$vmlinuz" > "$K/guest/Image"; else cp "$vmlinuz" "$K/guest/Image"; fi
file "$K/guest/Image" | tee "$K/provenance/kernel-file.txt"
R="$W/init"
mkdir -p "$R"/{bin,dev,proc,sys,tmp}
busybox="$(find "$W/guest" -type f -name busybox -print -quit)"
test -s "$busybox"; install -m 755 "$busybox" "$R/bin/busybox"
for n in sh mount insmod mkdir cat uname poweroff sleep sync ls; do ln -s busybox "$R/bin/$n"; done
mknod -m 600 "$R/dev/console" c 5 1
mknod -m 666 "$R/dev/null" c 1 3
# BinderFS may be integrated into binder_linux or packaged separately.
unpack_module() {
 local module="$1" dest="$2"
 test -s "$module"
 case "$module" in
  *.zst) zstd -dc "$module" > "$dest";;
  *.xz) xz -dc "$module" > "$dest";;
  *.gz) gzip -dc "$module" > "$dest";;
  *) cp "$module" "$dest";;
 esac
 modinfo "$dest" >> "$K/provenance/binder-modinfo.txt"
}
if grep -Fxq 'CONFIG_ANDROID_BINDER_IPC=m' "$cfg"; then
 module="$(find "$W/guest" \( -name 'binder_linux.ko*' -o -name 'binder.ko*' \) -print -quit)"
 unpack_module "$module" "$R/binder.ko"
 test -z "$(modinfo -F depends "$R/binder.ko")"
fi
fsmod="$(find "$W/guest" -name 'binderfs.ko*' -print -quit)"
if [ -n "$fsmod" ]; then
 unpack_module "$fsmod" "$R/binderfs.ko"
 deps="$(modinfo -F depends "$R/binderfs.ko")"
 [[ -z "$deps" || "$deps" = binder_linux || "$deps" = binder ]]
fi
aarch64-linux-gnu-gcc -static -O2 -Wall -Wextra -Werror "$S/binder_probe.c" -o "$R/bin/binder_probe"
cat > "$R/init" <<'INIT'
#!/bin/sh
export PATH=/bin
set -e
trap 'echo CV26_GUEST_FAIL; poweroff -f; while :; do sleep 1; done' EXIT
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t devtmpfs devtmpfs /dev
echo "CV26_GUEST_ARCH $(uname -m)"
test "$(uname -m)" = aarch64
if [ -f /binder.ko ]; then insmod /binder.ko; fi
if [ -f /binderfs.ko ]; then insmod /binderfs.ko; fi
mkdir -p /dev/binderfs
mount -t binder binder /dev/binderfs
/bin/binder_probe
echo CV26_GUEST_BINDER_PASS
sync
trap - EXIT
poweroff -f
while :; do sleep 1; done
INIT
chmod 755 "$R/init"
(cd "$R"; find . -print0 | cpio --null -o --format=newc --owner=0:0 | gzip -1 > "$K/guest/initramfs.cpio.gz")
# Reuse exact already verified host kit; no host package rebuild.
test -d "$O/host-kit"
(cd "$O/host-kit"; sha256sum -c SHA256SUMS)
cp -a "$O/host-kit/." "$K/"
rm "$K/SHA256SUMS"
cp "$S/boot_guest.sh" "$K/"
cp "$S/binder_probe.c" "$K/provenance/"
cp "$S/build_vm.sh" "$S/ubuntu_kernel.sh" "$K/provenance/"
dpkg-query -W -f='${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n' > "$K/provenance/guest-build-package-versions.tsv"
mkdir -p "$K/provenance/copyright"
for f in /usr/share/doc/*/copyright; do
 [ -f "$f" ] || continue
 cp -L "$f" "$K/provenance/copyright/$(basename "$(dirname "$f")").txt"
done
# Actual guest package notices from the extracted original packages.
for f in "$W"/guest/usr/share/doc/*/copyright; do
 [ -f "$f" ] || continue
 cp -L "$f" "$K/provenance/copyright/guest-$(basename "$(dirname "$f")").txt"
done
# Exact source metadata and actual corresponding archives for QEMU, Linux, BusyBox.
qver="$(sed 's/^qemu=//' "$O/host-kit/provenance/source-versions.txt")"
bsource="$(dpkg-deb -f "$bb" Source)"
bver="$(printf '%s' "$bsource" | sed -n 's/^busybox (\(.*\))$/\1/p')"
if [ -z "$bver" ]; then bver="$(dpkg-deb -f "$bb" Version)"; fi
lspec="$(cat "$O/ubuntu-kernel/source-version.txt")"
# Linux binary package can come from linux-signed-arm64; source dependency
# is the same-version linux package. Record source package metadata separately.
cd "$O/source"
for spec in "busybox=$bver"; do
 apt-get source --download-only "$spec"
done
(sha256sum *.dsc *.tar.* > SHA256SUMS)
cp /etc/apt/sources.list.d/debian.sources "$K/provenance/apt-sources.txt"
printf '%s\n' "qemu=$qver" "$lspec" "busybox=$bver" > "$K/provenance/source-versions.txt"
"$K/run-qemu.sh" --version | tee "$K/provenance/qemu-version.txt"
