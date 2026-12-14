# 검증 기준 — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

- 검증 기준 = 올리기 **전에** 정해 두는 것이다: 목표, 유지할 기능, 완료 기준, 변경 범위. 올린 뒤에 맞춰 쓰지 않는다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 문제 기록: `notes/problems.md` · 차이 분석: `notes/gap.md` · 규칙: `CLAUDE.md`
- 기대값은 2022년 원본(커밋 `e6ce35a`)이 **실제로 낸 출력**이다. `tests/expected/`에 있다. 업무 규칙으로 계산한 값도, 지금 코드가 내는 값도 아니다. 베끼지 않는다.
- 이 문서는 사람이 정한다. Claude는 이 문서를 근거로 일하고, 바꿔야 할 것이 보이면 알린다.

## 목표

| 항목 | 지금 | 목표 | 근거 |
|---|---|---|---|
| Python | 3.10 | 3.12 | `runtime.txt:1`, `Dockerfile:1,34`, `.venv`의 Python |
| Django | 4.0 | 6 | `requirements/base.txt:1` |
| Wagtail | 2.16.3 | 8.1 | `requirements/base.txt:3`, `.venv`의 `wagtail/__init__.py:10` |

- 목표 판으로 **한 번에** 올린다(`CLAUDE.md` 「공통 규칙」).
- 올린 뒤에도 아래 「유지할 기능」이 그대로다.

## 유지할 기능

한 줄 = `notes/request.md`의 유지할 기능 하나다. 세부 줄은 `notes/keep.md`에 있다.

| 번호 | 유지할 기능 (`notes/request.md`) | 세부(`notes/keep.md`) | 기대값 |
|---|---|---|---|
| K1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | 1절 9줄 | `tests/expected/`(아직 없음) |
| K2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | 3절 5줄 | 〃 |
| K3 | 빵: 빵마다 원산지와 종류가 보인다 | 4절 4줄 | 〃 |
| K4 | 매장: 영업시간과 영업 상태 문구가 보인다 | 5절 4줄 | 〃 |
| K5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | 6절 3줄 | 〃 |
| K6 | 문의: 문의를 보내면 감사 화면이 뜬다 | 7절 3줄 | 〃 |
| K7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | 9절 5줄 | 〃 |
| K8 | 데이터: DB의 페이지와 이미지가 그대로다 | 10절 3줄 | 〃 |
| (보조) | `notes/keep.md`에만 있고 `notes/request.md`에는 없는 기능: 홈(2절 4줄), 일반 페이지 · 갤러리(8절 2줄) | 6줄 | 〃 |

- 올리기 전 기준 개수(DB를 읽기 전용으로 읽은 값): 페이지 31개(전부 공개) · 이미지 37개 · 블로그 태그 연결 12개 · 영업시간 42줄 · 문의 제출 1건 · 검색어 기록 4건. 근거 `notes/problems.md` 「올리기 전에 해 둘 일」.

## 완료 기준

「됐다」는 말이 아니라 아래 출력으로 보인다. 하나라도 어긋나면 안 된 것이다. 확인 방법의 명령과 화면은 `notes/problems.md`의 문제마다 있다.

| 번호 | 완료 기준 | 확인 | 근거 |
|---|---|---|---|
| D1 | 판이 목표와 같다 | 새 가상환경의 Python이 `3.12.`, Django가 `6.`, Wagtail이 `8.1.`로 시작한다 | `notes/problems.md` 문제 1 · 2 |
| D2 | 설정과 임포트가 맞다 | `manage.py check`가 `no issues`로 끝난다 | 문제 3 · 4 · 5 · 9 · 10 |
| D3 | 모델과 마이그레이션이 맞다 | `manage.py makemigrations --check --dry-run`이 `No changes detected`로 끝난다 | 문제 7 · 8 |
| D4 | 테스트가 **있고** 통과한다 | `manage.py test`가 `Ran N tests`에 `OK`이고, N은 기대값이 있는 기능마다 하나 이상이다. `Ran 0 tests … OK`는 완료가 아니다 | 지금 출력이 `Ran 0 tests … OK`, 종료 코드 0이다(이 문서를 쓰며 확인) |
| D5 | 기능이 그대로다 | 「유지할 기능」 K1~K8과 보조 기능이 기대값과 같다 | `tests/expected/` |
| D6 | 데이터가 그대로다 | 올린 뒤 개수가 위 기준 개수와 같다(페이지 31 · 공개 31 · 이미지 37 …). 마이그레이션은 **DB 복사본**에서 돌린다 | 문제 8 |
| D7 | API 응답이 그대로다 | 올리기 전에 저장한 응답과 올린 뒤 응답이 같다 | 문제 15 |
| D8 | 원본은 그대로다 | `.venv`와 실제 DB `bakerydemodb`가 안 바뀌었다. DB는 올리기 전 지문 `sha256 d25d4aee4f240cec1ad3d751e9768369578db8d4771a39570a23056fc264bfe1`(1,228,800바이트)과 같다 | 이 문서를 쓰며 읽음 |
| D9 | 커밋에 낄 것만 낀다 | `git status --short --untracked-files=all`에 의도한 파일만 있다(`.venv*` · DB 복사본 · `before_*.json` · `after_*.json` 같은 것이 없다) | `.gitignore:15,23,26` |

