#!/bin/bash
# Portable host QEMU only. Independent of the guest image.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
K=/out/host-kit
mkdir -p "$K"/{bin,lib,modules,share,provenance/copyright} /out/qemu-source
sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/debian.sources
apt-get update -qq
apt-get install -y --no-install-recommends qemu-system-arm qemu-utils
for n in qemu-system-aarch64 qemu-img; do cp -L "/usr/bin/$n" "$K/bin/$n"; done
cp -aL /usr/share/qemu/. "$K/share/"
if [ -d /usr/lib/x86_64-linux-gnu/qemu ]; then
 find /usr/lib/x86_64-linux-gnu/qemu -maxdepth 1 -name '*.so' -exec cp -L '{}' "$K/modules/" \;
fi
for p in "$K"/bin/* "$K"/modules/*.so; do
 [ -f "$p" ] || continue
 ldd "$p" > /tmp/cv26-ldd
 ! grep -q 'not found' /tmp/cv26-ldd
 awk '/=> \// {print $3} /^[[:space:]]*\// {print $1}' /tmp/cv26-ldd | while read -r lib; do cp -L "$lib" "$K/lib/$(basename "$lib")"; done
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
dpkg-query -W -f='${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n' > "$K/provenance/installed-package-versions.tsv"
for f in /usr/share/doc/*/copyright; do
 [ -f "$f" ] || continue
 cp -L "$f" "$K/provenance/copyright/$(basename "$(dirname "$f")").txt"
done
cp /etc/apt/sources.list.d/debian.sources "$K/provenance/apt-sources.txt"
cp /src/host_only.sh "$K/provenance/"
qver="$(dpkg-query -W -f='${source:Version}' qemu-system-arm)"
cd /out/qemu-source
apt-get source --download-only "qemu=$qver"
sha256sum *.dsc *.tar.* > SHA256SUMS
echo "qemu=$qver" > "$K/provenance/source-versions.txt"
"$K/run-qemu.sh" --version | tee "$K/provenance/qemu-version.txt"
"$K/run-qemu.sh" -machine help | grep -E '^virt[[:space:]]'
