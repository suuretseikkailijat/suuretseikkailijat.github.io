"""Download Suuret Seikkailijat WordPress posts, pages, and images.

Divi shortcodes and layout wrappers are removed. The visible text, links,
lists, tables, and pictures are kept.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "import" / "raw"
OUT_POSTS = ROOT / "src" / "content" / "arkisto"
OUT_PAGES = ROOT / "src" / "content" / "sivut"
MEDIA = ROOT / "public" / "media"
BASE = "https://suuretseikkailijat.com"
API = f"{BASE}/wp-json/wp/v2"
UPLOAD_RE = re.compile(r"https?://suuretseikkailijat\.com/wp-content/uploads/[A-Za-z0-9_./%-]+")
SHORTCODE_RE = re.compile(r"\[/?et_pb_[^\]]*\]", re.I)
KEEP = {
    "p", "h1", "h2", "h3", "h4", "ul", "ol", "li", "a", "strong", "em", "b", "i",
    "br", "img", "table", "thead", "tbody", "tr", "th", "td", "blockquote",
    "figure", "figcaption", "hr",
}

client = httpx.Client(timeout=60, follow_redirects=True, headers={"User-Agent": "suuretseikkailijat-import"})


def get_all(path: str) -> list[dict]:
    items: list[dict] = []
    page = 1
    while True:
        response = client.get(f"{API}/{path}", params={"per_page": 100, "page": page})
        if response.status_code == 400 and page > 1:
            break
        response.raise_for_status()
        batch = response.json()
        if not batch:
            break
        items.extend(batch)
        total = int(response.headers.get("X-WP-TotalPages", "1"))
        if page >= total:
            break
        page += 1
    return items


def yaml_quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def plain_title(value: str) -> str:
    text = BeautifulSoup(html.unescape(value), "html.parser").get_text(" ", strip=True)
    return re.sub(r"\s+", " ", text)


def normalize_upload(url: str) -> str:
    clean = url.split("?")[0].rstrip(").,")
    return clean.replace("http://suuretseikkailijat.com/", "https://suuretseikkailijat.com/")


def local_media_path(url: str) -> Path:
    relative = urlparse(normalize_upload(url)).path.removeprefix("/wp-content/uploads/").lstrip("/")
    return MEDIA / relative


def download(url: str, cache: dict[str, str]) -> str | None:
    clean = normalize_upload(url)
    if clean in cache:
        return cache[clean]
    target = local_media_path(clean)
    public_url = "/" + target.relative_to(ROOT / "public").as_posix()
    if not target.exists() or target.stat().st_size == 0:
        try:
            response = client.get(clean)
            response.raise_for_status()
        except httpx.HTTPError as error:
            print(f"skip {clean}: {error}")
            return None
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(response.content)
    cache[clean] = public_url
    return public_url


def rewrite_href(href: str, routes: dict[str, str], media: dict[str, str]) -> str:
    if not href or href.startswith(("#", "mailto:", "tel:")):
        return href
    absolute = href
    if href.startswith("/"):
        absolute = BASE + href
    if "suuretseikkailijat.com/wp-content/uploads/" in absolute:
        local = media.get(normalize_upload(absolute))
        return local or href
    if "suuretseikkailijat.com" not in absolute and not href.startswith("/"):
        return href
    path = urlparse(absolute).path.rstrip("/")
    return routes.get(path, href)


def sanitize(fragment: str, routes: dict[str, str], media: dict[str, str]) -> str:
    soup = BeautifulSoup(fragment, "html.parser")
    unknown = [tag for tag in soup.find_all(True) if tag.name not in KEEP]
    for tag in reversed(unknown):
        tag.unwrap()
    for tag in list(soup.find_all(True)):
        if tag.name == "a":
            href = rewrite_href(tag.get("href") or "", routes, media)
            tag.attrs = {"href": href} if href else {}
        elif tag.name == "img":
            src = tag.get("src") or ""
            src = media.get(normalize_upload(src), src)
            if "suuretseikkailijat.com/wp-content/uploads/" in src:
                src = media.get(normalize_upload(src), "")
            alt = tag.get("alt") or ""
            if not src or src.startswith("data:"):
                tag.decompose()
                continue
            tag.attrs = {"src": src, "alt": alt}
        elif tag.name in {"td", "th"}:
            attrs = {}
            if tag.get("colspan"):
                attrs["colspan"] = tag["colspan"]
            if tag.get("rowspan"):
                attrs["rowspan"] = tag["rowspan"]
            tag.attrs = attrs
        else:
            tag.attrs = {}

    for tag in list(soup.find_all(True)):
        if tag.name in {"p", "h1", "h2", "h3", "h4", "li"}:
            text = tag.get_text(" ", strip=True)
            if not text and not tag.find("img"):
                tag.decompose()
    rendered = soup.decode_contents().strip()
    rendered = re.sub(r"\n{3,}", "\n\n", rendered)
    return rendered


def clean_html(raw: str, routes: dict[str, str], media: dict[str, str]) -> str:
    for url in UPLOAD_RE.findall(raw):
        download(url, media)
    fragment = SHORTCODE_RE.sub("", html.unescape(raw))
    cleaned = sanitize(fragment, routes, media)
    included = set(re.findall(r'src="([^"]+)"', cleaned))
    extras = []
    for url in UPLOAD_RE.findall(raw):
        local = media.get(normalize_upload(url))
        if local and local not in included and local not in extras:
            extras.append(local)
            included.add(local)
    if extras:
        cleaned += "\n" + "\n".join(f'<p><img src="{src}" alt=""></p>' for src in extras)
    return cleaned


def write_entry(folder: Path, slug: str, meta: dict, body: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    lines = ["---"]
    for key, value in meta.items():
        if isinstance(value, list):
            lines.append(f"{key}:")
            for item in value:
                lines.append(f"  - {yaml_quote(str(item))}")
        elif value is None:
            continue
        else:
            lines.append(f"{key}: {yaml_quote(str(value))}")
    lines.extend(["---", "", body.strip(), ""])
    (folder / f"{slug}.md").write_text("\n".join(lines), encoding="utf-8")


def route_for(kind: str, slug: str) -> str:
    if slug == "181-2":
        return "/tietosuoja/"
    folder = "arkisto" if kind == "post" else "sivut"
    return f"/{folder}/{slug}/"


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    categories = get_all("categories")
    posts = get_all("posts")
    pages = get_all("pages")
    (RAW / "categories.json").write_text(json.dumps(categories, ensure_ascii=False, indent=2), encoding="utf-8")

    category_names = {item["id"]: item["name"] for item in categories}
    category_slugs = {item["id"]: item["slug"] for item in categories}
    routes: dict[str, str] = {}
    records: list[tuple[str, dict, str, dict]] = []

    for post in posts:
        slug = post["slug"]
        path = urlparse(post["link"]).path.rstrip("/")
        routes[path] = route_for("post", slug)
        records.append(("post", post, slug, {
            "categories": [category_names.get(cid, str(cid)) for cid in post.get("categories", [])],
            "categorySlugs": [category_slugs.get(cid, "") for cid in post.get("categories", [])],
        }))
    for page in pages:
        slug = page["slug"] or f"sivu-{page['id']}"
        path = urlparse(page["link"]).path.rstrip("/")
        if path:
            routes[path] = route_for("page", slug)
        records.append(("page", page, slug, {"wpId": str(page["id"])}))

    for category in categories:
        routes[f"/category/{category['slug']}"] = f"/tapahtumat/#{category['slug']}"

    media: dict[str, str] = {}
    for kind, item, slug, extra in records:
        body = clean_html(item["content"]["rendered"], routes, media)
        if not BeautifulSoup(body, "html.parser").get_text(" ", strip=True) and "<img" not in body:
            body = "<p>Tällä sivulla ei ollut omaa tekstiä WordPressissä.</p>"
        meta = {
            "title": plain_title(item["title"]["rendered"]),
            "date": item["date"][:10],
            "slug": slug,
            "oldUrl": item["link"],
            "kind": kind,
            **extra,
        }
        folder = OUT_POSTS if kind == "post" else OUT_PAGES
        write_entry(folder, slug, meta, body or "<p></p>")
        print(kind, slug, "chars", len(body))

    redirects = {source: destination for source, destination in routes.items() if source}
    (ROOT / "import" / "redirects.json").write_text(json.dumps(redirects, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"posts={len(posts)} pages={len(pages)} images={len(media)} redirects={len(redirects)}")


if __name__ == "__main__":
    main()
