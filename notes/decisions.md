# 결정 기록 (초안)

올리는 동안 내린 결정과, 아직 정하지 않은 것. 사용자가 읽고 고친 뒤 확정한다.
상태: 확정 = 사용자가 말했거나 규칙으로 정해진 것 / 제안 = Claude가 정했고 사용자 확인이 필요한 것 / 열림 = 사용자가 정할 것.

## 1. 확정

| # | 결정 | 근거 |
|---|---|---|
| 1 | 목표 판은 Wagtail 8.1 · Django 6 · Python 3.12이고, 한 번에 올린다 | `CLAUDE.md` 「공통 규칙」 |
| 2 | 지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다. 원본의 버그도 지키고 표시한다 | 테스트 요청, `tests/test_keep.py`의 「원본 버그」 표시 |
| 3 | 기대값은 원본(태그 `legacy-start` + `.venv`)이 낸 출력에서만 만든다. 이번 한 번만 `tests/expected/`에 썼다 | 사용자 요청. 같은 값이 두 번 나오는 것을 확인(42개 파일 동일) |
| 4 | 테스트가 실패하면 테스트와 기대값은 고치지 않고 멈춰서 보고한다 | `CLAUDE.md` 「공통 규칙」 |
| 5 | 새 가상환경은 `.venv312`다. 원본 `.venv`, 태그 `legacy-start`, 실제 DB `bakerydemodb`는 건드리지 않는다 | 사용자 요청. `.venv`는 Django 4.0.10, DB sha256 앞부분 `d25d4aee…` 그대로 |
| 6 | 커밋과 태그는 사용자가 정한 때에 한다. 이번에는 규칙 중 commit · tag · push 거부를 사용자가 풀어서 Claude가 했다 | `.claude/settings.json`에서 해당 줄이 주석 처리됨 |

## 2. 제안 (Claude가 정함, 확인 필요)

| # | 결정 | 이유 | 근거 |
|---|---|---|---|
| 7 | `wagtailfontawesome` 패키지를 빼고, CSS와 글꼴을 `bakerydemo/static/wagtailfontawesome/`로 옮겼다 | 이 패키지의 `wagtail_hooks.py`가 새 Wagtail에 없는 모듈을 불러서 `manage.py check`가 막힌다. 화면 쪽은 정적 파일만 필요했다 | `.venv312/.../wagtailfontawesome/wagtail_hooks.py:10-14` 임포트 오류 |
| 8 | 예제 데이터 `base/fixtures/bakerydemo.json`을 새 모델에 맞게 3가지만 고쳤다: 검색 쿼리 앱 이름, 그룹 권한 필드, 페이지 `locale` | 새 판에서 그대로는 불러지지 않는다. CONTRACT의 「고치지 않을 파일」에 있던 파일이라 예외다 | 불러올 때 오류 3종(`wagtailsearch` 모델 없음, `permission_type`, `locale_id` NOT NULL) |
| 9 | `api.py`에서 API 정렬 동점은 번호(id) 오름차순으로 고정했다 | `order=-first_published_at`에서 같은 시각의 페이지 순서가 새 판에서 달라졌다 | 테스트 `k09_04` 실패 → 수정 후 통과 |
| 10 | 운영 설정(`settings/production.py`)은 `STORAGES`로 바꿨다 | Django 6에 `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE`가 없다 | gap.md §2. **운영에서는 돌려 보지 못했다(「추측」)** |
| 11 | 옛 마이그레이션 파일은 임포트 이름만 바꾸고(`wagtail.core` → `wagtail`), 바뀐 필드는 새 마이그레이션 2개(`base/0007`, `blog/0004`)로 만들었다 | `wagtail.core`가 없어져 옛 파일이 불러지지 않는다 | `makemigrations --check` → 변경 없음 |

## 3. 열림 (사용자가 정할 것)

### A. 검색어 "bread" 실패 2건 (`k06_01`, `k09_05`)

- 사실: 원본은 "bread"에 Bagel을 보여 주고(6건), 새 판은 보여 주지 않는다(5건).
- 원인: 원본 검색이 색인 번호만으로 페이지를 걸러서, 이미지 39번("Rye Bread")이 빵 페이지 39번(Bagel)과 겹쳤다. 근거는 원본 `.venv`의 `wagtail/search/backends/database/sqlite/sqlite.py:471,476`과 색인 조회 결과다.
- 선택지
  1. 원본의 오류로 보고 두 기대값을 새 판 값(5건)으로 바꾼다. 기대값은 사용자가 바꾼다.
  2. 앱 코드에서 번호 겹침을 흉내 낸다. 권하지 않는다.
  3. 기대값은 두고 실패한 채로 둔다. 이 경우 실제 DB 올리기는 시작하지 않는다.
- 결정:  원본의 오류로 보고 두 기대값을 새 판 값(5건)으로 바꾼다. 기대값은 사용자가 바꾼다.

### B. 실제 DB(`bakerydemodb`) 올리기

- 상태: **완료.** 백업(`..\backup\bakerydemodb.before-upgrade`) → 복사본 리허설 → 검색어 빼 두기 → 옛 권한 4개 정리 → `migrate` → `update_index` → 검색어 다시 넣기. 전후 페이지 31 · 이미지 37 · 검색어 4건이 같다(`notes/report.md` §4).
- 알려진 것: 검색 쿼리 테이블 이름이 바뀐다(`wagtailsearch_query` → `wagtailsearchpromotions_query`). 기존 DB의 검색어 기록 3건과 일별 조회 3건이 옮겨져야 한다.
- 결정: (미정) A는 정해졌다. 아래 B-1 · B-2를 정한 뒤에 한다.

