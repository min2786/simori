# SIMOri for After Effects 설치 (관리자 권한 필요 없음)
# 1) 확장을 %APPDATA%\Adobe\CEP\extensions\com.sid.simori.ae 에 복사
# 2) 서명 안 된 사내 확장이 보이도록 CSXS 11~13 PlayerDebugMode = 1
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$src  = Join-Path $here 'com.sid.simori.ae'
$dst  = Join-Path $env:APPDATA 'Adobe\CEP\extensions\com.sid.simori.ae'
if (-not (Test-Path $src)) { throw "com.sid.simori.ae 폴더를 찾을 수 없습니다: $src" }
if (Get-Process -Name 'AfterFX' -ErrorAction SilentlyContinue) {
  Write-Host 'After Effects 가 실행 중입니다. 설치 후 AE 를 다시 시작해야 패널이 바뀝니다.' -ForegroundColor Yellow
}
New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
Copy-Item -Recurse -Force $src $dst
foreach ($v in 11, 12, 13) {
  $k = "HKCU:\Software\Adobe\CSXS.$v"
  New-Item -Path $k -Force | Out-Null
  Set-ItemProperty -Path $k -Name 'PlayerDebugMode' -Value '1' -Type String
}
Write-Host ''
Write-Host "설치 완료: $dst" -ForegroundColor Green
Write-Host 'After Effects 2026 을 다시 시작한 뒤  창(Window) > 확장(Extensions) > SIMOri Composer  를 여세요.'
