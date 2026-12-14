# 문제 기록 (초안) — 올리기를 막는 것과 기능을 깨뜨릴 수 있는 것

목표(`notes/request.md`): Wagtail 8.1 · Django 6 · Python 3.12로 올리되, `notes/keep.md`의 기능 42개를 유지한다.
출처: `notes/gap.md`의 차이 분석. 이 문서는 초안이다. **무엇을 올릴지는 읽고 직접 고른다.**

구성
- 문제 15개: gap.md에서 "올리기를 막는 줄"과 "keep.md 기능을 깨뜨릴 수 있는 줄(위험 중간 이상)"만 올렸다.
- 「올리지 않은 줄」: 문제로 올리지 않은 gap.md 줄을 한 줄씩 이유와 함께 모았다.
- 문제마다 **함께 풀 문제**를 적었다. 한쪽만 고치면 확인이 안 되는 묶음이다.

묶음 한눈에 보기

| 묶음 | 문제 | 왜 함께 푸는가 |
|---|---|---|
| 설치 | 1 · 2 · 9 · 10 | 새 Python으로 새 venv를 만들고, 그 안에 새 범위의 패키지를 한 번에 설치해야 한다. 하나라도 범위가 안 맞으면 설치가 안 된다. |
| 임포트 | 3 · 4 · 5 (+ 6) | 모두 "없어진 이름을 임포트한다"는 오류다. 하나만 고치면 `manage.py check`가 통과하지 않는다. 6은 3과 같은 파일(`search/views.py:5,6`)이다. |
| 데이터 | 3 · 7 · 8 (+ 12 · 14 · 15) | 옛 마이그레이션이 `wagtail.core`를 임포트해서, 3이 풀려야 `migrate`가 돈다. 7의 본문 변환과 8의 DB 이전은 같은 `migrate`에서 일어난다. 12 · 14 · 15는 이전된 데이터로 확인한다. |
| 운영 | 2 · 11 | 운영 설정은 Django 6의 설정 이름과 운영 패키지 범위가 정해져야 풀린다. |

## 0. 올리기 전에 해 둘 일 (모든 문제의 기준값)

아래 값은 지금 DB(`bakerydemodb`)를 읽기 전용으로 읽은 결과다. 올린 뒤 같은 명령으로 다시 세어 비교한다.

| 항목 | 지금 값 |
|---|---|
| 페이지 | 31개(전부 공개). 홈 1 · 일반 1 · 갤러리 1 · 문의 1 · 블로그 목록 1 · 블로그 글 6 · 빵 목록 1 · 빵 11 · 매장 목록 1 · 매장 6 · 루트 1 |
| 이미지 | 37개, 변환본 38개 |
| 블로그 태그 연결 | 12개 |
| 영업시간 줄 | 42개 |
| 문의 제출 기록 | 1개 |
| 검색어 기록 | 4개 |
| 사이트 | 호스트 `127.0.0.1`, 포트 8000, 기본 사이트, 루트 페이지 번호 60 |

- DB 파일 `bakerydemodb`를 올리기 전에 복사해 둔다. 마이그레이션이 파일을 제자리에서 바꾸기 때문에 되돌릴 방법이 복사본뿐이다. (문제 8)
- 올리기 **전** 서버(`runserver 8040`)를 띄우고 API 응답을 저장해 둔다. (문제 15)

---

# 문제

## 문제 1. Python이 3.12가 아니다

- **문제** 막는 것: 새 Wagtail이 요구하는 Python보다 낮다.
- **함께 풀 문제** 문제 2(새 venv에 새 패키지를 설치), 문제 11(Docker 이미지의 Python).
- **근거** gap.md 1절 Python 줄. `runtime.txt:1`(3.10.2), `Dockerfile:1,34`(3.9), Wagtail 8.1.1 `Requires-Python >=3.11`(`wagtail-8.1.1.dist-info/METADATA:30`).
- **완료 상태** 프로젝트의 venv가 Python 3.12.x이고 `runtime.txt`와 `Dockerfile`도 3.12를 가리킨다.
- **확인 방법**
  ```powershell
  .\.venv\Scripts\python.exe -c "import sys; print(sys.version.split()[0])"
  ```
  `3.12.`로 시작하면 풀렸다. `runtime.txt` 첫 줄도 `python-3.12.`로 시작해야 한다.

