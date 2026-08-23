"""Render a Business into a static one-page site."""

import re
import shutil
from pathlib import Path
from urllib.parse import quote_plus

from jinja2 import Environment, FileSystemLoader, select_autoescape

from .copywriter import Copy
from .model import Business, SiteConfig

_TEMPLATES = Path(__file__).parent / "templates"
THEMES = ("clean", "bold")


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower())
    return slug.strip("-")


def _is_url(photo: str) -> bool:
    return photo.startswith(("http://", "https://"))


def build_site(
    biz: Business,
    theme: str,
    out_dir: str | Path,
    config: SiteConfig | None,
    copy: Copy,
    base_dir: str | Path = ".",
) -> Path:
    """Write index.html (+ assets/ for local photos) into out_dir. Returns index path."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    photos = []
    for photo in biz.photos:
        if _is_url(photo):
            photos.append(photo)
        else:
            src = Path(base_dir) / photo
            (out / "assets").mkdir(exist_ok=True)
            dest = out / "assets" / src.name
            shutil.copyfile(src, dest)
            photos.append(f"assets/{src.name}")

    query = biz.effective_maps_query()
    services = [
        {"name": s.name, "blurb": s.blurb or copy.blurbs.get(s.name, "")} for s in biz.services
    ]
    env = Environment(
        loader=FileSystemLoader(_TEMPLATES),
        autoescape=select_autoescape(["html", "j2"], default=True),
        keep_trailing_newline=True,
    )
    html = env.get_template(f"{theme}.html.j2").render(
        biz=biz,
        copy=copy,
        services=services,
        hero=photos[0] if photos else None,
        og_image=biz.photos[0] if biz.photos and _is_url(biz.photos[0]) else None,
        hours_rows=[(h.split(": ", 1) + [""])[:2] for h in biz.hours],
        map_src=f"https://www.google.com/maps?q={quote_plus(query)}&output=embed",
        directions_url=f"https://www.google.com/maps/dir/?api=1&destination={quote_plus(query)}",
        banner=config.banner_text(biz.name) if config else None,
    )
    index = out / "index.html"
    index.write_text(html, encoding="utf-8")
    return index
