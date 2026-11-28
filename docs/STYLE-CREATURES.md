# Style des créatures

Toutes les créatures — starters, sauvages, dresseurs, et plus tard évolutions, fusions et hybrides — passent par le même cadre.

- Image de 96 × 96 pixels.
- Le corps tient dans 72 pixels de haut. Les pieds reposent sur la ligne y = 90.
- Contour d'un pixel, couleur `#2A100C`.
- Trois tons : ombre à 62 % de la couleur, couleur de base, lumière à 28 % vers le blanc, plus un petit reflet.
- Au plus 28 couleurs plates. Pas de flou.
- Agrandissement au plus proche (nearest-neighbor) seulement.
- Un dessin de face pour l'adversaire, un dessin de dos pour le joueur, dans le même cadre.
- Le sexe ne change pas la taille.
- Une fusion réutilise ce cadre. Le grand dessin est celui du nouveau compagnon. Deux petits dessins rappellent les parents.

Le générateur est `tools/build_art.py`. Il écrit les images dans `assets/creatures/`.
