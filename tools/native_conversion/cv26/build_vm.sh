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
apt-get install -y --no-install-recommends qemu-system-arm qemu-utils cpio kmod gzip xz-utils zstd binutils gcc-aarch64-linux-gnu libc6-dev-arm64-cross ca-certificates python3 file
cd "$W/debs"
apt-get download linux-image-arm64:arm64 busybox-static:arm64
meta="$(find . -name 'linux-image-arm64_*.deb' -print -quit)"
test -n "$meta"
kernel="$(dpkg-deb -f "$meta" Depends | grep -oE 'linux-image-[0-9][A-Za-z0-9.+~-]*-arm64' | head -1)"
test -n "$kernel"
apt-get download "$kernel:arm64"
image="$(find . -name "$kernel"'_*.deb' -print -quit)"
bb="$(find . -name 'busybox-static_*.deb' -print -quit)"
test -s "$image"; test -s "$bb"
sha256sum *.deb > "$K/provenance/guest-packages.sha256"
for p in "$image" "$bb" "$meta"; do dpkg-deb -f "$p" >> "$K/provenance/guest-packages.txt"; done
dpkg-deb -x "$image" "$W/guest"
dpkg-deb -x "$bb" "$W/guest"
cfg="$(find "$W/guest/boot" -name 'config-*' -print -quit)"
vmlinuz="$(find "$W/guest/boot" -name 'vmlinuz-*' -print -quit)"
test -s "$cfg"; test -s "$vmlinuz"
cp "$cfg" "$K/guest/kernel.config"
grep -E '^CONFIG_ANDROID_BINDER_IPC=(m|y)$' "$cfg"
grep -Fx 'CONFIG_ANDROID_BINDERFS=y' "$cfg"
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
if grep -Fxq 'CONFIG_ANDROID_BINDER_IPC=m' "$cfg"; then
 module="$(find "$W/guest" -name 'binder_linux.ko*' -print -quit)"
 test -s "$module"
 test -z "$(modinfo -F depends "$module")"
 case "$module" in
  *.zst) zstd -dc "$module" > "$R/binder.ko";;
  *.xz) xz -dc "$module" > "$R/binder.ko";;
  *.gz) gzip -dc "$module" > "$R/binder.ko";;
  *) cp "$module" "$R/binder.ko";;
 esac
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
if [ -f /binder.ko ]; then insmod /binder.ko devices=binder,hwbinder,vndbinder; fi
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
# Retain executable, its dependency closure, firmware and modules, without
# installing host packages in the private sandbox. Same Debian release.
for n in qemu-system-aarch64 qemu-img; do cp -L "/usr/bin/$n" "$K/bin/$n"; done
cp -aL /usr/share/qemu/. "$K/share/"
if [ -d /usr/lib/x86_64-linux-gnu/qemu ]; then
  find /usr/lib/x86_64-linux-gnu/qemu -maxdepth 1 -name '*.so' -exec cp -L '{}' "$K/modules/" \;
fi
for p in "$K"/bin/* "$K"/modules/*.so; do
 [ -f "$p" ] || continue
 ldd "$p" > "$W/ldd"
 ! grep -q 'not found' "$W/ldd"
 awk '/=> \// {print $3} /^\s*\// {print $1}' "$W/ldd" | while read -r lib; do cp -L "$lib" "$K/lib/$(basename "$lib")"; done
done
cp -L /lib64/ld-linux-x86-64.so.2 "$K/lib/"
cat > "$K/run-qemu.sh" <<'RUN'
#!/bin/sh
set -eu
p=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export QEMU_MODULE_DIR="$p/modules"
exec "$p/lib/ld-linux-x86-64.so.2" --library-path "$p/lib" "$p/bin/qemu-system-aarch64" -L "$p/share" "$@"
RUN
chmod 755 "$K/run-qemu.sh"
cp "$S/boot_guest.sh" "$K/"
cp "$S/binder_probe.c" "$K/provenance/"
cp "$S/build_vm.sh" "$K/provenance/"
dpkg-query -W -f='${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n' > "$K/provenance/installed-package-versions.tsv"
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
qver="$(dpkg-query -W -f='${source:Version}' qemu-system-arm)"
lver="$(dpkg-deb -f "$image" Version)"
bver="$(dpkg-deb -f "$bb" Version)"
# Linux binary package can come from linux-signed-arm64; source dependency
# is the same-version linux package. Record source package metadata separately.
cd "$O/source"
for spec in "qemu=$qver" "linux=$lver" "busybox=$bver"; do
 apt-get source --download-only "$spec"
done
(sha256sum *.dsc *.tar.* > SHA256SUMS)
cp /etc/apt/sources.list.d/debian.sources "$K/provenance/apt-sources.txt"
printf '%s\n' "qemu=$qver" "linux=$lver" "busybox=$bver" > "$K/provenance/source-versions.txt"
"$K/run-qemu.sh" --version | tee "$K/provenance/qemu-version.txt"
