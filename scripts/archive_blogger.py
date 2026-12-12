"""Save Oulu Rogaa blog posts and pull article images that WordPress hid.

Featured images are not part of the post HTML, so the first import skipped
them. Blogger still hosts a few full-size pictures and one post that never
moved to WordPress. Links to oulurogaa.blogspot.com are pointed at the local
copies, because that blog is going away.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlparse

import httpx
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "src" / "content"
MEDIA = ROOT / "public" / "media"
RAW = ROOT / "import" / "raw"
NS = {"a": "http://www.w3.org/2005/Atom"}
RESIZE_RE = re.compile(r"-\d+x\d+(?=\.[A-Za-z0-9]+$)")
REMOTE_IMG_RE = re.compile(
    r"https?://(?:[^\"'\s>]*\.)?(?:bp\.blogspot\.com|blogger\.googleusercontent\.com|googleusercontent\.com|fbcdn\.net)/[^\"'\s>]+",
    re.I,
)
BLOG_LINK_RE = re.compile(r"https?://oulurogaa\.blogspot\.(?:com|fi)[^\"'\s<)]*", re.I)

client = httpx.Client(timeout=60, follow_redirects=True, headers={"User-Agent": "suuretseikkailijat-import"})


def yaml_quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def safe_name(url: str) -> str:
    name = unquote(urlparse(url).path.rsplit("/", 1)[-1])
    name = name.split("?")[0]
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-")
    return name or "kuva.jpg"


def download(url: str, target: Path) -> bool:
    if target.exists() and target.stat().st_size > 0:
        return True
    try:
        response = client.get(url.replace("&amp;", "&"))
        response.raise_for_status()
    except httpx.HTTPError as error:
        print(f"skip {url[:120]}: {error}")
        return False
    kind = response.headers.get("content-type", "")
    looks_like_image = "image" in kind or target.suffix.lower() in {".jpg", ".jpeg", ".png", ".gif", ".webp"}
    if not looks_like_image:
        print(f"skip {url[:120]}: {kind}")
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(response.content)
    return target.stat().st_size > 0


def public_url(path: Path) -> str:
    return "/" + path.relative_to(ROOT / "public").as_posix()


def entries(path: Path) -> list[dict]:
    root = ET.parse(path).getroot()
    found = []
    for entry in root.findall("a:entry", NS):
        href = ""
        for link in entry.findall("a:link", NS):
            if link.attrib.get("rel") == "alternate":
                href = link.attrib.get("href", "")
        published = entry.find("a:published", NS).text or ""
        found.append(
            {
                "title": (entry.find("a:title", NS).text or "").strip(),
                "href": href,
                "date": published[:10],
                "html": entry.find("a:content", NS).text or "",
                "kind": "page" if "/p/" in urlparse(href).path else "post",
            }
        )
    return found


def load_docs() -> list[dict]:
    docs = []
    for path in CONTENT.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        slug = re.search(r'^slug: "(.*)"', text, re.M)
        docs.append(
            {
                "path": path,
                "slug": slug.group(1) if slug else path.stem,
                "folder": path.parent.name,
                "text": text,
            }
        )
    return docs


def match_doc(slug: str, kind: str, docs: list[dict]) -> dict | None:
    pool = [doc for doc in docs if doc["folder"] == ("sivut" if kind == "page" else "arkisto")]
    pool += [doc for doc in docs if doc not in pool]
    for doc in pool:
        if doc["slug"] == slug:
            return doc
    for doc in pool:
        if len(slug) >= 12 and (doc["slug"].startswith(slug) or slug.startswith(doc["slug"])):
            return doc
    return None


def blog_path(href: str) -> str:
    path = urlparse(href).path
    return path if path.endswith(".html") or path.endswith("/") else path


def collect_remote_images(html: str) -> list[str]:
    urls = []
    for match in REMOTE_IMG_RE.findall(html):
        clean = match.replace("&amp;", "&").rstrip(").,")
        if "emoji.php" in clean:
            continue
        if clean not in urls:
            urls.append(clean)
    return urls


def mirror_wordpress_media() -> dict[str, Path]:
    saved: dict[str, Path] = {}
    page = 1
    while True:
        response = client.get(
            "https://suuretseikkailijat.com/wp-json/wp/v2/media",
            params={"per_page": 100, "page": page, "_fields": "id,source_url,post,alt_text"},
        )
        if response.status_code == 400:
            break
        response.raise_for_status()
        batch = response.json()
        if not batch:
            break
        for item in batch:
            url = item["source_url"].split("?")[0]
            relative = urlparse(url).path.removeprefix("/wp-content/uploads/").lstrip("/")
            target = MEDIA / relative
            if download(url, target):
                saved[url] = target
                print("media", relative)
        if page >= int(response.headers.get("X-WP-TotalPages", "1")):
            break
        page += 1
    return saved


def featured_by_slug() -> dict[str, str]:
    found: dict[str, str] = {}
    page = 1
    while True:
        response = client.get(
            "https://suuretseikkailijat.com/wp-json/wp/v2/posts",
            params={"per_page": 100, "page": page, "_fields": "slug,featured_media"},
        )
        if response.status_code == 400:
            break
        response.raise_for_status()
        batch = response.json()
        if not batch:
            break
        for post in batch:
            media_id = post.get("featured_media") or 0
            if not media_id:
                continue
            media = client.get(
                f"https://suuretseikkailijat.com/wp-json/wp/v2/media/{media_id}",
                params={"_fields": "source_url"},
            )
            if media.status_code != 200:
                print("featured missing", post["slug"], media_id)
                continue
            found[post["slug"]] = media.json()["source_url"].split("?")[0]
        if page >= int(response.headers.get("X-WP-TotalPages", "1")):
            break
        page += 1
    return found


def insert_image(text: str, src: str, alt: str) -> str:
    if Path(src).name in text:
        return text
    block = f'<p><img src="{src}" alt="{alt}"></p>\n\n'
    parts = text.split("---", 2)
    if len(parts) < 3:
        return block + text
    return parts[0] + "---" + parts[1] + "---\n\n" + block + parts[2].lstrip()


def upgrade_resized(text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        src = match.group(1)
        full_name = RESIZE_RE.sub("", Path(src).name)
        if full_name == Path(src).name or not src.startswith("/media/"):
            return match.group(0)
        folder = MEDIA.joinpath(*Path(src.removeprefix("/media/")).parts[:-1])
        exact = {path.name: path for path in folder.glob(full_name) if path.name == full_name}
        candidate = exact.get(full_name)
        if candidate and candidate.stat().st_size > 0:
            return match.group(0).replace(src, public_url(candidate))
        return match.group(0)

    return re.sub(r'src="(/media/[^"]+)"', replace, text)


def write_new_post(entry: dict, body: str) -> None:
    slug = urlparse(entry["href"]).path.rstrip("/").rsplit("/", 1)[-1].removesuffix(".html")
    target = CONTENT / "arkisto" / f"{slug}.md"
    lines = [
        "---",
        f"title: {yaml_quote(entry['title'])}",
        f"date: {yaml_quote(entry['date'])}",
        f"slug: {yaml_quote(slug)}",
        f"oldUrl: {yaml_quote(entry['href'])}",
        'kind: "post"',
        "categories:",
        '  - "Oulu Rogaa ja Rollaa"',
        "categorySlugs:",
        '  - "oulu-rogaa"',
        "---",
        "",
        body.strip(),
        "",
    ]
    target.write_text("\n".join(lines), encoding="utf-8")
    print("new post", slug)


def clean_blog_html(html: str, images: dict[str, str]) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.find_all("img"):
        src = (tag.get("src") or "").replace("&amp;", "&")
        if "emoji.php" in src:
            tag.decompose()
            continue
        local = images.get(src)
        alt = tag.get("alt") or ""
        if local:
            tag.attrs = {"src": local, "alt": alt}
        else:
            tag.attrs = {"src": src, "alt": alt}
    for tag in soup.find_all("a"):
        href = (tag.get("href") or "").replace("&amp;", "&")
        tag.attrs = {"href": images.get(href, href)}
    return soup.decode_contents().strip()


def main() -> None:
    print("wordpress media")
    mirror_wordpress_media()
    featured = featured_by_slug()
    docs = load_docs()
    by_slug = {doc["slug"]: doc for doc in docs}

    for slug, url in featured.items():
        doc = by_slug.get(slug)
        if not doc:
            continue
        relative = urlparse(url).path.removeprefix("/wp-content/uploads/").lstrip("/")
        target = MEDIA / relative
        if not download(url, target):
            continue
        updated = insert_image(doc["text"], public_url(target), "")
        if updated != doc["text"]:
            doc["path"].write_text(updated, encoding="utf-8")
            doc["text"] = updated
            print("featured", slug, public_url(target))

    # Posters that lived in the media library without a featured-image link.
    extra = {
        "pimia-2022": "https://suuretseikkailijat.com/wp-content/uploads/2022/08/Pimia-2022-FB-Event-.jpg",
        "pimia-2023": "https://suuretseikkailijat.com/wp-content/uploads/2023/09/2023-09-04-08_25_09-2023-05-23-11_33_54-WhatsApp-Image-2023-05-22-at-20.59.46.jpeg-‎-Photos.png-15.png",
        "pimia-2021": "https://suuretseikkailijat.com/wp-content/uploads/2021/05/PIMIA-2021-FB-Event.png",
    }
    for slug, url in extra.items():
        doc = by_slug.get(slug)
        if not doc or "<img" in doc["text"].split("---", 2)[-1]:
            continue
        relative = urlparse(url).path.removeprefix("/wp-content/uploads/").lstrip("/")
        target = MEDIA / relative
        if download(url, target):
            updated = insert_image(doc["text"], public_url(target), "")
            doc["path"].write_text(updated, encoding="utf-8")
            doc["text"] = updated
            print("poster", slug)

    routes: dict[str, str] = {}
    blog_images: dict[str, str] = {}
    for feed in ("blogger-posts.xml", "blogger-pages.xml"):
        for entry in entries(RAW / feed):
            slug = urlparse(entry["href"]).path.rstrip("/").rsplit("/", 1)[-1].removesuffix(".html")
            doc = match_doc(slug, entry["kind"], docs)
            local_route = f"/{doc['folder']}/{doc['slug']}/" if doc else f"/arkisto/{slug}/"
            routes[urlparse(entry["href"]).path] = local_route
            saved_here = []
            for remote in collect_remote_images(entry["html"]):
                target = MEDIA / "blogspot" / safe_name(remote)
                if download(remote, target):
                    blog_images[remote] = public_url(target)
                    saved_here.append(public_url(target))
            if doc is not None:
                present = set()
                for existing in re.findall(r"/media/[^\"'\s>]+", doc["text"]):
                    present.add(RESIZE_RE.sub("", Path(existing).name).lower())
                fresh = [src for src in saved_here if RESIZE_RE.sub("", Path(src).name).lower() not in present]
                if fresh:
                    extra = "\n".join(f'<p><img src="{src}" alt=""></p>' for src in fresh)
                    doc["path"].write_text(doc["text"].rstrip() + "\n\n" + extra + "\n", encoding="utf-8")
                    doc["text"] = doc["path"].read_text(encoding="utf-8")
                    print("added blog images", doc["slug"], len(fresh))
            if doc is None:
                body = clean_blog_html(entry["html"], blog_images)
                write_new_post(entry, body)
                docs.append(
                    {
                        "path": CONTENT / "arkisto" / f"{slug}.md",
                        "slug": slug,
                        "folder": "arkisto",
                        "text": "",
                    }
                )

    for path in CONTENT.rglob("*.md"):
        for remote in collect_remote_images(path.read_text(encoding="utf-8")):
            if remote in blog_images:
                continue
            target = MEDIA / "blogspot" / safe_name(remote)
            if download(remote, target):
                blog_images[remote] = public_url(target)

    changed = 0
    for path in CONTENT.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        original = text

        def blog_link(match: re.Match[str]) -> str:
            href = match.group(0).rstrip(").,")
            path_key = urlparse(href).path
            return routes.get(path_key, href)

        text = BLOG_LINK_RE.sub(blog_link, text)
        for remote, local in blog_images.items():
            text = text.replace(remote, local)
        text = upgrade_resized(text)
        if text != original:
            path.write_text(text, encoding="utf-8")
            changed += 1
    print(f"rewrote {changed} files, blog images {len(blog_images)}")

    missing = []
    for path in CONTENT.rglob("*.md"):
        for src in re.findall(r'src="(/media/[^"]+)"', path.read_text(encoding="utf-8")):
            file = ROOT / "public" / src.lstrip("/")
            if not file.exists():
                missing.append(f"{path.name} {src}")
    print("missing local images", len(missing))
    for line in missing[:30]:
        print(" ", line)


if __name__ == "__main__":
    main()