## 문제 2. Django · Wagtail와 새 의존 패키지의 판 범위가 안 맞는다

- **문제** 막는 것: 요구 파일이 Django 4.0, Wagtail 2.16에 고정돼 있어 새 판이 설치되지 않는다.
- **함께 풀 문제** 문제 1(Python), 문제 9(아이콘 패키지), 문제 10(디버그 툴바). 같은 `requirements/base.txt`를 고치고 한 번에 설치해야 확인된다. 운영 요구 파일은 문제 11.
- **근거** gap.md 1절 Django · wagtail · django-modelcluster · django-taggit · 새 의존 줄. `requirements/base.txt:1`(`Django>=4.0,<4.1`), `requirements/base.txt:3`(`wagtail>=2.16,<2.17`). 8.1.1 은 Django `>=5.2`(`METADATA:25-27`)를 요구하고, modelcluster `>=6.5,<7.0`과 taggit `>=5.0,<7`도 요구한다(PyPI `requires_dist`).
- **완료 상태** Django 6.x, Wagtail 8.1.x가 설치되고 패키지끼리 충돌이 없다.
- **확인 방법**
  ```powershell
  .\.venv\Scripts\python.exe -c "import django, wagtail; print(django.get_version(), wagtail.__version__)"
  .\.venv\Scripts\python.exe -m pip check
  ```
  첫 줄이 `6.` · `8.1.`로 시작하고, 둘째 줄이 `No broken requirements found.`이면 풀렸다.

## 문제 3. `wagtail.core`가 사라졌다 (앱 이름 · 임포트 · 마이그레이션)

- **문제** 막는 것: 설치 앱과 코드와 옛 마이그레이션이 없어진 `wagtail.core`를 가리킨다. 서버도 마이그레이션도 시작하지 못한다.
- **함께 풀 문제** 문제 4 · 5(같은 종류의 임포트 오류, 셋이 모두 풀려야 `check`가 통과), 문제 7 · 8(같은 `migrate`), 문제 6(같은 `search/views.py`). 이 문제가 먼저 풀려야 6 · 7 · 8 · 12 · 14 · 15를 확인할 수 있다.
- **근거** gap.md 2절 #1 · #5. `settings/base.py:60`, `base/models.py:16,17`, `blog/models.py:14,15`, `breads/models.py:10,11`, `locations/models.py:9,11`, `search/views.py:5`, `urls.py:9`, 마이그레이션 8개 파일 36줄. 8.1.1 에는 `wagtail/core` 폴더가 없다.
- **완료 상태** 저장소 어디에도 `wagtail.core`가 남아 있지 않고, 장고 점검이 오류 없이 끝난다.
- **확인 방법**
  ```powershell
  git grep -n "wagtail\.core" -- bakerydemo
  .\.venv\Scripts\python.exe manage.py check
  ```
  첫 명령 결과가 비어 있고, 둘째 명령이 `System check identified no issues`로 끝나면 풀렸다. (둘째 명령은 문제 4 · 5가 같이 풀려야 통과한다.)

## 문제 4. 편집 패널 이름이 없어졌다

- **문제** 막는 것: `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel`과 `edit_handlers` 모듈이 새 판에 없어 모델 파일이 임포트되지 않는다.
- **함께 풀 문제** 문제 3 · 5. 같은 모델 파일(`base/models.py`, `blog/models.py`, `breads/models.py`, `locations/models.py`)의 임포트 줄을 함께 고치게 된다.
- **근거** gap.md 2절 #2. `base/models.py:8,19,60,129,130,253,261,265,320,321,356,357`, `blog/models.py:13,16,18,38,82,83,156`, `breads/models.py:7,14,127,128,174`, `locations/models.py:10,13,123,169,170`.
- **완료 상태** 세 패널 이름과 `edit_handlers` 임포트가 코드에 없고, 관리자의 페이지 편집 화면이 열린다.
- **확인 방법**
  ```powershell
  git grep -n -E "edit_handlers|ImageChooserPanel|StreamFieldPanel|SnippetChooserPanel" -- bakerydemo
  ```
  결과가 비어 있어야 한다. 화면으로는 관리자에 로그인해 `http://127.0.0.1:8040/admin/pages/` 에서 블로그 글 하나를 "편집"으로 열어 본다. 이미지 · 본문 · 작성자 칸이 보이면 풀렸다.

