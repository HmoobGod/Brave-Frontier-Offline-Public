#!/bin/sh
# Generate two private trap-only markers and compile a read-only audit. Never package markers.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
kit=$(realpath "$1"); plan=$(realpath "$2"); dest=$(realpath -m "$3")
mkdir -p "$dest"
B="$kit/apex/com.android.runtime/lib64/bionic"
clang --target=aarch64-linux-android30 -ffreestanding -fno-stack-protector -fPIC -O2 -nostdlib -fuse-ld=lld -pie -Wl,-z,defs,-z,max-page-size=16384,--dynamic-linker=/system/bin/linker64,-e,_start "$here/binding_audit.c" "$here/start.S" -L"$B" -lc -ldl -o "$dest/audit"
for mode in ordinary global; do
 flag=; [ "$mode" = global ] && flag=-Wl,-z,global
 clang --target=aarch64-linux-android30 -nostdlib -fuse-ld=lld -shared -Wl,-z,defs,-z,max-page-size=16384,-soname,libmarker_$mode.so $flag "$plan/private-marker.S" -o "$dest/libmarker_$mode.so"
done
