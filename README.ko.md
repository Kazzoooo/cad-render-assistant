# CAD Render Assistant 1.1.0

Linux x86_64와 CPython 3.12에서 실행하는 개인용 CAD 도구다. 설치 후에는 CAD 서버, 별도 계정, Docker, 사용자 PC 연결 없이 비서의 컴퓨터에서 계산한다. 기계 부품 서식 54종과 사용자 지정 shape/1 문서를 지원한다. 채팅 비서가 요청을 해석하며 이 도구는 치수로 형상과 도면을 만든다.

## 설치

전달받은 압축 파일의 SHA-256을 발신자가 따로 알려 준 값과 대조한다. 실행이 허용된 새 작업 폴더에 압축을 풀고 `cad-render-1.1.0`에서 `sha256sum -c SHA256SUMS`로 내부 파일을 확인한다. 아래의 `DEST`는 비서가 계속 쓸 수 있는 새 폴더다. 홈에 쓸 수 없다면 작업 공간의 절대 경로를 선택한다. 기존 시험판과 환경은 보존한다.

```bash
DEST="$PWD/../cad-render-tools-1.1.0"
```

다음 중 환경에 맞는 한 가지를 선택한다. 설치 프로그램은 기존 경로에 덮어쓰지 않는다.

| 환경 | 실행할 명령 |
|---|---|
| 기존 환경을 우선하고 필요할 때만 다운로드할 경우 | `python3.12 -B -E -P install.py --prefix "$DEST" --download-if-missing` |
| 기존 Python에 OCP, ezdxf, Pillow가 있고 다운로드하지 않을 경우 | `python3.12 -B -E -P install.py --prefix "$DEST"` |
| 이전에 전용 가상환경을 만든 경우 | `"$VIRTUAL_ENV/bin/python" -B -E -P install.py --prefix "$DEST"` |
| 오프라인 ZIP을 받은 경우 | `python3.12 -B -E -P install.py --prefix "$DEST" --wheelhouse ./wheels` |
| 새 가상환경과 다운로드를 허용한 경우 | `python3.12 -B -E -P install.py --prefix "$DEST" --download` |
| Python 표준 라이브러리와 Node만 쓰는 미리보기 | `python3.12 -B -E -P install.py --prefix "$DEST" --wasm-only` |

`VIRTUAL_ENV`에는 이전 CAD 가상환경의 절대 경로를 지정한다. 기존 Python은 그대로 유지하며 그 실행 파일을 계속 사용한다. 설치 후 기존 가상환경을 지우면 실행할 수 없다. 새 가상환경 옵션에는 venv와 ensurepip가 필요하다. `--download-if-missing`은 OCP, ezdxf, Pillow 중 하나라도 없을 때, `--download`는 항상 공식 PyPI에서 해시가 고정된 wheel 8개 약 103 MB를 새 환경에 설치한다. 기본 실행에는 다운로드가 없다. 오프라인 ZIP과 새 가상환경은 glibc 2.28 이상에서 사용한다. 시스템 라이브러리나 글꼴은 자동 설치하지 않는다.

설치가 성공하면 JSON의 `command`와 `skill` 경로를 기억한다. 비서의 도구 등록 기능이 있다면 지원 방식에 맞춰 설치 폴더의 `SKILL.md`를 사용한다. 설치 프로그램은 PATH, 셸 시작 파일, 비서 설정을 변경하지 않는다. 자동 호출 지원 여부와 보존 기간은 비서에 따라 다르다.

## 사용

```bash
CAD="$DEST/cad-render"
"$CAD" --version
"$CAD" doctor
"$CAD" presets 플랜지
"$CAD" template '볼트 구멍 플랜지'
"$CAD" render --preset '슈트 라이너' --set L=600 W=240 T=16 P=340 B=26 --out ./liner-600
"$CAD" render --input ./liner-600/input.shape.json --set L=720 --out ./liner-720
```

결과 폴더의 `model.step`, `drawing.dxf`, `sheet.png`, `edit.html`을 사용자에게 보낸다. `index.html`은 도면과 치수를 함께 보여 주는 열람용 파일이다. `input.shape.json`은 다음 수정용이고 `report.json`은 측정값과 판정, 경고를 담는다. 재질과 공차를 별도로 확인한다. 서식의 예시값은 제작 승인을 뜻하지 않는다. 추가 예시와 입력 규칙은 `SKILL.md`에서 확인한다.

