#!/bin/sh
# Independent exact local server probe, not a playable app or original client.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
kit=$(realpath "$1"); out=$(realpath -m "$2"); B="$kit/apex/com.android.runtime/lib64/bionic"
clang --target=aarch64-linux-android30 -mno-outline-atomics -ffreestanding -fno-stack-protector -fPIC -O2 -nostdlib -fuse-ld=lld -Wall -Wextra -Werror -pie -Wl,-z,defs,-z,max-page-size=16384,--dynamic-linker=/system/bin/linker64,-e,_start -I"$here/../cv14" "$here/terms_probe.c" "$here/start.S" -L"$B" -lc -ldl -o "$out"
