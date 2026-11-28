# Style des créatures

Toutes les créatures — starters, sauvages, dresseurs, et plus tard évolutions, fusions et hybrides — passent par le même cadre.

- Image de 96 × 96 pixels.
- Le corps tient dans environ 80 pixels de haut. Les pieds reposent vers le bas de l'image.
- Contour net, couleur proche de `#24120E`.
- Quatre tons par matière : ombre, base, lumière, reflet. Bords durs, pas de flou.
- Les tuiles du monde font 32 × 32 pixels, avec du relief (toits, fenêtres, herbe, chemin).
- Agrandissement au plus proche (nearest-neighbor) seulement.
- Un dessin de face pour l'adversaire, un dessin de dos pour le joueur, dans le même cadre.
- Le sexe ne change pas la taille.
- Une fusion réutilise ce cadre. Le grand dessin est celui du nouveau compagnon. Deux petits dessins rappellent les parents.

Le générateur est `tools/build_art.py`. Il écrit les images dans `assets/creatures/`.
