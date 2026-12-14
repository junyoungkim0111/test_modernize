# 업그레이드 간극 — 올리기를 막는 것 · 올리면 깨질 수 있는 기능

목표: Wagtail 8.1 · Django 6 · Python 3.12. 이 문서를 만들 때 아무것도 고치지 않았다.

## 근거를 얻은 방법
- **프로젝트 코드:** 이 저장소를 읽었다. 표기는 `파일:줄`이다.
- **Wagtail 8.1.1:** PyPI 휠(`wagtail-8.1.1-py3-none-any.whl`)을 내려받아 소스를 직접 읽었다. `wagtail81/`은 그 압축을 푼 폴더다.
- **Django 6.1.4:** PyPI 휠을 내려받아 `django/conf/global_settings.py`를 읽었다.
- **현재 설치(2.16.3):** `.venv/Lib/site-packages/wagtail/`과 비교했다.
- **패키지 요구 범위:** PyPI JSON의 `requires_python`과 `requires_dist` 값이다.
- **프로젝트의 `wagtail.*` 임포트 전수 점검:** 파이썬 `ast`로 모든 `from wagtail... import ...`를 8.1.1 소스에서 찾아보았다. 24건이 없었고, 1건(`urls.py:6`)은 도구가 하위 모듈을 못 알아본 오탐이다.
- **실행해서 확인한 것은 아니다.** 새 판에서 서버를 띄워 보지 않았다. 표의 "미확인"은 코드만으로 판단할 수 없었다는 뜻이다.

## 1. 패키지가 요구하는 판 범위

| 패키지 | 지금 고정된 값 | 새 판이 요구하는 범위 | 근거 | 조치 방향 |
|---|---|---|---|---|
| Python | 3.10(venv) · 3.9(Docker) | Wagtail 8.1.1 은 `>=3.11`, Django 6.1.4 는 `>=3.12` | `runtime.txt:1`, `Dockerfile:1`, `Dockerfile:34`, `wagtail81/wagtail-8.1.1.dist-info/METADATA:30` | 3.12로 새로 만든다 |
| Django | `>=4.0,<4.1` | `>=5.2` (인증된 판: 5.2 · 6.0 · 6.1) | `requirements/base.txt:1`, `wagtail81/wagtail-8.1.1.dist-info/METADATA:25-27` | 범위 교체 |
| wagtail | `>=2.16,<2.17` | 8.1.1 | `requirements/base.txt:3`, 설치본 `.venv/Lib/site-packages/wagtail/__init__.py:10` (2.16.3) | 범위 교체 |
| django-modelcluster | 고정 없음(Wagtail이 끌어옴) | Wagtail 8.1.1 이 `>=6.5,<7.0` 요구. 6.5.1 은 Django `>=4.2` | PyPI `wagtail 8.1.1 requires_dist`, `django-modelcluster 6.5.1 requires_dist` | Wagtail이 정하게 둔다 |
| django-taggit | 고정 없음(Wagtail이 끌어옴) | Wagtail 8.1.1 이 `>=5.0,<7` 요구. 최신 7.0.0 은 범위 밖 | PyPI `wagtail 8.1.1 requires_dist`, `django-taggit 7.0.0` | 6.x 로 제한된다 |
| Wagtail이 새로 요구하는 것 | 요구 파일에 없음 | django-treebeard `>=4.8,<6.0`, djangorestframework `>=3.18.0,<4.0`, django-ninja `>=1.6.3,<2.0`, django-filter `>=23.3`, draftjs_exporter `>=7.3.0,<8.0`, django-tasks `>=0.9,<0.13`, django-permissionedforms `>=0.1,<1.0` | PyPI `wagtail 8.1.1 requires_dist`, `requirements/base.txt:1-5` (목록에 없음) | 새로 설치된다 |
| wagtailfontawesome | `>=1.1.3,<1.2` | 1.2.1(최신)은 Django `>=1.7.1`, wagtail `>=1.4.0` 로 상한이 없다. 그러나 `pkg_resources`를 임포트한다 | `requirements/base.txt:4`, `fa/wagtailfontawesome-1.2.1.dist-info/METADATA:19-20`, `fa/wagtailfontawesome/wagtail_hooks.py:2` | setuptools 설치 또는 대체 필요 |
| django-debug-toolbar | `>=3.2,<4` | 9.0.0(최신)은 Django `>=5.2`, Python `>=3.10` | `requirements/base.txt:5`, PyPI `django-debug-toolbar 9.0.0` | 범위 교체 |
| django-dotenv | `==1.4.1` | 최신 1.4.2, Python 요구 없음 | `requirements/base.txt:2`, `manage.py:9` | 영향 낮음 |
| modeladmin | Wagtail 내장 | 8.1.1 에는 없고, 별도 패키지 wagtail-modeladmin 2.5.0 이 Wagtail `>=7.0` 요구 | `settings/base.py:57`, `base/wagtail_hooks.py:1-5`, `ls wagtail81/wagtail/contrib` 출력에 `modeladmin` 없음 | 별도 패키지로 교체 |
| elasticsearch | `==5.5.3` | 8.1.1 의 검색 백엔드는 elasticsearch7·8·9, opensearch2·3 뿐 | `requirements/production.txt:2`, `settings/production.py:54`, `ls wagtail81/wagtail/search/backends` 출력 | 운영에서 쓰는 경우만 해당 |
| whitenoise | `>=5.0,<5.1` | 최신 6.12.0, Python `>=3.10` | `requirements/production.txt:7`, `settings/production.py:91` | Django 6 지원은 미확인 |
| dj-database-url | `==0.4.1` | 최신 3.1.2, Python `>=3.10` | `requirements/production.txt:4`, `settings/production.py:5,36` | 범위 교체 |
| django-cache-url | `==2.0.0` | 최신 3.4.6 | `requirements/production.txt:15`, `settings/production.py:6,45` | 범위 교체 |
| django-storages | `>=1.8,<1.9` | 최신 1.14.6 | `requirements/production.txt:10`, `settings/production.py:99,109` | 범위 교체 |
| django-redis | `==5.2.0` | 최신 7.0.0, Python `>=3.10` | `requirements/production.txt:14` | 범위 교체 |
| psycopg2 | `>=2.7,<3.0` | 최신 2.9.13, Python `>=3.10` (현재 범위 안) | `requirements/production.txt:6` | 3.12 빌드는 미확인 |
| uwsgi | `>=2.0.17,<2.1` | 최신 2.0.31 (현재 범위 안) | `requirements/production.txt:5` | 3.12 빌드는 미확인 |
| boto3 · botocore · google-cloud-storage | `==1.9.189` · `>=1.12.33,<1.13` · `==1.20.0` | 최신 1.44.23 · 3.18.1, Python `>=3.10` | `requirements/production.txt:8,9,12` | 3.12 동작은 미확인 |
| aws-requests-auth | `==0.4.0` | 최신 0.4.3 | `requirements/production.txt:13` | Elasticsearch 쓸 때만 해당 |

