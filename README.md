# SIMOri 시모리 — SID MoGraph

3ds Max 2027용 모그라프 플러그인 (V-Ray 호환).

> After Effects 2026용 **시모리 에프터이펙트** 는 [ae/](ae/README.md) 폴더에 있습니다.

## 처음 설치
1. [dist/SIMOri.mzp](dist/SIMOri.mzp) 를 내려받습니다.
2. 3ds Max 화면에 끌어다 놓습니다.
3. Customize > Customize User Interface > Toolbars 에서 Category `SID` 의 `SIMOri` 를 툴바로 끌어다 씁니다.

## 업데이트
시모리 창 오른쪽 아래 **업데이트 확인** 버튼을 누르면 새 버전을 받아 설치합니다. (하루 한 번 자동 확인)

## 배포 (개발용)
`src/` 수정 → `src/SIMOri.ms` 의 `SIMOri_ver` 와 `version.txt` 첫 줄을 같은 버전으로 올림 → `./build.sh` → main 에 push.
