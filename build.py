"""CS Atlas의 기본 공부 페이지를 공개용 정적 HTML(docs/)로 뽑는다. Atlas 코드는 읽기만 한다."""

import html
import json
import posixpath
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote, unquote

from flask import Flask, render_template_string

ROOT = Path(__file__).resolve().parent
ATLAS = ROOT.parents[1] / "_Apps" / "CS_Atlas"
OUT = ROOT / "docs"
sys.path.insert(0, str(ATLAS))

import core  # noqa: E402
from ui import HEAD, _head  # noqa: E402
import arch_app  # noqa: E402
import cs_app  # noqa: E402

SITE_BRAND = "컴퓨터 시스템"
SITE_SUB = "컴퓨터 아키텍처 · 프로그래밍 언어 · 컴파일러 · 그래픽스"
# (Atlas 분야 fslug, 화면 이름) — 공개할 분야만.
FIELDS = [("Programming_Languages", "프로그래밍 언어"), ("Compilers", "컴파일러"),
          ("Computer_Graphics", "그래픽스")]
ARCH_LABEL = "컴퓨터 아키텍처"
ARCH_DIR = "Computer_Architecture"

# 링크·그림 주소가 이 꼴이면 비공개 자료를 가리키는 것 — 빌드 실패.
BAD_TARGET = re.compile(r"^/|\.pdf\b|^[A-Za-z]:[\\/]|localhost|127\.0\.0\.1|\.md\b", re.I)
# 본문 글자로 남은 내부 경로·파일명 — 유출은 아니지만 보고한다.
TEXT_MENTIONS = {"내부 폴더명": r"_(?:Papers|Courses|Books|Labs)\b",
                 "Atlas 주소": r"/(?:arch|cs)/[a-z]+", "PDF 파일명": r"[\w.-]+\.pdf\b"}

_MD_LINK_RE = re.compile(r"(!?)\[([^\[\]]*)\]\(([^)\s]*)\)")
_HTML_A_RE = re.compile(r'<a\s[^>]*href="([^"]*)"[^>]*>(.*?)</a>', re.S)
_HTML_IMG_RE = re.compile(r'<img\s[^>]*src="([^"]*)"[^>]*>', re.S)
_ALT_RE = re.compile(r'alt="([^"]*)"')
_ATTR_RE = re.compile(r'(?:href|src)="([^"]*)"')
_WIKI_RE = re.compile(r"\[\[([^\[\]|]+?)(?:\|([^\[\]]+?))?\]\]")
_CODE_RE = re.compile(r"(```[\s\S]*?```|`[^`\n]*`)")


def h1_title(path, fallback):
    m = re.search(r"^#\s+(.+)$", core.strip_frontmatter(path.read_text(encoding="utf-8")), re.M)
    return m.group(1).strip() if m else fallback


def collect_pages():
    """공개 페이지 목록: {src, out, title, ...}. 링크 해석의 기준표이기도 하다."""
    pages = []
    for stem, meta in core.notes_index().items():
        pages.append({"kind": "arch", "src": core.NOTES_ROOT / f"{stem}.md",
                      "out": f"{ARCH_DIR}/{stem}.html", "stem": stem, "title": meta["title"]})
    groups, lookup = cs_app.cs_study_data()
    fields = []
    for fslug, label in FIELDS:
        dom, item = next(((g, it) for g in groups for it in g["items"] if it.get("fslug") == fslug), (None, None))
        if not item:
            raise SystemExit(f"Atlas에서 분야 {fslug}를 못 찾음")
        notes = []
        for n in core.flat_field_notes(item.get("notes", [])):
            title = str(n["title"]).strip('"')
            if title == n["stem"]:  # frontmatter title이 없으면 Atlas는 파일명을 준다 — 본문 첫 제목을 쓴다
                title = h1_title(lookup[n["slug"]], title)
            notes.append({"stem": n["stem"], "slug": n["slug"], "num": n.get("num"), "title": title})
        for n in item.get("aux_notes", []):
            notes.append({"stem": n["stem"], "slug": n["slug"], "num": None,
                          "title": h1_title(lookup[n["slug"]], n["title"])})
        field = {"fslug": fslug, "label": label, "dom": dom, "item": item, "notes": notes}
        fields.append(field)
        pages.append({"kind": "field", "src": lookup[item["slug"]], "out": f"{fslug}/index.html",
                      "stem": "README", "title": label, "field": field})
        for n in notes:
            pages.append({"kind": "fnote", "src": lookup[n["slug"]], "out": f"{fslug}/{n['stem']}.html",
                          "stem": n["stem"], "title": n["title"], "field": field, "note": n})
    return pages, fields


