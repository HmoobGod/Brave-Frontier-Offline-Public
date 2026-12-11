#!/usr/bin/env bash
set -euo pipefail
w="${1:?workspace}"
printf 'no\n' | avdmanager create avd --force --name cv85probe --package 'system-images;android-35;google_apis;x86_64' --device pixel_2
"$ANDROID_HOME/emulator/emulator" -avd cv85probe -no-window -no-audio -no-boot-anim -no-snapshot -wipe-data -gpu swiftshader_indirect -partition-size 8192 > "$w/evidence/emulator.log" 2>&1 &
trap 'adb emu kill || true' EXIT
timeout 300 adb wait-for-device
for i in $(seq 1 150); do [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ] && break; sleep 2; done
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1
adb shell getprop ro.build.version.sdk | tee "$w/evidence/api.txt"
adb shell getprop ro.product.cpu.abi | tee "$w/evidence/abi.txt"
adb shell df -h /data | tee "$w/evidence/storage.txt"
adb shell cmd connectivity airplane-mode enable
adb shell svc wifi disable
adb shell settings get global airplane_mode_on | tee "$w/evidence/airplane.txt"
grep -qx '1' "$w/evidence/airplane.txt"
timeout 600 adb install --streaming "$w/signed.apk" | tee "$w/evidence/install.txt"
grep -qx 'Success' "$w/evidence/install.txt"
package=org.bravefrontier.cv85probe
activity="$package/org.bravefrontier.cv29activity.ProvisionProbe"
run(){
  local phase="$1" expected="$2" reopen="$3"
  adb logcat -c
  adb shell am start -W -n "$activity" --ez reopen "$reopen" | tee "$w/evidence/launch-$phase.txt"
  for i in $(seq 1 120); do
    adb logcat -d -s CV85Provision:I '*:S' > "$w/evidence/$phase.txt"
    if grep -q 'FAIL synthetic Android probe' "$w/evidence/$phase.txt"; then cat "$w/evidence/$phase.txt"; return 1; fi
    if grep -q "$expected" "$w/evidence/$phase.txt"; then break; fi
    sleep 1
  done
  cat "$w/evidence/$phase.txt"
  grep -q 'PASS actual Android package archive signature' "$w/evidence/$phase.txt"
  grep -q "$expected" "$w/evidence/$phase.txt"
}
run first 'PASS FIRST_RUN' false
adb shell pidof "$package" | tee "$w/evidence/pid-first.txt"
adb shell am force-stop "$package"
test -z "$(adb shell pidof "$package" || true)"
run reopen 'PASS COLD_REOPEN' true
adb shell pidof "$package" | tee "$w/evidence/pid-reopen.txt"
! cmp -s "$w/evidence/pid-first.txt" "$w/evidence/pid-reopen.txt"
printf 'Synthetic Android framework provisioning and cold SQLite reopen PASS; no original client or actual gameplay.\n' > "$w/evidence/RESULT.txt"