## 2. 올리기를 막는 코드

| # | 막는 것 | 프로젝트 근거 | 새 판에서 확인한 것 |
|---|---|---|---|
| 1 | `wagtail.core` 앱이 사라졌다. 설치 앱 이름은 `wagtail`이다. | 설치 앱 `settings/base.py:60`. 임포트 `base/blocks.py:3`, `base/models.py:16,17`, `base/management/commands/load_initial_data.py:8`, `base/templatetags/navigation_tags.py:3`, `blog/models.py:14,15`, `breads/models.py:10,11`, `locations/models.py:9,11`, `search/views.py:5`, `urls.py:9` | `ls wagtail81/wagtail/core` → 없음. 앱 이름은 `wagtail`, 라벨은 `wagtailcore`(`wagtail81/wagtail/apps.py:8-9`). 라벨이 같아서 마이그레이션 의존 이름은 그대로다 |
| 2 | `edit_handlers` 모듈과 `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel`이 없다. | `base/models.py:8,19,60,129,130,253,261,265,320,321,356,357`, `blog/models.py:13,16,18,38,82,83,156`, `breads/models.py:7,14,127,128,174`, `locations/models.py:10,13,123,169,170` | `wagtail/admin/edit_handlers.py`·`wagtail/snippets/edit_handlers.py` 없음. `wagtail/images/edit_handlers.py`에는 비교용 클래스(`ImageFieldComparison`)만 있다. 세 이름은 어디에도 정의돼 있지 않다(`grep -rln "class ImageChooserPanel…"` 결과 없음). 패널은 `wagtail/admin/panels/`에 있다(`group.py:186,191`, `inline_panel.py:17`, `page_chooser_panel.py:6`) |
| 3 | `wagtail.contrib.modeladmin`이 없다. | `settings/base.py:57`, `base/wagtail_hooks.py:1-5` | `ls wagtail81/wagtail/contrib/modeladmin` → 없음. 관리자 화면 기능이지만 서버 시작을 막는다 |
| 4 | `Query` 모델이 `wagtail.search.models`에서 `wagtail.contrib.search_promotions.models`로 옮겨졌다. | `search/views.py:6`(임포트), `search/views.py:38,41`(사용), `settings/base.py:44`(search_promotions 설치됨) | 8.1.1 은 `wagtail81/wagtail/contrib/search_promotions/models.py:12`(`class Query`)와 `:21`(`def add_hit`). `wagtail81/wagtail/search/models.py`에는 `Query` 없음. 현재 2.16.3 은 `.venv/Lib/site-packages/wagtail/search/models.py:22` |
| 5 | 기존 마이그레이션이 `wagtail.core.*`를 임포트한다. 1번이 풀려도 마이그레이션이 로드되지 않는다. | 마이그레이션 8개 파일 36줄: `base/migrations/0001_initial.py`, `base/migrations/0002_auto_20170329_0055.py`, `blog/migrations/0001_initial.py`, `blog/migrations/0003_auto_20170329_0055.py`, `breads/migrations/0001_initial.py`, `breads/migrations/0003_auto_20170329_0055.py`, `locations/migrations/0001_initial.py`, `locations/migrations/0003_auto_20170329_0055.py` | `ls wagtail81/wagtail/core` → 없음 |
| 6 | StreamField가 전부 옛 저장 방식이다. 8.1.1 은 JSON 열만 쓴다. 기존 DB는 열 변환이 필요하다. | 모델 `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`. 마이그레이션 8개 파일 17곳 | `wagtail81/wagtail/fields.py:111`(`use_json_field=True` 기본), `:118`("Ignored, but retained for compatibility with historical migrations"), `:183`(`models.JSONField`). 변환 마이그레이션이 자동으로 만들어지는지는 미확인 |
| 7 | `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` 설정이 Django 6.1.4 에는 없다. `STORAGES`로 바뀌었다. | `settings/production.py:92,101,110` | `django61/django/conf/global_settings.py:285`(`STORAGES`). 같은 파일에 `STATICFILES_STORAGE`·`DEFAULT_FILE_STORAGE` 정의가 없다 |
| 8 | 운영 설정이 Elasticsearch 5 백엔드를 가리킨다. | `settings/production.py:50-54` | `ls wagtail81/wagtail/search/backends` 출력에 `elasticsearch5` 없음. `ELASTICSEARCH_ENDPOINT`를 설정한 환경에서만 걸린다 |
| 9 | `wagtailfontawesome`이 `pkg_resources`를 임포트한다. 3.12 의 새 venv 에는 setuptools 가 기본으로 없다. | `settings/base.py:65`, `templates/includes/head.html:30-31` | 최신판 `fa/wagtailfontawesome/wagtail_hooks.py:2`가 `from pkg_resources import parse_version`. 현재 설치본도 같은 경고를 서버 시작 때 냈다(이 세션에서 확인) |
| 10 | 디버그 툴바를 무조건 임포트한다. 새 판 범위로 올려야 한다. | `urls.py:5,24`, `settings/base.py:66,78` | 최신판 9.0.0 이 Django `>=5.2` 요구(위 표) |
| 11 | `USE_L10N` 설정이 Django 6.1.4 에 없다. 남아 있어도 무시된다. | `settings/base.py:152` | `django61/django/conf/global_settings.py`에 `USE_L10N` 정의 없음 |
| 12 | `DEFAULT_AUTO_FIELD`가 `AutoField`로 고정돼 있다. 기본값이 `BigAutoField`로 바뀌었으니 지우면 모든 모델의 마이그레이션이 새로 생긴다. | `settings/base.py:91` | `django61/django/conf/global_settings.py:451`(`BigAutoField`) |

