#!/usr/bin/env bash
# Creates a Capacitor Android project around the web build. Usage: platform/android/prepare.sh <web-build-dir> <work-dir>
# Needs node, JDK 21 and the Android SDK (preinstalled on GitHub runners).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; WEB="$(cd "$1" && pwd)"; mkdir -p "$2"; cd "$2"
cp "$HERE/package.json" "$HERE/capacitor.config.json" .; mkdir -p www; cp -r "$WEB/." www/
npm install --no-audit --no-fund; npx cap add android
M=android/app/src/main; python3 - "$M/AndroidManifest.xml" <<'PY'
import re, sys
p = sys.argv[1]; s = open(p).read()
s = s.replace('android:launchMode="singleTask"', 'android:launchMode="singleTask"\n            android:screenOrientation="sensorLandscape"', 1)
s = re.sub(r'\s*<uses-permission android:name="android.permission.INTERNET" />', '', s)  # the game is offline; see production/platforms/android/data-safety.md
s = s.replace('<application', '<application\n        android:isGame="true"\n        android:appCategory="game"', 1)
open(p, 'w').write(s)
PY
cp "$HERE/MainActivity.java" "$(find android/app/src/main/java -name MainActivity.java)"
for d in mdpi:48 hdpi:72 xhdpi:96 xxhdpi:144 xxxhdpi:192; do s=${d#*:}; for n in ic_launcher ic_launcher_round; do python3 -c "from PIL import Image;import sys;Image.open(sys.argv[1]).convert('RGB').resize((int(sys.argv[2]),)*2,Image.LANCZOS).save(sys.argv[3])" "$HERE/../desktop/icon.png" "$s" "$M/res/mipmap-${d%:*}/$n.png"; done; done
rm -rf "$M/res/mipmap-anydpi-v26"
