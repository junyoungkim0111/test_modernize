# 완료 조건 전후 비교 보고

확인만 했다. 앱 코드 · 테스트 · 기대값 · 실제 DB는 고치지 않았다. 확인한 때의 커밋은 `fd67b2b`(태그 `upgrade-1`)이다.
「원본」 = 태그 `legacy-start`(커밋 `e6ce35a`) 코드 + 원본 `.venv`. 「지금」 = `fd67b2b` + `.venv312`.

## 결론

**아직 완료 조건에 오지 못했다.** (이 보고서의 표는 기대값 2개를 바꾸기 전 상태로 쓴 것이다. 바꾼 뒤 `.venv312`로 `manage.py test -v 2` → `Ran 42 tests … OK`, 종료 코드 0이므로 아래 「실패 2건」은 해소됐다. 남은 것은 실제 DB 올리기다.)
판 · 화면 · 테스트 수는 원본과 같거나 맞지만, 다음이 남았다.

1. 테스트 42개 중 2개가 실패한다(`k06_01`, `k09_05`). 둘 다 검색어 "bread"의 결과가 6건에서 5건으로 달라져서다. 사용자가 `notes/decisions.md` A에서 「원본의 오류로 보고 두 기대값을 새 판 값(5건)으로 바꾼다. 기대값은 사용자가 바꾼다」로 정했다. 기대값 파일은 이 보고서를 쓴 뒤 사용자 요청으로 바꿨다(`k06_01.json`, `k09_05.json`만. `git diff --stat -- tests` → 2개 파일). 바꾼 뒤 테스트 42개가 모두 통과했다.
2. **실제 DB 복사본에 새 판으로 `migrate`를 돌렸더니 두 가지가 나왔다.** 마지막 단계에서 오류로 끝나고(`RuntimeError: 4 permission rename conflict(s) detected.`), 검색어 기록이 4건에서 0건으로 줄었다. 사용자는 `decisions.md` B-1 · B-2에서 「올리기 전에 검색어 4건을 빼 두었다가 올린 뒤 다시 넣는다」「충돌하는 옛 권한 4개를 올리기 전에 정리한다」로 정했다. 두 단계는 아직 하지 않았고, 실제 DB는 올리지 않았다.

## 1. 판

| 항목 | 원본 | 지금 | 달라진 것이 유저에게 보이나 | 근거 |
|---|---|---|---|---|
| Python | 3.10.22 | 3.12.16 | 아니오 | `.venv/Scripts/python.exe -c "import sys…"` → `원본 3.10.22 4.0.10 2.16.3` / `.venv312/…` → `지금 3.12.16 6.1.4 8.1.1` |
| Django | 4.0.10 | 6.1.4 | 아니오 | 같은 출력 |
| Wagtail | 2.16.3 | 8.1.1 | 아니오 | 같은 출력 |
| 요구 파일 | `Django>=4.0,<4.1`, `wagtail>=2.16,<2.17`, `wagtailfontawesome`, `django-debug-toolbar>=3.2,<4` | `Django>=6.0,<6.2`, `wagtail>=8.1,<8.2`, `wagtail-modeladmin>=2.5,<3`, `django-debug-toolbar>=6,<10`, `setuptools<81` | 아니오 | `cat requirements/base.txt` |
| `manage.py check` | (이전 값 없음) | 오류 없음, 경고 1건: `wagtailadmin.W003 WAGTAILADMIN_BASE_URL not defined` | 아니오(관리자 알림 주소) | `.venv312/Scripts/python.exe manage.py check` → `System check identified 1 issue (0 silenced).` |
| `makemigrations --check --dry-run` | — | `No changes detected` | 아니오 | 같은 방식 실행 |
| 원본 `.venv` · `legacy-start` | — | 그대로 | — | `.venv` Django 4.0.10 확인, `git rev-parse "legacy-start^{commit}"` → `e6ce35a…` |
| 알림 | | `.venv312`에는 `wagtailfontawesome 1.2.1`이 아직 설치돼 있다(`pip list`). 설정 · 요구 파일에서는 뺐다 | 아니오 | `pip list`, `requirements/base.txt` |

## 2. 기능 중심 테스트