## 문제 5. `modeladmin`이 Wagtail 안에서 빠졌다

- **문제** 막는 것: 설치 앱과 관리자 메뉴 훅이 없어진 `wagtail.contrib.modeladmin`을 쓴다. 서버 시작이 막힌다. 사용자 화면 기능은 아니다.
- **함께 풀 문제** 문제 3 · 4(같은 임포트 오류 묶음). 대체 패키지를 쓰면 문제 2의 설치 범위에도 한 줄이 늘어난다.
- **근거** gap.md 2절 #3, 1절 modeladmin 줄. `settings/base.py:57`, `base/wagtail_hooks.py:1-5`. 8.1.1 에는 `wagtail/contrib/modeladmin` 폴더가 없다. 대체 패키지 wagtail-modeladmin 2.5.0 은 Wagtail `>=7.0`을 요구한다.
- **완료 상태** 설치 앱에 `wagtail.contrib.modeladmin`이 없고, 관리자 왼쪽 메뉴에 "Bread Categories"와 "People"이 여전히 보인다.
- **확인 방법**
  ```powershell
  git grep -n "wagtail.contrib.modeladmin" -- bakerydemo
  ```
  결과가 비어 있어야 한다. 관리자 `http://127.0.0.1:8040/admin/` 왼쪽 메뉴에서 "Bread Categories"를 눌러 재료 · 종류 · 원산지 목록이 열리면 풀렸다.

## 문제 6. 검색어 기록 모델이 옮겨졌고, 검색 결과가 달라질 수 있다

- **문제** 막는 것 + 깨질 수 있는 것: `Query` 임포트가 틀려 `/search/`가 시작하지 못한다. 풀린 뒤에도 인덱스를 다시 만들어야 하고 결과 순서가 달라질 수 있다.
- **함께 풀 문제** 문제 3(같은 `search/views.py`의 5번 줄과 6번 줄), 문제 8(이전된 DB를 대상으로 인덱스를 다시 만든다).
- **근거** gap.md 2절 #4, 3절 6-1. `search/views.py:6`(임포트), `search/views.py:38,41`(사용), `settings/base.py:44`. 8.1.1 은 `wagtail/contrib/search_promotions/models.py:12`.
- **완료 상태** 검색 화면이 열리고, 같은 검색어에 올리기 전과 같은 글 · 빵 · 매장이 나온다. 검색어 기록(4개)이 이어서 쌓인다.
- **확인 방법**
  ```powershell
  .\.venv\Scripts\python.exe manage.py update_index
  ```
  그 뒤 올리기 **전**에 `http://127.0.0.1:8040/search/?q=bagel` 과 `?q=baking`의 결과 제목을 적어 두고, 올린 뒤 같은 주소를 열어 같은 제목이 나오는지 본다. 이어서 검색어 기록이 4개 그대로이거나 늘어났는지 본다.
  ```powershell
  .\.venv\Scripts\python.exe manage.py shell -c "from wagtail.contrib.search_promotions.models import Query; print(Query.objects.count())"
  ```

## 문제 7. 본문(StreamField) 저장 방식이 바뀐다

