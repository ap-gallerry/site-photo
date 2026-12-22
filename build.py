"""Génère le site statique dans docs/ à partir de photos.json.

Usage :  python build.py
Aucune photo n'est nécessaire sur ton PC : les miniatures sont fabriquées par Cloudinary
(via l'adresse de l'image), et le clic charge l'original.
"""
import json
import shutil
from pathlib import Path
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader

BASE = Path(__file__).resolve().parent
CONFIG = json.loads((BASE / "config.json").read_text(encoding="utf-8"))
OUT = BASE / "docs"

CLOUD = CONFIG["cloud_name"]
THUMB = CONFIG.get("thumb_transform", "c_limit,w_600,q_auto,f_auto")
FULL = CONFIG.get("full_transform", "").strip()  # vide = fichier original, intact


def url(item: dict, transform: str, ext: bool) -> str:
    t = f"{transform}/" if transform else ""
    suffix = f".{item['format']}" if ext else ""
    pid = quote(item["public_id"], safe="/")
    return f"https://res.cloudinary.com/{CLOUD}/image/upload/{t}v{item['version']}/{pid}{suffix}"


def main() -> None:
    if CLOUD in ("", "TON_CLOUD_NAME"):
        raise SystemExit('Renseigne "cloud_name" dans config.json')

    manifest_path = BASE / "photos.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    photos = []
    for name in sorted(manifest, key=str.lower):
        item = manifest[name]
        photos.append({
            "thumb": url(item, THUMB, ext=False),
            # sans transformation : l'original ; avec : version redimensionnée
            "full": url(item, FULL, ext=True),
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
