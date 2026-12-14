# SIMOri for After Effects (시모리 에프터이펙트)

After Effects 2026용 프리셋 패널 (CEP 패널 + ExtendScript). 3ds Max 시모리와 같은 저장소의 `ae/` 폴더입니다.

## 처음 설치
1. [dist/SIMOri_AE.zip](dist/SIMOri_AE.zip) 을 내려받아 압축을 풉니다.
2. After Effects 를 닫고 `install.bat` 을 더블클릭합니다. (관리자 권한 필요 없음)
3. After Effects 2026 → 창(Window) → 확장(Extensions) → **SIMOri Composer**

설치 파일이 하는 일: `%APPDATA%\Adobe\CEP\extensions\com.sid.simori.ae` 에 복사, 사내용(서명 없는) 확장이 보이도록 `HKCU\Software\Adobe\CSXS.11~13\PlayerDebugMode = 1`.

## 쓰는 법
레이어 선택 → 썸네일에 마우스 → 클릭(오른쪽에서 길이·강도·방향·느낌 조절) → **선택 레이어에 적용** (더블클릭 = 바로 적용)
- 등장은 레이어 시작, 퇴장은 레이어 끝, 강조는 현재 시간에 들어갑니다.
- 트랜지션은 레이어 2개 이상 선택 (앞 레이어 끝 → 뒤 레이어 시작).
- 글자 프리셋은 텍스트 레이어 전용입니다.
- **적용됨** 탭에서 고르면 값을 바꿔 다시 적용하거나 지울 수 있습니다. (기록은 레이어 주석에 `[SIMOri]` 로 남음)
- Ctrl+Z 로 한 번에 되돌릴 수 있습니다.

## 업데이트
패널의 **업데이트** 탭: 자동(새 버전을 받아 두었다가 다음에 패널을 열 때 설치, 렌더 중에는 설치 안 함) / 수동(지금 업데이트).
`ae/version.txt` 첫 줄과 `ae/files.txt`(검사값) 를 읽어 `ae/ext/` 의 파일을 받습니다. 설치 전 파일은 `%APPDATA%\SIMOri\AE\update\backup-<버전>` 에 남습니다.

## 로그·설정
`%APPDATA%\SIMOri\AE\logs\simori_ae_YYYYMMDD.log`, `%APPDATA%\SIMOri\AE\settings.json` — 패널 **로그** 탭에서도 봅니다.

## 배포 (개발용)
`ae/ext` 수정 → `ae/version.txt` 첫 줄, `ext/js/main.js` 의 `VERSION`, `ext/CSXS/manifest.xml` 의 버전을 같게 올림 → `ae/build.sh` → main 에 push.
`CSXS/manifest.xml` 이 바뀐 업데이트는 AE 를 다시 시작해야 적용됩니다.

## 구성
| 경로 | 내용 |
|---|---|
| `ext/js/presets.js` | 프리셋 100종 정의와 키프레임 계산 |
| `ext/jsx/host.jsx` | AE 에 키프레임·이펙트·표현식을 넣고 기록·되돌리기 (ES3) |
| `ext/js/preview.js` | 썸네일·미리보기 (마우스를 올린 것만 재생) |
| `ext/js/main.js` | 패널 화면, 로그, 업데이트 연결 |
| `ext/js/updater.js`, `ext/js/store.js` | 업데이트, 설정·로그 파일 |

1단계에서 효과음은 비활성입니다. C++ 네이티브 플러그인(.aex)은 다음 단계에서 추가합니다.
