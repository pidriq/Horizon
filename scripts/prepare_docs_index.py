"""Generate docs/index.html for the Cloudflare Pages deploy.

Picks the newest summary markdown (preferring Chinese) from docs/_posts or
data/summaries and renders a minimal static homepage embedding it.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"


def candidates():
    found = []
    for base in (DOCS / "_posts", ROOT / "data" / "summaries"):
        if base.is_dir():
            found += [p for p in base.rglob("*.md") if p.is_file()]
    return sorted(found, key=lambda p: ("zh" in p.name, p.name), reverse=True)


def strip_front_matter(text):
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            return parts[2].lstrip()
    return text


def render(md):
    out = []
    for line in md.splitlines():
        line = line.rstrip()
        if not line:
            continue
        esc = html.escape(line)
        esc = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
                     r'<a href="\2">\1</a>', esc)
        esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
        m = re.match(r"(#{1,6})\s+(.*)", esc)
        if m:
            level = min(len(m.group(1)) + 1, 6)
            out.append(f"<h{level}>{m.group(2)}</h{level}>")
        elif esc.startswith("- "):
            out.append(f"<li>{esc[2:]}</li>")
        else:
            out.append(f"<p>{esc}</p>")
    return "\n".join(out)


def main():
    posts = candidates()
    if posts:
        latest = posts[0]
        body = render(strip_front_matter(latest.read_text(encoding="utf-8")))
        source = html.escape(latest.name)
    else:
        body = "<p>暂无摘要。</p>"
        source = "none"
    page = (
        "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        "<title>Horizon 每日摘要</title>\n"
        "<style>body{font-family:system-ui,sans-serif;max-width:760px;"
        "margin:2rem auto;padding:0 1rem;line-height:1.7;color:#111}"
        "a{color:#0969da}li{margin:.3rem 0}</style>\n</head>\n<body>\n"
        "<h1>Horizon 每日摘要</h1>\n" + body +
        f"\n<footer><small>source: {source}</small></footer>\n</body>\n</html>\n"
    )
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "index.html").write_text(page, encoding="utf-8")
    print(f"wrote docs/index.html from {source}")


if __name__ == "__main__":
    main()
