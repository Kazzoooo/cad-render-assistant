# CAD Render Assistant

사진과 치수를 AI 비서에게 보내고 대화로 도면을 고치세요. 비서가 자기 작업 공간에서 계산합니다. 설치 후에는 별도 CAD 서버, Docker, API 키, 사용자 PC 연결이 필요 없습니다.

## 비서에게 보낼 한 문장

> https://github.com/Kazzoooo/cad-render-assistant 에서 v1.1.1을 받아 네 작업 공간에 설치해 줘. 기존 CAD용 Python을 우선 쓰고, 없으면 공식 PyPI에서 필요한 패키지만 새 가상환경에 설치해도 돼. 설치 검사를 통과하면 SKILL.md와 실행 경로를 기억해서 다음부터 “CAD로 그려 줘”라고 하면 사용해 줘.

설치 후에는 이렇게 요청해 보세요.

> 슈트 라이너를 600×240×16 mm로 그려 줘. 폭 중앙에 Ø26 관통 구멍 2개를 길이 방향으로 340 mm 간격으로 대칭 배치해 줘.

일반 모드에서는 한글 도면 PNG와 STEP·DXF를 받습니다. 이어서 “길이만 720으로 바꿔 줘”라고 해 보세요. 구멍 간격은 340 mm로 유지되고 양끝에서 가까운 구멍 중심까지의 거리는 130 mm에서 190 mm로 바뀝니다. 원본이 남아 있다면 “처음 600짜리로 돌아가 줘”라고 할 수도 있습니다.

PC로 옮길 때는 “PC에서 이어서 작업할 ZIP을 줘”라고 요청하세요. 편집기와 설계 원본, 검사 보고서가 함께 들어 있습니다. 작업 공간이 초기화될 수 있으니 중요한 도면은 이 ZIP을 따로 저장하세요.

## 내 브라우저에서 치수 바꾸기

1. 비서가 보낸 `edit.html`을 기기에 저장하고 Edge나 Chrome에서 여세요. ZIP으로 받았다면 먼저 압축을 풉니다. 편집기와 계산 엔진이 한 파일에 들어 있어 인터넷 없이 열립니다.
2. 예를 들어 길이를 600에서 720으로 바꾸면 3D 그림과 외형 치수가 바뀝니다. 치수를 고치면 출처가 ‘가정’으로 돌아갑니다. 확인한 값은 출처를 따로 선택하세요.
3. **수정본 받기 (.json)**를 눌러 `edited.shape.json`을 비서에게 보내고 아래처럼 요청하세요. 첨부하기 어렵다면 **수정 요청 복사**를 눌러 같은 대화에 붙여 넣으세요. 이때는 비서에게 원본 작업 폴더가 남아 있어야 합니다.

> 첨부한 JSON으로 다시 그려 줘. STEP과 DXF 치수를 확인하고 한글 도면 PNG와 새 편집용 HTML도 보내 줘.

브라우저에서 받는 STEP과 GLB는 미검증 초안입니다. 변경 사항은 자동 저장되지 않습니다. HTML과 JSON에는 형상 계산식과 치수, 입력한 표제란 등 도면 정보가 담깁니다. 공개 저장소에 도면을 올릴 필요가 없습니다.

## AI 비서용 설치 순서

**지원 환경**은 Linux x86_64와 CPython 3.12입니다. 셸과 로컬 프로그램 실행이 허용되어야 합니다. 새 가상환경을 만들 때는 glibc 2.28 이상, venv와 ensurepip가 필요합니다. 한글 도면에는 나눔고딕 또는 Noto CJK 등 한글 글꼴이 필요합니다.

1. 먼저 등록된 `cad-render`가 있으면 `--version`과 `doctor`로 확인합니다. 미리보기 설치는 `doctor --wasm`으로 확인합니다. 같은 버전이 정상이면 그대로 씁니다. 업데이트할 때는 이전 버전을 보존하고 새 폴더에 설치한 뒤 검사를 통과하면 새 경로를 사용합니다.
2. 쓰기와 실행이 허용된 지속 작업 공간에서 시작합니다. 이미 다른 도구가 사용하는 폴더에는 설치하지 않습니다. 홈에 쓸 수 없다면 비서의 작업 공간을 사용합니다.
3. 이전 CAD 가상환경이 있으면 아래 `PY`에 해당 Python 3.12의 절대 경로를 지정합니다. 코드 블록의 각 명령은 앞 단계가 성공했을 때만 실행합니다.

