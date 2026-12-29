#!/usr/bin/env bash
set -euo pipefail
export PATH="$ANDROID_HOME/platform-tools:$PATH"
mkdir -p artifacts/screenshots

APK="app/build/outputs/apk/debug/app-debug.apk"
adb wait-for-device
adb install -r "$APK" | tee /tmp/adb-install.txt
grep -q "Success" /tmp/adb-install.txt

adb logcat -c
adb shell am force-stop app.devtab
adb shell am start -W -n app.devtab/.MainActivity | tee /tmp/am-start.txt
sleep 8
PID1=$(adb shell pidof app.devtab | tr -d '\r')
[ -n "$PID1" ] || { echo "App process not running after first launch"; exit 1; }
adb exec-out screencap -p > artifacts/screenshots/phase0-projects.png

# Tap the row containing project code 7041 via UIAutomator bounds to open the project.
adb shell uiautomator dump /sdcard/devtab-ui.xml >/dev/null
adb pull /sdcard/devtab-ui.xml /tmp/devtab-ui.xml >/dev/null
python3 - <<'PY'
import re, subprocess
xml = open('/tmp/devtab-ui.xml', encoding='utf-8').read()
bounds = None
for tag in re.findall(r'<node\b[^>]*>', xml):
    if 'text="7041"' in tag:
        m = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', tag)
        if m:
            bounds = list(map(int, m.groups()))
            break
if not bounds:
    raise SystemExit('Could not find code 7041 in UI hierarchy')
x1, y1, x2, y2 = bounds
subprocess.run(['adb', 'shell', 'input', 'tap', str((x1 + x2) // 2), str((y1 + y2) // 2)], check=True)
PY
sleep 5
PID2=$(adb shell pidof app.devtab | tr -d '\r')
[ -n "$PID2" ] || { echo "App process not running after opening project"; exit 1; }
adb exec-out screencap -p > artifacts/screenshots/phase0-project-open.png

# Cold restart check: force-stop then open again and verify no crash and process alive.
adb shell am force-stop app.devtab
adb logcat -c
adb shell am start -W -n app.devtab/.MainActivity >/tmp/am-start-2.txt
sleep 8
PID3=$(adb shell pidof app.devtab | tr -d '\r')
[ -n "$PID3" ] || { echo "App process not running after cold restart"; exit 1; }

adb logcat -d > /tmp/devtab-logcat.txt
if grep -q "FATAL EXCEPTION" /tmp/devtab-logcat.txt; then
  grep -A 20 "FATAL EXCEPTION" /tmp/devtab-logcat.txt
  exit 1
fi

python3 - <<'PY'
for p in ['artifacts/screenshots/phase0-projects.png', 'artifacts/screenshots/phase0-project-open.png']:
    data = open(p, 'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n', f'Not a PNG: {p}'
    assert len(data) > 20000, f'Screenshot suspiciously small: {p} ({len(data)} bytes)'
print('PNG screenshots verified')
PY

{
  echo "First PID: $PID1"
  echo "After tap PID: $PID2"
  echo "Cold restart PID: $PID3"
  cat /tmp/am-start.txt
  adb shell dumpsys package app.devtab | grep -E 'versionCode|versionName|minSdk|targetSdk' || true
} > artifacts/emulator-smoke.txt
echo "Emulator smoke test passed"
