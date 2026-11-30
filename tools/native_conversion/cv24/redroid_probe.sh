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
# Modern kernel may expose binderfs only. Allocate actual Binder devices using its UAPI.
devices=()
if [ ! -c /dev/binder ] || [ ! -c /dev/hwbinder ] || [ ! -c /dev/vndbinder ]; then
  sudo mkdir -p /dev/cv24-binderfs
  sudo mount -t binder binder /dev/cv24-binderfs
  sudo python3 - <<'PY'
import fcntl,struct,os,stat
with open('/dev/cv24-binderfs/binder-control','rb+',buffering=0) as ctl:
 for name in (b'binder',b'hwbinder',b'vndbinder'):
  existing='/dev/cv24-binderfs/'+name.decode()
  if os.path.exists(existing):
   assert stat.S_ISCHR(os.stat(existing).st_mode), existing
   print(name.decode(),'already allocated by kernel')
   continue
  data=bytearray(struct.pack('=256sII',name,0,0))
  # _IOWR('b', 1, struct binderfs_device), 264 bytes
  fcntl.ioctl(ctl.fileno(),0xC1086201,data,True)
  print(name.decode(),struct.unpack_from('=II',data,256))
PY
  for dev in binder hwbinder vndbinder; do
    test -c "/dev/cv24-binderfs/$dev"
    devices+=(--device "/dev/cv24-binderfs/$dev:/dev/$dev")
  done
  ls -l /dev/cv24-binderfs | tee "$out/binder.txt"
else
  ls -l /dev/{binder,hwbinder,vndbinder} | tee "$out/binder.txt"
fi
cleanup() {
 docker logs --tail 150 "$name" > "$out/container-tail.txt" 2>&1 || true
 docker exec "$name" logcat -d -t 500 > "$out/android-tail.txt" 2>&1 || true
 docker rm -fv "$name" >/dev/null 2>&1 || true
 if mountpoint -q /dev/cv24-binderfs; then sudo umount /dev/cv24-binderfs || true; fi
}
trap cleanup EXIT
docker run -d --name "$name" --privileged --network none --mount type=volume,destination=/data "${devices[@]}" "$image" androidboot.use_memfd=true androidboot.redroid_gpu_mode=guest androidboot.redroid_width=720 androidboot.redroid_height=1280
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
