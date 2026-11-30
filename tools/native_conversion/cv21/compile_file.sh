#!/bin/sh
set -eu
bundle=$(realpath "$1"); kit=$(realpath "$2"); here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd); output=$3
clang --target=aarch64-linux-android30 -DBF_FREESTANDING_ANDROID -ffreestanding -fno-stack-protector -fPIC -O2 -nostdlib -fuse-ld=lld -pie -Wl,-z,defs,-z,max-page-size=16384,--dynamic-linker=/system/bin/linker64,-e,_start -I"$bundle" "$here/file_probe.c" "$here/file_delivery.c" "$here/start.S" -L"$bundle" -L"$kit/apex/com.android.runtime/lib64/bionic" -lbfbridge -lc -o "$output"