def rel_href(page, target_out, anchor=""):
    rel = posixpath.relpath(target_out, posixpath.dirname(page["out"]) or ".")
    return quote(rel, safe="/.-_") + anchor


class Linker:
    def __init__(self, pages):
        self.by_src = {p["src"].resolve(): p for p in pages}
        self.by_stem = {}
        for p in pages:
            if p["stem"] != "README":
                self.by_stem.setdefault(p["stem"], p)
        self.by_route = {f"/arch/notes/{p['stem']}": p for p in pages if p["kind"] == "arch"}
        for p in pages:
            if p["kind"] == "field":
                self.by_route[f"/cs/domain/{p['field']['dom']['dslug']}/{p['field']['fslug']}"] = p
            elif p["kind"] == "fnote":
                self.by_route[f"/cs/domain/{p['field']['dom']['dslug']}/{p['field']['fslug']}/{p['stem']}"] = p

    def resolve(self, page, target):
        """링크 대상 → 공개 페이지(있으면), 앵커."""
        path, _, anchor = target.partition("#")
        anchor = f"#{anchor}" if anchor else ""
        if not path:
            return None, anchor
        if path.startswith("/"):
            return self.by_route.get(re.sub(r"/+$", "", path)), anchor
        if re.match(r"^[a-z]+:", path, re.I):
            return None, anchor
        try:
            f = (page["src"].parent / path).resolve()
        except Exception:
            return None, anchor
        if f.is_dir():
            f = f / "README.md"
        return self.by_src.get(f), anchor

    def wiki(self, page, m):
        target, alias = m.group(1).strip(), m.group(2)
        stem = re.sub(r"\.md$", "", target.split("#")[0], flags=re.I).split("/")[-1]
        hit = self.by_stem.get(stem)
        if page["kind"] == "arch" and not hit:
            resolved = core._resolve_note_target(stem)
            hit = self.by_stem.get(resolved) if resolved else None
        label = (alias or (hit["title"] if hit else stem)).strip()
        return f"[{label}]({rel_href(page, hit['out'])})" if hit else label


_META_RE = re.compile(r"AI 초안|자동 초안|사람 검증|사람 검토|그룹 \d+편 중")


def strip_meta_quote(text):
    """인용문 속 작업 메모 문장만 뺀다. 같은 인용문 안의 다른 문장과 코드블록은 그대로 둔다."""
    out, dropping, prev_ended, in_code = [], False, True, False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        if in_code or not line.startswith(">"):
            out.append(line)
            dropping, prev_ended = False, True
            continue
        inner = line[1:].strip()
        if _META_RE.search(inner):
            dropping = True
        elif not (dropping and not prev_ended):  # 메모 문장이 다음 줄로 이어진 경우만 계속 뺀다
            dropping = False
        if not dropping:
            out.append(line)
        prev_ended = bool(re.search(r"[.!?。)]$|다\.?$", inner))
    return "\n".join(out)