- 「됐다」를 판단하는 사람은 사용자다. Claude는 위 출력을 `CLAUDE.md` 「보고 형식」의 표에 근거로 붙여 보고한다.
- 지문(D8)은 서버를 띄워 화면을 쓰면 바뀔 수 있다(검색은 검색어 기록을, 문의는 제출 기록을 DB에 쓴다. `bakerydemo/search/views.py:41`). 지문은 서버를 띄우기 전에 읽은 값이어야 한다.

## 변경 범위

원인 분석(`analyze-cause`)이 확정하기 전의 **후보**다. 근거는 `notes/gap.md` · `notes/problems.md`다.

### 고칠 파일 (후보)

| 파일 | 이유(문제 번호) |
|---|---|
| `requirements/base.txt` · `requirements/production.txt` | 판 범위 · 패키지 교체(2 · 9 · 10 · 11). 묻고 고친다 |
| `runtime.txt` · `Dockerfile` | Python 3.12(1 · 11) |
| `bakerydemo/settings/base.py` | `wagtail.core` · `modeladmin` 설치 앱(3 · 5) |
| `bakerydemo/settings/production.py` | `STORAGES`(11) |
| `bakerydemo/urls.py` | `wagtail.core` 임포트, 디버그 툴바(3 · 10) |
| `bakerydemo/base/models.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` | `wagtail.core` · 패널 이름 · StreamField(3 · 4 · 7) |
| `bakerydemo/base/blocks.py` · `bakerydemo/base/templatetags/navigation_tags.py` | `wagtail.core` 임포트(3) |
| `bakerydemo/base/wagtail_hooks.py` | `modeladmin`(5) |
| `bakerydemo/base/management/commands/load_initial_data.py` | `wagtail.core` 임포트(3) |
| `bakerydemo/search/views.py` | `wagtail.core` · `Query` 위치(3 · 6) |
| 기존 마이그레이션 8개와 새 마이그레이션 | `wagtail.core` 임포트(3), StreamField 변환(7 · 8) |

### 고치지 않을 파일

| 파일 | 이유 |
|---|---|
| `tests/expected/**` | 2022년 원본의 출력이다. `CLAUDE.md` 「폴더」, `.claude/settings.json` deny |
| 원본 `.venv/` | 원본 환경이다. 새 가상환경을 따로 만든다(`.venv*/`는 git이 무시한다. `.gitignore:23`) |
| `bakerydemodb` (실제 DB) | git이 무시해서(`.gitignore:15`) 망가지면 되돌릴 길이 없다. 복사본에서 마이그레이션을 돌린다 |
| `bakerydemo/media/` | 이미지 파일이다. git이 무시한다(`bakerydemo/media/.gitignore:2`) |
| `bakerydemo/templates/` · `bakerydemo/static/` | 이번 문제 목록에 템플릿 수정이 없다(`notes/gap.md` 3절). 고쳐야 할 것이 보이면 묻는다 |
| `bakerydemo/base/fixtures/bakerydemo.json` | 초기 데이터다. 건드리면 새 환경의 기준이 바뀐다 |
| `.gitignore` · `.gitattributes` | 셋업이 만든 것이다 |
| `harness/CONTRACT.md` | 이 문서다. 사람이 정한다 |

## 열린 것 (사람이 정한다)

- `tests/expected/`가 아직 없다. 누가 어떻게 만드는지 정하지 않았다. 없으면 D4 · D5를 채울 수 없다.
- 테스트 파일을 둘 위치와 이름을 정하지 않았다.
- 새 가상환경의 이름을 정하지 않았다(`.venv*`이면 git이 무시한다).

## 하지 말 것

- `tests/expected/`를 고치지 않는다. 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다.
- 원본 `.venv/`와 `bakerydemodb`를 바꾸지 않는다.
- 커밋과 태그는 사용자가 한다.
