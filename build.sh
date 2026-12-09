#!/bin/bash
# Installs Acar: builds Acar.app, starts it at login, and (re)starts it now. Run it again after any change.
set -e; cd "$(dirname "$0")"
# Stable failure codes let the updater report the step without sending build output.
FAILURE=60   # prepare
STAGE=
trap 'result=$?; [ -z "$STAGE" ] || rm -rf "$STAGE"; [ "$result" -eq 0 ] || exit "$FAILURE"' EXIT
VERSION=$(tr -d '\n' < VERSION)
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Invalid VERSION: $VERSION"; exit 1; }
IFS=. read -r VERSION_MAJOR VERSION_MINOR VERSION_PATCH <<< "$VERSION"
(( VERSION_MINOR < 1000 && VERSION_PATCH < 1000 )) || { echo "VERSION components must be below 1000"; exit 1; }
BUILD=$((VERSION_MAJOR * 1000000 + VERSION_MINOR * 1000 + VERSION_PATCH))
COMMIT=$(git rev-parse HEAD 2>/dev/null || echo unknown)
[ "$(sw_vers -productVersion | cut -d. -f1)" -ge 26 ] || { echo "Acar needs macOS 26 or later (it uses Apple's new on-device speech)."; exit 1; }
xcode-select -p >/dev/null 2>&1 || { echo "Needs Apple's command line tools. Run: xcode-select --install   then run ./build.sh again."; exit 1; }
command -v python3 >/dev/null || { echo "Acar needs Python 3. Install it, then run ./build.sh again."; exit 1; }
command -v claude >/dev/null || [ -x ~/.local/bin/claude ] || echo "Note: Claude Code is not installed yet. Acar's setup window can install it, or you can pick Codex, Devin or Pi."
STAGE=$(mktemp -d)
# A compiler error must leave the installed app and its resources alone.
FAILURE=61   # compile
swiftc -O -target "$(uname -m)-apple-macos26.0" Acar.swift -o "$STAGE/Acar"
FAILURE=64   # package
APP="$STAGE/Acar.app"   # stage resources and signing before replacing the installed app
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources/ui"
cp acar.py "$APP/Contents/Resources/"
cp ui/*.html ui/*.js ui/*.css "$APP/Contents/Resources/ui/"
cp ui/AppIcon.icns "$APP/Contents/Resources/"
cat > "$APP/Contents/Info.plist" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleIdentifier</key><string>com.acar.app</string>
<key>CFBundleName</key><string>Acar</string>
<key>CFBundleExecutable</key><string>Acar</string>
<key>CFBundleVersion</key><string>$BUILD</string>
<key>CFBundleShortVersionString</key><string>$VERSION</string>
<key>AcarCommit</key><string>$COMMIT</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleIconFile</key><string>AppIcon</string>
<key>AcarSource</key><string>$(pwd)</string>
<key>LSUIElement</key><true/>
<key>NSMicrophoneUsageDescription</key><string>Acar listens when you use its shortcut or microphone button.</string>
<key>NSAppleEventsUsageDescription</key><string>Acar controls apps like Finder, Chrome and Music when you ask it to.</string>
<key>NSCalendarsFullAccessUsageDescription</key><string>Acar reads your calendar, adds events you request, and asks before moving or deleting existing events. Calendar details are sent to your chosen AI model.</string>
<key>NSSpeechRecognitionUsageDescription</key><string>Acar turns your words into text on this Mac.</string>
</dict></plist>
P
mv "$STAGE/Acar" "$APP/Contents/MacOS/Acar"
# With a code-signing identity named "Acar Local Signing" in the keychain, macOS keeps permissions across
# rebuilds and auto-updates; ad hoc signing would ask for every permission again after each one. So make it once.
# codesign may use a key without a password prompt only if the key's partition list has "apple:", and setting that needs
# the keychain's password. A prompt hangs or fails every background update, so the key lives in Acar's own keychain,
# whose password this script knows. A login-keychain key from older builds stays only if it already allows codesign.
FAILURE=62   # sign
KC=~/Library/Keychains/acar-signing.keychain-db
KCPW=~/.config/acar/signing.key   # the keychain's password: random per install, never a fixed string in this file
identity() { security find-identity -p codesigning "$@" | awk '/Acar Local Signing/{print $2; exit}'; }
keychain_password() {
  if [ ! -s "$KCPW" ]; then
    mkdir -p "$(dirname "$KCPW")" || return 1
    ( umask 077; /usr/bin/openssl rand -hex 24 | tr -d '\n' > "$KCPW" ) || return 1
  fi
  cat "$KCPW"
}
make_keychain() {   # a fresh keychain and signing identity, so permissions survive rebuilds; fails quietly: ad hoc still works
  PW=$(keychain_password) || return 0
  K=$(mktemp -d)
  /usr/bin/openssl req -x509 -newkey rsa:2048 -nodes -days 7300 -subj "/CN=Acar Local Signing" -addext "extendedKeyUsage=critical,codeSigning" \
    -addext "keyUsage=critical,digitalSignature" -keyout "$K/k.pem" -out "$K/c.pem" 2>/dev/null &&
  /usr/bin/openssl pkcs12 -export -inkey "$K/k.pem" -in "$K/c.pem" -out "$K/a.p12" -passout "pass:$PW" 2>/dev/null &&
  security create-keychain -p "$PW" "$KC" && security set-keychain-settings "$KC" &&
  security import "$K/a.p12" -k "$KC" -P "$PW" -T /usr/bin/codesign >/dev/null 2>&1 &&
  security set-key-partition-list -S apple-tool:,apple: -s -k "$PW" "$KC" >/dev/null 2>&1 ||
    { security delete-keychain "$KC" 2>/dev/null || true; rm -f "$KCPW" || true; }
  rm -rf "$K"
}
# A valid Apple Development or Developer ID certificate (Xcode makes one for a signed-in Apple ID) is the steadiest choice:
# trusted, so codesign finds it in the login keychain without Acar's own keychain, and permissions survive every rebuild.
# A revoked one still lists as valid, but macOS kills what it signed (and may remove the app): sign a copy of true with each
# candidate and keep the first whose copy runs.
DEV=
for c in $(security find-identity -v -p codesigning 2>/dev/null | awk '/"(Developer ID Application|Apple Development): /{print $2}'); do
  cp /usr/bin/true "$STAGE/probe" && codesign -s "$c" --force "$STAGE/probe" 2>/dev/null && "$STAGE/probe" 2>/dev/null && { DEV=$c; break; }
done
rm -f "$STAGE/probe"
ID=
[ -n "$DEV" ] || [ -e "$KC" ] || { ID=$(identity); [ -z "$ID" ] || security dump-keychain -a 2>/dev/null |
  awk '/^keychain:/{k=0} /description: a\.p12$/{k=1} k && /description: (.*, )?apple:/{f=1} END{exit !f}' || ID=; }
if [ -z "$DEV" ] && [ -z "$ID" ]; then
  [ -e "$KC" ] || make_keychain
  if [ -e "$KC" ]; then
    PW=$(keychain_password) || PW=
    if [ -n "$PW" ] && security unlock-keychain -p "$PW" "$KC" 2>/dev/null; then   # it locks again at every restart
      ID=$(identity "$KC")
    else   # the password file is gone or stale: start over rather than fail every rebuild
      security delete-keychain "$KC" 2>/dev/null || true
      rm -f "$KCPW" || true
    fi
  fi
fi
# The keychain is named to codesign, never added to the user's search list: that list stays theirs.
if [ -n "$DEV" ]; then codesign -s "$DEV" --force "$APP"
elif [ -e "$KC" ] && [ -n "$ID" ]; then codesign -s "$ID" --force --keychain "$KC" "$APP" || codesign -s - --force "$APP"   # an untrusted self-made key: ad hoc rather than no app
else codesign -s "${ID:--}" --force "$APP"; fi
# Remove quarantine so Gatekeeper doesn't block on first run
xattr -cr "$APP"
FAILURE=63   # install
DEST=~/Applications/Acar.app
mkdir -p "$(dirname "$DEST")"
[ ! -e "$DEST" ] || mv "$DEST" "$STAGE/previous.app"
if ! mv "$APP" "$DEST"; then
  [ ! -e "$STAGE/previous.app" ] || mv "$STAGE/previous.app" "$DEST"
  exit 1
fi
APP="$DEST"
# register with macOS, or System Settings can't list it for permissions
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$APP"
AGENT=~/Library/LaunchAgents/com.acar.app.plist   # starts at login, restarts if it crashes (Quit stays quit)
mkdir -p ~/Library/LaunchAgents ~/.config/acar
cat > "$AGENT" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>com.acar.app</string>
<key>ProgramArguments</key><array><string>$APP/Contents/MacOS/Acar</string></array>
<key>RunAtLoad</key><true/>
<key>KeepAlive</key><dict><key>SuccessfulExit</key><false/></dict>
<key>StandardErrorPath</key><string>$HOME/.config/acar/app.err</string>
</dict></plist>
P
[ -n "$ACAR_NO_RESTART" ] && exit 0   # the app's own updater restarts it when idle
# Reload the job so launchd refreshes its executable signing requirement after a rebuild.
launchctl bootout gui/$(id -u)/com.acar.app 2>/dev/null || true
pkill -f "$APP/Contents/MacOS/Acar$" 2>/dev/null && sleep 1   # stop a copy opened by hand too
# bootout can return before the job has finished unloading.
launchctl bootstrap gui/$(id -u) "$AGENT" 2>/dev/null || { sleep 1; launchctl bootstrap gui/$(id -u) "$AGENT" 2>/dev/null || {
  echo "Could not add Acar to Login Items; opening it directly instead."
  open "$APP"
}; }
echo "Acar is running. Hold Control+Option+Space and talk."
