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



## Supprimer une photo
1. Ouvre photos.json et supprime le bloc de la photo
   (du nom entre guillemets jusqu'a l'accolade fermante avec sa virgule).
   Si c'est la derniere photo du fichier, retire aussi la virgule
   de l'entree precedente. S'il ne reste aucune photo, le fichier contient {}
2. Supprime le fichier dans le dossier photos/ de ton PC
   (sinon upload.py le renverrait)
3. python build.py
4. git add . ; git commit -m "Retrait d'une photo" ; git push
5. Sur Cloudinary (Assets > dossier photos), supprime la photo
   (apres le push, sinon le site affiche une image cassee quelques minutes)