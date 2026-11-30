#!/bin/bash
set -euo pipefail
p="$(cd "$(dirname "$0")" && pwd)"
out="$1"
test ! -e "$out"
# No virtual NIC, no shared host directory, no port forwarding, no game data.
timeout 180 "$p/run-qemu.sh" -machine virt,gic-version=3 -cpu cortex-a72 -accel tcg,thread=multi -smp 2 -m 512 -nodefaults -nographic -serial stdio -monitor none -nic none -no-reboot -kernel "$p/guest/Image" -initrd "$p/guest/initramfs.cpio.gz" -append 'console=ttyAMA0 rdinit=/init panic=-1' > "$out" 2>&1
grep -F 'CV26_GUEST_ARCH aarch64' "$out"
for n in binder hwbinder vndbinder; do grep -F "CV26_BINDER_NODE $n protocol=8" "$out"; done
grep -F 'CV26_GUEST_BINDER_PASS' "$out"
! grep -Fq 'CV26_GUEST_FAIL' "$out"