- **문제** 막는 것 + 깨질 수 있는 것: 새 판은 본문을 JSON 열로만 저장한다. 기존 DB의 본문을 변환하지 못하면 본문 블록이 안 열린다.
- **함께 풀 문제** 문제 3(옛 마이그레이션의 임포트가 먼저 풀려야 한다), 문제 8(같은 `migrate`에서 DB 열이 바뀐다), 문제 4(`StreamFieldPanel` 교체).
- **근거** gap.md 2절 #6, 3절 2-4 · 10-3. 모델 `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, 마이그레이션 8개 파일 17곳. 8.1.1 `wagtail/fields.py:111,118,183`.
- **완료 상태** 공개 페이지 31개가 모두 오류 없이 열리고, 본문의 제목 · 문단 · 이미지 · 인용 · 임베드가 그대로 보인다.
- **확인 방법**
  ```powershell
  .\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
  .\.venv\Scripts\python.exe manage.py shell -c "from django.test import Client; from wagtail.models import Page; c=Client(); bad=[(p.id,p.url_path,r.status_code) for p in Page.objects.live().filter(depth__gt=1) for r in [c.get(p.url or '/')] if r.status_code!=200]; print(len(bad), bad)"
  ```
  첫 명령이 `No changes detected`로 끝나고 둘째 명령이 `0 []`이면 풀렸다. (둘째 명령은 실행해 보지 않았다. 오류가 나면 알려 달라.) 화면으로는 `http://127.0.0.1:8040/blog/bread-circuses/` 같은 글을 열어 본문을 읽어 본다.

## 문제 8. DB의 페이지와 이미지가 마이그레이션으로 바뀐다

- **문제** 깨질 수 있는 것: SQLite 파일을 제자리에서 바꾼다. Wagtail 코어 마이그레이션이 70개에서 101개로 늘어난다. 중간에 멈추면 되돌릴 수 없다.
- **함께 풀 문제** 문제 3(먼저), 문제 7(같은 `migrate`), 문제 2(새 판이 설치되어 있어야 한다). 문제 12 · 14 · 15는 이 결과 DB로 확인한다.
- **근거** gap.md 3절 10-1 · 10-2. `settings/base.py:116-121`, `settings/base.py:172-173`. `ls .venv/Lib/site-packages/wagtail/core/migrations`는 70개, `ls wagtail81/wagtail/migrations`는 101개.
- **완료 상태** 마이그레이션이 끝까지 적용되고, 위 "지금 값" 표와 같은 개수가 나온다(페이지 31 · 공개 31 · 이미지 37 · 태그 연결 12 · 영업시간 42 · 문의 제출 1).
- **확인 방법**
  ```powershell
  .\.venv\Scripts\python.exe manage.py migrate
  .\.venv\Scripts\python.exe manage.py shell -c "from wagtail.models import Page; from wagtail.images.models import Image; print(Page.objects.count(), Page.objects.live().count(), Image.objects.count())"
  ```
  마지막 줄이 `31 31 37`이면 풀렸다. 화면으로는 `http://127.0.0.1:8040/` 홈과 `/breads/` 에서 이미지가 깨지지 않고 보이는지 본다.

## 문제 9. 아이콘 패키지가 `pkg_resources`를 쓴다

- **문제** 막는 것: `wagtailfontawesome`이 3.12 새 venv에 기본으로 없는 `pkg_resources`를 임포트한다. 서버 시작이 오류가 된다.
- **함께 풀 문제** 문제 2(패키지 범위 교체와 같은 `requirements/base.txt:4`), 문제 10, 문제 1(Python 3.12 venv).
- **근거** gap.md 2절 #9. `settings/base.py:65`, `templates/includes/head.html:30-31`, `requirements/base.txt:4`. 최신 1.2.1 `wagtailfontawesome/wagtail_hooks.py:2`. 오늘 서버를 띄울 때 같은 경고가 났다.
- **완료 상태** 서버 시작 로그에 `pkg_resources` 경고나 오류가 없고, 화면의 아이콘이 보인다.
- **확인 방법**
  ```powershell
  .\.venv\Scripts\python.exe manage.py runserver 8040
  ```
  시작 로그에 `pkg_resources`가 없어야 한다. 브라우저로 `http://127.0.0.1:8040/breads/anadama-bread/` 를 열어 맨 위 빵부스러기의 집 모양 아이콘이 보이면 풀렸다.

