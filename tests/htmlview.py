"""화면 HTML에서 유저가 보는 것(글 · 순서 · 링크)만 꺼내는 작은 도구.

HTML 태그 모양이나 클래스 이름이 바뀌어도 깨지지 않게, 태그 이름 · 접근성 이름(aria-label) ·
글자로만 찾는다. 표준 라이브러리만 쓴다(옛 판과 새 판 모두에서 돌아야 하기 때문이다).
"""
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param",
        "source", "track", "wbr"}
BLOCK = {"address", "article", "aside", "blockquote", "body", "br", "dd", "details", "div", "dl",
         "dt", "fieldset", "figcaption", "figure", "footer", "form", "h1", "h2", "h3", "h4", "h5",
         "h6", "header", "hr", "li", "main", "nav", "ol", "p", "pre", "section", "table", "td",
         "th", "tr", "ul", "label", "option", "select", "textarea", "button", "input"}
NOT_SHOWN = {"script", "style", "head", "title", "template", "noscript"}
# 새 요소가 열리면 열려 있던 같은 종류가 닫히는 것(끝 태그를 생략하는 HTML)
CLOSES_ON_OPEN = {"li": {"li"}, "p": {"p"}, "dt": {"dt", "dd"}, "dd": {"dt", "dd"},
                  "option": {"option"}, "tr": {"tr"}, "td": {"td", "th"}, "th": {"td", "th"}}
P_CLOSERS = {"address", "blockquote", "div", "dl", "fieldset", "figure", "footer", "form", "h1",
             "h2", "h3", "h4", "h5", "h6", "header", "hr", "main", "nav", "ol", "p", "pre",
             "section", "table", "ul"}


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.children = []

    def get(self, name, default=""):
        value = self.attrs.get(name)
        return default if value is None else value

    def has_class(self, name):
        return name in self.get("class").split()

    def elements(self):
        """자기 아래 모든 요소를 문서 순서대로."""
        for child in self.children:
            if isinstance(child, Node):
                yield child
                yield from child.elements()

    def find_all(self, tag=None, **attrs):
        found = []
        for node in self.elements():
            if tag is not None and node.tag != tag:
                continue
            if all(node.get(k.replace("_", "-")) == v for k, v in attrs.items()):
                found.append(node)
        return found

    def find(self, tag=None, **attrs):
        found = self.find_all(tag, **attrs)
        return found[0] if found else None

    def text(self):
        parts = []
        self._collect(parts)
        return " ".join("".join(parts).split())

    def lines(self):
        """보이는 글을 블록(문단 · 제목 · 항목)마다 한 줄로. 화면에서 위에서 아래로 읽는 순서다."""
        parts = []
        self._collect(parts, "\n")
        out = []
        for raw in "".join(parts).split("\n"):
            line = " ".join(raw.split())
            if line:
                out.append(line)
        return out

    def _collect(self, parts, sep=" "):
        if self.tag in NOT_SHOWN:
            return
        block = self.tag in BLOCK
        if block:
            parts.append(sep)
        for child in self.children:
            if isinstance(child, Node):
                child._collect(parts, sep)
            else:
                parts.append(child.replace("\n", " ") if sep != " " else child)
        if block:
            parts.append(sep)

    def links(self):
        """(보이는 글, 주소) 목록. 주소가 없는 a 는 뺀다."""
        return [(a.text(), a.get("href")) for a in self.find_all("a") if a.get("href")]


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("[root]", {}, None)
        self.current = self.root

    def handle_starttag(self, tag, attrs):
        # 끝 태그를 생략한 li · p 따위를 닫는다
        if tag in CLOSES_ON_OPEN:
            node = self.current
            while node is not self.root and node.tag not in ("ul", "ol", "div", "table", "dl", "select"):
                if node.tag in CLOSES_ON_OPEN[tag]:
                    self.current = node.parent
                    break
                node = node.parent
        if tag in P_CLOSERS and self.current.tag == "p":
            self.current = self.current.parent
        node = Node(tag, attrs, self.current)
        self.current.children.append(node)
        if tag not in VOID:
            self.current = node

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, attrs, self.current)
        self.current.children.append(node)

    def handle_endtag(self, tag):
        node = self.current
        while node is not self.root:
            if node.tag == tag:
                self.current = node.parent
                return
            node = node.parent

    def handle_data(self, data):
        self.current.children.append(data)


def parse(html):
    builder = _Builder()
    builder.feed(html)
    builder.close()
    return builder.root


def page_view(response):
    """응답 하나에서 화면의 영역을 찾아 돌려준다."""
    html = response.content.decode("utf-8")
    root = parse(html)
    return PageView(root, response.status_code)


class PageView:
    def __init__(self, root, status):
        self.root = root
        self.status = status

    @property
    def main(self):
        return self.root.find("main")

    @property
    def menu(self):
        return self.root.find("nav", aria_label="Primary site navigation")

    @property
    def breadcrumb(self):
        return self.root.find("nav", aria_label="breadcrumb")

    @property
    def footer(self):
        return self.root.find("footer")

    @property
    def title(self):
        node = self.root.find("title")
        return node.text() if node else ""

    @property
    def search_form(self):
        return self.root.find("form", role="search")

    @property
    def menu_button(self):
        return self.root.find("button", aria_label="Mobile menu")