| 항목 | 원본 | 지금 | 근거 |
|---|---|---|---|
| 실행 결과 | `Ran 42 tests … OK` | `Ran 42 tests … FAILED (failures=2)` | 원본: `legacy-start` 코드에 지금의 `tests/`를 놓고 `.venv`로 `manage.py test -v 2` / 지금: `.venv312/Scripts/python.exe manage.py test -v 2` |
| 실패한 것 | 없음 | `test_k06_01_search_finds_posts_breads_locations`, `test_k09_05_api_hides_private_pages` | 위 출력의 `… FAIL` 두 줄 |
| 건너뜀 | 0 | 0 | `grep -n "skip\|expectedFailure\|@unittest" tests/*.py` → 결과 없음, 출력에 `skipped` 없음 |
| 테스트 개수 | 42 | 42 (고정할 때와 같다) | `grep -c "    def test_k" tests/test_keep.py` → 42, `git diff --stat tests-1 HEAD -- tests` → 비어 있음 |
| 기대값 파일 | 42 | 42, 바뀐 것 없음 | `ls tests/expected | wc -l` → 42, `git diff --stat HEAD -- tests` 비어 있음 |
| 테스트당 확인 | 한 줄에 `expect` 하나 | 같다 | `tests/test_keep.py` 구조(테스트 이름 = 기대값 파일 이름) |
| 버그를 넣었을 때 잡히는지 | 42개 모두 잡힘 | 이번에 다시 하지 않았다 | 이전 실행 결과, 이번 보고에서 새로 확인한 것 아님 |

실패 원인: 원본은 "bread"를 검색하면 제목에 "bread"가 없는 Bagel을 같이 보여 주었다. 원본 검색이 색인 번호만으로 페이지를 걸렀기 때문이다. 이미지 39번 "Rye Bread"가 빵 페이지 39번(Bagel)과 번호가 같았다(`entries object_id=39: [('wagtailimages | image', 'Rye Bread'), ('breads | bread page', 'Bagel')]`, 원본 `.venv`의 `sqlite.py:471,476`). 새 판은 보여 주지 않는다. 이 둘 외의 검색어(bagel, yeast, reykjavik, iceland, BAGEL)는 원본과 같다.

## 3. 화면 — `notes/keep.md` 줄마다

「같음」 = 그 줄의 테스트가 지금 통과한다(원본 기대값과 같다). 테스트가 보는 것은 글 · 순서 · 링크다. 색 · 배치 · 이미지 모양은 보지 않는다.