## 문제 10. 디버그 툴바가 무조건 로드된다

- **문제** 막는 것: 툴바를 항상 임포트하는데, 현재 고정 범위(`<4`)는 새 Django와 맞지 않는다. 운영에서도 툴바가 없으면 시작하지 못한다.
- **함께 풀 문제** 문제 2(같은 `requirements/base.txt:5`), 문제 9.
- **근거** gap.md 2절 #10. `urls.py:5,24`, `settings/base.py:66,78`, `requirements/base.txt:5`. 최신 9.0.0 은 Django `>=5.2`를 요구한다.
- **완료 상태** 새 범위의 툴바가 설치되어 서버가 시작하고 홈 화면이 열린다.
- **확인 방법**
  ```powershell
  .\.venv\Scripts\python.exe manage.py check
  ```
  오류 없이 끝나고, `http://127.0.0.1:8040/` 홈이 열리면 풀렸다.

## 문제 11. 운영 설정과 운영 패키지가 옛 방식이다

- **문제** 막는 것: 운영 설정이 새 Django에 없는 설정 이름을 쓰고, 운영 패키지 고정값이 오래돼 설치가 안 될 수 있다. 정적 파일이 안 나오면 ☰ 메뉴와 화면 모양이 같이 깨진다.
- **함께 풀 문제** 문제 2(새 Django가 정해져야 설정 이름이 맞는다), 문제 1(Docker 이미지의 Python), 문제 3(운영 설정은 기본 설정을 가져다 쓴다).
- **근거** gap.md 2절 #7, 1절 whitenoise · dj-database-url · django-cache-url · django-storages · django-redis · psycopg2 · uwsgi · boto3 · botocore · google-cloud-storage · aws-requests-auth 줄, 3절 1-5. `settings/production.py:92,101,110`, `requirements/production.txt:4,5,6,7,8,9,10,12,13,14,15`. Django 6.1.4 `global_settings.py:285`(`STORAGES`)에는 `STATICFILES_STORAGE`·`DEFAULT_FILE_STORAGE`가 없다. 오래된 운영 패키지가 Python 3.12에서 동작하는지는 아직 확인하지 못했다.
- **완료 상태** 운영 설정으로 시작되고 정적 파일 수집이 되며, 운영 설정에서도 ☰ 메뉴가 열린다.
- **확인 방법**
  ```powershell
  .\.venv\Scripts\python.exe -m pip install -r requirements.txt --dry-run
  $env:DJANGO_SETTINGS_MODULE="bakerydemo.settings.production"; .\.venv\Scripts\python.exe manage.py check --deploy
  ```
  첫 명령이 충돌 없이 끝나고, 둘째 명령이 설정 오류 없이 끝나면 풀렸다. 마지막으로 운영 설정으로 서버를 띄워 좁은 창에서 ☰ 단추를 눌러 메뉴가 열리는지 본다.

## 문제 12. 블로그 태그가 새 라이브러리에서 달라질 수 있다

- **문제** 깨질 수 있는 것: 태그 라이브러리가 새 판(taggit 6.x, modelcluster 6.5)으로 바뀐다. 태그 목록과 태그별 글 걸러내기가 달라질 수 있다.
- **함께 풀 문제** 문제 2(어떤 taggit 판이 설치되는지 정해진다), 문제 3 · 8(임포트와 이전된 데이터가 먼저 있어야 확인된다).
- **근거** gap.md 3절 3-2 · 3-3. `blog/models.py:74`, `blog/models.py:181-183`, `blog/models.py:206-211,213`. 8.1.1 `wagtail/contrib/routable_page/models.py:49`.
- **완료 상태** 블로그 목록에 태그가 중복 없이 정렬되어 나오고, 태그를 누르면 그 태그의 글만 남는다. 없는 태그 주소는 목록으로 돌아온다.
- **확인 방법**
  1. `http://127.0.0.1:8040/blog/` 에서 태그 목록이 중복 없이 알파벳순인지 본다.
  2. `http://127.0.0.1:8040/blog/tags/baking/` 을 열어 "Viewing all blog posts by baking" 문구가 나오고, 그 태그를 가진 글만 있는지 본다.
  3. `http://127.0.0.1:8040/blog/tags/no-such-tag/` 을 열어 안내 메시지와 함께 `/blog/`로 돌아오는지 본다.

  올리기 전 같은 주소의 글 제목과 순서를 적어 두고 비교한다.

