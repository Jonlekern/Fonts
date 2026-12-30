# Les outils

Les outils communs à toutes les polices. Chacun porte le nom d'un morceau ou d'un disque de Nirvana, choisi pour ce qu'il fait.
Le moteur propre à une police, lui, est dans son dossier `source/`.

## Regarder

| Outil | Ce qu'il fait | Pourquoi ce nom |
|---|---|---|
| `in_bloom.py` | La loupe : chaque lettre en très grand, 6 par planche. Obligatoire sur chaque police | *In Bloom* : en fleur. La lettre s'ouvre, comme la maison |
| `come_as_you_are.py` | Les gros plans sur les défauts trouvés | *Come as You Are* : la lettre telle qu'elle est, sans tricher |
| `bleach.py` | Toute la police d'un coup d'œil, 150 signes par planche | *Bleach*, le premier disque : du noir sur du blanc |
| `nevermind.js` | La photo : une planche HTML devient une image | *Nevermind* : le disque dont tout le monde connaît la photo |

## Contrôler

| Outil | Ce qu'il fait | Pourquoi ce nom |
|---|---|---|
| `negative_creep.py` | Le détecteur : échardes (encre trop fine), fentes (blanc trop étroit), marches | *Negative Creep* : le blanc qui rampe dans l'encre |
| `lithium.js` | Une page en quatre humeurs, ordi et téléphone, claire et sombre : ce qui déborde, les erreurs, les compteurs faux | *Lithium* : la même chanson, calme puis à fond |
| `radio_friendly_unit_shifter.js` | Pousse tous les curseurs d'un testeur et signale ceux qui ne changent rien | *Radio Friendly Unit Shifter* : il décale tout ce qui se décale |

## Corriger les fichiers livrés

| Outil | Ce qu'il fait | Pourquoi ce nom |
|---|---|---|
| `something_in_the_way.py` | L'apostrophe et les guillemets qui collent à la lettre | *Something in the Way* : il y a quelque chose au milieu |
| `stay_away.py` | Desserre les paires de lettres que le crénage colle | *Stay Away* : garde tes distances |
| `endless_nameless.py` | Ajoute les espaces insécables qui manquent | *Endless, Nameless* : le morceau caché. Un signe qu'on ne voit pas |
| `breed.py` | Refait les WOFF2, monte la version de 0.001, refait la page, la fiche et les zips | *Breed* : les fichiers se multiplient |

## L'accueil

| Outil | Ce qu'il fait | Pourquoi ce nom |
|---|---|---|
| `unplugged.py` | Réduit les polices de l'accueil aux seules lettres des cartes. Il appelle `unplugged-largeurs.js` et `unplugged-textes.js` | *MTV Unplugged in New York* : les mêmes morceaux, en version légère |

L'ordre dans lequel on s'en sert est dans [`MARCHE-A-SUIVRE.md`](../MARCHE-A-SUIVRE.md).

```
pip install fonttools shapely numpy pillow uharfbuzz brotli
npm install playwright
```
