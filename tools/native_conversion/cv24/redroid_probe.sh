#!/usr/bin/env bash
# On an isolated throwaway ARM64 runner or dedicated private ARM64 test host.
# This script boots only a pinned public OS image, and never mounts host files or publishes ADB.
set -euo pipefail
test "$(uname -m)" = aarch64
out="$(realpath -m "$1")"
mkdir -p "$out"
name="cv24-redroid-${GITHUB_RUN_ID:-$$}"
image=redroid/redroid@sha256:a6c464bbedcf1dcb67dbf91f329fbb19bee5b50631f0ca6bda6ed7c41b0e64e2
docker pull --platform linux/arm64 "$image"
docker image inspect --format '{{.Architecture}} {{json .RepoDigests}}' "$image" | tee "$out/image.txt"
sudo modprobe binder_linux devices=binder,hwbinder,vndbinder
ls -l /dev/{binder,hwbinder,vndbinder} | tee "$out/binder.txt"
cleanup() {
 docker logs --tail 150 "$name" > "$out/container-tail.txt" 2>&1 || true
 docker exec "$name" logcat -d -t 500 > "$out/android-tail.txt" 2>&1 || true
 docker rm -fv "$name" >/dev/null 2>&1 || true
}
trap cleanup EXIT
docker run -d --name "$name" --privileged --network none "$image" androidboot.use_memfd=true androidboot.redroid_gpu_mode=guest androidboot.redroid_width=720 androidboot.redroid_height=1280
test "$(docker inspect --format '{{.HostConfig.NetworkMode}}' "$name")" = none
docker inspect --format '{{json .NetworkSettings.Networks}}' "$name" > "$out/network.json"
docker exec "$name" ip -o link show > "$out/interfaces.txt"
docker exec "$name" ip route show > "$out/routes.txt"
! grep -q '^default' "$out/routes.txt"
test "$(wc -l < "$out/interfaces.txt")" -eq 1
grep -q 'lo:' "$out/interfaces.txt"
for i in $(seq 1 120); do
  boot="$(docker exec "$name" getprop sys.boot_completed 2>/dev/null | tr -d '\r' || true)"
  if [ "$boot" = 1 ]; then break; fi
  if [ "$(docker inspect --format '{{.State.Running}}' "$name")" != true ]; then exit 4; fi
  sleep 2
done
test "$(docker exec "$name" getprop sys.boot_completed | tr -d '\r')" = 1
docker exec "$name" getprop ro.product.cpu.abilist > "$out/abis.txt"
grep -q arm64-v8a "$out/abis.txt"
docker exec "$name" getprop ro.build.version.sdk > "$out/sdk.txt"
docker exec "$name" getprop ro.build.fingerprint > "$out/fingerprint.txt"
docker exec "$name" pm path com.android.settings > "$out/package.txt"
docker exec "$name" am start -W -a android.settings.SETTINGS > "$out/activity.txt"
grep -q 'Status: ok' "$out/activity.txt"
docker exec "$name" dumpsys SurfaceFlinger --list > "$out/layers.txt"
test -s "$out/layers.txt"
docker exec "$name" screencap -p > "$out/settings.png"
python3 - "$out/settings.png" <<'PY'
import sys,struct
with open(sys.argv[1],'rb') as f:
 b=f.read(24)
assert b[:8]==b'\x89PNG\r\n\x1a\n'
w,h=struct.unpack('>II',b[16:24])
assert w>0 and h>0
print('stock Android screenshot',w,h)
PY
echo 'PASS: native ARM64 full Android boot, stock Settings Activity and SurfaceFlinger, loopback only. No original client or game files.' > "$out/STATUS.txt"
