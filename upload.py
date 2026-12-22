"""Envoie les photos de photos/ vers Cloudinary et met à jour photos.json.

Usage :  python upload.py
Les photos déjà envoyées (présentes dans photos.json) sont ignorées.
Les identifiants viennent du fichier .env (voir .env.example), jamais de GitHub.
"""
import json
import os
from pathlib import Path

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")

CONFIG = json.loads((BASE / "config.json").read_text(encoding="utf-8"))
MANIFEST = BASE / "photos.json"
PHOTOS_DIR = Path(os.environ.get("PHOTOS_DIR", BASE / "photos"))
FOLDER = CONFIG.get("cloudinary_folder", "photos")
EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
MAX_BYTES = 10 * 1024 * 1024  # limite de l'offre gratuite : 10 Mo par image


def main() -> None:
    cloudinary.config(
        cloud_name=CONFIG["cloud_name"],
        api_key=os.environ.get("CLOUDINARY_API_KEY"),
        api_secret=os.environ.get("CLOUDINARY_API_SECRET"),
        secure=True,
    )
    if not (os.environ.get("CLOUDINARY_API_KEY") and os.environ.get("CLOUDINARY_API_SECRET")):
        raise SystemExit("Clés manquantes : remplis CLOUDINARY_API_KEY et CLOUDINARY_API_SECRET dans .env")
    if not PHOTOS_DIR.is_dir():
        raise SystemExit(f"Dossier introuvable : {PHOTOS_DIR}")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    files = sorted(
        (p for p in PHOTOS_DIR.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS),
        key=lambda p: p.name.lower(),
    )

    done = skipped = failed = 0
    for p in files:
        if p.name in manifest:
            skipped += 1
            continue
        if p.stat().st_size > MAX_BYTES:
            print(f"[!] {p.name} : {p.stat().st_size / 1e6:.1f} Mo, plus de 10 Mo (limite offre gratuite). Ignorée.")
            failed += 1
            continue
        try:
            r = cloudinary.uploader.upload(
                str(p),
                folder=FOLDER,
                use_filename=True,
                unique_filename=False,
                overwrite=False,
                resource_type="image",
                type="authenticated",
            )
        except Exception as e:
            print(f"[!] {p.name} : échec ({e})")
            failed += 1
            continue
        manifest[p.name] = {
            "public_id": r["public_id"],
            "version": r["version"],
            "format": r["format"],
            "width": r.get("width"),
            "height": r.get("height"),
        }
        # on sauvegarde après chaque photo : si ça plante, rien n'est perdu
        MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[+] {p.name}")
        done += 1

    print(f"Terminé : {done} envoyée(s), {skipped} déjà présente(s), {failed} problème(s).")


if __name__ == "__main__":
    main()