### B-1. 검색어 기록 4건이 올린 뒤 0건 (초안, `report.md` §4)

- 사실: 실제 DB 복사본에 새 판으로 `migrate`를 돌렸더니 검색어 기록이 4건(chocolate · london · circus · bread)에서 0건이 되고, 일별 조회도 4건에서 0건이 됐다. 페이지 · 이미지 · 태그 · 문의 제출은 모두 같았다.
- 근거: `select count(*) from wagtailsearch_query` = 4(원본 DB), `wagtailsearchpromotions_query` = 0(복사본). `migrate` 출력에 `wagtailsearchpromotions.0004_copy_queries ... OK`가 있는데 복사되지 않았다.
- 모르는 것: 왜 0건이 되는지(「추측」: 복사 마이그레이션이 옛 테이블을 읽는 방식과 맞지 않을 수 있다). `notes/gap.md`에 이 데이터가 지워진다고 적혀 있는지는 다시 보지 않았다.
- 유저가 보는 결과: 화면에는 안 나온다. 검색어 기록은 관리자의 검색 통계에만 쓰인다고 본다(「추측」).
- 선택지
  1. 올리기 전에 4건을 빼 두었다가(JSON 등) 올린 뒤 새 테이블에 다시 넣는다. 사용자가 처음 요청한 순서와 맞다.
  2. 기록을 포기한다(검색 통계가 필요 없을 때).
  3. 먼저 복사본에서 왜 0건이 되는지 원인을 찾는다.
- 결정: 올리기 전에 4건을 빼 두었다가(JSON 등) 올린 뒤 새 테이블에 다시 넣는다. 사용자가 처음 요청한 순서와 맞다.

### B-2. `migrate`가 마지막에 오류로 끝남 (초안, `report.md` §4)

- 사실: 복사본에서 마이그레이션은 모두 `OK`로 적용되지만, 마지막 단계에서 `Failed to rename permission 145 from 'add_pagerevision' to 'add_revision'`(145~148) 네 건 뒤에 `RuntimeError: 4 permission rename conflict(s) detected.`로 끝난다. 다시 돌리면 `No migrations to apply.`이다. 종료 코드는 1이다.
- 근거: `manage.py migrate` 출력(Django `auth` 앱의 권한 이름 바꾸기 단계). 복사본에서만 돌렸고 실제 DB는 건드리지 않았다.
- 모르는 것: 충돌한 권한이 어디서 왔는지(「추측」: 예제 데이터의 그룹 권한 가운데 `pagerevision` 쪽과 새 `revision` 쪽이 둘 다 있어서일 수 있다). 오류가 난 뒤 권한 · 그룹이 온전한지는 확인하지 않았다.
- 유저가 보는 결과: 화면에는 안 나온다. 관리자 권한 이름에만 해당한다.
- 선택지
  1. 올리기 전에 충돌하는 옛 권한 4개를 정리하는 단계를 순서에 넣는다.
  2. 오류를 받아들이고(마이그레이션은 적용됨), 올린 뒤 권한 · 그룹이 온전한지 확인한다.
  3. 먼저 복사본에서 원인을 찾는다.
- 결정: 올리기 전에 충돌하는 옛 권한 4개를 정리하는 단계를 순서에 넣는다.

### C. 그 밖에 확인하지 못한 것

- 관리자 화면의 메뉴 아이콘(`fa-suitcase` 등)은 새 판에서 보이지 않을 수 있다(「추측」).
- `WAGTAILADMIN_BASE_URL` 미설정 경고가 남아 있다. 값을 정해야 한다.
- 운영 패키지(`requirements/production.txt`)는 새 판으로 올리지 않았다.
- ☰ 단추 열고 닫기는 JS 동작이라 테스트가 확인하지 못한다(연결만 봄).

## 4. 지나온 기록

| 때 | 한 일 | 이름 |
|---|---|---|
| 검증 기준 | `harness/CONTRACT.md` 작성 | 태그 `contract-1` (`f5d0cbe`) |
| 테스트 | 기능 중심 테스트 42개 + 기대값 42개. 줄마다 버그를 넣어 42개 모두 실패 확인 | 태그 `tests-1` (`04bc41d`) |
| 규칙 | `CLAUDE.md`, `.claude/`, `notes/` | 태그 `notes-1` (`a36347a`) |
| 올림 | 코드를 새 판으로. 테스트 40/42 통과 | 태그 `upgrade-1` (`fd67b2b`) |
| 기대값 | 「bread」 검색 기대값 2개를 새 판 값으로. 테스트 42/42 통과 | 태그 `tests-2` (`efe66ff`) |
| 실제 DB | B-1 · B-2대로 올림 | 이 커밋 |
| 보고 | 완료 조건 전후 비교: 판 · 테스트 · 화면 · 데이터 · 커밋. D1 ~ D9 모두 충족 | `notes/report.md` |

`git push`는 `main`을 `a36347a`까지 올렸다. `upgrade-1` 커밋과 태그들은 아직 원격에 없다.