| # | keep.md 줄 | 테스트 | 원본 | 지금 | 유저에게 달라 보이나 |
|---|---|---|---|---|---|
| 1-1 | 홈과 위 메뉴로 모든 화면에 간다 | k01_01 | 통과 | 통과 | 같음 |
| 1-2 | 하위 페이지 메뉴는 드롭다운 | k01_02 | 통과 | 통과 | 같음 |
| 1-3 | 현재 위치 표시 | k01_03 | 통과 | 통과 | 같음 |
| 1-4 | 로고 → `/` | k01_04 | 통과 | 통과 | 같음 |
| 1-5 | ☰ 단추로 메뉴 열고 닫기 | k01_05 | 통과 | 통과 | **확인하지 못함**: 단추 · 메뉴 · 스크립트가 이어진 것만 봄. 열리고 닫히는 동작은 못 봄 |
| 1-6 | 헤더 검색 → `/search?q=` | k01_06 | 통과 | 통과 | 같음 |
| 1-7 | 빵부스러기 | k01_07 | 통과 | 통과 | 같음 |
| 1-8 | 푸터 텍스트 | k01_08 | 통과 | 통과 | 같음 |
| 1-9 | 없는 주소는 404 | k01_09 | 통과 | 통과 | 같음 |
| 2-1 | 홈 히어로 | k02_01 | 통과 | 통과 | 같음 (이미지는 개수만 봄) |
| 2-2 | 프로모션 | k02_02 | 통과 | 통과 | 같음 |
| 2-3 | 추천 섹션 4 · 3 · 6개 | k02_03 | 통과 | 통과 | 같음 |
| 2-4 | 본문 블록 | k02_04 | 통과 | 통과 | 같음 |
| 3-1 | 글 목록 최신순, 공개만 | k03_01 | 통과 | 통과 | 같음 |
| 3-2 | 태그 중복 없이 정렬 | k03_02 | 통과 | 통과 | 같음 |
| 3-3 | 태그를 누르면 그 태그만 | k03_03 | 통과 | 통과 | 같음 |
| 3-4 | 없는 태그는 안내와 함께 목록으로 | k03_04 | 통과 | 통과 | 같음 |
| 3-5 | 글 상세 | k03_05 | 통과 | 통과 | 같음 |
| 4-1 | 빵 목록 순서 · 12개씩 | k04_01 | 통과 | 통과 | 같음 (원본의 `?page=&page=N` 링크 오류도 같게 유지) |
| 4-2 | 목록의 원산지 · 종류 | k04_02 | 통과 | 통과 | 같음 |
| 4-3 | 빵 상세 | k04_03 | 통과 | 통과 | 같음 |
| 4-4 | 빈 값은 숨김 | k04_04 | 통과 | 통과 | 같음 |
| 5-1 | 매장 목록 가나다순 | k05_01 | 통과 | 통과 | 같음 |
| 5-2 | 매장 상세 주소 · 지도 · 본문 | k05_02 | 통과 | 통과 | 같음 (지도는 좌표와 스크립트 주소까지만 봄) |
| 5-3 | 영업시간 · Closed | k05_03 | 통과 | 통과 | 같음 |
| 5-4 | 영업 상태 문구 | k05_04 | 통과 | 통과 | 같음 (시각을 고정하고 9개 경우를 봄) |
| 6-1 | 검색하면 글 · 빵 · 매장 | k06_01 | 통과 | **실패** | **달라짐: "bread" 검색 결과가 6건에서 5건으로, Bagel이 빠진다.** 원본의 번호 겹침 오류 때문이라고 본다 |
| 6-2 | 검색어 없으면 비어 있음 | k06_02 | 통과 | 통과 | 같음 |
| 6-3 | 10개씩 · 페이지 이동 | k06_03 | 통과 | 통과 | 같음 (원본의 「쪽 이동 링크 없음」도 같게 유지) |
| 7-1 | 문의 입력 항목 | k07_01 | 통과 | 통과 | 같음 |
| 7-2 | 보내면 감사 화면 | k07_02 | 통과 | 통과 | 같음 |
| 7-3 | 필수 항목 비우면 오류 문구 | k07_03 | 통과 | 통과 | 같음 (Subject만 오류가 나오는 원본 동작 유지) |
| 8-1 | 일반 페이지 | k08_01 | 통과 | 통과 | 같음 |
| 8-2 | 갤러리 | k08_02 | 통과 | 통과 | 같음 |
| 9-1 | API 페이지 목록 | k09_01 | 통과 | 통과 | 같음 |
| 9-2 | API 페이지 상세 | k09_02 | 통과 | 통과 | 같음 |
| 9-3 | API 이미지 · 문서 | k09_03 | 통과 | 통과 | 같음 |
| 9-4 | 필터 · 정렬 · 검색 · 페이징 | k09_04 | 통과 | 통과 | 같음 (정렬 동점 순서는 코드를 고쳐서 맞춤: `api.py`) |
| 9-5 | 비공개 페이지는 API에 안 나옴 | k09_05 | 통과 | **실패** | **달라짐: API `?search=bread` 건수 6 → 5** (공개 · 비공개 구분은 같음) |
| 10-1 | DB 페이지 | k10_01 | 통과 | 통과 | 같음 (예제 데이터 기준) |
| 10-2 | DB 이미지 | k10_02 | 통과 | 통과 | 같음 (예제 데이터 기준) |
| 10-3 | 모든 페이지가 열림 | k10_03 | 통과 | 통과 | 같음 (예제 데이터 기준) |

합계: 같음 40 · 달라짐 2 · 확인하지 못한 동작 1(1-5, 테스트는 통과하지만 JS 동작은 못 봄).

## 4. 데이터

예제 데이터로 돌린 테스트(10-1 ~ 10-3)는 위 표대로 통과한다. 실제 DB가 어떻게 되는지는 **복사본**으로 따로 확인했다(`bakerydemodb`를 `copy.sqlite3`로 복사해 `.venv312`로 `migrate`; 실제 DB 지문은 전후 `d25d4aee…` 그대로).

