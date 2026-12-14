#!/bin/sh
# ae/ext 를 묶어 dist/SIMOri_AE.zip 을 만들고, 업데이트용 files.txt(검사값)를 새로 쓴다.
# 버전은 version.txt 첫 줄 = js/main.js VERSION = CSXS/manifest.xml 이 같아야 한다.
set -e
cd "$(dirname "$0")"
V=$(head -1 version.txt | tr -d '\r ')
grep -q "var VERSION = '$V'" ext/js/main.js || { echo "버전 불일치: main.js"; exit 1; }
grep -q "ExtensionBundleVersion=\"$V\"" ext/CSXS/manifest.xml || { echo "버전 불일치: manifest.xml"; exit 1; }
(cd ext && find . -type f ! -name '.DS_Store' | sed 's|^\./||' | LC_ALL=C sort | xargs -d '\n' sha256sum) > files.txt
mkdir -p dist
rm -f dist/SIMOri_AE.zip
STAGE=$(mktemp -d)
mkdir -p "$STAGE/SIMOri_AE/com.sid.simori.ae"
cp -r ext/. "$STAGE/SIMOri_AE/com.sid.simori.ae/"
cp install/install.bat install/install.ps1 install/uninstall.bat "$STAGE/SIMOri_AE/"
cp install/README.txt "$STAGE/SIMOri_AE/"
(cd "$STAGE" && zip -q -X -r SIMOri_AE.zip SIMOri_AE)
mv "$STAGE/SIMOri_AE.zip" dist/
rm -rf "$STAGE"
echo "dist/SIMOri_AE.zip v$V ($(wc -l < files.txt) files)"
