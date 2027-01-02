# Kern-Lab Pro : ce qu'on veut faire

Note de conception. Rien n'est codé. Lue sur VectorCraft du 1er janvier 2027 (commit `743af10`), puis essayée sur la version stable 0.27.0 et la version de test du 31 décembre 2026.

## L'idée

Un logiciel pour dessiner une police et la créner au même endroit. La base est VectorCraft, un logiciel libre de dessin vectoriel de l'équipe ArtCraft. On le garde en entier, et nos outils sont intégrés en dur dedans. La police passe en premier.

## Ce que Johnny a décidé

- On part de VectorCraft (choix B), pas d'une page à nous (A), ni de deux logiciels séparés (C).
- On garde VectorCraft complet : on n'enlève pas ses outils de dessin.
- Nos outils sont dans le logiciel, pas en plug-ins à installer.
- Nos outils Python sont adaptés.
- L'outil de police est la priorité.
- La version pure de Kern-Lab ne bouge pas.
- L'interface de Kern-Lab lui plaît telle qu'elle est : elle va dans le logiciel aussi, pas seulement le calcul.

## La police en premier

VectorCraft a déjà une fenêtre « Create Font » : une planche par lettre, et six onglets (Glyphs, Spacing, Kerning, Style, Features, Info). Dans Kern-Lab Pro :

- Le logiciel s'ouvre sur l'atelier de police : nouvelle police, ouvrir une police, reprendre la dernière. Le dessin libre reste à un clic.
- La grille des lettres reste visible à côté de la lettre qu'on dessine.
- L'onglet Kerning ouvre Kern-Lab, tel qu'on le connaît (voir plus bas).
- Les défauts (échardes, fentes, marches) se voient sur la lettre pendant qu'on dessine.
- L'export vérifie la police, ajoute les espaces insécables et sort l'OTF, le TTF et le WOFF2.

## Kern-Lab dedans, tel qu'il est

La page actuelle (`kern-lab/`) est le modèle. On garde :

- les modes : Batch Cooking, Recipe, Chef, Blind Tasting, Food Critic, avec Family Dinner et Takeaway ;
- le langage de cuisine en anglais, avec la petite explication en français ;
- le fond presque noir, l'accent rouge, le blanc entre les lettres montré en rouge ;
- les gestes : glisser la lettre dans le mot, la jauge, les flèches du clavier, Raw et Cooked ;
- les règles : « Serve the whole family » jamais automatique, et la vraie raison quand une police est refusée.

Ce qui change : plus besoin de déposer un fichier. The Counter montre les graisses de la police en cours. Une lettre redessinée se voit aussitôt dans le mot, et ses paires sont signalées à recuire. D'autres polices peuvent toujours être posées sur le comptoir.

Les écrans sont refaits avec les composants de VectorCraft, d'après la page, pour que tout tienne dans une seule fenêtre et marche sans navigateur. La page en ligne reste comme elle est, gratuite et sans installation.

## Nos outils, réécrits en Rust

VectorCraft est en Rust et ses plug-ins n'acceptent pas Python. On réécrit donc :

| Outil | Sa place |
|---|---|
| `outils/kern-lab/` | à la place du crénage automatique de VectorCraft |
| `something_in_the_way.py`, `stay_away.py` | juste après le crénage |
| `negative_creep.py` | les défauts, affichés sur la lettre |
| `in_bloom.py`, `come_as_you_are.py`, `bleach.py` | la vue loupe |
| `endless_nameless.py` | à l'export |

`breed.py` et `unplugged.py` restent en Python : ils servent au site.

skia-pathops n'est pas repris, VectorCraft soude et découpe déjà les formes. Les mesures faites avec Shapely sont réécrites. fontTools reste de notre côté, pour contrôler les résultats.

**La règle :** pour une même police et un même réglage, la version Rust donne les mêmes valeurs que la version pure, paire par paire. Un écart est un défaut à corriger, pas une tolérance.

