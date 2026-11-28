# Ovalis — cahier des charges complet (décidé avec Yann, le propriétaire)

Yann n'est pas développeur. Il a des difficultés de vue : PAS de police pixel, texte grand et très lisible (police Atkinson Hyperlegible), contraste fort, taille de texte réglable, mode daltonien. Téléphones : Samsung Galaxy S22 et S23 FE (Android, Chrome). Jeu en français.

## Plateforme
- Application web installable (PWA) : icône sur l'écran d'accueil, plein écran, fonctionne hors ligne.
- Hébergée sur GitHub Pages : dépôt https://github.com/Yanndom61/ovalis (branche main, racine) -> https://yanndom61.github.io/ovalis/
- Affichage en PAYSAGE uniquement.
- Contrôles : joystick invisible (apparaît où on pose le pouce gauche) + boutons A et B à droite.
- Sauvegarde automatique sur le téléphone + fichier de sauvegarde de secours exportable/importable (pour passer d'un téléphone à l'autre).
- Musique + bruitages, bouton pour couper. Vibrations (éclosion, début de combat).
- Rendu : vue du dessus en 2D, dessins colorés et nets, style Pokémon console portable, mais créatures 100 % originales.
- RÈGLE : tous les noms (créatures, types inventés, objets, lieux, organisations) doivent être originaux, rien repris de Pokémon.