## 문제 13. 매장 "영업 중" 문구가 서버 시각에 따라 달라진다

- **문제** 깨질 수 있는 것: 판정이 시간대 없는 서버 시각을 쓴다. 서버 환경(Docker 이미지, 시간대)이 바뀌면 같은 시각에 다른 문구가 나온다.
- **함께 풀 문제** 문제 1 · 11(Python과 Docker 이미지가 바뀌는 것이 원인이 된다). 코드 자체는 다른 문제와 독립이다.
- **근거** gap.md 3절 5-4. `locations/models.py:185-197`, `settings/base.py:148,154`, `Dockerfile:1`.
- **완료 상태** 같은 시각에, 올리기 전과 같은 영업 상태 문구가 나온다.
- **확인 방법** `http://127.0.0.1:8040/locations/akranes/` 을 열어 페이지 위쪽 문구("This location is currently open" 또는 "Sorry, this location is currently closed")를 그 매장의 시간표와 서버의 현재 요일 · 시각에 맞춰 본다. 올리기 전에 같은 매장의 문구와 시각을 적어 두면 비교할 수 있다.

## 문제 14. 문의 화면의 저장 · 감사 화면이 새 폼 앱에서 달라질 수 있다

- **문제** 깨질 수 있는 것: 문의 페이지가 Wagtail 폼 앱을 쓰는데, 폼 앱 마이그레이션과 제출 기록이 같이 옮겨진다.
- **함께 풀 문제** 문제 8(폼 앱 마이그레이션이 같은 `migrate`에서 돈다), 문제 3 · 4(`base/models.py`의 임포트가 먼저 풀려야 한다).
- **근거** gap.md 3절 7-1. `base/models.py:330-366`, `templates/base/form_page.html:37-48`, 8.1.1 `wagtail/contrib/forms/models.py:79,391`. 지금 제출 기록은 1개다.
- **완료 상태** 문의를 보내면 감사 화면이 뜨고, 관리자의 제출 목록에 기록이 늘고 기존 1건도 남아 있다.
- **확인 방법** `http://127.0.0.1:8040/contact-us/` 을 열어 항목을 채워 보내고, 감사 문구가 나오는지 본다. 이어서 관리자 `http://127.0.0.1:8040/admin/forms/` 에서 제출이 2건(기존 1건과 방금 것)인지 본다. 서버 콘솔에 메일 출력이 찍히면 발송도 동작한 것이다(`settings/dev.py:5`).

## 문제 15. 외부 연동 API의 응답이 달라질 수 있다

- **문제** 깨질 수 있는 것: `/api/v2/` 응답이 Wagtail 기본값에 전부 맡겨져 있어, 새 판에서 항목이나 값이 바뀌면 외부 연동이 깨진다.
- **함께 풀 문제** 문제 2(DRF가 `>=3.18.0`으로 올라간다), 문제 8(응답 값이 이전된 DB에서 나온다), 문제 3(`api.py`가 쓰는 Wagtail 모듈이 먼저 로드되어야 한다).
- **근거** gap.md 3절 9-1 ~ 9-4. `api.py:11-13`. 페이지 응답 항목 목록은 2.16.3(`.venv/Lib/site-packages/wagtail/api/v2/views.py:384-407`)과 8.1.1(`wagtail/api/v2/views.py:495-520`)이 같았다. 이미지·문서 응답의 기본 항목과 필터 목록은 비교하지 못했다.
- **완료 상태** 같은 요청에 대한 응답이 올리기 전 저장본과 같다(항목 이름과 값).
- **확인 방법** 올리기 **전**에 저장해 둔다.
  ```powershell
  curl.exe -s "http://127.0.0.1:8040/api/v2/pages/?limit=100" -o before_pages.json
  curl.exe -s "http://127.0.0.1:8040/api/v2/pages/76/" -o before_page_76.json
  curl.exe -s "http://127.0.0.1:8040/api/v2/images/?limit=100" -o before_images.json
  curl.exe -s "http://127.0.0.1:8040/api/v2/documents/" -o before_documents.json
  ```
  올린 뒤 같은 명령을 `after_*.json`으로 저장하고 비교한다.
  ```powershell
  git diff --no-index --stat before_pages.json after_pages.json
  ```
  차이가 없으면 풀렸다. 차이가 있으면 어느 항목인지 본다.

