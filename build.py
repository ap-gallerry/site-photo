"""Génère le site statique dans docs/ à partir de photos.json.

Usage :  python build.py
Aucune photo n'est nécessaire sur ton PC : les miniatures sont fabriquées par Cloudinary
(via l'adresse de l'image), et le clic charge l'original.
"""
import json
import os
import shutil
from pathlib import Path
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader
import cloudinary
import cloudinary.utils
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")
CONFIG = json.loads((BASE / "config.json").read_text(encoding="utf-8"))
OUT = BASE / "docs"

CLOUD = CONFIG["cloud_name"]
THUMB_W = CONFIG.get("thumb_width", 600)
FULL_W = CONFIG.get("full_width", 2000)
WATERMARK = CONFIG.get("watermark_text", "").strip()


def signed_url(item: dict, transformation: list, with_format: bool) -> str:
    url, _ = cloudinary.utils.cloudinary_url(
        item["public_id"],
        type="authenticated",
        sign_url=True,
        secure=True,
        version=item["version"],
        format=item["format"] if with_format else None,
        transformation=transformation,
    )
    return url


def main() -> None:
    if CLOUD in ("", "TON_CLOUD_NAME"):
        raise SystemExit('Renseigne "cloud_name" dans config.json')

    key, secret = os.environ.get("CLOUDINARY_API_KEY"), os.environ.get("CLOUDINARY_API_SECRET")
    if not (key and secret):
        raise SystemExit("Clés manquantes dans .env")
    cloudinary.config(cloud_name=CLOUD, api_key=key, api_secret=secret, secure=True)

    thumb_t = [{"width": THUMB_W, "crop": "limit", "quality": "auto", "fetch_format": "auto"}]
    full_t = []
    if FULL_W:
        full_t.append({"width": FULL_W, "height": FULL_W, "crop": "limit", "quality": "auto"})
    if WATERMARK:
        full_t.append({
            "overlay": {"font_family": "Arial", "font_size": 46, "font_weight": "bold", "text": WATERMARK},
            "color": "white",
            "opacity": 45,
            "gravity": "south_east",
            "x": 30,
            "y": 30,
        })

    manifest_path = BASE / "photos.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    photos = []
    for name in sorted(manifest, key=str.lower):
        item = manifest[name]
        photos.append({
            "thumb": signed_url(item, thumb_t, with_format=False),
            "full": signed_url(item, full_t, with_format=True),
            "title": Path(name).stem,
            "ratio": f"{item['width']} / {item['height']}" if item.get("width") else None,
        })

    OUT.mkdir(exist_ok=True)
    shutil.copytree(BASE / "static", OUT, dirs_exist_ok=True)
    (OUT / ".nojekyll").touch()

    env = Environment(loader=FileSystemLoader(BASE / "templates"), autoescape=True)
    html = env.get_template("index.html").render(
        photos=photos, title=CONFIG.get("site_title", "Galerie"), subtitle=CONFIG.get("site_subtitle", "")
    )
    (OUT / "index.html").write_text(html, encoding="utf-8")
    print(f"OK : {len(photos)} photo(s) -> {OUT / 'index.html'}")


if __name__ == "__main__":
    main()