## 인터넷 없이 직접 편집하기

사용자가 `edit.html` 하나를 내려받아 Edge나 Chrome에서 열면 현재 부품이 바로 보인다. 채팅 미리보기에서 실행되지 않으면 파일을 저장해 브라우저로 연다. 브라우저가 치수 변경에 따라 3D와 투상도를 다시 계산한다. STEP과 GLB 초안은 정밀 대조 전 파일이다. 계산이 차단돼도 유효한 치수는 JSON으로 받을 수 있다.

**수정본 받기 (.json)**로 저장한 파일을 비서에게 보내면 다음 명령으로 다시 그린다.

```bash
"$CAD" render --input ./edited.shape.json
```

**수정 요청 복사**로 받은 요청에는 원본 번호와 변경한 값, 출처만 들어간다. 원본 번호는 `report.json`의 `input_sha256` 앞 12자리다. 해당 원본이 없다면 수정본 JSON을 요청한다. 매번 새 결과 폴더를 사용하고 이전 작업을 보존한다. 편집기에는 자동 저장이나 온라인 동기화가 없다. HTML과 JSON에는 형상 계산식과 표제란을 포함한 입력 정보가 들어 있으므로 본인에게만 보낸다.

일반 설치 검사는 600×240×16mm 예제로 STEP과 DXF, PNG를 만든다. STEP의 입체와 Ø26 관통 구멍 두 개, DXF의 단위와 치수, PNG의 파일 형식을 검사한다. `font_found`는 글꼴 경로를 찾았다는 뜻이다. 한글이 깨지면 기존 한글 글꼴 파일을 `CADRENDER_FONT`에 지정하고 다시 실행한다.

종료 코드 0은 해당 모드의 계산 성공, 1은 입력 또는 실행 오류, 2는 인자 오류나 일부 파일의 누락·검증 실패다. 계산에 성공해도 자동으로 대조하지 못한 치수가 있을 수 있으므로 경고와 치수표를 확인한다. 비서용 정밀 도면은 선 투상에 최대 45초, 전체 계산에 최대 60초를 배정한다. 시간이 초과되면 DXF가 생략될 수 있다. Node 미리보기는 `doctor --wasm`과 `render --wasm`을 사용한다. 기존 시스템 패키지를 바꾸거나 실행 제한을 우회하지 않는다.

## 유지 관리

새 버전은 별도 새 경로에 설치하고 검사 후 비서가 사용하는 경로를 바꾼다. 문제 발생 시 이전 경로로 되돌린다. 설치 폴더를 옮기면 실행 파일과 가상환경의 경로가 달라지므로 새 위치에서 다시 설치한다. 제거할 때는 설치 경로를 확인하고 필요한 도면을 먼저 보관한다. 이 설치로 생성한 전용 폴더만 제거한다. 재사용한 외부 가상환경은 유지한다.

일반 Python 배포 방식도 쓸 수 있다. Linux x86_64에서 `pipx install --python python3.12 ./cad_render_assistant-1.1.0-py3-none-linux_x86_64.whl`을 실행하면 전용 환경에 의존성을 설치한다. 이 방법은 패키지 저장소에 접속할 수 있고 설치 파일의 해시 고정 절차가 다르므로 기본 설치 방법은 위의 install.py다. pipx 설치 후 `cad-render doctor`와 `cad-render skill`을 실행한다.

## 구성과 출처

Sculta 0.4.6의 Linux 실행 파일과 WASM을 포함한다. 원본 소스, GPL-3.0-or-later 라이선스, 고정 리비전과 Cargo.lock은 wheel 안의 `cad_render_assistant/source/sculta`에 있다. Rust 1.83에서 `cargo build --locked --profile static-release -p sculta-cli --target x86_64-unknown-linux-musl`과 `cargo build --locked --profile wasm-release -p sculta-wasm --target wasm32-unknown-unknown`으로 빌드한 바이너리다. 설치하거나 사용할 때 컴파일하지 않는다.

Sculta와 외부 구성 요소의 출처는 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)에 있다. GitHub 기본판에는 Open CASCADE와 Python 의존성 wheel을 묶지 않는다. 별도로 준비한 오프라인 ZIP은 해당 wheel과 notices 폴더를 포함한다.
