"""CDN에서 로컬 vendor 사본을 다시 받는다. 버전 올릴 때만 실행(평소엔 불필요).
ui.py HEAD의 <script>/<link> 버전 문자열과 아래 URL을 맞춰서 바꿀 것."""
import re
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent

FILES = {
    "marked.min.js": "https://cdn.jsdelivr.net/npm/marked/marked.min.js",
    "chart.min.js": "https://cdn.jsdelivr.net/npm/chart.js@4",
    "mermaid.min.js": "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js",
    "katex/katex.min.css": "https://cdn.jsdelivr.net/npm/katex@0.16/dist/katex.min.css",
    "katex/katex.min.js": "https://cdn.jsdelivr.net/npm/katex@0.16/dist/katex.min.js",
    "katex/auto-render.min.js": "https://cdn.jsdelivr.net/npm/katex@0.16/dist/contrib/auto-render.min.js",
}


def fetch(url: str, dest: Path) -> bytes:
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = urllib.request.urlopen(url, timeout=30).read()
    dest.write_bytes(data)
    return data


def main():
    for rel, url in FILES.items():
        dest = HERE / rel
        print(f"{rel} <- {url}")
        fetch(url, dest)

    # katex.min.css가 참조하는 fonts/*.{woff2,woff,ttf}도 같이 받는다
    css_text = (HERE / "katex/katex.min.css").read_text(encoding="utf-8")
    font_files = sorted(set(re.findall(r"fonts/[A-Za-z0-9_.-]+\.(?:woff2|woff|ttf)", css_text)))
    base = "https://cdn.jsdelivr.net/npm/katex@0.16/dist/"
    for f in font_files:
        dest = HERE / "katex" / f
        print(f"{f} <- {base}{f}")
        fetch(base + f, dest)

    print(f"done: {len(FILES)} files + {len(font_files)} fonts")


if __name__ == "__main__":
    main()
