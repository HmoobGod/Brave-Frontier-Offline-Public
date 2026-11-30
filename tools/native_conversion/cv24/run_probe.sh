#!/usr/bin/env bash
set -euo pipefail
sdk="${ANDROID_HOME:?}"
apk="$(realpath "$1")"
out="$(realpath -m "$2")"
mkdir -p "$out"
ns="cv24-$GITHUB_RUN_ID"
me="$(id -un)"
run() { sudo ip netns exec "$ns" sudo -u "$me" env HOME="$HOME" ANDROID_HOME="$sdk" ANDROID_SDK_ROOT="$sdk" PATH="$sdk/platform-tools:$sdk/emulator:$PATH" "$@"; }
sudo ip netns add "$ns"
cleanup() { run adb -s emulator-5554 emu kill >/dev/null 2>&1 || true; run adb kill-server >/dev/null 2>&1 || true; sudo ip netns del "$ns" || true; }
trap cleanup EXIT
sudo ip netns exec "$ns" ip link set lo up
sudo ip netns exec "$ns" ip -j link show > "$out/network-links.json"
sudo ip netns exec "$ns" ip -j route show table all > "$out/network-routes.json"
python3 - "$out" <<'PY'
import json,sys,pathlib
p=pathlib.Path(sys.argv[1])
assert [x['ifname'] for x in json.loads((p/'network-links.json').read_text())]==['lo']
assert not any(x.get('dev')!='lo' for x in json.loads((p/'network-routes.json').read_text()))
PY
run adb start-server
run emulator -avd cv24 -port 5554 -no-window -no-snapshot -no-audio -no-boot-anim -camera-back none -camera-front none -gpu swiftshader_indirect -accel on > "$out/emulator.log" 2>&1 &
timeout 240 sudo ip netns exec "$ns" sudo -u "$me" env HOME="$HOME" "$sdk/platform-tools/adb" -s emulator-5554 wait-for-device
for i in $(seq 1 150); do
 if [ "$(run adb -s emulator-5554 shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; then break; fi
 sleep 2
done
adb_local() { run adb -s emulator-5554 "$@"; }
test "$(adb_local shell getprop sys.boot_completed | tr -d '\r')" = 1
adb_local shell getprop ro.product.cpu.abilist > "$out/abis.txt"
adb_local shell getprop ro.dalvik.vm.native.bridge > "$out/native-bridge.txt"
grep -q arm64-v8a "$out/abis.txt"
adb_local shell input keyevent 82
adb_local install "$apk"
adb_local shell dumpsys package org.bravefrontier.cv24probe > "$out/package.txt"
grep -q 'primaryCpuAbi=arm64-v8a' "$out/package.txt"
adb_local logcat -c
adb_local shell am start -W -n org.bravefrontier.cv24probe/.ProbeActivity > "$out/activity.txt"
wait_marker() {
 for i in $(seq 1 45); do
   adb_local logcat -d -s CV24:I AndroidRuntime:E '*:S' > "$out/lifecycle.txt"
   if grep -q "$1" "$out/lifecycle.txt"; then return 0; fi
   sleep 2
 done
 return 1
}
wait_marker JNI_ARM64_BRIDGE_COLD_PASS
wait_marker ARM64_GL_FRAME_PASS
adb_local shell input keyevent 3
wait_marker ACTIVITY_PAUSE
adb_local shell am start -W -n org.bravefrontier.cv24probe/.ProbeActivity >> "$out/activity.txt"
for i in $(seq 1 30); do
 adb_local logcat -d -s CV24:I AndroidRuntime:E '*:S' > "$out/lifecycle.txt"
 if [ "$(grep -c ACTIVITY_RESUME "$out/lifecycle.txt")" -ge 2 ]; then break; fi
 sleep 2
done
test "$(grep -c ACTIVITY_RESUME "$out/lifecycle.txt")" -ge 2
! grep -q 'FATAL EXCEPTION' "$out/lifecycle.txt"
echo 'PASS: independent ARM64 translated JNI/GL and real Activity; exact bridge cold only; no original client or game data.' > "$out/STATUS.txt"
