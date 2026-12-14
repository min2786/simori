@echo off
chcp 65001 >nul
echo SIMOri for After Effects 제거
rmdir /s /q "%APPDATA%\Adobe\CEP\extensions\com.sid.simori.ae" 2>nul
echo 패널을 지웠습니다. 설정과 로그는 %APPDATA%\SIMOri\AE 에 남아 있습니다.
pause