## Rester capable de suivre VectorCraft

VectorCraft fait plus de quatre millions de lignes et change tous les jours. Nos outils vont dans des modules à nous, et on touche au reste en aussi peu d'endroits que possible. Chaque endroit touché est noté dans une liste. On prend une version précise, et on n'en change que quand Johnny le décide.

Pour mettre à jour : leur nouvelle version sur une copie à part, on mélange, on règle les conflits, on relance tous les tests (mêmes valeurs de crénage, anciens fichiers qui s'ouvrent), on montre à Johnny. Si c'est moins bien, on garde l'ancienne. Rythme proposé : tous les deux ou trois mois, ou tout de suite pour une faille ou un bug gênant.

## Le nom et la licence

Le code est sous licence MIT ou Apache 2.0, au choix : on peut le modifier, le publier et le vendre, en gardant les textes de licence. Le nom et les logos d'ArtCraft ne sont pas compris : une version modifiée doit les retirer. Le logiciel s'appelle donc Kern-Lab Pro, avec le logo de Johnny, et dit « basé sur VectorCraft ».

## Les étapes

Chaque étape se montre à Johnny avant la suivante.

1. **L'essai.** Fait, voir plus bas.
2. **L'œil en Rust**, comparé à la version pure.
3. **Le crénage complet en Rust**, comparé paire par paire.
4. **Kern-Lab dans l'onglet Kerning**, mode par mode, comparé à la page actuelle côte à côte.
5. **L'atelier de police en ouverture.**
6. **Les défauts, la loupe et l'export.**
7. **Le nom, le logo, le look.**

## L'essai du 1er janvier 2027

VectorCraft non modifié, sur Linux.

- **Dessiner et exporter** (0.27.0, navigateur) : V, A et O tracés à la plume, à la barre et à l'ellipse, A soudé, O percé, export OTF et TTF. Les fichiers s'ouvrent, les contours sont justes.
- **Ouvrir une police existante** (0.27.0) : 78 signes d'Overshoot Gale importés puis réexportés en OTF. Mêmes surfaces d'encre, mêmes chasses, même nombre de courbes. Perdus : la graisse (800 devient 400), la chasse de l'espace (263 devient 300), le crénage et les fonctions.
- **Kern-Lab derrière** : la version pure accepte cet OTF et donne AV −155, LY −170, To −60, comme sur l'original réduit au même alphabet.
- **Leur crénage automatique** (version de test), même police : 419 paires, LY, AV, AT et LT toutes à −82, rien sur To, Ta et Te. Kern-Lab : 885 paires.
- **L'atelier** : en 0.27.0 c'est une longue fenêtre aux textes presque illisibles. Celui à onglets, avec la grille des lettres, n'est que dans la version de test. On se base donc sur la première version stable qui le contient, pas sur la 0.27.0.
- **Le navigateur** : démarre, mais pèse 92 Mo compressés. Raison de plus pour commencer par l'ordinateur.

Pas essayé : Mac, Windows, iPad, et l'export depuis la version de test.

## Les limites connues

- VectorCraft se dit encore en alpha.
- Import d'une police existante : 256 signes à la fois, et les fonctions OpenType (ligatures, alternatives) ne suivent pas. La graisse n'est pas gardée depuis un fichier UFO.
- Crénage dans un document : 10 920 paires et 128 groupes au plus. À agrandir chez nous si une police dépasse.
- Le cadratin est fixé à 1 000 unités.
- iPad avec l'Apple Pencil : prévu dans le code. iPhone : rien de clair.
- Dans un navigateur, la police s'exporte mais ne s'installe pas sur l'ordinateur.

## Ce qui reste à décider

- Où ranger le logiciel : il est trop gros pour le dépôt des polices, il lui faudra le sien.
- Ordinateur ou navigateur d'abord. Proposition : l'ordinateur, le navigateur ensuite avec le même code.
- Gratuit ou payant.