def publicize_md(page, linker):
    """frontmatter·안내 인용 제거, 공개 페이지 간 링크는 상대경로로, 그 밖은 글자만, 로컬 그림은 설명만."""
    text = core.strip_frontmatter(page["src"].read_text(encoding="utf-8"))
    if page["kind"] != "arch":
        text = core.strip_orientation_quote(text)
    else:
        text = strip_meta_quote(text)

    def md_link(m):
        bang, label, target = m.groups()
        if target.startswith(("http://", "https://", "mailto:")) or target.startswith("#"):
            return m.group(0)
        if bang:
            return f"*{label}*" if label else ""
        hit, anchor = linker.resolve(page, target)
        if hit:
            return f"[{label}]({rel_href(page, hit['out'], anchor)})"
        # VPN[31:22](10비트) 같은 표기는 링크가 아니다 — 글자를 그대로 보여준다
        if not re.search(r"[/.]", target):
            return f"\\[{label}\\]({target})"
        return label

    def a_tag(m):
        target, inner = m.groups()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            return m.group(0)
        hit, anchor = linker.resolve(page, target)
        return f'<a href="{rel_href(page, hit["out"], anchor)}">{inner}</a>' if hit else inner

    def img_tag(m):
        if m.group(1).startswith(("http://", "https://", "data:")):
            return m.group(0)
        alt = _ALT_RE.search(m.group(0))
        return f"<p><em>{alt.group(1)}</em></p>" if alt else ""

    def segment(seg):
        seg = _MD_LINK_RE.sub(md_link, seg)
        seg = _HTML_A_RE.sub(a_tag, seg)
        seg = _HTML_IMG_RE.sub(img_tag, seg)
        # 위키링크가 만든 링크를 위 md 링크 처리가 다시 건드리지 않도록 마지막에 바꾼다
        return _WIKI_RE.sub(lambda m: linker.wiki(page, m), seg)

    parts = _CODE_RE.split(text)
    return "".join(p if i % 2 else segment(p) for i, p in enumerate(parts))


def bad_targets(text, out_rel=None):
    """비공개 주소를 가리키거나, docs/ 안에 실제로 없는 파일을 가리키는 링크."""
    text = "".join(p for i, p in enumerate(_CODE_RE.split(text)) if i % 2 == 0)
    targets = [m.group(3) for m in re.finditer(r"(?<!\\)(!?)\[([^\[\]]*)\]\(([^)\s]*)\)", text)]
    targets += _ATTR_RE.findall(text)
    bad = []
    for t in targets:
        if t.startswith(("http://", "https://", "mailto:", "data:", "#")) or re.search(r"\{\{|' \+|\$\{", t):
            continue
        if BAD_TARGET.search(t):
            bad.append(t)
        elif out_rel is not None:
            path = unquote(t.split("#")[0])
            if path and not (OUT / posixpath.dirname(out_rel) / path).resolve().is_file():
                bad.append(f"없는 파일: {t}")
    return bad


def site_nav(depth, fields):
    up = "../" * depth
    items = [(f"{up}index.html#{ARCH_DIR}", ARCH_LABEL, f"/{ARCH_DIR}/")]
    items += [(f"{up}{f['fslug']}/index.html", f["label"], f"/{f['fslug']}/") for f in fields]
    return "".join(f'    <a href="{h}" data-m="{re.escape(m)}">{t}</a>\n' for h, t, m in items)


def public_head(title, depth, fields):
    up = "../" * depth
    page = (HEAD.replace("@TITLE@", html.escape(title)).replace("@SUB@", SITE_SUB)
                .replace("@BRAND@", SITE_BRAND).replace("@BRANDHREF@", f"{up}index.html")
                .replace("@BREADCRUMB@", "").replace("@TOPNAV@", "")
                .replace("@AXISNAV@", site_nav(depth, fields)))
    # Atlas 상단 띠(사이트명+전체 이동)는 공개 사이트에선 제목과 겹치기만 한다
    page, n = re.subn(r'\s*<div class="topbar">[\s\S]*?</div>\n', "\n", page, count=1)
    if not n:
        raise SystemExit("Atlas HEAD의 topbar 구성이 바뀌었다 — build.py를 맞춰야 한다")
    return page.replace('"/static/', f'"{up}static/')


def strip_atlas_head(page, atlas_head, name):
    if not page.startswith(atlas_head):
        raise SystemExit(f"Atlas {name} 머리 구성이 바뀌었다 — build.py를 맞춰야 한다")
    return page[len(atlas_head):]


def arch_body():
    body = strip_atlas_head(arch_app.PAGE_ARCHNOTES,
                            _head("CS Atlas — 개념 노트", "컴퓨터 아키텍처 주제별 개념 노트 · 논문·강의 연결", "", "on"),
                            "PAGE_ARCHNOTES")
    body = body.replace('<div class="linkgroup"><div><a href="/arch"><b>← 컴퓨터 아키텍처</b></a></div></div>',
                        '<div class="linkgroup"><div><a href="../index.html"><b>← 처음으로</b></a></div></div>')
    return body.replace('href="/arch/notes/{{t.stem}}"', 'href="{{t.stem|urlencode}}.html"')


