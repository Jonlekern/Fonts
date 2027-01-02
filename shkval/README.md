# ШКВАЛ (SHKVAL)

Overshoot qui parle russe. Grotesque extra-large de LaFleurStudio : le latin d'Overshoot, lettre pour lettre, et un alphabet russe complet construit avec ses mesures et ses pièces. ШКВАЛ veut dire « la rafale » : un coup de vent soudain qui déborde.

## La recette

- **Le latin** : celui d'Overshoot (A–Z, a–z, chiffres, ponctuation, signes). Seuls × < > ont pris la chasse du +, pour que tous les signes de maths aient la même largeur.
- **Le russe** : construit graisse par graisse avec les fûts, les barres, les coins et les courbes d'Overshoot.
  - Les lettres qui ont la même forme qu'en latin sont reprises : А В Е К М Н О Р С Т Х, а е о р с у х.
  - **Я** : le R retourné. **И** : le N retourné. **Й** : И avec la brève. **Ё** : le Ë.
  - **Л** : le crochet du J, coupé à l'horizontale.
  - **Ж** : les bras du K de chaque côté d'un fût. **Б Ь Ъ Ы** : la boucle du P. **Ф** : deux boucles du P.
  - **Э** : le C retourné avec une barre. **З** : le 3. **У** : les traits du y. **Ч** : le coin du U.
  - **Д Ц Щ** : jambages coupés à l'horizontale.
  - Les minuscules suivent celles d'Overshoot (к et ж avec les bras du k, б et ф avec le o et le b).
- **L'italique** : penchée de 12°, comme celle d'Overshoot.
- **Le crénage** : celui d'Overshoot ; chaque lettre russe prend celui de sa sœur latine (Г comme F, Т comme T, н comme u à droite…), aussi entre russe et latin. т n'a pas de crénage ; б, я, Я, л, з et Э pas à gauche ; Я, я et л ont un peu plus d'approche à gauche, pour leur pied et leur crochet. Un test mesure le blanc entre les paires russes fréquentes : aucune ne se touche.
- **Les lettres** : le russe, le latin de base, les chiffres, la ponctuation et les signes, avec **№** (le N et un petit o souligné) et **₽** (le Р et ses deux barres). Pas d'accents latins : ШКВАЛ sert à écrire le russe.
- **L'accent tonique** : l'aigu combinant (U+0301) se pose tout seul, centré, sur les voyelles russes (за́мок, ЗА́МОК), en droit comme en italique.

## Les graisses

L'échelle du vent, en russe.

| Poids | Nom | Fichiers |
| --- | --- | --- |
| 100 | Shtil (Штиль) | `SHKVAL-Shtil.otf` · `SHKVAL-ShtilItalic.otf` |
| 200 | Tikhiy (Тихий) | `SHKVAL-Tikhiy.otf` · `SHKVAL-TikhiyItalic.otf` |
| 300 | Lyogkiy (Лёгкий) | `SHKVAL-Lyogkiy.otf` · `SHKVAL-LyogkiyItalic.otf` |
| 400 | Slabyy (Слабый) | `SHKVAL-Slabyy.otf` · `SHKVAL-SlabyyItalic.otf` |
| 500 | Umerennyy (Умеренный) | `SHKVAL-Umerennyy.otf` · `SHKVAL-UmerennyyItalic.otf` |
| 600 | Svezhiy (Свежий) | `SHKVAL-Svezhiy.otf` · `SHKVAL-SvezhiyItalic.otf` |
| 700 | Silnyy (Сильный) | `SHKVAL-Silnyy.otf` · `SHKVAL-SilnyyItalic.otf` |
| 800 | Krepkiy (Крепкий) | `SHKVAL-Krepkiy.otf` · `SHKVAL-KrepkiyItalic.otf` |
| 900 | Shtorm (Шторм) | `SHKVAL-Shtorm.otf` · `SHKVAL-ShtormItalic.otf` |

## Fichiers

- `fonts/otf/` : les 9 graisses et leurs italiques à installer (OpenType)
- `fonts/woff2/` : les 9 graisses et leurs italiques pour le web
- `SHKVAL.zip` : les 18 fichiers (OTF) + la licence
- `LICENCE.txt` : la licence
- `source/` : les scripts qui construisent le russe et fabriquent les fichiers (`python3 source/build_all.py`, à partir des fichiers d'Overshoot)
- `source/reporter.py` : reporte une correction d'Overshoot dans ШКВАЛ en gardant le crénage et les espaces (version 1.004 : les joints de К, Ж, к, ж, е, ё, у et des signes latins)

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite de LaFleurStudio : info@lafleurstudio.ch. Voir `LICENCE.txt`.

© 2026 LaFleurStudio · Jonathan Kern