---

# 올리지 않은 줄

문제 15개로 올리지 않은 gap.md 줄이다. 줄마다 이유를 한 줄로 적었다. 이유가 바뀌면(예: 운영에서 Elasticsearch를 쓴다) 문제로 올릴 수 있다.

## gap.md 1절 (패키지 범위)

| 줄 | 올리지 않은 이유 |
|---|---|
| elasticsearch `==5.5.3` (`requirements/production.txt:2`) | `ELASTICSEARCH_ENDPOINT`를 설정한 환경에서만 쓰이고 기본 설정은 DB 검색이다(`settings/production.py:50-54`, `settings/base.py:55-60`). 쓰는 곳이 있으면 알려 달라. |
| django-dotenv `==1.4.1` (`requirements/base.txt:2`, `manage.py:9`) | 최신 1.4.2 도 Python 요구가 없어 막지 않는다. 영향이 낮다. |

(1절의 나머지 18줄은 문제 1 · 2 · 5 · 9 · 10 · 11에 들어갔다.)

## gap.md 2절 (막는 코드)

| 줄 | 올리지 않은 이유 |
|---|---|
| #8 운영 설정의 Elasticsearch 5 백엔드 (`settings/production.py:50-54`) | 위 elasticsearch 줄과 같다. 환경 변수를 설정한 경우에만 걸린다. |
| #11 `USE_L10N` (`settings/base.py:152`) | Django 6.1.4 가 이 설정을 정의하지 않을 뿐 남아 있어도 무시되어 막지 않는다. 정리만 하면 된다. |
| #12 `DEFAULT_AUTO_FIELD`가 `AutoField` (`settings/base.py:91`) | 막는 것이 아니라 바꾸면 안 되는 설정이다. 문제 7의 `makemigrations --check`가 바뀌었는지 알려 준다. |

## gap.md 3절 (keep.md 기능, 위험 낮음)

모두 gap.md 3절에서 위험이 **낮음**으로 매겨진 줄이다. 막는 것이 풀리면 같이 열린다고 본다.