```bash
DEST="$PWD/tools/cad-render-1.1.1"
PY=python3.12
git clone --depth 1 --branch v1.1.1 https://github.com/Kazzoooo/cad-render-assistant.git cad-render-source-1.1.1
cd cad-render-source-1.1.1
sha256sum -c SHA256SUMS
"$PY" -B -E -P install.py --prefix "$DEST" --preflight
```

실행 권한과 패키지 검사 결과를 확인합니다. 기존 환경이 정상이거나 새 가상환경 다운로드를 허용했다면 다음 명령을 실행합니다. 제한이 있으면 [오프라인 설치와 초안 선택](README.ko.md)을 따릅니다.

```bash
"$PY" -B -E -P install.py --prefix "$DEST" --download-if-missing
```

Git을 사용할 수 없다면 [기본 ZIP](https://github.com/Kazzoooo/cad-render-assistant/releases/download/v1.1.1/CAD-Render-Assistant-1.1.1-linux-x86_64.zip)을 [릴리스 SHA-256](https://github.com/Kazzoooo/cad-render-assistant/releases/download/v1.1.1/SHA256SUMS)과 대조하고 새 폴더에 풉니다. `cad-render-1.1.1`으로 이동해 위의 검사와 설치 명령을 실행합니다. `DEST`는 압축을 푼 폴더 밖에 지정합니다.

### 다운로드 범위

`--download-if-missing`은 OCP, ezdxf, Pillow를 실제로 불러올 수 있으면 선택한 Python을 재사용합니다. 불러올 수 없는 패키지가 있으면 새 전용 가상환경에 공식 PyPI의 해시 고정 패키지 8개를 설치합니다. 처음에 약 103 MB가 필요합니다. 다운로드를 허용하지 않는 환경에서는 옵션을 빼고 실행하세요. 기존 Python, PATH, 셸 설정을 바꾸지 않습니다.

## 설치 확인과 사용

설치 결과 JSON의 `command`와 `skill`에 절대 경로가 나옵니다. 새 작업 위치에서 다음을 실행합니다. 아래 `DEST`는 설치할 때 지정한 경로입니다.

```bash
CAD="$DEST/cad-render"
"$CAD" --version
"$CAD" doctor
"$CAD" presets 라이너
"$CAD" render --preset '슈트 라이너' --set L=600 W=240 T=16 P=340 B=26
```

- `doctor`는 600 mm 시험판을 만들어 STEP 입체와 관통 구멍, DXF 치수와 배치, PNG 형식을 검사합니다. `ok`가 참인지 확인합니다.
- 비서의 개인 도구 등록 기능이 있으면 설치본의 `SKILL.md`와 실행 경로를 연결합니다. 등록이 지원되지 않으면 재호출 경로를 사용자에게 알려 줍니다. 환경 보존 기간은 서비스에 따라 다릅니다.
- 결과의 `status`와 경고를 먼저 읽고 이번 `output` 폴더에서 `attachments`에 지정된 파일을 확인합니다. 다음 수정에 쓸 `input.shape.json`과 검사 결과 `report.json`을 보관합니다. 편집용 HTML은 요청할 때 전달합니다. 별도 게시나 업로드는 필요 없습니다.
- 54종의 예제 치수는 검토용 가정입니다. 도면을 열어 경고와 표기를 확인하고 제작 전에 치수, 재질, 공차, 가공 조건을 확인하세요.

[부품 만들기와 수정 방법](SKILL.md) · [다른 설치 방법과 제거](README.ko.md) · [릴리스 파일](https://github.com/Kazzoooo/cad-render-assistant/releases/tag/v1.1.1) · [엔진 소스와 외부 라이브러리](THIRD_PARTY_NOTICES.md)

이 저장소는 설치용 배포본입니다. Python 코드와 실행 파일은 wheel 안에 들어 있습니다. Sculta의 소스와 빌드용 의존성은 같은 릴리스에서 [소스 압축 파일](https://github.com/Kazzoooo/cad-render-assistant/releases/download/v1.1.1/Sculta-0.4.6-source.tar.gz)로도 제공합니다.