## Monde
- Nom du jeu = nom du super continent : Ovalis, qui regroupe 5 continents.
- Continent 1 conçu à la main : 15 villes dont 8 avec arène ; 2-3 routes entre les villes ; 2-3 routes bloquées ; routes spéciales (sur l'eau, grottes/souterrains, routes qui changent la nuit ou selon la météo, routes secrètes, routes liées à un type).
- Déblocage des zones : badges, capacités de terrain (couper arbres/buissons, nager + plonger, briser rochers, éclairer grottes, escalader falaises), objets spéciaux, progression de l'histoire (battre les méchants), certaines seulement après la Ligue. Pas de vol : colonnes de téléportation vers les villes déjà visitées.
- Lieux : centre de soin + boutique dans chaque ville (boîtes de stockage accessibles au centre, places illimitées), pension d'élevage, laboratoire de fusion, sanctuaire de fusion dans chaque ville à arène, pension de stockage visitable (on se promène et joue avec ses créatures stockées), repaires des méchants, sanctuaires des légendaires, tour de combat (après la Ligue).
- Continents 2 à 5 générés automatiquement par le jeu (procédural), même schéma (villes, routes, arènes, Ligue, organisations, nouvelles créatures, nouvelles fusions), chacun avec climat/thème propre (désert, glace, jungle, volcan…), un nouveau type débloqué, adversaires plus forts (difficulté proportionnelle), fusions plus poussées. Tailles : au moins un petit, un moyen, un grand. Le continent suivant n'est généré qu'après la quasi-totalité du précédent (quêtes, histoires, 45/50 fusions, 95/100 créatures). Continent 5 = lieu ultime des 7 créatures divines.

## Créatures
- Continent 1 : 100 créatures originales, 18 types (les 18 types classiques avec leurs forces/faiblesses habituelles, noms pouvant rester descriptifs : Feu, Eau, Plante…) + quelques types nouveaux inventés.
- Starters : Feu, Eau, Plante, choisis chez le/la professeur au début. Les 2 non choisis s'obtiennent plus tard (événements, échanges, parfois sur les routes).
- Évolutions par niveau ou objet, parfois plusieurs branches : certaines 2 évolutions, certaines 1, certaines aucune sauf après la Ligue (jusqu'à 3 branches supplémentaires débloquées après la Ligue).
- Niveau max 100 jusqu'à la Ligue ; ensuite réinitialisation possible : retour niveau 1, garde évolutions et attaques, un peu plus forte à chaque fois ; c'est aussi un moyen de débloquer les branches d'évolution supplémentaires.
- Sexe : mâle, femelle, hermaphrodite, visible physiquement.
- Équipe de 6, 4 attaques chacune, niveaux et XP. XP : 100 % pour celles qui combattent, 50 % pour le reste de l'équipe.
- Les créatures peuvent ramasser des objets. Des éléments du décor donnent des objets.

## Combats
- Tour par tour façon Pokémon, puis capture avec capsules de capture (plusieurs qualités).
- Combats doubles : 2 membres d'organisation, parent/enfant, 2 dresseurs face à face avec le joueur au milieu, couples, frères/sœurs, jumeaux.
- Dresseurs sur les routes qui viennent vers le joueur quand ils le voient ; revanches possibles.
- 8 champions d'arène (un type chacun), rival(s) récurrent(s) de plus en plus forts, conseil de 4 élites puis champion de la Ligue.
- La créature ultime des champions d'arène, de la Ligue et des boss d'organisations a 5 niveaux de plus que leurs autres créatures.
- Difficulté équilibrée comme un jeu Pokémon.
- Rencontres sauvages partout : hautes herbes, eau (cannes à pêche de plusieurs niveaux), grottes, cimetières, etc.

## Fusions (cœur du jeu)
- 7 stades : 1 normal, 2 rare, 3 épique, 4 fabuleux, 5 préhistorique, 6 légendaire, 7 mythique. Le stade divin n'est JAMAIS atteint par fusion.
- Une fusion mélange apparence et pouvoirs, des combinaisons secrètes sont à découvrir, le résultat est plus fort. Les fusions doivent être visuellement très différentes.
- Monter de stade : fusionner une fusion avec une autre créature ou fusion ; au sanctuaire de fusion chaque badge débloque un stade. Légendaire et mythique très instables, débloquables seulement dans les dernières villes avant la Ligue, taux d'échec élevé.
- Fusion réversible (on récupère les deux). Échec : rien de perdu, on réessaie.
- Objets de stabilité : réduisent le risque d'échec, plusieurs qualités (plus rares = plus efficaces), empêchent une fusion légendaire/mythique de se séparer seule, gagnés en quêtes/boss (pas achetés), avec fiches d'utilisation.
- Continent 1 : 50 fusions possibles ; plus dans les continents suivants (générées).
- Les 7 créatures divines ne fusionnent pas.

## Œufs
- Trouvés sur la carte, pondus à la pension, reçus lors d'événements. Raretés et couleurs différentes.
- Éclosion UNIQUEMENT en marchant (pas avec l'heure réelle, pour éviter la triche). Couveuse portable pour les transporter.
- Reproduction : mâle + femelle ; hermaphrodite avec mâle ou femelle. Mêmes parents/espèce = version bébé. Espèces différentes : selon la compatibilité des types, une créature hybride nouvelle est possible (30 hybrides au continent 1), sinon l'espèce d'un des parents.

## Divin
- 7 créatures divines au continent 5. Les objets du dernier continent peuvent faire évoluer une créature SAUVAGE (pas une fusion) au niveau mythique et/ou divin, en partie au hasard mais surtout selon sa puissance, sa résistance et son affinité.

## Objets emblématiques
Capsules de capture (plusieurs qualités), pierres de fusion, objets de stabilité, couveuse portable, potions et soins, objets d'évolution, reliques pour réveiller les créatures divines, cannes à pêche (plusieurs niveaux), vêtements/accessoires.

## Événements aléatoires
Météo qui change les apparitions, jour/nuit selon l'heure réelle, légendaire de passage pour un temps limité, personnages et marchands (échanges, quêtes), surprises à la pension pendant l'absence, dresseurs.

## Histoire
- Vraie histoire : professeur, rival(s), 3-4 organisations criminelles (tailles et objectifs différents, chefs inventés). Les rivaux peuvent rejoindre temporairement une organisation selon leur caractère.
- Tutoriels sous forme d'histoires racontées par le/la professeur et ses collaborateurs ; chaque système débloqué progressivement (œufs, fusions, stades, hybrides).
- Après la Ligue : alliance des organisations (menace finale), chasse aux légendaires/mythiques, défense du titre contre des challengers, champions d'arène renforcés pour des revanches et qui défient le joueur au hasard, tournoi régional (même format sur chaque continent, règle différente par continent : doubles seulement / un seul type / niveau max imposé / sans objets de soin / fusions interdites), lieux bloqués qui s'ouvrent avec de nouvelles histoires, puis nouveau continent avec nouveaux méchants, jusqu'à 5 continents.
- Objectifs : 8 arènes + Ligue, bestiaire complet, puis jeu sans fin.

## Héros
Nom, garçon/fille/autre apparence, couleur de peau, coiffure, couleur des cheveux et des yeux, vêtements et accessoires achetés ou trouvés.

## Écrans
Bestiaire illustré (types, où trouver), livre des fusions découvertes (avec indices), carte du continent, fiche détaillée par créature (stats, attaques, stade, sexe), journal de ce qui s'est passé pendant l'absence, carte de dresseur (badges, temps de jeu), journal des quêtes, écran de pause, fiches des catalyseurs/objets de fusion par stade, réglages (son, taille du texte, mode daltonien, vitesse du texte, export/import de sauvegarde).

## Style visuel (décidé le 27-28/11)
- Style A : pixel art façon Pokémon Noir et Blanc / HeartGold (Nintendo DS) pour cartes, personnages et créatures, avec touches modernes (lumière du soir, nuit avec lucioles, petits effets d'attaque).
- Textes et menus JAMAIS en police pixel : Atkinson Hyperlegible, grosses lettres, fenêtres arrondies façon DS.
- Créatures mignonnes au début, impressionnantes en évoluant ; seulement un petit mouvement quand elles attaquent.
- Décor de combat selon le lieu et l'heure (jour, soir, nuit).
- TOUTES les créatures (fusions et hybrides compris) ont exactement le même rendu que les starters validés.
- Fusion = une toute nouvelle créature avec un petit rappel des deux parents.
- En combat, le type est écrit en toutes lettres dans une étiquette colorée SOUS le nom.
- Bouton A tout en bas à droite, B au-dessus en diagonale vers la gauche. Boutons déplaçables et agrandissables dans les réglages.
- Livraison : un fichier HTML unique pour chaque test ; seule la version finale en APK Android (emballage du jeu web, ex. Capacitor).

## Décisions du 28/11 (comparaison avec le prompt ChatGPT) — ELLES PRIMENT sur ce qui précède
- Starters : Solarix (Feu), Nimbleu (Eau), Verdelin (Plante). Nom du jeu : Ovalis.
- Types : 22 = les 18 classiques (noms Plante et Vol) + Lumière, Son, Cristal, + Divin (réservé aux créatures divines). Pas de Cosmique ni Plasma. Le dernier continent peut ajouter un type.
- Niveaux : Ligue continent 1 vers 55, continent 2 vers 70, 3 vers 80, 4 vers 90, 5 jusqu'à 100. Niveaux des champions et de la Ligue du continent 1 à recalibrer pour finir vers 55.
- 100 créatures, 50 fusions, 30 hybrides par continent (agrandissable plus tard).
- Fusion ratée : rien de perdu, on réessaie. Divines : seulement pour les créatures sauvages, avec les objets du dernier continent.
- Pas d'endurance cachée ; points d'attaque classiques. XP 100 % combattants, 50 % les autres.
- Caractéristiques : PV, Attaque, Défense, Attaque spéciale, Défense spéciale, Vitesse + Stabilité (résistance aux problèmes d'état).
- 8 problèmes d'état : brûlure, poison, paralysie, sommeil, gel, confusion, peur, charme.
- Combats : solo, duo, raids contre une créature géante. PAS de trio.
- Plus : 3 sauvegardes de secours par partie ; pas par œuf selon la rareté, sac de 6 œufs et incubateurs ; couleurs rares héréditaires (chromatique, alpha, ancestrale — pas d'albinos ni mélanique) ; vitesse des animations de combat x1/x2/x3/désactivées ; les créatures ramassent des objets ; pêche automatique sans mini-jeu avec 5 cannes.
- Histoire reprise de ChatGPT : mythologie (Grande Fracture, 5 forces primordiales Genèse/Harmonie/Mutation/Convergence/Ascension) ; 6 chercheurs (Élias Vernalis 52, Lyra Voss 34, Maëlys Florane 29, Darius Solheim 46, Kaël Meridian 27, Séléné Astralis 41) ; 4 rivaux (Axel Valcor, Léna Avelis, Silas Noctis, Nyra Veylan) ; 5 organisations (Syndicat Obsidian/Victor Blackthorne, Cercle Gaïa/Éléonore Sylva, Consortium Chimera/Dr Adrian Veyr, Ordre de l'Éclipse/Aurelian Vael, Directoire Némésis/Générale Valéria Draven).
- Professeure du début : Séléné Astralis = la femme du dessin validé (carré argenté, lunettes rondes, blouse verte). Élias Vernalis reste un chercheur.
- Champions continent 1 : Iris Sylvestre (Plante, badge Germination), Marin Delmare (Eau, Marée), Hector Ignis (Feu, Fournaise), Voltia Sparks (Électrique, Impulsion), Morgane Vesper (Spectre, Éther), Gaspard Terran (Sol, Fondation), Célestine Oria (Psy, Esprit), Draven Arkhon (Dragon, Souverain).
- Ligue continent 1 : Bastien Kensei (Combat), Isadora Frost (Glace), Magnus Ferrum (Acier), Vespera Nocturne (Ténèbres), maître Aurélien Valmont.
- Identités des continents : I tempéré ; II désert (Égypte/Afrique/Mésopotamie) ; III boréal (nordique/celte/slave) ; IV technologique ; V primordial (Grèce/Asie/Madagascar/cosmique).
