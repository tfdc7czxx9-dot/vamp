#!/usr/bin/env bash
# Creates a Capacitor iOS project around the web build. Usage: platform/ios/prepare.sh <web-build-dir> <work-dir>
# Needs macOS with Xcode, CocoaPods and node. Open <work-dir>/ios/App/App.xcworkspace to sign and archive.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; WEB="$(cd "$1" && pwd)"; mkdir -p "$2"; cd "$2"
cp "$HERE/package.json" "$HERE/capacitor.config.json" .; mkdir -p www; cp -R "$WEB/." www/
npm install --no-audit --no-fund; npx cap add ios
cp "$HERE/../desktop/icon.png" ios/App/App/Assets.xcassets/AppIcon.appiconset/AppIcon-512@2x.png
python3 - ios/App/App/Info.plist <<'PY'
import plistlib, sys
p = sys.argv[1]
with open(p, 'rb') as f: d = plistlib.load(f)
land = ['UIInterfaceOrientationLandscapeLeft', 'UIInterfaceOrientationLandscapeRight']
d['UISupportedInterfaceOrientations'] = land
d['UISupportedInterfaceOrientations~ipad'] = land
d['UIRequiresFullScreen'] = True
d['UIStatusBarHidden'] = True
d['UIViewControllerBasedStatusBarAppearance'] = False
d['LSApplicationCategoryType'] = 'public.app-category.games'
d['ITSAppUsesNonExemptEncryption'] = False  # the game is offline and contains no encryption of its own
with open(p, 'wb') as f: plistlib.dump(d, f)
PY
