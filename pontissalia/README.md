# Pontissalia

Des capitales Art nouveau, lourdes en bas et grasses à gauche. Création de LaFleurStudio, 4 graisses.

Le nom vient de Pontarlier, dans le Haut-Doubs, la capitale de l'absinthe en 1900. Ses habitants s'appellent les Pontissaliens.

## D'où elle vient

Elle est **inspirée d'une enseigne peinte, vue à Prague** : des lettres Art nouveau, hautes, les pieds évasés. Aucun contour n'est repris : tout est dessiné à neuf.

## La recette

- **Lourde en bas** : le poids descend dans les pieds.
- **Grasse à gauche** : quand une lettre a deux hampes, celle de gauche est la plus épaisse.
- **Tout en haut ou tout en bas** : les doubles barres du E et du F sous le plafond, celles du L et du Z au sol, avec une fente entre les deux.
- **La fente** revient dans le A, le H, le O et le Q.
- **Un seul alphabet** : les minuscules tapent les capitales.
- **L'arobase** : un A cerclé qui déborde du rond.
- **Deux emojis** dessinés comme les lettres : le verre (U+1F377), avec sa cuillère et son sucre, et la bouteille au long cou (U+1F37E).
- **Le crénage sur mesure**, graisse par graisse.

`tnum` donne la même largeur à tous les chiffres.

## Les graisses

Elles portent des degrés d'absinthe.

| Style | Poids |
|---|---|
| 45 | 300 |
| 55 | 400 |
| 68 | 700 |
| 74 | 900 |

Dans la plupart des logiciels, chaque degré s'affiche comme une police à part : Pontissalia 45, Pontissalia 55, Pontissalia 68, Pontissalia 74.

## Les fichiers

| Fichier | Ce que c'est |
|---|---|
| `Pontissalia.zip` | Les 4 graisses en TTF + licence |
| `fonts/ttf/` | Pour installer sur un ordinateur (237 glyphes par graisse) |
| `fonts/woff2/` | Pour le web |
| `source/` | Le moteur : `formes.py` (les briques), `lettres.py` (lettres et chiffres), `signes.py` (ponctuation, signes, accents, emojis), `jeu.py`, `espace.py` (espacement et crénage), `regles.py` (OpenType), `fabrique.py` |

## Refabriquer

```
pip install fonttools skia-pathops numpy brotli uharfbuzz pytest
python3 source/build_all.py
python3 -m pytest source/tests
```

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir [`LICENCE.txt`](LICENCE.txt).