| 줄 | 기능 | 올리지 않은 이유 |
|---|---|---|
| 1-1 | 홈과 위 메뉴로 모든 화면에 간다 | 8.1.1 에도 `in_menu`·`Site.find_for_request`가 있다(`wagtail/query.py:333`, `wagtail/models/sites.py:150`). |
| 1-2 | 드롭다운 | Wagtail과 무관한 정적 Bootstrap JS다(`templates/base.html:42-43`). |
| 1-3 | 현재 위치 표시 | 8.1.1 이 `self`를 계속 준다(`wagtail/models/pages.py:1334`). |
| 1-4 | 로고 링크 | 고정 링크라 Wagtail 코드와 무관하다(`templates/includes/header.html:6`). |
| 1-6 | 헤더 검색창 | 폼 주소만 있고(`templates/includes/header.html`), 막히는 쪽은 문제 6이다. |
| 1-7 | 빵부스러기 | `ancestor_of`와 `self`가 8.1.1 에 있다(`wagtail/query.py:76`, `pages.py:1334`). |
| 1-8 | 푸터 텍스트 | 스니펫과 `richtext` 필터만 쓴다(`navigation_tags.py:94-102`). |
| 1-9 | 404 화면 | Django 기본 404 핸들러가 `templates/404.html`을 쓴다. |
| 2-1 | 홈 히어로 | 이미지·링크 태그가 8.1.1 에 있다(`wagtail/images/templatetags/wagtailimages_tags.py`). 이미지가 비었을 때의 동작은 미확인이지만 지금 데이터에는 이미지가 있다. |
| 2-2 | 홈 프로모션 | `RichTextField`와 `safe` 필터만 쓴다(`templates/base/home_page.html:30-36`). |
| 2-3 | 홈 추천 섹션 | 모델의 `children()`과 `slice`만 쓴다(`home_page.html:40-60`). |
| 3-1 | 블로그 글 최신순 | 일반 ORM 정렬이다(`blog/models.py:170-175`). |
| 3-4 | 없는 태그 안내 | `messages` 프레임워크만 쓴다(`blog/models.py:183-192`). |
| 3-5 | 블로그 글 상세 | `get_rendition`·`img_tag`가 8.1.1 에 있다(`wagtail/images/models.py:533,1464`). |
| 4-1 | 빵 목록 순서 · 12개씩 | Django `Paginator`와 ORM 정렬이다(`breads/models.py:182-204`). |
| 4-2 | 빵 원산지 · 종류 (목록) | 모델 필드와 템플릿 조건문이다(`breads_index_page.html:27-32`). |
| 4-3 | 빵 상세 | `ParentalManyToManyField`는 modelcluster 6.5 에 있다(`breads/models.py:123`). |
| 4-4 | 빈 값 숨김 | 템플릿 `{% if %}`뿐이다(`bread_page.html:32,38,45`). |
| 5-1 | 매장 목록 가나다순 | 일반 ORM 정렬이다(`locations/models.py:114-120`). |
| 5-2 | 매장 상세 | 템플릿과 좌표 문자열 처리뿐이다(`locations/models.py:201-206`). |
| 5-3 | 영업시간 표 | 모델과 템플릿뿐이다(`location_page.html:41-60`). 판정은 문제 13이다. |
| 6-2 | 검색어 없으면 빈 결과 | `Page.objects.none()`뿐이다(`search/views.py:44`). |
| 6-3 | 10개씩 나눔 | Django `Paginator`다(`search/views.py:48`). |
| 7-2 | 감사 화면 | 템플릿 이름 규칙이 같다(`wagtail/contrib/forms/models.py:221-226`). 저장 쪽은 문제 14다. |
| 7-3 | 필수 항목 오류 문구 | Django 폼 기능이다(`templates/base/form_page.html:29-40`). |
| 8-1 | 일반 페이지 | 일반 모델과 템플릿이다(`base/models.py:106-131`). 본문은 문제 7에 포함된다. |
| 8-2 | 갤러리 | `Image.objects.filter(collection=...)`뿐이다(`gallery_tags.py:3,10-11`). |
| 9-5 | 비공개 페이지는 API에 안 나옴 | 8.1.1 이 `live()` 필터를 건다(`wagtail/api/v2/views.py:445`). API 저장본 비교(문제 15)에서 함께 드러난다. |

---

## 선택해서 보는 화면 훑기 (위험이 낮은 기능)

서버를 `runserver 8040`으로 띄우고 순서대로 연다. 올리기 전과 같으면 된다.

1. `http://127.0.0.1:8040/` 홈 — 히어로 · 프로모션 · 추천 섹션 3개 · 메뉴 · 푸터
2. 메뉴의 About · Blog · Breads · Contact Us · Gallery · Locations 6개 이동, 좁은 창에서 ☰ 단추
3. `/breads/` — 12개씩 나뉘고 빵마다 Origin · Type이 보임. `?page=2` 이동
4. `/breads/anadama-bread/` — 원산지 · 종류 · 재료 · 이미지
5. `/locations/` — 제목순, 지도 단추. `/locations/akranes/` — 시간표(휴무일 Closed), 주소
6. `/gallery/`, `/about/` — 이미지와 본문
7. 존재하지 않는 주소 — 404 화면
