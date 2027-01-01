# Kern-Lab Pro : ce qu'on veut faire

Note de conception. Rien n'est codé. Lue sur VectorCraft du 1er janvier 2027 (commit `743af10`), sans l'avoir lancé.

## L'idée

Un logiciel pour dessiner une police et la créner au même endroit. La base est VectorCraft, un logiciel libre de dessin vectoriel de l'équipe ArtCraft. On le garde en entier, et nos outils sont intégrés en dur dedans. La police passe en premier.

## Ce que Johnny a décidé

- On part de VectorCraft (choix B), pas d'une page à nous (A), ni de deux logiciels séparés (C).
- On garde VectorCraft complet : on n'enlève pas ses outils de dessin.
- Nos outils sont dans le logiciel, pas en plug-ins à installer.
- Nos outils Python sont adaptés.
- L'outil de police est la priorité.
- La version pure de Kern-Lab ne bouge pas.

## La police en premier

VectorCraft a déjà une fenêtre « Create Font » : une planche par lettre, et six onglets (Glyphs, Spacing, Kerning, Style, Features, Info). Dans Kern-Lab Pro :

- Le logiciel s'ouvre sur l'atelier de police : nouvelle police, ouvrir une police, reprendre la dernière. Le dessin libre reste à un clic.
- La grille des lettres reste visible à côté de la lettre qu'on dessine.
- L'onglet Kerning est celui de Kern-Lab : les recettes, les curseurs, les paires à goûter.
- Les défauts (échardes, fentes, marches) se voient sur la lettre pendant qu'on dessine.
- L'export vérifie la police, ajoute les espaces insécables et sort l'OTF, le TTF et le WOFF2.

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

VectorCraft fait plus de quatre millions de lignes et change tous les jours. Nos outils vont dans des modules à nous, et on touche au reste en aussi peu d'endroits que possible. Chaque endroit touché est noté dans une liste. On prend une version précise, et on n'en change que quand on le décide.

## Le nom et la licence

Le code est sous licence MIT ou Apache 2.0, au choix : on peut le modifier, le publier et le vendre, en gardant les textes de licence. Le nom et les logos d'ArtCraft ne sont pas compris : une version modifiée doit les retirer. Le logiciel s'appelle donc Kern-Lab Pro, avec le logo de Johnny, et dit « basé sur VectorCraft ».

## Les étapes

Chaque étape se montre à Johnny avant la suivante.

1. **L'essai.** Lancer VectorCraft tel quel, dessiner une lettre, sortir un OTF. Vérifier aussi la version navigateur. Si ça coince, on le sait tout de suite.
2. **L'œil en Rust**, comparé à la version pure.
3. **Le crénage complet en Rust**, comparé paire par paire.
4. **Kern-Lab dans l'onglet Kerning.**
5. **L'atelier de police en ouverture.**
6. **Les défauts, la loupe et l'export.**
7. **Le nom, le logo, le look.**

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
