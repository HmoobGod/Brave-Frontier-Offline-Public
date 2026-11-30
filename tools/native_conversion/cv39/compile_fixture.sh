#!/bin/sh
# Private exact-layout fixture only; never include in an APK.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
kit=$(realpath "$1"); private=$(realpath "$2"); out=$(realpath -m "$3")
B="$kit/apex/com.android.runtime/lib64/bionic"
clang --target=aarch64-linux-android30 -ffreestanding -fno-stack-protector -fPIC -O2 -nostdlib -fuse-ld=lld -Wall -Wextra -Werror -pie -Wl,-z,defs,-z,max-page-size=16384,--dynamic-linker=/system/bin/linker64,-e,_start -I"$private" -I"$here/../cv14" "$here/response_fixture.c" "$here/start.S" -L"$B" -lc -ldl -o "$out"
