"""기능 테스트의 바탕: 예제 데이터 · 고정 시각 · 기대값 비교.

원칙
- 지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다. 원본의 이상한 동작도 그대로 지키고,
  테스트 안에 「원본 버그」라고 표시해 둔다.
- 기대값은 원본(태그 legacy-start + .venv)이 실제로 낸 출력에서만 만든다.
  tests/expected/<이름>.json 한 파일이 keep.md 한 줄에 대응한다.
- 앱 코드는 가져오지 않는다. 모델은 앱 라벨로 찾고(apps.get_model), 화면은 HTTP로만 본다.
  옛 판과 새 판 양쪽에서 같은 테스트가 돌아야 하기 때문이다.

환경 변수
- BAKERY_EXPECTED_DIR : 기대값을 읽을 폴더(기본: tests/expected)
- BAKERY_WRITE_EXPECTED : 값이 있으면 비교하지 않고 그 폴더에 기대값을 쓴다(원본에서만 쓴다).
"""
import json
import os
import shutil
import tempfile
from datetime import date, datetime
from unittest import mock

from django.apps import apps
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.test import TestCase, override_settings

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(TESTS_DIR)
FIXTURES_DIR = os.path.join(REPO_DIR, "bakerydemo", "base", "fixtures")

EXPECTED_DIR = os.environ.get("BAKERY_EXPECTED_DIR") or os.path.join(TESTS_DIR, "expected")
WRITE_DIR = os.environ.get("BAKERY_WRITE_EXPECTED")

# 시각에 따라 바뀌는 값은 이 시각으로 고정한다 (2022-04-13 수요일 10:00, 원본이 나온 때 근처)
FROZEN_NOW = datetime(2022, 4, 13, 10, 0, 0)


def model(label, name):
    return apps.get_model(label, name)


def at(moment):
    """매장의 「영업 중」 판단이 쓰는 현재 시각을 고정한다. 앱 코드는 고치지 않고 가져다 쓰는 쪽만 바꾼다."""
    fake = mock.MagicMock(wraps=datetime)
    fake.now.return_value = moment
    return mock.patch("bakerydemo.locations.models.datetime", fake)


class BakeryTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(load_initial_data)를 테스트 DB에 넣는다."""

    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp(prefix="bakery_media_")
        cls._media_override = override_settings(MEDIA_ROOT=cls._media)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        shutil.copytree(os.path.join(FIXTURES_DIR, "media"), cls._media, dirs_exist_ok=True)
        Site, Page = model("wagtailcore", "Site"), model("wagtailcore", "Page")
        # load_initial_data 와 같은 순서: 기본 사이트와 첫 페이지를 지우고, 예제 데이터를 넣고, 색인한다
        Site.objects.filter(hostname="localhost").delete()
        Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
        call_command("loaddata", os.path.join(FIXTURES_DIR, "bakerydemo.json"), verbosity=0)
        call_command("update_index", verbosity=0)

    # ---- 기대값 -------------------------------------------------------
    def expect(self, name, value):
        value = json.loads(json.dumps(value, ensure_ascii=False, default=str))
        if WRITE_DIR:
            os.makedirs(WRITE_DIR, exist_ok=True)
            with open(os.path.join(WRITE_DIR, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
                json.dump(value, f, ensure_ascii=False, indent=1)
                f.write("\n")
            return
        path = os.path.join(EXPECTED_DIR, name + ".json")
        if not os.path.exists(path):
            self.fail("기대값 파일이 없다: %s" % path)
        with open(path, encoding="utf-8") as f:
            expected = json.load(f)
        self.assertEqual(value, expected, "원본과 다르다: %s" % name)

    # ---- 예제 데이터 찾기 ---------------------------------------------
    def page(self, title):
        return model("wagtailcore", "Page").objects.get(title=title)

    def path(self, title):
        """페이지 제목으로 사이트 안의 주소를 얻는다 (홈 페이지가 사이트 뿌리다)."""
        p = self.page(title)
        return p.url_path.replace("/home/", "/", 1)

    # ---- 시험용 데이터 더하기 (원본 예제 데이터에 없는 것만) ------------
    def add_breads(self, count, prefix="Extra Loaf", in_menu=False, **fields):
        BreadPage = model("breads", "BreadPage")
        index = model("breads", "BreadsIndexPage").objects.get()
        made = []
        for n in range(1, count + 1):
            page = BreadPage(
                title="%s %02d" % (prefix, n),
                slug="%s-%02d" % (prefix.lower().replace(" ", "-"), n),
                introduction="Test only bread number %d" % n,
                show_in_menus=in_menu,
                first_published_at=datetime(2020, 1, n, 12, 0, 0, tzinfo=_utc()),
                **fields,
            )
            index.add_child(instance=page)
            made.append(page)
        return made

    def add_document(self, title="Test price list"):
        Document = model("wagtaildocs", "Document")
        doc = Document(title=title)
        doc.file.save("price-list.txt", ContentFile(b"price list"), save=False)
        doc.save()
        Document.objects.filter(pk=doc.pk).update(created_at=datetime(2022, 1, 1, 9, 0, 0, tzinfo=_utc()))
        return doc


def _utc():
    from datetime import timezone
    return timezone.utc
