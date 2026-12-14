"""지킬 기능 테스트 — notes/keep.md 한 줄이 테스트 하나다.

지키는 것은 「지금 동작」이다. 원본의 이상한 동작은 고치지 않고 그대로 지키며,
테스트 안에 「원본 버그」로 표시해 둔다. (표시한 곳: 아래에서 `원본 버그`를 찾는다.)

이름 규칙: test_k<절>_<줄>_<설명>. 같은 이름의 기대값 파일이 tests/expected/ 에 있다.
확인은 유저가 보는 글 · 순서 · 링크로 한다. 태그 모양이나 클래스가 바뀌어도 깨지지 않게 하려고
tests/htmlview.py 로 「보이는 글」만 꺼낸다. (예외: 현재 위치 표시는 화면에서 강조되는 항목이라
`active` 클래스를 본다.)
"""
import re
from datetime import date, datetime

from .htmlview import Node, page_view
from .support import FROZEN_NOW, BakeryTestCase, at, model


class KeepTests(BakeryTestCase):
    def setUp(self):
        # 시각에 따라 바뀌는 값(매장 영업 중 여부)을 고정한다
        patcher = at(FROZEN_NOW)
        patcher.start()
        self.addCleanup(patcher.stop)

    # ---- 도우미 --------------------------------------------------------
    def get(self, url, **kw):
        response = self.client.get(url, **kw)
        return response, page_view(response)

    @staticmethod
    def heading(view):
        node = view.main.find("h1") if view.main else None
        return node.text() if node else None

    @staticmethod
    def menu(view):
        """위 메뉴: 항목마다 글 · 링크 · 현재 위치 표시 · 드롭다운 항목."""
        items = []
        ul = view.menu.find("ul")
        for li in ul.children:
            if not isinstance(li, Node) or li.tag != "li":
                continue
            anchor = next(c for c in li.children if isinstance(c, Node) and c.tag == "a")
            sub = li.find("ul")
            items.append({
                "text": anchor.text(),
                "href": anchor.get("href"),
                "current": li.has_class("active"),
                "has_submenu": li.has_class("has-submenu"),
                "submenu": sub.links() if sub else [],
            })
        return items

    @staticmethod
    def breadcrumb(view):
        crumbs = []
        for li in view.breadcrumb.find_all("li"):
            a = li.find("a")
            crumbs.append({"text": li.text(), "href": a.get("href") if a else None})
        return crumbs

    @staticmethod
    def banner(view):
        """안내 문구(messages)."""
        node = view.root.find("ul", **{"class": "messages"})
        return [li.text() for li in node.find_all("li")] if node else []

    def tag_page(self, name, slug, **fields):
        model_class = model("blog", "BlogPage")
        index = model("blog", "BlogIndexPage").objects.get()
        post = model_class(title=name, slug=slug, **fields)
        index.add_child(instance=post)
        return post

    # =====================================================================
    # 1. 메뉴
    # =====================================================================
    def test_k01_01_menu_reaches_every_screen(self):
        _, home = self.get("/")
        walked = []
        for item in self.menu(home):
            response, view = self.get(item["href"])
            walked.append({**item, "status": response.status_code, "h1": self.heading(view)})
        self.expect("k01_01", walked)

    def test_k01_02_menu_dropdown_shows_children(self):
        self.add_breads(1, prefix="Menu Child", in_menu=True)
        _, home = self.get("/")
        self.expect("k01_02", self.menu(home))

    def test_k01_03_menu_marks_current_place(self):
        urls = ["/", "/breads/", self.path("Anadama"), "/blog/", self.path("Tracking Wild Yeast"),
                "/blog/tags/yeast/", "/locations/", self.path("Reykjavik"), "/gallery/",
                "/contact-us/", "/about/", "/search/?q=bagel"]
        seen = {}
        for url in urls:
            _, view = self.get(url)
            seen[url] = [i["text"] for i in self.menu(view) if i["current"]]
        self.expect("k01_03", seen)

    def test_k01_04_logo_goes_to_home(self):
        _, view = self.get(self.path("Anadama"))
        logo = [(t, h) for t, h in view.root.links() if h == "/" and t == "The Wagtail Bakery"]
        response, home = self.get(logo[0][1])
        self.expect("k01_04", {"logo": logo, "status": response.status_code, "h1": self.heading(home)})

    def test_k01_05_narrow_screen_menu_button(self):
        # ☰ 단추를 눌러 열고 닫는 것은 브라우저의 JS가 한다. 여기서는 단추 · 메뉴 · 스크립트가
        # 서로 이어져 있는지만 본다(실제로 열리는지는 이 테스트로 확인하지 못한다).
        _, view = self.get("/")
        button = view.menu_button
        target = button.get("data-target")
        nav = view.menu
        scripts = [s.get("src") for s in view.root.find_all("script") if s.get("src")]
        self.expect("k01_05", {
            "button_label": button.get("aria-label"),
            "button_toggle": button.get("data-toggle"),
            "button_target": target,
            "nav_id": nav.get("id"),
            "nav_collapses": nav.has_class("collapse"),
            "scripts": [s for s in scripts if "bootstrap" in s or "jquery" in s],
        })

    def test_k01_06_header_search_goes_to_search(self):
        _, view = self.get("/")
        form = view.search_form
        field = form.find("input")
        response, results = self.get("/search?q=bagel", follow=True)
        self.expect("k01_06", {
            "form_action": form.get("action"),
            "form_method": form.get("method"),
            "field_name": field.get("name"),
            "redirects": response.redirect_chain,
            "status": response.status_code,
            "result_lines": results.main.lines(),
        })

    def test_k01_07_breadcrumb_links(self):
        pages = [self.path("Anadama"), self.path("Tracking Wild Yeast"), self.path("Reykjavik"), "/about/", "/blog/", "/"]
        self.expect("k01_07", {url: self.breadcrumb(self.get(url)[1]) for url in pages})

    def test_k01_08_footer_text(self):
        _, view = self.get("/")
        self.expect("k01_08", {"lines": view.footer.lines(), "links": view.footer.links()})

    def test_k01_09_missing_address_shows_404(self):
        shown = {}
        for url in ["/no-such-page/", "/breads/no-such-bread/", "/blog/2019/", "/locations/akranes/extra/"]:
            response, view = self.get(url)
            shown[url] = {"status": response.status_code, "lines": view.main.lines(),
                          "menu": [i["text"] for i in self.menu(view)]}
        self.expect("k01_09", shown)

    # =====================================================================
    # 2. 홈
    # =====================================================================
    def home_parts(self):
        _, view = self.get("/")
        home = self.page("Welcome to the Wagtail Bakery!").specific
        return view, home, view.main.lines(), view.main.links()

    def test_k02_01_home_hero(self):
        view, home, lines, links = self.home_parts()
        cut = lines.index(home.promo_title)
        cta = [(t, h) for t, h in links if t == home.hero_cta]
        response, target = self.get(cta[0][1])
        self.expect("k02_01", {"lines": lines[:cut], "cta": cta, "cta_status": response.status_code,
                               "cta_h1": self.heading(target), "images": len(view.main.find_all("img"))})

    def test_k02_02_home_promo(self):
        view, home, lines, links = self.home_parts()
        start = lines.index(home.promo_title)
        end = lines.index(home.featured_section_1_title, start)
        self.expect("k02_02", lines[start:end])

    def test_k02_03_home_featured_sections(self):
        view, home, lines, links = self.home_parts()
        sections = []
        for n in (1, 2, 3):
            index = getattr(home, "featured_section_%d" % n)
            prefix = self.path(index.title)
            items = [(t, h) for t, h in links if t and h.startswith(prefix) and h != prefix]
            sections.append({"title": getattr(home, "featured_section_%d_title" % n),
                             "count": len(items), "items": items})
        start = lines.index(home.featured_section_2_title)
        after_2 = lines[start:]
        self.expect("k02_03", {"headings": [h.text() for h in view.main.find_all("h2")],
                               "sections": sections, "after_section_2": after_2})

    def test_k02_04_home_body_blocks(self):
        view, home, lines, links = self.home_parts()
        start = lines.index(home.featured_section_1_title)
        end = lines.index(home.featured_section_2_title, start)
        self.expect("k02_04", {"lines": lines[start:end],
                               "links": [(t, h) for t, h in links if h.startswith("http")]})

    # =====================================================================
    # 3. 블로그
    # =====================================================================
    def blog_posts(self, view, blog_path="/blog/"):
        return [(t, h) for t, h in view.main.links()
                if h.startswith(blog_path) and "/tags/" not in h and h != blog_path]

    def test_k03_01_blog_list_newest_first_live_only(self):
        self.tag_page("Hidden Draft Post", "hidden-draft", live=False, date_published=date(2030, 1, 1))
        self.tag_page("Newest Public Post", "newest-public", date_published=date(2030, 2, 2))
        _, view = self.get("/blog/")
        self.expect("k03_01", self.blog_posts(view))

    def test_k03_02_blog_list_tags_unique_sorted(self):
        _, view = self.get("/blog/")
        self.expect("k03_02", [(t, h) for t, h in view.main.links() if "/tags/" in h])

    def test_k03_03_blog_tag_filter(self):
        shown = {}
        for slug in ("yeast", "fermentation", "dessert"):
            _, view = self.get("/blog/tags/%s/" % slug)
            shown[slug] = {"lines": [l for l in view.main.lines() if l.startswith("Viewing all")],
                           "posts": self.blog_posts(view),
                           "tags": [(t, h) for t, h in view.main.links() if "/tags/" in h]}
        self.expect("k03_03", shown)

    def test_k03_04_blog_unknown_tag_goes_back_with_message(self):
        response, view = self.get("/blog/tags/no-such-tag/", follow=True)
        self.expect("k03_04", {"redirects": response.redirect_chain, "status": response.status_code,
                               "message": self.banner(view), "posts": self.blog_posts(view)})

    def test_k03_05_blog_post_detail(self):
        shown = {}
        for title in ("Tracking Wild Yeast", "The Joy of (Baking) Soda"):
            _, view = self.get(self.path(title))
            shown[title] = {"lines": view.main.lines(), "links": view.main.links(),
                            "images": len(view.main.find_all("img")),
                            "title": view.title}
        self.expect("k03_05", shown)

    # =====================================================================
    # 4. 빵
    # =====================================================================
    def bread_cards(self, view):
        return [(t, h) for t, h in view.main.links() if h.startswith("/breads/")]

    def test_k04_01_bread_list_order_and_paging(self):
        # 예제 데이터의 빵은 11개라 12개씩 나뉘는 것을 볼 수 없다. 시험용 빵 14개를 더해 3쪽으로 만든다.
        _, base = self.get("/breads/")
        base_state = {"cards": self.bread_cards(base), "pager": base.main.lines()[-4:],
                      "pager_links": [(t, h) for t, h in base.main.links() if h.startswith("?")]}
        self.add_breads(14)
        pages = {}
        for query in ("", "?page=1", "?page=2", "?page=3", "?page=99", "?page=abc"):
            _, view = self.get("/breads/" + query)
            pages[query or "(none)"] = {
                "titles": [t.split(" Origin")[0].split(" Type")[0] for t, h in self.bread_cards(view)],
                "pager": [(t, h) for t, h in view.main.links() if h.startswith("?")],
                "pager_text": view.main.lines()[-9:],
            }
        # 원본 버그: 빵이 한 쪽(11개)뿐인데도 「previous 1 next」가 나오고,
        # 쪽 번호 링크가 `?page=&page=N` 꼴이다. 그대로 지킨다.
        self.expect("k04_01", {"one_page_state": base_state, "pages": pages})

    def test_k04_02_bread_list_shows_origin_and_type(self):
        _, view = self.get("/breads/")
        self.expect("k04_02", self.bread_cards(view))

    def make_full_bread(self):
        BreadPage = model("breads", "BreadPage")
        index = model("breads", "BreadsIndexPage").objects.get()
        country = model("breads", "Country").objects.get(title="Japan")
        kind = model("breads", "BreadType").objects.get(title="Sweet bun")
        page = BreadPage(title="Detail Loaf", slug="detail-loaf", introduction="Every field is filled.",
                         origin=country, bread_type=kind)
        index.add_child(instance=page)
        page.ingredients = list(model("breads", "BreadIngredient").objects.filter(name__in=["Yeast", "Salt"]))
        page.save()
        return page

    def test_k04_03_bread_detail(self):
        full = self.make_full_bread()
        shown = {}
        for title in ("Anadama", full.title):
            _, view = self.get(self.path(title))
            shown[title] = {"lines": view.main.lines(), "links": view.main.links(),
                            "images": len(view.main.find_all("img"))}
        self.expect("k04_03", shown)

    def test_k04_04_empty_values_are_hidden(self):
        # 원산지 · 종류 · 재료 · 소개가 모두 빈 빵
        BreadPage = model("breads", "BreadPage")
        index = model("breads", "BreadsIndexPage").objects.get()
        index.add_child(instance=BreadPage(title="Plain Loaf", slug="plain-loaf"))
        _, detail = self.get("/breads/plain-loaf/")
        _, listing = self.get("/breads/")
        card = [(t, h) for t, h in self.bread_cards(listing) if h == "/breads/plain-loaf/"]
        self.expect("k04_04", {"detail_lines": detail.main.lines(), "list_card": card})

    # =====================================================================
    # 5. 매장
    # =====================================================================
    def location_state(self, moment, titles=None):
        out = {}
        with at(moment):
            for title in titles or ["Akranes", "Hof", "Höfn", "Reykjavik", "Selfoss", "Vik"]:
                _, view = self.get(self.path(title))
                out[title] = [l for l in view.main.lines() if "location is currently" in l]
        return out

    def test_k05_01_location_list_sorted_by_title(self):
        _, view = self.get("/locations/")
        self.expect("k05_01", {"lines": view.main.lines(), "links": view.main.links()})

    def test_k05_02_location_detail_address_map_body(self):
        shown = {}
        for title in ("Akranes", "Vik"):
            _, view = self.get(self.path(title))
            script = " ".join(s.text() for s in view.root.find_all("script") if not s.get("src"))
            lat = re.findall(r"lat:\s*([-\d.]+)", script)
            lng = re.findall(r"lng:\s*([-\d.]+)", script)
            api = [s.get("src") for s in view.root.find_all("script") if "maps.googleapis" in (s.get("src") or "")]
            shown[title] = {"lines": view.main.lines(), "map_lat": lat, "map_lng": lng,
                            "map_script": [re.sub(r"key=[^&]*", "key=KEY", a) for a in api],
                            "map_box": bool(view.main.find("div", id="map"))}
        self.expect("k05_02", shown)

    def test_k05_03_opening_hours_by_day_and_closed(self):
        shown = {}
        for title in ("Akranes", "Hof", "Höfn", "Reykjavik", "Selfoss", "Vik"):
            _, view = self.get(self.path(title))
            shown[title] = [t.text() for t in view.main.find_all("time")]
        self.expect("k05_03", shown)

    def test_k05_04_open_or_closed_sentence(self):
        wednesday = datetime(2022, 4, 13)
        sunday = datetime(2022, 4, 17)
        cases = {
            "수 10:00": wednesday.replace(hour=10),
            "수 05:00": wednesday.replace(hour=5),
            "수 23:00": wednesday.replace(hour=23),
            "일 10:00": sunday.replace(hour=10),
            "일 12:00:00 (Vik 닫는 시각 정각)": sunday.replace(hour=12),
            "일 12:00:01": sunday.replace(hour=12, second=1),
            "수 08:00:00 (Vik 여는 시각 정각)": wednesday.replace(hour=8),
            "수 07:59:59": wednesday.replace(hour=7, minute=59, second=59),
            "화 10:00 (Selfoss 휴무)": datetime(2022, 4, 12, 10),
        }
        self.expect("k05_04", {name: self.location_state(moment) for name, moment in cases.items()})

    # =====================================================================
    # 6. 검색
    # =====================================================================
    def search(self, query, page=None):
        url = "/search/?q=%s" % query
        if page:
            url += "&page=%s" % page
        response, view = self.get(url)
        return {"status": response.status_code, "lines": view.main.lines(),
                "links": [(t, h) for t, h in view.main.links()]}

    def test_k06_01_search_finds_posts_breads_locations(self):
        # 원본 동작: 결과는 글 → 빵 → 매장이 아니라 페이지 트리 순서로 나오고,
        # 빵에는 「Bread」(쌍점 없음), 글에는 「Blog post:」, 매장에는 「Location:」가 붙는다.
        queries = ["bagel", "yeast", "reykjavik", "bread", "iceland", "BAGEL"]
        self.expect("k06_01", {q: self.search(q) for q in queries})

    def test_k06_02_search_without_words_is_empty(self):
        shown = {
            "q 없음": self.get("/search/")[1].main.lines(),
            "q 빈칸": self.get("/search/?q=")[1].main.lines(),
            "맞는 것 없음": self.get("/search/?q=qqqzzzxxx")[1].main.lines(),
        }
        self.expect("k06_02", shown)

    def test_k06_03_search_pages_of_ten(self):
        # 예제 데이터만으로는 10개를 넘는 결과가 없다. 같은 낱말을 가진 시험용 빵 14개를 더한다.
        self.add_breads(14, prefix="Zzyx Loaf")
        shown = {}
        for page in (None, 1, 2, 3, "abc"):
            result = self.search("zzyx", page)
            shown["page=%s" % page] = {"count": len([h for t, h in result["links"] if h.startswith("/breads/")]),
                                       "lines": result["lines"]}
        # 원본 버그: 검색 결과 화면에는 쪽 이동 링크가 없다. 주소에 ?page=N 을 직접 써야 한다.
        shown["links_to_other_pages"] = [h for t, h in self.search("zzyx", 1)["links"] if "page=" in h]
        self.expect("k06_03", shown)

    # =====================================================================
    # 7. 문의
    # =====================================================================
    def form_fields(self, view):
        fields = []
        for box in view.main.find_all("div"):
            if "aria-required" not in box.attrs:
                continue
            label = box.find("label")
            control = box.find("input") or box.find("select") or box.find("textarea")
            options = [o.text() for o in box.find_all("option")]
            fields.append({"label": label.text() if label else None, "required": box.get("aria-required"),
                           "star": bool(box.find("span", **{"class": "required"})),
                           "control": control.tag if control else None,
                           "type": control.get("type") if control else None,
                           "name": control.get("name") if control else None, "options": options})
        return fields

    def test_k07_01_contact_form_shows_fields(self):
        _, view = self.get("/contact-us/")
        form = view.main.find("form")
        self.expect("k07_01", {"lines": view.main.lines(), "action": form.get("action"),
                               "method": form.get("method"), "fields": self.form_fields(view)})

    def valid_message(self, view=None):
        view = view or self.get("/contact-us/")[1]
        fields = {f["name"]: f for f in self.form_fields(view)}
        data = {}
        for name, field in fields.items():
            if field["type"] == "email":
                data[name] = "visitor@example.com"
            elif field["options"]:
                data[name] = field["options"][0]
            else:
                data[name] = "Test value for %s" % name
        return data, fields

    def test_k07_02_sending_shows_thank_you(self):
        data, _ = self.valid_message()
        response = self.client.post("/contact-us/", data)
        view = page_view(response)
        self.expect("k07_02", {"status": response.status_code, "lines": view.main.lines(),
                               "form_still_shown": bool(view.main.find("form"))})

    def test_k07_03_missing_required_shows_error(self):
        data, fields = self.valid_message()
        shown = {}
        for name in list(fields) + ["(전부 비움)"]:
            body = {k: ("" if name == "(전부 비움)" or k == name else v) for k, v in data.items()}
            response = self.client.post("/contact-us/", body)
            view = page_view(response)
            alerts = [li.text() for li in view.main.find_all("li") if li.get("role") == "alert"]
            shown[name] = {"status": response.status_code, "alerts": alerts,
                           "thank_you": any(l.startswith("Thanks!") for l in view.main.lines()),
                           "form_shown": bool(view.main.find("form"))}
        # 원본 버그: 화면에 오류 문구를 그리는 곳은 「Subject」 하나뿐이다. 다른 항목을 비우면
        # 양식이 다시 나오지만 이유는 어디에도 쓰이지 않는다. 그대로 지킨다.
        self.expect("k07_03", shown)

    # =====================================================================
    # 8. 기타 화면
    # =====================================================================
    def test_k08_01_standard_page(self):
        _, view = self.get("/about/")
        self.expect("k08_01", {"lines": view.main.lines(), "links": view.main.links(),
                               "images": len(view.main.find_all("img")), "title": view.title})

    def test_k08_02_gallery_shows_collection_images(self):
        _, view = self.get("/gallery/")
        gallery = model("base", "GalleryPage").objects.get()
        in_collection = model("wagtailimages", "Image").objects.filter(collection=gallery.collection).count()
        self.expect("k08_02", {"lines": view.main.lines(),
                               "captions": [c.text() for c in view.main.find_all("figcaption")],
                               "images": len(view.main.find_all("img")), "images_in_collection": in_collection})

    # =====================================================================
    # 9. 외부 연동 API  (응답 전체가 그대로여야 한다)
    # =====================================================================
    def api(self, url):
        response = self.client.get(url)
        try:
            body = response.json()
        except ValueError:
            body = response.content.decode("utf-8")
        return {"status": response.status_code, "body": body}

    def test_k09_01_api_pages_list(self):
        # 한 번에 줄 수 있는 최대는 20개다(limit=100은 400). 31쪽을 두 번에 나누어 본다.
        self.expect("k09_01", {"default": self.api("/api/v2/pages/"),
                               "first_20": self.api("/api/v2/pages/?limit=20"),
                               "rest": self.api("/api/v2/pages/?limit=20&offset=20"),
                               "limit_100": self.api("/api/v2/pages/?limit=100")})

    def test_k09_02_api_page_detail(self):
        ids = {t: self.page(t).pk for t in ("About", "Welcome to the Wagtail Bakery!", "Anadama",
                                            "Tracking Wild Yeast", "Reykjavik", "Breads", "Blog", "Contact Us")}
        self.expect("k09_02", {t: self.api("/api/v2/pages/%d/" % pk) for t, pk in ids.items()}
                    | {"없는 번호": self.api("/api/v2/pages/99999/")})

    def test_k09_03_api_images_and_documents(self):
        doc = self.add_document()
        first = model("wagtailimages", "Image").objects.order_by("pk").first()
        self.expect("k09_03", {
            "images": self.api("/api/v2/images/"),
            "images_page_2": self.api("/api/v2/images/?limit=20&offset=20"),
            "image": self.api("/api/v2/images/%d/" % first.pk),
            "documents": self.api("/api/v2/documents/"),
            "document": self.api("/api/v2/documents/%d/" % doc.pk),
        })

    def test_k09_04_api_filter_order_search_paging(self):
        blog_id = self.page("Blog").pk
        queries = ["?type=breads.BreadPage", "?type=blog.BlogPage&limit=20", "?child_of=%d" % blog_id,
                   "?order=title&limit=20", "?order=-title&limit=20", "?order=-first_published_at&limit=20",
                   "?order=title&limit=20&offset=20", "?search=bagel", "?search=yeast&type=blog.BlogPage",
                   "?limit=3", "?limit=3&offset=2", "?limit=3&offset=40", "?limit=1000", "?limit=abc",
                   "?type=nothing.Here", "?child_of=99999", "?nonsense=1", "?slug=about"]
        shown = {q: self.api("/api/v2/pages/" + q) for q in queries}
        # order=random 은 부를 때마다 순서가 달라서 순서는 보지 않고 개수만 본다
        rnd = self.api("/api/v2/pages/?order=random&limit=20")
        shown["?order=random&limit=20"] = {"status": rnd["status"], "total": rnd["body"]["meta"]["total_count"],
                                           "items": len(rnd["body"]["items"]),
                                           "ids": sorted(i["id"] for i in rnd["body"]["items"])
                                           if False else "(순서 · 선택은 매번 다름)"}
        self.expect("k09_04", shown)

    def test_k09_05_api_hides_private_pages(self):
        BreadPage = model("breads", "BreadPage")
        index = model("breads", "BreadsIndexPage").objects.get()
        draft = BreadPage(title="Draft Bread", slug="draft-bread", live=False)
        index.add_child(instance=draft)
        hidden = BreadPage(title="Members Only Bread", slug="members-only-bread")
        index.add_child(instance=hidden)
        model("wagtailcore", "PageViewRestriction").objects.create(page=hidden, restriction_type="password",
                                                                   password="secret")
        listing = self.api("/api/v2/pages/?type=breads.BreadPage&limit=20")
        titles = [item["title"] for item in listing["body"]["items"]]
        self.expect("k09_05", {"titles": titles, "total": listing["body"]["meta"]["total_count"],
                               "draft_detail": self.api("/api/v2/pages/%d/" % draft.pk)["status"],
                               "restricted_detail": self.api("/api/v2/pages/%d/" % hidden.pk)["status"],
                               "search": self.api("/api/v2/pages/?search=bread&limit=20")["body"]["meta"]["total_count"]})

    # =====================================================================
    # 10. 데이터
    # =====================================================================
    def test_k10_01_pages_unchanged(self):
        Page = model("wagtailcore", "Page")
        rows = [[p.depth, p.url_path, p.slug, p.live, p.content_type.model, p.show_in_menus,
                 str(p.first_published_at)] for p in Page.objects.order_by("path")]
        self.expect("k10_01", {"count": len(rows), "rows": rows})

    def test_k10_02_images_unchanged(self):
        import os
        from django.conf import settings
        Image = model("wagtailimages", "Image")
        rows = []
        for image in Image.objects.order_by("pk"):
            rows.append([image.pk, image.title, image.file.name, image.collection.name, image.width, image.height,
                         os.path.exists(os.path.join(settings.MEDIA_ROOT, image.file.name))])
        self.expect("k10_02", {"count": len(rows), "rows": rows})

    def test_k10_03_every_page_opens(self):
        Page = model("wagtailcore", "Page")
        opened = {}
        for p in Page.objects.filter(depth__gt=1).order_by("path"):
            url = p.url_path.replace("/home/", "/", 1) if p.url_path != "/home/" else "/"
            response, view = self.get(url)
            opened[p.url_path] = {"status": response.status_code,
                                  "shows_text": bool(view.main and view.main.text())}
        self.expect("k10_03", opened)
