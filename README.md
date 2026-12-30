# SUNNY EXECUTOR X 2.0
독립형 Luau 편집기입니다. Roblox/Studio 연결 없이 켜지며, 게임에 코드를 주입하거나 실행하지 않습니다.

## EXE 만들기
A. 내 PC에 Python 설치 없이 (GitHub)
1. github.com에서 새 저장소 생성
2. 이 ZIP의 압축을 풀고 모든 파일 업로드 (.github/workflows/build.yml 포함. 빠지면 Add file > Create new file에서 그 경로로 붙여넣기)
3. Actions 탭 > build-exe > Run workflow
4. 완료된 실행 화면의 Artifacts에서 다운로드

B. Python이 있는 Windows PC: python.org 3.12 설치 후 build.bat 더블클릭 → dist 폴더

완성된 EXE는 받는 사람 PC에 Python이 필요 없습니다.

## 사용
- Ctrl+N/O/S/F/W: 새 파일, 열기, 저장, 검색, 탭 닫기
- Script Hub: 더블클릭으로 열기. 폴더는 기본 %APPDATA%\SunnyExecutorX\scripts
- 게임에서 실행: Studio용 복사 → 예제 첫 줄에 적힌 위치의 스크립트에 붙여넣기 → Play
- 문법 검사는 괄호, 문자열, end/until 짝만 확인합니다

## 오류 해결
- `py`를 찾을 수 없음: Python 재설치 시 py launcher 선택
- tkinter 오류: 설치 옵션에서 tcl/tk 선택
- SmartScreen 경고: 서명 없는 EXE라 뜰 수 있음. 직접 빌드한 파일인지 확인 후 추가 정보 > 실행
- 백신 차단: PyInstaller 파일은 오탐될 수 있음. 백신을 끄지 말고 백신사에 검사 요청
- 실행이 안 됨: build.bat에서 --windowed를 --console로 바꿔 오류 메시지 확인