| 항목 | 올리기 전(원본 DB) | 올린 뒤(복사본) | 달라 보이나 | 근거 |
|---|---|---|---|---|
| 페이지 수 · 공개 수 | 31 · 31 | 31 · 31 | 같음 | `select count(*), sum(live) from wagtailcore_page` |
| 페이지 트리(경로 · 슬러그 · 공개 · 제목) | — | 행이 모두 같음 | 같음 | 두 DB에서 같은 쿼리를 비교 → `pages 31 31 같음` |
| 이미지 수 · 내용 | 37 | 37, 행이 모두 같음 | 같음 | `images 37 37 같음`, `renditions 38 38` |
| 태그 · 문의 제출 · 사이트 · 사용자 | 13 · 1 · 1 · 1 | 13 · 1 · 1 · 1, 내용 같음 | 같음 | 같은 비교 |
| 본문(StreamField) | JSON 글 | 같은 글 | 같음 | `base_homepage.body` 앞부분이 같음 |
| 새 판에서 페이지 열림 | — | 30개 모두 200 | 같음 | 복사본 DB로 테스트 클라이언트 요청 → `열림 아닌 것 []` (홈 페이지 제외한 깊이 2 이상 30개) |
| API | — | `/api/v2/pages/?limit=20` 200, `total_count 30` | 같음 | 같은 실행 |
| **검색어 기록** | **4건, 일별 조회 4건**(chocolate · london · circus · bread) | **0건, 0건** | **유저 화면에는 안 보이나 데이터는 줄었다** | `select count(*) from wagtailsearch_query` = 4 / `wagtailsearchpromotions_query` = 0 |
| **`migrate` 끝맺음** | — | **오류로 끝난다**: `Failed to rename permission 145 from 'add_pagerevision' to 'add_revision'…`(145~148) → `RuntimeError: 4 permission rename conflict(s) detected.` 마이그레이션 자체는 모두 `OK`이고 다시 돌리면 `No migrations to apply.` | 아니오(관리자 권한 이름) | `manage.py migrate` 출력 |

「페이지 31」에는 깊이 1(Root)이 들어 있다. 열림 확인은 Root를 뺀 30개다.
검색어 기록이 사라진 이유는 확인하지 못했다(「추측」: `wagtailsearchpromotions.0004_copy_queries`가 옛 테이블에서 복사한다고 보이는데 복사본에는 0건).
`notes/gap.md`에는 검색어 기록이 지워진다는 줄이 없다(`grep -n "검색어\|Query\|querydailyhits\|지워" notes/gap.md` → 4번 줄은 `Query` 모델이 옮겨졌다는 것뿐, 지워진다는 말은 없음). `notes/problems.md` 문제 6의 완료 상태는 「검색어 기록(4개)이 이어서 쌓인다」이므로, 이 기준에는 못 미친다.

**권한 충돌의 모습**(원본 DB는 읽기 전용으로 열어 본 것, 복사본은 `migrate` 뒤):

| | 권한 id 145~148 | 새 `revision` 권한 |
|---|---|---|
| 원본 DB | `add/change/delete/view_pagerevision`, 종류 `wagtailcore.pagerevision` | 없음 |
| 복사본(`migrate` 뒤) | 이름은 그대로 `…_pagerevision`인데 종류가 `wagtailcore.revision`으로 바뀜 | id 261~264 `add/change/delete/view_revision`가 새로 생김 |

같은 종류에 이름이 둘이 되어 Django가 이름을 바꾸지 못한다. 옛 145~148을 그룹에 붙인 곳은 없다(`select count(*) from auth_group_permissions where permission_id in (… codename like '%revision%')` → 0, 원본 · 복사본 모두). 사용자 권한(`auth_user_user_permissions`)은 확인하지 않았다.

## 5. 커밋

| 항목 | 결과 | 근거 |
|---|---|---|
| 지금 브랜치 위치 | `main` = `fd67b2b`(`upgrade-1`) | `git log --oneline --decorate` |
| 원격 | `origin/main` = `a36347a`. 지금 커밋 1개 뒤처져 있다. 태그 4개(`contract-1`, `tests-1`, `notes-1`, `upgrade-1`)는 원격에 없다 | `git rev-parse origin/main HEAD` |
| 작업 폴더 | 커밋하지 않은 것: `notes/decisions.md`(새 파일) 하나 | `git status --short` |
| 커밋에 낀 것 | 설정 · 코드 · 마이그레이션 · 글꼴 정적 파일. `.venv312` · DB · 복사본은 안 들어감 | `git status` 깨끗, `.gitignore` 규칙 |
| 원본 태그 | `legacy-start`는 그대로 `e6ce35a` | `git rev-parse "legacy-start^{commit}"` |
| 원본 대비 변경 | 90개 파일(`+9910 −109`). 대부분 테스트 · 기대값 · 문서 · 글꼴 | `git diff --stat legacy-start HEAD` |
| 줄바꿈 | 새 마이그레이션 2개는 CRLF → LF로 바뀜(내용은 같음) | 커밋 때 git 경고 |

## 6. 달라진 줄 한눈에

