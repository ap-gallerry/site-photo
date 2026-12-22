# AP Gallery - GitHub Pages + Cloudinary

## Mise en place (une fois)
1. Cree un compte Cloudinary, note ton "Cloud name" -> config.json
2. Copie .env.example en .env et mets ta cle API + secret
3. pip install -r requirements.txt

## A chaque ajout de photos
1. Mets les photos dans photos/ (max 10 Mo chacune)
2. python upload.py     (envoie sur Cloudinary, met a jour photos.json)
3. python build.py      (genere docs/)
4. git add . ; git commit -m "Nouvelles photos" ; git push
