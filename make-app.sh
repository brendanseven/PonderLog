#!/bin/bash
# Builds PonderLog.app. Rerun after moving this folder or upgrading Python to a new minor version (e.g. 3.15 -> 3.16).
set -euo pipefail
cd "$(dirname "$0")"
DIR="$PWD"
PYCONFIG=/opt/homebrew/opt/python@3.15/bin/python3.15-config

[ -x .venv/bin/python ] || { /opt/homebrew/opt/python@3.15/bin/python3.15 -m venv .venv; .venv/bin/pip install -q pywebview; }
SITE=$(.venv/bin/python -c "import site; print(site.getsitepackages()[0])")

rm -rf PonderLog.app
mkdir -p PonderLog.app/Contents/{MacOS,Resources}
cp icon.icns PonderLog.app/Contents/Resources/
clang launcher.c -o PonderLog.app/Contents/MacOS/PonderLog \
  -DPROJECT_DIR="\"$DIR\"" -DSITE_PACKAGES="\"$SITE\"" \
  $($PYCONFIG --cflags --embed) $($PYCONFIG --ldflags --embed) -Wno-unused-parameter
cat > PonderLog.app/Contents/Info.plist <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>PonderLog</string>
  <key>CFBundleExecutable</key><string>PonderLog</string>
  <key>CFBundleIconFile</key><string>icon</string>
  <key>CFBundleIdentifier</key><string>local.ponderlog</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
EOF
echo "Built $DIR/PonderLog.app"