| 줄 | 달라진 것 | 유저가 보는 결과가 달라지나 | 상태 |
|---|---|---|---|
| 6-1 검색 | "bread" 검색에서 Bagel이 빠진다(6 → 5건) | **예** | 사용자가 「새 판 값으로 받아들임」으로 정함(`decisions.md` A). 기대값 파일은 아직 안 바뀜 → 테스트는 계속 실패 |
| 9-5 API 검색 | `?search=bread` 건수 6 → 5 | **예**(API 쓰는 쪽) | 같음(`decisions.md` A 범위) |
| DB 검색어 기록 | 복사본에서 4건 → 0건 | 아니오(화면에 안 나옴) | 사용자가 정함(`decisions.md` B-1): 올리기 전에 빼 두었다가 올린 뒤 다시 넣는다. 아직 안 함 |
| `migrate` 끝 | 권한 이름 충돌 오류로 끝남 | 아니오 | 사용자가 정함(`decisions.md` B-2): 올리기 전에 옛 권한 4개를 정리한다. 아직 안 함 |
| 아이콘(푸터) | `wagtailfontawesome` 패키지 대신 같은 CSS · 글꼴을 저장소에서 서빙 | 아니오라고 본다(「추측」, 눈으로 보지 못함) | 아래 7번 |
| 관리자 메뉴 아이콘 | 확인하지 못함 | 편집자 화면이라 keep.md 밖 | 아래 7번 |

## 7. 확인하지 못한 줄과 직접 볼 방법

서버 실행은 `.\.venv312\Scripts\python.exe manage.py runserver 8040`이다. 단, 실제 DB를 올리지 않았으니 이대로 띄우면 옛 DB와 새 판이 어긋난다. 눈으로 볼 때는 DB 복사본을 쓰는 것이 안전하다(복사본 설정 파일은 이번 확인에서 쓴 임시 폴더에 있다. 필요하면 만들어 드린다).

| 확인하지 못한 것 | 직접 볼 방법 |
|---|---|
| 1-5 ☰ 단추가 열리고 닫히는지 | 브라우저 창을 좁혀(폭 약 700px 이하) 홈에서 ☰를 눌러 메뉴가 열리고 다시 누르면 닫히는지 본다 |
| 홈 · 블로그 · 매장 이미지가 원본과 같게 보이는지 | 원본 서버(8000번대)와 새 서버를 나란히 띄워 홈 · 블로그 글 · 매장 상세를 눈으로 비교한다. 테스트는 이미지 개수만 본다 |
| 푸터의 아이콘(GitHub · Twitter · 링크) | 아무 화면 맨 아래에서 세 아이콘이 네모(깨진 글자)가 아니라 그림으로 보이는지 본다 |
| 지도 | 매장 상세에서 지도 영역이 나오는지 본다. 지도 열쇠(`GOOGLE_MAP_API_KEY`)가 없으면 원본도 같이 안 나올 수 있다 |
| 관리자 화면 | `/admin/`에서 로그인해 왼쪽 메뉴의 빵 · 매장 · 사람 관련 항목과 아이콘이 나오는지 본다 |
| 운영 설정 · 운영 패키지 | `requirements/production.txt`는 올리지 않았다. 운영 서버가 있으면 그쪽에서 따로 확인해야 한다 |
| 검색어 기록 4건이 사라지는 이유 | 복사본으로 `migrate` 전후에 `select * from wagtailsearchpromotions_query`를 비교한다 |
| `migrate` 오류 | 복사본에서 `manage.py migrate`를 돌려 마지막 줄을 본다. 오류가 나도 마이그레이션 자체는 적용된다 |

## 8. 남은 일과 사용자가 정할 것

정해진 것(`decisions.md`)에서 남은 일은 아래 순서다. 아직 아무것도 하지 않았다.

1. 기대값 `k06_01` · `k09_05`를 새 판 값(5건)으로 바꾼다 — **사용자가 한다.** 바꾼 뒤 테스트를 다시 돌려 42개가 통과하는지 확인하고 이 보고를 고친다.
2. 실제 DB를 올리기 전: 검색어 기록 4건과 일별 조회 4건을 빼 둔다(B-1). 옛 권한 145~148을 정리한다(B-2).
3. 실제 DB를 올린다(`migrate`, 검색 색인 다시 만들기). 올리기 전에 순서를 먼저 보여 드리고 확인을 받는다.
4. 빼 둔 검색어 기록을 새 테이블에 다시 넣고, 전후 페이지 · 이미지 수를 비교한다.

아직 정하지 않은 것:
- 위 2번의 옛 권한 정리를 정확히 어떤 명령으로 할지(삭제 · 이름 바꾸기). 원본 DB를 바꾸는 일이라 확인을 받고 한다.
- `WAGTAILADMIN_BASE_URL`(경고 1건)의 값, 관리자 메뉴 아이콘, 운영 패키지(`decisions.md` C).
- 커밋: `notes/decisions.md`와 이 보고서를 커밋할지, `upgrade-1`과 태그 4개를 원격에 올릴지.
