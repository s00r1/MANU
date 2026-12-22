# Fabriquer les guides A4

Chaque fichier JSON contient les quatre rubriques et les seize volets d’une langue. Conserve leur ordre et les noms français des réglages affichés sur le téléphone. Les commandes locales données en exemple doivent pouvoir être reconnues par le modèle français. Le numéro de version provient de `manu/__init__.py`.

## Préparer le poste de publication

Utilise un environnement Python séparé du NanoPi. Installe Poppler avec `pdftoppm` dans le PATH, puis exécute ces commandes à la racine du dépôt.

```sh
python -m pip install playwright "qrcode[pil]>=7.4,<9" pymupdf zxing-cpp
python -m playwright install chromium
```

Sous Windows, le générateur utilise Microsoft Edge par défaut. Passe `--channel chromium` pour utiliser Chromium. Pour retrouver le rendu publié, installe les polices Segoe UI, Malgun Gothic, Microsoft YaHei et Noto Sans Arabic ou leurs équivalents. Vérifie les glyphes et le sens des lignes arabes sur les pages rendues.

## Modifier, relire et publier

```sh
python scripts/guides/build.py fr
python scripts/guides/build.py --update-docs
python scripts/guides/validate.py
```

La première commande produit un aperçu français dans `output/pdf/`. La deuxième produit les onze PDF et les copie vers les chemins des README. La troisième vérifie les 44 pages A4, le numéro de version, les liens, les marges, les axes de pliage et la lecture du QR code dans deux résolutions. Inspecte les images de `tmp/pdfs/`, notamment les planches `contact*.png`. Lance ces contrôles sans l’option Python `-O`, qui désactive les assertions.

Lors d’un changement de version, retire les anciens PDF versionnés de `docs/guides/` dans le même commit. Le guide français conserve le chemin `docs/MODE D'EMPLOIS.pdf`. Mets aussi à jour les liens des onze README, les notes et le workflow de publication. Les versions antérieures restent disponibles dans les releases GitHub.