def field_body(page_tpl, name):
    body = strip_atlas_head(page_tpl, _head("CS Atlas — 분야" if name == "PAGE_FIELD" else "CS Atlas — 분야 노트",
                                            "분야별 학습 자료", axis="field"), name)
    body = body.replace('<a href="/cs/domain/{{dom.dslug}}#learning"><b>← {{dom.name}}</b></a>',
                        '<a href="../index.html"><b>← 처음으로</b></a>')
    body = re.sub(r'<div class="eyebrow">\{\{dom\.name\}\} 세부</div>\s*<nav class="weeks">[\s\S]*?</nav>',
                  "", body, count=1)
    body = re.sub(r'<div class="eyebrow">수집 논문</div>\s*<div class="linkgroup">.*?</div></div>',
                  "", body, count=1)
    body = body.replace('href="/cs/domain/{{dom.dslug}}/{{cur.fslug}}/{{n.stem}}"', 'href="{{n.stem|urlencode}}.html"')
    body = body.replace('href="/cs/domain/{{dom.dslug}}/{{cur.fslug}}/{{c.stem}}"', 'href="{{c.stem|urlencode}}.html"')
    if "/cs/" in body:
        raise SystemExit(f"{name} 안에 바꾸지 못한 /cs/ 링크가 남았다")
    return body


INDEX_BODY = """
<style>
.home { margin-top:var(--sp-5); }
.home .rtwo { grid-template-columns:repeat(3,minmax(0,1fr)); }
.home .wide { grid-column:1 / -1; }
.home .rbox h4 a { color:inherit; }
.home .subfields { margin-top:var(--sp-3); }
.home .subfields a.sf:hover { color:var(--fg); text-decoration:none; border-color:var(--line-2); }
.home .start { margin-top:var(--sp-3); font-size:var(--fs-sm); }
.toc { margin-top:var(--sp-7); }
.toc details { border-top:1px solid var(--line); padding:var(--sp-3) 0; }
.toc summary { cursor:pointer; font-weight:700; }
.toc summary span { color:var(--sub); font-weight:400; margin-left:6px; }
.toc .grp { margin-top:var(--sp-3); }
.toc .links { display:flex; flex-wrap:wrap; gap:6px 18px; margin-top:4px; word-break:keep-all; }
@media (max-width:920px) { .home .rtwo { grid-template-columns:minmax(0,1fr); } }
</style>
<main class="home">
  <div class="rtwo">
    <div class="rbox libcard wide" id="{{arch_dir}}">
      <h4><a href="{{arch_dir}}/{{groups[0].topics[0].stem|urlencode}}.html">{{arch_label}}</a>
        <span class="rchip">{{arch_n}}편</span></h4>
      <div class="subfields">
        {% for g in groups %}<a class="sf" href="{{arch_dir}}/{{g.topics[0].stem|urlencode}}.html">{{g.label}} {{g.topics|length}}</a>{% endfor %}
      </div>
      <div class="start"><a href="{{arch_dir}}/{{groups[0].topics[0].stem|urlencode}}.html">{{groups[0].topics[0].name}} →</a></div>
    </div>
    {% for f in fields %}
    <div class="rbox libcard" id="{{f.fslug}}">
      <h4><a href="{{f.fslug}}/index.html">{{f.label}}</a> <span class="rchip">{{f.notes|length}}편</span></h4>
      <div class="subfields">
        {% for n in f.notes[:8] %}<a class="sf" href="{{f.fslug}}/{{n.stem|urlencode}}.html">{{n.title}}</a>{% endfor %}
        {% if f.notes|length > 8 %}<span class="sf">외 {{f.notes|length - 8}}편</span>{% endif %}
      </div>
      <div class="start"><a href="{{f.fslug}}/index.html">분야 개요 →</a></div>
    </div>
    {% endfor %}
  </div>

  <section class="toc">
    <div class="rh2">전체 노트</div>
    <details>
      <summary>{{arch_label}}<span>{{arch_n}}편</span></summary>
      {% for g in groups %}
      <div class="grp"><div class="eyebrow">{{g.label}}</div>
        <div class="links">{% for t in g.topics %}<a href="{{arch_dir}}/{{t.stem|urlencode}}.html">{{t.name}}</a>{% endfor %}</div>
      </div>
      {% endfor %}
    </details>
    {% for f in fields %}
    <details>
      <summary>{{f.label}}<span>{{f.notes|length}}편</span></summary>
      <div class="links grp"><a href="{{f.fslug}}/index.html">분야 개요</a>
        {% for n in f.notes %}<a href="{{f.fslug}}/{{n.stem|urlencode}}.html">{% if n.num %}{{n.num}}. {% endif %}{{n.title}}</a>{% endfor %}</div>
    </details>
    {% endfor %}
  </section>
</main>
</body></html>"""