## 3. keep.md 기능별 위험

위험 단계: **낮음**은 새 판에서도 같은 이름이 있고 코드가 그대로 맞는다. **중간**은 데이터나 환경에 따라 달라질 수 있다. **높음**은 데이터가 바뀌거나 그대로 못 쓴다.
"막는 것 #n"은 위 2절의 번호다. 해당 번호가 풀려야 그 기능이 시작된다.

| # | 기능 (keep.md) | 위험 | 근거 |
|---|---|---|---|
| 1-1 | 홈과 위 메뉴로 모든 화면에 간다 | 낮음 (막는 것 #1) | `navigation_tags.py:42`(`in_menu()`), `navigation_tags.py:17`(`Site.find_for_request`). 8.1.1: `wagtail81/wagtail/query.py:333`(`in_menu`), `wagtail81/wagtail/models/sites.py:150`(`find_for_request`) |
| 1-2 | 하위 페이지가 있는 메뉴는 드롭다운이 나온다 | 낮음 | `navigation_tags.py:24`, `templates/tags/top_menu.html:7`(`allow-toggle`, `dropdown-toggle`). Bootstrap JS는 정적 파일로 직접 싣는다(`templates/base.html:42-43`) |
| 1-3 | 지금 보는 메뉴 항목이 현재 위치로 표시된다 | 낮음 | `templates/base.html:12`(`calling_page=self`), `navigation_tags.py:48`. 8.1.1 이 `self`를 계속 준다: `wagtail81/wagtail/models/pages.py:1334` |
| 1-4 | 로고를 누르면 `/`로 간다 | 낮음 | `templates/includes/header.html:6`(고정 링크). Wagtail 코드와 무관 |
| 1-5 | 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열리고 닫힌다 | 중간 (운영에서만) | `templates/includes/header.html:8`(`data-toggle`), `templates/base.html:42-43`(jQuery 1.12.4 · bootstrap.min.js 정적 파일). Wagtail·Django와 무관하다. 다만 운영은 정적 파일을 `settings/production.py:92`의 저장 방식으로 내므로 막는 것 #7 이 풀려야 한다 |
| 1-6 | 헤더 검색창에서 `/search?q=...`로 간다 | 낮음 (막는 것 #4) | `templates/includes/header.html`(`form action="/search"`), `urls.py:20` |
| 1-7 | 상위 경로(빵부스러기) 링크가 나온다 | 낮음 | `navigation_tags.py:79-91`(`context.get('self')`, `ancestor_of(self, inclusive=True)`). 8.1.1: `wagtail81/wagtail/query.py:76`(`ancestor_of`), `wagtail81/wagtail/models/pages.py:1334`(`self`) |
| 1-8 | 푸터 텍스트가 나온다 | 낮음 | `navigation_tags.py:94-102`, `base/models.py:85-103`(`FooterText` 스니펫), `templates/base/include/footer_text.html`(`richtext` 필터) |
| 1-9 | 없는 주소는 404 화면이 나온다 | 낮음 | `templates/404.html`, `urls.py:47`(개발용 확인 주소). Django 기본 404 핸들러가 `404.html`을 쓴다 |
| 2-1 | 홈 히어로 이미지 · 문구 · 링크 단추 | 낮음 (이미지 없는 경우 미확인) | `templates/base/home_page.html:7-21`(`{% image page.image fill-1920x600 as image %}`, `{% pageurl page.hero_cta_link %}`). 이미지 태그 라이브러리가 있다: `wagtail81/wagtail/images/templatetags/wagtailimages_tags.py`. 이미지가 비어 있을 때 동작은 `home_page.html:7`에 방어 코드가 없어서 8.1.1 에서의 결과를 확인하지 못했다 |
| 2-2 | 홈 프로모션 영역 | 낮음 | `templates/base/home_page.html:30-36`(`{{ page.promo_text\|safe }}`), `base/models.py:192`(`RichTextField`) |
| 2-3 | 홈 추천 섹션 1·2·3 | 낮음 | `templates/base/home_page.html:40-60`(`featured_section_1.specific.children\|slice:"4"`), `blog/models.py:164`, `breads/models.py:189`, `locations/models.py:108`(`children()`) |
| 2-4 | 본문 블록(제목 · 문단 · 이미지 · 인용 · 임베드) | 높음 (막는 것 #1 · #6) | 블록 정의 `base/blocks.py:3`(임포트), 블록 템플릿이 `self`를 쓴다(`templates/blocks/blockquote.html:3`, `heading_block.html`, `image_block.html`). 8.1.1 이 `self`를 계속 준다: `wagtail81/wagtail/blocks/base.py:285`. 저장 방식이 바뀌어 기존 본문 데이터 변환이 필요하다(`fields.py:183`) |
| 3-1 | 블로그 글 목록이 발행일 최신순이고 공개된 글만 나온다 | 낮음 | `blog/models.py:170-175`(`.live().order_by('-date_published')`) |
| 3-2 | 목록에 태그가 중복 없이 정렬되어 나온다 | 중간 | `blog/models.py:213`(`get_child_tags`), `blog/models.py:74`(`ClusterTaggableManager`). taggit 6.x·modelcluster 6.5 로 바뀐다(1절). 실제 동작은 미확인 |
| 3-3 | 태그를 누르면 그 태그의 글만 남는다 | 중간 | `blog/models.py:181-183`(`@route`), `blog/models.py:206-211`(`get_posts`). 라우팅 믹스인은 8.1.1 에 있다: `wagtail81/wagtail/contrib/routable_page/models.py:49`, `:46`(`route`). `filter(tags=tag)`는 taggit 새 판에서의 동작을 확인하지 못했다 |
| 3-4 | 없는 태그 주소는 안내 메시지와 함께 목록으로 돌아온다 | 낮음 | `blog/models.py:183-192`(`Tag.DoesNotExist`, `messages.add_message`), `templates/includes/messages.html` |
| 3-5 | 글 상세(제목 · 부제 · 이미지 · 작성자 · 발행일 · 태그 · 본문) | 낮음 | `blog/models.py:95-123`, `templates/blog/blog_page.html:20`(`{% image author.image fill-50x50-c100 %}`), `base/models.py:68-75`(`get_rendition(...).img_tag()`). 8.1.1: `wagtail81/wagtail/images/models.py:533`(`get_rendition`), `:1464`(`img_tag`) |
| 4-1 | 빵 목록이 최근 첫 발행순, 12개씩, 페이지 이동 | 낮음 | `breads/models.py:182-184`(`order_by('-first_published_at')`), `breads/models.py:195-204`(`Paginator(…, 12)`) |
| 4-2 | 목록의 빵마다 원산지와 종류가 보인다 | 낮음 | `templates/breads/breads_index_page.html:27-32`, `breads/models.py:104-122`(`origin`, `bread_type`) |
| 4-3 | 빵 상세(원산지 · 종류 · 재료 · 이미지 · 본문) | 낮음 | `templates/breads/bread_page.html:32-57`, `breads/models.py:123`(`ParentalManyToManyField`) |
| 4-4 | 값이 비어 있는 항목은 숨겨진다 | 낮음 | `templates/breads/bread_page.html:32,38,45`(`{% if %}`) |
| 5-1 | 매장 목록이 제목 가나다순 | 낮음 | `locations/models.py:114-120`(`order_by('title')`) |
| 5-2 | 매장 상세(주소 · 지도 · 본문) | 낮음 | `templates/locations/location_page.html:68-109`, `locations/models.py:201-206`(`lat_long`·`google_map_api_key`), `settings/base.py:176`(키 설정) |
| 5-3 | 영업시간이 요일별로 나오고 휴무일은 "Closed" | 낮음 | `templates/locations/location_page.html:41-60`, `locations/models.py:70-84`(`LocationOperatingHours`) |
| 5-4 | 영업 상태 문구 | 중간 | `locations/models.py:185-197`(`datetime.now()`는 시간대 없는 서버 시각), `settings/base.py:148,154`(`UTC`, `USE_TZ`). 서버의 시간대 환경이 달라지면 결과가 달라진다. 이미지·환경을 바꾸므로(`Dockerfile:1`) 확인이 필요하다 |
| 6-1 | 검색하면 글 · 빵 · 매장이 나온다 | 중간 (막는 것 #4) | `search/views.py:23-35`(DB 검색 백엔드), `settings/base.py:55-60`. 검색 인덱스는 올린 뒤 다시 만들어야 한다: `wagtail81/wagtail/search/management/commands/update_index.py`. 8.1.1 의 DB 검색 구현은 `wagtail81/wagtail/search/backends/database/`로 바뀌어, 결과 순서와 일치 규칙이 같은지는 미확인 |
| 6-2 | 검색어가 없으면 결과가 비어 있다 | 낮음 | `search/views.py:44`(`Page.objects.none()`) |
| 6-3 | 10개씩 나뉘고 페이지 이동이 된다 | 낮음 | `search/views.py:48`(`Paginator(…, 10)`) |
| 7-1 | 문의 화면에 입력 항목이 나온다 | 중간 | `base/models.py:330-366`(`FormField`, `FormPage`), `templates/base/form_page.html:37-48`. 8.1.1: `wagtail81/wagtail/contrib/forms/models.py:79`(`AbstractFormField`), `:391`(`AbstractEmailForm`). 폼 앱 마이그레이션이 바뀌어 기존 제출 기록과 함께 옮겨야 한다. 동작은 미확인 |
| 7-2 | 문의를 보내면 감사 화면이 뜬다 | 낮음 | `templates/base/form_page_landing.html:10`, `base/models.py:351`. 템플릿 이름 규칙이 같다: `wagtail81/wagtail/contrib/forms/models.py:221-226`(`name + "_landing" + ext`), `:260`(`render_landing_page`) |
| 7-3 | 필수 항목을 비우면 오류 문구가 나온다 | 낮음 | `templates/base/form_page.html:29-35,38,40`. Django 폼 기능이다 |
| 8-1 | 일반 페이지가 제목 · 소개 · 이미지 · 본문으로 나온다 | 낮음 (막는 것 #1 · #6) | `base/models.py:106-131`, `templates/base/standard_page.html:10` |
| 8-2 | 갤러리가 지정한 컬렉션의 이미지를 보여준다 | 낮음 | `base/templatetags/gallery_tags.py:3,10-11`(`Image.objects.filter(collection=...)`), `base/models.py:309-316`. 이미지 모델 위치는 그대로다(체크 도구가 `wagtail.images.models` 임포트를 문제 삼지 않음) |
| 9-1 | `/api/v2/pages/` 응답의 항목 이름과 값 | 중간 | `api.py:11-13`. 응답 항목 목록이 같다: 2.16.3 `.venv/Lib/site-packages/wagtail/api/v2/views.py:384-407` 과 8.1.1 `wagtail81/wagtail/api/v2/views.py:495-520` 모두 `title`, `html_url`, `slug`, `first_published_at`, `alias_of`, `parent`, `locale`에 `show_in_menus`·`seo_title`·`search_description`(필드가 있을 때). 값은 같은 DB 데이터를 쓰므로 같을 것으로 보이나, 실제 응답 비교는 하지 않았다 |
| 9-2 | `/api/v2/pages/<id>/` 상세 응답 | 중간 | 상세 전용 항목 `parent`가 양쪽 모두 같다: 2.16.3 `views.py:407`, 8.1.1 `views.py:526`. 항목 순서와 값은 비교하지 않았다 |
| 9-3 | `/api/v2/images/` 와 `/api/v2/documents/` | 중간 (미비교) | `api.py:3,4,12,13`. 이 두 뷰의 기본 항목은 2.16.3 과 8.1.1 을 비교하지 못했다 |
| 9-4 | 필터 · 정렬 · 검색 · 페이징 | 중간 (미비교) | 8.1.1 `wagtail81/wagtail/api/v2/views.py:478-487`(`type`, `child_of`, `ancestor_of`, `descendant_of`, `translation_of`, `locale`, `site`). 2.16.3 쪽 목록은 비교하지 않았다. DRF 가 `>=3.18.0`으로 올라간다(1절) |
| 9-5 | 비공개 페이지는 API에 나오지 않는다 | 낮음 | 8.1.1 `wagtail81/wagtail/api/v2/views.py:445`(`Page.objects.all().live()`) |
| 10-1 | DB의 페이지가 그대로다 | 높음 | SQLite 파일을 제자리에서 바꾼다: `settings/base.py:116-121`. Wagtail 코어 마이그레이션이 70개에서 101개가 된다(`ls .venv/Lib/site-packages/wagtail/core/migrations` 와 `ls wagtail81/wagtail/migrations` 의 개수). 되돌릴 수 없으니 복사본이 필요하다 |
| 10-2 | DB의 이미지가 그대로다 | 중간 | 파일은 `settings/base.py:172-173`(`MEDIA_ROOT`). 이미지 앱 마이그레이션이 29개(`ls wagtail81/wagtail/images/migrations`)다. 변환본(rendition)은 다시 만들어질 수 있다 |
| 10-3 | 모든 페이지의 본문이 깨지지 않고 열린다 | 높음 (막는 것 #1 · #6) | 본문 필드 `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`. 저장 방식이 바뀌므로(`wagtail81/wagtail/fields.py:183`) 변환 결과를 열어 보기 전에는 알 수 없다 |

## 4. 아직 확인하지 못한 것
- 8.1.1 에서 서버를 띄우거나 `migrate`를 실행해 보지 않았다.
- StreamField 열 변환 마이그레이션이 자동으로 만들어지는지는 미확인이다(막는 것 #6).
- `/api/v2/images/` · `/documents/`의 기본 항목, 필터 목록은 2.16.3 과 8.1.1 을 비교하지 못했다(9-3, 9-4).
- 3-2 · 3-3 의 태그 동작은 taggit 6.x 와 modelcluster 6.5 로 실행해 보지 않았다.
- 오래된 운영 패키지(boto3 1.9, botocore 1.12 등)가 Python 3.12 에서 동작하는지는 미확인이다.
