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
        "<style>*{box-sizing:border-box}body{font-family:system-ui,-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;max-width:1100px;background:#101116;color:#e8e9ec;"
        "margin:0 auto;padding:24px 20px 48px;line-height:1.75}h1{font-size:28px;margin:8px 0 4px}h1::before{content:'📰 ';color:#e5484d}h2{font-size:22px;color:#fff}h3{color:#e5484d;font-size:15px;letter-spacing:.08em;margin-top:32px}h4{background:#1b1d24;border:1px solid #262933;border-radius:14px;padding:16px 18px 4px;margin:18px 0 0;font-size:17px;line-height:1.5}p,li{color:#c9ccd4}"
        "a{color:#7ab8ff;text-decoration:none}a:hover{text-decoration:underline}li{margin:.35rem 0}strong{color:#fff}footer{color:#8a8f9c;margin-top:36px;border-top:1px solid #262933;padding-top:14px}</style>\n</head>\n<body>\n"
        "<h1>Horizon 每日摘要</h1>\n" + body +
        f"\n<footer><small>source: {source}</small></footer>\n</body>\n</html>\n"
    )
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "index.html").write_text(page, encoding="utf-8")
    print(f"wrote docs/index.html from {source}")


if __name__ == "__main__":
    main()