def main():
    pages, fields = collect_pages()
    linker = Linker(pages)
    # docs 자체는 남기고 안만 비운다 — 탐색기·셸이 폴더를 열어 두면 rmdir이 실패한다
    OUT.mkdir(exist_ok=True)
    for child in OUT.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    shutil.copytree(ATLAS / "static" / "vendor", OUT / "static" / "vendor")

    app = Flask(__name__)
    # Atlas 내부 분류명은 공개 화면에 맞게 바꾼다
    groups = [dict(g, label="기타" if g["label"].startswith("기타(") else g["label"])
              for g in core.notes_groups()]
    tpl_arch = arch_body()
    tpl_field = field_body(cs_app.PAGE_FIELD, "PAGE_FIELD")
    tpl_fnote = field_body(cs_app.PAGE_FIELD_NOTE, "PAGE_FIELD_NOTE")
    bad, mentions, written = {}, {k: {} for k in TEXT_MENTIONS}, []
    with app.app_context():
        for p in pages:
            md = publicize_md(p, linker)
            depth = p["out"].count("/")
            head = public_head(f"{p['title']} — {SITE_BRAND}", depth, fields)
            if p["kind"] == "arch":
                html_out = render_template_string(head + tpl_arch, groups=groups, cur=p["stem"], md=md)
            else:
                f = p["field"]
                cur = {"fslug": f["fslug"], "title": f["label"],
                       "notes": [dict(n, kind="leaf") for n in f["notes"]]}
                dom = {"name": f["label"], "dslug": ""}
                if p["kind"] == "field":
                    html_out = render_template_string(head + tpl_field, dom=dom, cur=cur, md=md)
                else:
                    html_out = render_template_string(head + tpl_fnote, dom=dom, cur=cur, note=p["note"],
                                                      notestem=p["stem"], md=md)
            written.append((p["out"], md, html_out))
            for name, pat in TEXT_MENTIONS.items():
                n = len(re.findall(pat, md))
                if n:
                    mentions[name][p["out"]] = n
            dest = OUT / p["out"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(html_out, encoding="utf-8")
        index_html = render_template_string(public_head(SITE_BRAND, 0, fields) + INDEX_BODY,
                                            groups=groups, fields=fields, arch_label=ARCH_LABEL, arch_dir=ARCH_DIR,
                                            arch_n=sum(len(g["topics"]) for g in groups))
        (OUT / "index.html").write_text(index_html, encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    written.append(("index.html", "", index_html))
    for out_rel, md, html_out in written:
        # md는 JSON으로 박혀 있어 HTML 검사와 따로 본다
        found = bad_targets(md, out_rel) + bad_targets(re.sub(r"renderMd(?:Into)?\([^\n]*", "", html_out), out_rel)
        if found:
            bad[out_rel] = sorted(set(found))

    counts = {k: sum(p["kind"] == k for p in pages) for k in ("arch", "field", "fnote")}
    print(json.dumps({"pages": counts, "bad_links": bad,
                      "text_mentions": {k: {"files": len(v), "count": sum(v.values())}
                                        for k, v in mentions.items()}},
                     ensure_ascii=False, indent=1))
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
