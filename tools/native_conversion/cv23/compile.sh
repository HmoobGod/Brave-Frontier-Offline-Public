#!/bin/sh
set -eu
bundle=$(realpath "$1");kit=$(realpath "$2");here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd);out=$3
clang --target=aarch64-linux-android30 -ffreestanding -fno-stack-protector -fPIC -O2 -nostdlib -fuse-ld=lld -pie -Wl,-z,defs,-z,max-page-size=16384,-dynamic-linker=/system/bin/linker64,-e,_start -I"$bundle" "$here/coresident_wire.c" "$here/start.S" -L"$kit/apex/com.android.runtime/lib64/bionic" -ldl -lc -o "$out"
