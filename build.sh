#!/bin/sh
# src 의 파일을 묶어 dist/SIMOri.mzp 를 만든다. 버전은 src/SIMOri.ms 와 version.txt 가 같아야 한다.
set -e
cd "$(dirname "$0")"
V=$(head -1 version.txt | tr -d '\r ')
grep -q "SIMOri_ver = \"$V\"" src/SIMOri.ms || { echo "버전 불일치: version.txt=$V"; exit 1; }
mkdir -p dist
rm -f dist/SIMOri.mzp
(cd src && zip -q -X -r ../dist/SIMOri.mzp mzp.run install.ms SIMOri.ms SID-SIMOri.mcr header.png simori_ui.py presets.json thumbs ui)
echo "dist/SIMOri.mzp v$V"
