<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/logo-sombre.svg">
  <img src="logo/logo-clair.svg" alt="Kern-Lab" width="520">
</picture>

# Kern Lab

**Kern-Lab Pure Version.** Python, for experienced users and AI agents.

Un programme qui crène une police tout seul. Il regarde le dessin de chaque signe, demande à un modèle ce qu'un bon dessinateur aurait posé entre deux signes, et écrit ce crénage dans le fichier.

Le modèle a appris en regardant le crénage de **183 familles libres**, crénées par leurs dessinateurs : 708 polices, 2,9 millions de paires. Sur des familles qu'il n'a jamais vues, il fait mieux que tout ce qu'on a pu faire tourner à côté de lui, sans égaler un dessinateur. Les chiffres sont plus bas, avec ce qui a raté.

**Gratuit.** Pour tout usage, même commercial. Une seule condition : le créditer (voir [Licence](#licence)).

**Le nom.** « Kern », c'est le crénage en anglais, et c'est le nom de celui qui dessine les polices du studio. « Lab », parce que tout ce qui est affirmé ici a été mesuré, et que les mesures se refont.

![Quatre polices que l'œil n'avait jamais vues : sans crénage, crénées par leur dessinateur, crénées par Kern Lab](images/jamais-vues.png)

*Quatre polices que le modèle n'a pas vues pendant son entraînement. Chaque fois : sans crénage, le crénage de son dessinateur, celui de Kern Lab sans aucun réglage.*

## S'en servir

C'est un programme Python, à lancer dans un terminal. Il n'a besoin d'aucun logiciel de dessin de caractères, ni d'internet une fois installé.

```
git clone --depth 1 --filter=blob:none --sparse https://github.com/Jonlekern/Fonts.git
cd Fonts
git sparse-checkout set outils
pip install -r outils/kern-lab/requirements.txt
```

Ces quatre lignes ne prennent que le dossier des outils, pas les polices du studio. Ensuite :

```
python3 outils/kern-lab/kern_lab.py --vers essai/ ma-police.otf
```

`--vers essai/` écrit une copie crénée dans `essai/` et ne touche pas à l'original. Sans cette option, la police est modifiée sur place. L'outil dit ce qu'il a fait ; ici sur Last Call Argon, une police du studio, telle qu'elle était avec son premier crénage :

```
LastCall-Argon.otf
  glyphes jugés : 273 (dont 0 sans code)
  habitudes imitées : minutie 50, vigueur 50 : 19 % des paires, ampleur 0.052, 37 % du creux
  paires crénées : 46863 avant, 11896 après (16.0 % des paires jugées)
  avant → après : AV -95 → -90  To -95 → -100  Ty -95 → -65  LT -110 → -100  r. -105 → -75  f) 15 → 0  ’a -50 → -30  L’ -15 → -60  F, -105 → -70  Va -65 → -70  Te -95 → -100  P. -105 → -95  y, -100 → -50  Yo -95 → -95  «A -40 → 0
  la paire la plus serrée : -115
  blanc minimum : 20 millièmes de cadratin entre deux encres rapprochées (un cinquième du blanc entre deux n, de 10 à 20 millièmes)
  paires desserrées pour tenir ce blanc : 54
  garde-fous, apostrophes : 88 paires desserrées
  garde-fous, collisions : 0 paires desserrées
  paires écartées parce qu'elles se cognaient : 135, dont 135 à cause d'un accent
  écarts de l'ancien crénage tenus : 32 paires (desserrées juste ce qu'il faut : sans ça, leurs encres se rapprochaient trop)
  au plus près : 20 millièmes de blanc, entre « V » et « ã »
  conseil : ce réglage ne garde que 18 % du rapprochement que portait la police. Pour retrouver la main de l'ancien crénage : --comme-avant. Pour un crénage plus ample sans le suivre : --style genereux ou --style profond (--styles les décrit).
  fichier : 126 ko
```

Les valeurs sont en millièmes de cadratin : en corps 100, un millième vaut un dixième de point.

Trois lignes parlent du blanc qui reste entre deux encres une fois le crénage posé. « blanc minimum » : aucun rapprochement ne laisse moins, et la ligne dit d'où vient cette mesure. « au plus près » : la paire rapprochée dont les encres finissent le plus près l'une de l'autre. Une ligne de plus, « déjà sous ce blanc sans crénage », paraît quand la police tient des encres plus près que ce blanc sans aucun crénage (un souligné qui passe sous le pied d'une lettre ou sous un ogonek) : le crénage n'y change rien, et l'outil les compte à part. « conseil » : elle ne paraît que sur une police déjà crénée, quand l'outil sans réglage garde moins de 40 % du rapprochement qu'elle portait ; elle nomme les réglages à essayer.

L'outil est fait pour une police qui n'a pas de crénage, ou dont le crénage est à refaire. Sur une police déjà crénée, rien ne dit d'avance lequel des deux crénages est le meilleur : il faut regarder. Sur 104 polices du studio, on en a recréné 65 et laissé 39 : voir [L'essai en grand](#lessai-en-grand) et [Le choix d'un réglage, en lecture masquée](#le-choix-dun-réglage-en-lecture-masquée).

Compter moins d'une minute pour une police de 270 signes, et quelques minutes pour une police de mille signes : le travail grandit comme le carré du nombre de signes.

| Réglage | Ce qu'il fait |
| --- | --- |
| `--style NOM` | Les trois habitudes d'un coup : `sobre`, `minutieux`, `franc`, `genereux`, `profond`, ou le fichier d'un style à soi. Voir [Les styles](#les-styles). |
| `--styles` | Montre les styles connus et s'arrête là. |
| `--minutie 50` | La part des paires crénées. 50 : réglé comme le maître médian, qui crène 19 % des paires. 75 : comme un maître minutieux. 25 : comme un maître sobre. |
| `--vigueur 50` | L'ampleur des valeurs, sur la même échelle. |
| `--profondeur 50` | La part du creux que prend le crénage là où le dessin est creux : sous la barre d'un T, contre un V, après un F. 50 : 37 % du creux, comme le maître médian. 90 : 57 %. Sans ce réglage, la profondeur suit `--vigueur`. |
| `--plafond 110` | Aucune paire n'est serrée de plus de 110 millièmes. |
| `--blanc-mini 25` | Aucun rapprochement ne laisse moins de 25 millièmes de blanc entre deux encres. Sans ce réglage : un cinquième du blanc entre deux n, 10 millièmes au moins, 20 au plus (étape 4, plus bas). |
| `--comme-avant` | Reprend les habitudes du crénage que la police porte déjà : sa part de paires crénées, son ampleur, sa profondeur. Ne serre jamais plus que lui, ne crène jamais plus de paires que lui, et ne laisse jamais moins de blanc que lui entre deux encres. |
| `--comme POLICE` | La même chose, mais la leçon vient d'une autre police : une autre graisse de la même famille, déjà crénée. |
| `--table-rase` | Ne garde rien de l'ancien crénage, pas même ce qui tenait deux encres séparées (étape 7, plus bas). |
| `--vers DOSSIER` | Écrit des copies dans `DOSSIER`. |
| `--essai` | N'écrit rien, montre ce qui changerait. |
| `--sans-garde-fous` | Saute les deux garde-fous du studio (étape 5, plus bas). |

Il faut Python 3 (testé avec la version 3.13) et quatre modules : `fonttools`, `numpy`, `shapely`, `uharfbuzz`. Le modèle se lit avec numpy seul : pas besoin de la bibliothèque qui l'a entraîné.

Pour contrôler le résultat :

```
python3 outils/kern-lab/controle.py ma-police.otf essai/ma-police.otf
```

Dans ce dépôt, comme pour toute retouche, on passe ensuite `outils/breed.py` (WOFF2, version, zips).

## Les styles

Un style, ce sont les trois habitudes d'un coup, sous un nom : combien de paires on crène, de combien, et jusqu'où on descend dans un creux. Le style dit la manière. Où créner, c'est toujours l'œil qui le voit.

```
python3 outils/kern-lab/kern_lab.py --styles
python3 outils/kern-lab/kern_lab.py --style profond --vers essai/ ma-police.otf
```

Cinq styles sont livrés. Ils viennent du crénage des maîtres et de lui seul : chacun est la médiane d'un groupe de maîtres. Quatre groupes répondent à deux questions : ce maître crène-t-il plus de paires que le maître médian ? prend-il plus de creux que lui ? Le cinquième réunit le cinquième des maîtres qui prend le plus de creux.

| Style | Les maîtres qu'il imite | Paires crénées | Ampleur | Part du creux |
| --- | --- | --- | --- | --- |
| *(sans style)* | le maître médian | 19 % | 0,052 | 37 % |
| `sobre` | peu de paires, peu de creux (169 polices) | 13 % | 0,052 | 29 % |
| `minutieux` | beaucoup de paires, de petites valeurs, peu de creux (184) | 30 % | 0,042 | 29 % |
| `franc` | peu de paires, de grandes valeurs, du fond (184) | 10 % | 0,077 | 47 % |
| `genereux` | beaucoup de paires, du fond (169) | 31 % | 0,051 | 46 % |
| `profond` | ceux qui prennent le plus de creux (142) | 18 % | 0,071 | 57 % |

![Kinovar Stroka et Last Call Argon : sans crénage, Kern Lab sans réglage, puis les styles sobre, minutieux, franc, généreux et profond](images/styles.png)

*Deux polices du studio, sur des copies : sans crénage, Kern Lab sans réglage, puis les cinq styles.*

**L'œil rend ces manières en plus sage.** Ses valeurs sont des moyennes : il crène moins de paires que le maître qu'on lui demande d'imiter, et il ne prend qu'une partie du fond qu'on lui demande. Voici ce qu'il rend sur 130 polices de maîtres qu'il n'avait jamais vues, quand on donne le même style à toutes. Ce sont des médianes ; leurs dessinateurs, eux, crènent 18 % des paires et prennent 38 % du creux. Les styles de cette mesure sont tirés des 578 autres polices : à peu de chose près, ceux du tableau du dessus.

| Style | Paires crénées | Ampleur | Part du creux |
| --- | --- | --- | --- |
| *(sans style)* | 10,8 % | 0,064 | 31 % |
| `sobre` | 7,4 % | 0,055 | 25 % |
| `minutieux` | 13,5 % | 0,061 | 30 % |
| `franc` | 8,8 % | 0,065 | 32 % |
| `genereux` | 19,1 % | 0,072 | 39 % |
| `profond` | 13,9 % | 0,074 | 39 % |

Les styles se distinguent, dans le bon sens, mais moins que les maîtres entre eux. `sobre` allège. `genereux` et `profond` creusent, et crènent plus de paires. `franc` et `minutieux` restent près du crénage sans réglage.

**Un réglage donné en plus remplace l'habitude du style, et elle seule.** `--style profond --profondeur 100` garde la part de paires et l'ampleur du style, et descend dans les creux comme le maître le plus profond. Avec un style, la profondeur ne suit plus `--vigueur` : elle reste celle du style.

**Un plafond.** `--plafond 110` : aucune paire n'est serrée de plus de 110 millièmes. C'est pour une police large, où l'œil descend sous un T plus bas qu'on ne le veut. Un style peut porter le sien (`"plafond": 110` dans son fichier) ; celui de la ligne de commande passe avant. Le plafond vaut pour les paires que l'outil juge.

**Son propre style.** Un style tient dans un petit fichier du dossier `styles/`. On peut l'écrire à la main :

```
{
  "en_bref": "peu de paires, de grandes valeurs, du fond",
  "part": 0.105,
  "ampleur": 0.077,
  "profondeur": 0.469
}
```

Ou le relever sur des polices dont on aime le crénage :

```
python3 outils/kern-lab/nouveau_style.py mon-style polices-que-j-aime/*.otf
python3 outils/kern-lab/kern_lab.py --style mon-style ma-police.otf
```

`nouveau_style.py` mesure les trois habitudes de chaque police, comme on les a mesurées chez les maîtres, et garde la médiane. Il ne copie aucune valeur de crénage.

**Créner comme une autre police.** `--comme Famille-Regular.otf Famille-*.otf` crène toute la famille à la manière du Regular : ses trois habitudes, jamais plus serré que lui, jamais plus de paires que lui, sorte de paires par sorte de paires. La référence, si elle est dans le lot, n'est pas touchée. C'est fait pour une graisse crénée à la main, dont on veut étendre la manière au reste de la famille.

À savoir avant de choisir :

- **Un style est un choix, pas une correction.** Il ne rend pas l'œil plus juste, il lui dit quelle manière on veut. Sans style, l'outil crène comme le maître médian : c'est le plus sûr quand on ne sait pas.
- **L'outil ne devine pas le style qui convient à une police.** On a essayé, d'après son dessin et d'après son genre : ça ne rapporte rien. On choisit à l'œil, sur une épreuve.
- **Les maîtres dessinent surtout du texte.** Sur 183 familles, 6 sont classées parmi les titrages. Aucun style ne rend le crénage très serré d'une affiche ; `--vigueur` et `--profondeur` y mènent.

Les mesures sont dans [Ce que valent les styles](#ce-que-valent-les-styles).

## Ce qu'il fait, dans l'ordre

1. **Il regarde** (`oeil.py`). Chaque signe est coupé en 38 bandes horizontales, calées sur la police : 8 sous la ligne de base, 16 dans la hauteur d'x, 8 jusqu'à la hauteur des capitales, 6 au-dessus. Dans chaque bande, il note où s'arrête l'encre, à gauche et à droite. Une italique est redressée d'abord. Tout est compté en hauteurs d'x, et les blancs à partir de l'approche de la police, lue casse par casse : le blanc entre les fûts de deux « n » pour les minuscules, les chiffres et la ponctuation ; le blanc que les capitales droites (H, I, N, E…) laissent de chaque côté de leurs fûts pour les capitales. Un Thin et un Black se lisent pareil ; une police dont les capitales sont plus lâches ou plus serrées que les minuscules aussi (voir [Le rythme, casse par casse](#le-rythme-casse-par-casse)). Au passage, il prend neuf mesures de la police : quand l'une sort de ce qu'il a vu chez les maîtres, le compte rendu le dit (voir [Quand un dessin sort de ce que l'œil a appris](#quand-un-dessin-sort-de-ce-que-lœil-a-appris)).
2. **Il juge** (`modele.py`). Pour chaque paire, 164 nombres décrivent ce que l'œil voit : le blanc bande par bande, les deux flancs, la casse, le contraste et la graisse de la police. S'y ajoute le **creux** de la paire : le blanc qu'elle a en trop par rapport à deux fûts, nul entre deux n comme entre deux H, grand sous la barre d'un T. Trois forêts d'arbres de décision répondent à trois questions : « de combien un maître crénerait-il ? », « la crénerait-il ? », « s'il la crène, de combien ? ». Devant un creux, elles ne répondent pas en millièmes mais en parts du creux. Le crénage est la moyenne de la première réponse et du produit des deux autres.
3. **Il met au propre.** Deux signes au même flanc reçoivent le même crénage (o, c, e). Une lettre accentuée suit sa lettre nue quand l'accent ne change rien au flanc (é suit e ; ï garde son propre jugement, son tréma déborde). Entre deux chiffres tabulaires, aucune valeur : ils restent en colonnes, même quand l'un d'eux a le flanc d'un chiffre proportionnel. Un rapprochement ne dépasse jamais la moitié de la chasse du plus étroit des deux signes (les quatre cinquièmes quand on imite un dessinateur très profond). Rien sous 12 millièmes, le reste arrondi à 5. Avec `--comme-avant` ou `--comme`, deux bornes de plus, pour chaque sorte de paires (capitale et minuscule, ponctuation et capitale…) : aucune valeur n'est plus serrée que la plus serrée du crénage qu'on imite, et l'on ne crène pas plus de paires que lui. S'il y en a trop, les plus petites valeurs retournent à zéro. Un plafond donné avec `--plafond`, ou porté par le style, borne toutes les paires de la même façon.
4. **Il tient le blanc minimum** (`encre.py`). Aucun rapprochement ne laisse moins d'un certain blanc entre deux encres, mesuré en deux dimensions : un cinquième du blanc entre deux n, 10 millièmes au moins, 20 au plus. Avec `--comme-avant` ou `--comme`, c'est le plus petit blanc que laisse le crénage qu'on imite, quand il est plus grand ; `--blanc-mini` en donne un autre. Une paire qui passerait dessous est desserrée cran par cran, juste ce qu'il faut pour tenir ce blanc, sans lui demander plus que le blanc de la police sans crénage. Aucune paire ne reste pile dessus, sauf quand ce blanc est relevé sur un crénage qu'on imite : le garde-fou du studio compare sans tolérance, et une égalité repartait au double. L'outil n'écarte pas : au pire, la paire revient à zéro. Quand la police tient déjà deux encres sous ce blanc sans aucun crénage, et que le rapprochement n'y change pas une demi-unité (un souligné qui passe sous le pied d'une lettre), la paire reste comme elle est. Cela vaut pour tous les signes qu'il juge, variantes de dessin comprises (`ss01`, `swsh`…). Le compte rendu dit quel blanc est tenu et d'où il vient, combien de paires ont été desserrées pour le tenir, et, à la fin, quelle paire rapprochée reste la plus proche ; celles que la police tenait déjà sous ce blanc sont comptées à part. Voir [Un retour d'essai sur Pontissalia](#un-retour-dessai-sur-pontissalia).
5. **Il passe les deux garde-fous du studio.** `outils/something_in_the_way.py` et `outils/stay_away.py` existaient avant lui : ce sont les règles de LaFleurStudio. Ils mesurent l'encre en deux dimensions et desserrent ce que le crénage a trop rapproché, autour des apostrophes (« l’atelier ») et partout où deux encres se frôlent (« peut-être »). Autour de l'apostrophe, ils sont plus prudents que les maîtres, exprès. Le second desserre d'un coup jusqu'au double de sa mesure d'alerte (un cinquième du blanc entre deux n, de 6 à 20 millièmes) ; derrière l'étape 4, qui tient au moins ce blanc, il ne trouve plus rien à retoucher entre deux signes que l'outil juge. Ils ne regardent que les signes qu'on peut taper, et hors de ce dépôt ils ne sont pas là du tout : c'est pourquoi l'étape 4 ne compte pas sur eux. `--sans-garde-fous` les saute.
6. **Il écarte ce qui se cogne** (`encre.py`). Quand l'encre de deux signes se touche, deux raisons d'écarter. Une quatrième forêt dit qu'un maître le ferait : « f) », « (j », « fT » ; elle laisse « fh » et « fl », où le crochet du f se fond exprès dans la lettre suivante. Sur ces paires, elle décide seule : ce que les trois premières forêts proposaient d'écarter ne compte pas. Ou bien c'est un accent qui cogne la lettre voisine (« ľk », « Tï ») : là, on écarte toujours. L'outil rend alors le blanc que les maîtres laissent en pareil cas : 15 % du blanc entre deux fûts, 25 millièmes au plus. Dans une police serrée exprès, où plus de 15 % des paires de minuscules se touchent sans aucun crénage, il n'écarte rien.
7. **Il tient ce que l'ancien crénage tenait écarté.** C'est la seule chose qu'il reprend de l'ancien crénage. Quand la police écartait deux signes (une valeur positive), que le nouveau crénage les laisse plus près, et que leur blanc tombe alors sous le blanc minimum de l'étape 4, la paire est écartée cran par cran, juste ce qu'il faut pour retrouver ce blanc, sans dépasser l'ancienne valeur ni demander plus de blanc qu'elle n'en donnait. Le dessinateur avait vu que ces deux encres se gênaient : l'outil ne le contredit pas. La règle ne fait qu'écarter : une paire tenue ressort avec une valeur positive, et un second passage de l'outil la retrouve. Entre deux chiffres tabulaires, il ne fabrique aucune valeur : l'ancien écart revient tel quel. Le compte rendu dit combien de paires sont dans ce cas ; `--table-rase` coupe cette règle.
8. **Il écrit et se relit.** Tout le crénage va dans une seule table, rangée par classes, à la place de l'ancienne. Le placement des accents (`mark`, `mkmk`) et les autres fonctions ne bougent pas. L'outil relit ensuite ce qu'il vient d'écrire : si ce n'est pas exactement ce qu'il voulait écrire, il remet le fichier comme il était et le dit.

## Ce qu'il laisse tranquille

- Les **polices variables** : l'œil ne juge qu'un dessin à la fois.
- Les **polices à chasse fixe** : leurs signes doivent rester en colonnes. L'outil mesure les chasses lui-même, il ne se fie pas à ce que le fichier déclare.
- Les **écritures liées et les gothiques serrées** : quand plus de 30 % des paires de minuscules se touchent sans aucun crénage, l'œil est devant un dessin qu'il n'a jamais appris. Chez les maîtres, la police la plus serrée en est à 20 % ; une gothique du studio, Krummstab, à 42 %.
- Les polices qui portent une ancienne table `kern`, et celles dont le crénage n'est pas fait de simples paires.
- Les fichiers WOFF et WOFF2 : l'outil travaille sur l'OTF ou le TTF.
- Les **signes qu'il n'a jamais appris à regarder** : symboles, flèches, chiffres en exposant ou en indice. Toute paire où entre un de ces signes garde son crénage d'avant, à l'unité près, même quand un garde-fou voudrait la retoucher.
- Les **écarts que la police portait déjà** entre deux encres qui, sans eux, se gêneraient : il en garde ce qu'il faut pour qu'elles ne se gênent pas (étape 7).
- Les **chiffres tabulaires entre eux** : aucune paire, ils restent en colonnes.
- Les **chasses**. Un accent plus large que sa lettre touche presque tous ses voisins : l'outil les écarte un par un et le signale, mais il n'élargit pas la lettre.

Une police refusée n'est pas modifiée, et l'outil dit pourquoi.

## Comment l'œil a appris

### Les maîtres

On a téléchargé 207 familles libres, telles que les distribue le projet [Fontsource](https://fontsource.org) : Inter, Roboto, Source Serif, EB Garamond, Playfair, Montserrat, Lora, Alegreya, IBM Plex… La liste est dans `entrainement/familles.txt`. Par famille, on lit quatre styles latins au plus (le normal, un gras, le plus maigre, un italique) et deux cyrilliques.

Le crénage est lu comme un logiciel le lirait : on compose chaque paire avec HarfBuzz et on note de combien la première lettre a bougé.

| | |
| --- | --- |
| Familles téléchargées | 207 |
| Familles gardées | **183** (24 n'ont pas de vrai crénage : moins de 1,5 % de leurs paires de lettres) |
| Polices | **708** : 580 latines, 128 cyrilliques, dont 119 italiques |
| Paires mesurées | 8,0 millions |
| Paires crénées par leur dessinateur | 1,4 million (19 %) |
| Exemples d'entraînement | **2,88 millions** : toutes les paires crénées, et une paire non crénée sur quatre |

Les polices des maîtres ne sont pas dans ce dépôt, et aucune de leurs valeurs non plus : `modele.npz` (1,3 Mo) ne contient que des arbres de décision.

L'œil n'a rien appris des polices du studio : aucune n'est dans la liste. Elles n'ont servi qu'à essayer l'outil.

### Quatre choix qui comptent plus que le reste

1. **Chaque police pèse autant qu'une autre**, quel que soit le nombre de paires que son dessinateur a crénées.
2. **Un zéro n'est pas toujours un jugement.** Quatre polices sur dix n'ont aucun crénage entre une minuscule et une capitale : personne n'a regardé « aT ». On range donc les paires en 16 blocs (minuscule, capitale, chiffre ou ponctuation, pour chacun des deux signes) et, police par police, on ne retient que les blocs que le dessinateur a travaillés.
3. **Les maîtres n'ont pas les mêmes habitudes.** L'un crène 7 % des paires, l'autre 37 % ; l'un prend un cinquième du creux sous la barre d'un T, l'autre neuf dixièmes. L'œil reçoit ces trois habitudes (la part des paires crénées, l'ampleur moyenne, la part du creux) comme trois réglages. À l'usage, c'est nous qui les choisissons : ce sont `--minutie`, `--vigueur` et `--profondeur`.
4. **Le creux pour unité.** Devant un creux, les forêts n'apprennent pas des millièmes mais la part du creux que le maître a prise. Chez eux elle bouge peu : de 30 à 38 %, que le creux fasse 0,15 ou 0,5 hauteur d'x. C'est ce qui permet à l'œil de créner profond quand le dessin est profond (voir [Les crénages profonds](#les-crénages-profonds)).

### Les essais

Le jeu d'exemples prêt, on a comparé les modèles avant le grand entraînement, sur 124 polices mises de côté que personne n'avait vues. L'accord est une corrélation : 1 voudrait dire que l'œil pose partout ce que pose le maître, 0 qu'il pose au hasard. L'erreur est l'écart moyen avec le crénage du dessinateur, en millièmes de cadratin ; sans aucun crénage, elle était de 7,16 sur ces polices.

| Essai | Accord avec les maîtres | Erreur |
| --- | --- | --- |
| 1. Une forêt. Tous les zéros comptent comme des jugements | 0,620 | 6,00 |
| 2. La même, sur les seuls blocs travaillés | 0,641 | 6,00 |
| 3. La même, à qui l'on donne les deux habitudes du dessinateur | 0,748 | 5,06 |
| 4. Deux questions au lieu d'une : « faut-il ? », puis « combien ? » | 0,754 | 4,91 |
| **5. Les deux regards ensemble (3 et 4) : retenu** | **0,758** | **4,90** |
| À côté : l'essai 3 avec le nom des lettres en plus | 0,754 | 4,98 |
| À côté : un réseau de neurones à la place de la forêt | 0,724 | 5,20 |
| À côté : l'essai 5 avec le réseau en plus | 0,759 | 4,87 |

Dans les essais 3 à 5, l'œil connaît les habitudes du dessinateur. Réglé à l'aveugle sur le maître médian, l'essai 3 donne 0,638 et 5,80.

Ce qu'on en a tiré :

- Les habitudes du dessinateur comptent plus que tout le reste : c'est le plus gros saut du tableau. D'où les réglages.
- Donner à l'œil **le nom des lettres** ne rapporte presque rien. Il reste donc aveugle aux noms : il juge un alphabet qu'il n'a jamais vu comme les autres, et une lettre mal nommée ne le trompe pas.
- Des arbres deux ou quatre fois plus gros ne font pas mieux. Le réseau de neurones fait moins bien seul et n'ajoute presque rien aux forêts : on ne l'a pas gardé.

Ces essais ont été faits avant les trois corrections qui suivent, avant que l'œil apprenne à créner profond, et avant qu'il lise le rythme casse par casse. Les mesures définitives sont dans [Ce que ça vaut](#ce-que-ça-vaut).

### Trois erreurs de lecture trouvées en route

Un œil qui lit mal apprend mal. En contrôlant ce qu'il voyait, on a trouvé trois erreurs, corrigées avant l'entraînement définitif.

- **La pente.** L'œil croyait l'angle d'italique que le fichier déclare. Or 15 polices de maîtres sur 705 déclarent un angle faux : l'italique de Roboto déclare 0° et penche de 9,9°, celle de Quattrocento Sans déclare 0° et penche de 12°. Chez nous, Guépard Course déclare 0° et penche de 23°. L'œil mesure maintenant la pente sur le dessin, le long des fûts des capitales droites. Il ne croit sa mesure que si les fûts sont d'accord entre eux : chez les maîtres, d'un fût à l'autre, la pente ne varie pas de plus de 0,5° ; dans une gothique, où le bord d'une capitale n'est pas un fût, elle varie de 20°, et l'œil garde l'angle déclaré.
- **Les contours sans point d'ancrage.** Certains contours TrueType n'ont que des points de contrôle. L'œil ne savait pas les lire : cinq familles restaient illisibles.
- **Les contours qui se croisent.** Quand un dessin est fait de pièces qui se chevauchent, l'ancienne lecture se trompait sur 0,2 à 0,5 % des signes, parfois de 160 unités (les i et les l de Sora). L'œil lit maintenant les contours tels quels. Contrôlé contre le rendu de FreeType : sur les trois polices où l'ancienne lecture se trompait, la plus grosse erreur passe de 164, 376 et 212 unités à 26, 17 et 20.

### Ce que les maîtres écartent

Les maîtres ne font pas que rapprocher. 6 % de leurs paires crénées sont écartées d'au moins 12 millièmes : « f) », « f? », « (j », « fï », « Tï ». L'œil, lui, n'écartait presque jamais : ses trois forêts donnent une moyenne de ce que font les maîtres, et sur ces paires les maîtres ne sont pas d'accord entre eux.

On a donc relevé, dans les 708 polices, toutes les paires dont l'encre se touche quand on ne crène pas : 40 235 paires, dans 647 polices. Leur dessinateur en écarte 21 % et en rapproche encore 5 %. Ce n'est pas de la négligence partout : « f » suivi de « h », « l », « b » ou « k » se touche dans une police sur cinq, et son dessinateur ne l'écarte qu'une fois sur sept, parce que le crochet du f est dessiné pour se fondre dans la lettre suivante. À l'inverse, « f) » et « (j » sont écartés deux fois sur trois ou plus.

**Une première règle, ratée.** « Si l'encre se touche et que l'œil penche pour écarter, on écarte. » Sur une famille jamais vue, DM Serif Display, elle coupait « aufhören » en « auf hören ». Sur 130 polices, elle écartait « fh », « fl », « fk » ou « fb » dans une trentaine, là où 2 dessinateurs seulement l'avaient fait. On l'a retirée.

**Ce qu'on a gardé.** Une quatrième forêt, qui n'a appris que sur ces paires qui se touchent, et à qui l'on pose une seule question : un maître écarterait-il ? (`entrainement/cogne.py`). Sur des familles qu'elle n'a jamais vues, à l'aveugle :

| Paire | Polices où elle se touche | Dessinateurs qui l'écartent | La forêt l'écarte |
| --- | --- | --- | --- |
| fh | 158 | 24 | 1 |
| fl | 159 | 25 | 5 |
| fk | 160 | 25 | 1 |
| fb | 168 | 27 | 3 |
| KA | 177 | 12 | 1 |
| f) | 188 | 140 | 168 |
| (j | 211 | 142 | 186 |
| fT | 143 | 74 | 106 |
| f’ | 129 | 102 | 121 |
| f? | 122 | 73 | 99 |

Sur l'ensemble : 57 % des paires qu'elle propose d'écarter l'ont été par le dessinateur, et elle retrouve 31 % de celles qu'il a écartées (68 % et 43 % quand on lui donne ses habitudes). Elle se trompe encore, mais du bon côté : elle laisse les fusions voulues.

**Six forêts plutôt qu'une.** Sur ces paires, les maîtres ne sont pas d'accord entre eux, et une forêt seule tranche les cas limites au hasard de son tirage. On en a entraîné douze, qui ne diffèrent que par ce tirage. Deux d'entre elles ne sont pas du même avis sur 3 % des paires ; une paire sur onze change de camp au moins une fois. « fh », « fl », « fk » et « fb » sont écartés de 4 à 24 fois selon la forêt, et presque jamais là où un dessinateur l'avait fait. La quatrième forêt est donc la moyenne de six : c'est elle que montre le tableau. Deux moyennes de six ne se contredisent plus que sur 1,4 % des paires. Ce qu'elles écartent l'a été par le dessinateur 57 fois sur 100 ; pour une forêt seule, c'est 55 à 57,5 fois selon le tirage. Un cas limite reste un cas limite : une moyenne le tranche toujours pareil, pas forcément bien.

![Newsreader et DM Serif Display : « fh » reste fondu, « f) », « (j » et « fT » sont écartés](images/se-cognent.png)

*Deux familles jamais vues. « Kaufhaus » et « aufhören » restent fondus ; « f) », « (j » et « fT » sont écartés, comme chez leur dessinateur.*

Quand un maître écarte, il rend à peu près le blanc que l'outil rend. « fT » dans Newsreader, en romain normal et en gras : l'outil calcule qu'il faut +110 et +115 ; le dessinateur a posé +108 et +118. Dans le maigre et l'italique de la même famille, le dessinateur écarte aussi (+80, +104) et l'outil non : la forêt n'y voit qu'un maître sur trois écarter.

**Ce qu'elle écarte encore à tort.** Sur les cinq lots, « fh », « fl », « fk » et « fb » se touchent 645 fois. La moyenne de six forêts les écarte 10 fois, jamais là où le dessinateur l'avait fait ; la forêt seule qu'on avait d'abord gardée, 21 fois. Ces dix fois sont toutes dans le premier lot, dans cinq familles à empattements (Crimson Text, DM Serif Display, DM Serif Text, Newsreader, Rosario), pour un avis de 0,51 à 0,67 quand le seuil est à 0,5. Dans DM Serif Display, « fl » reçoit +85 : « Kaufleute » y serait coupé en deux. Dans le gras de Newsreader, « fl » et « fb » reçoivent +120.

**Les accents qui cognent.** Pour eux, la forêt ne suffit pas. Les maîtres n'ont été lus qu'avec les accents du français, de l'allemand et de l'espagnol : elle ne sait rien de ľ, ď, ť ou ī. Et sur les accents qu'elle connaît, elle a surtout vu des paires qui n'existent dans aucun mot (« ïY », « ïV »), que les maîtres laissent se toucher. Or dans une police dont un accent dépasse, ce sont de vrais mots qui se cognent : « veľký », « loďka », « île », « Rīga ». D'où une seconde règle, toute géométrique : si les deux lettres ne se toucheraient pas sans leurs accents, c'est l'accent qui cogne, et on écarte toujours.

Ici l'outil s'écarte des maîtres exprès, et ça se voit dans les mesures (plus bas) : sur leurs polices, ils n'avaient écarté eux-mêmes qu'un quart des paires que cette règle écarte.

### Les crénages profonds

Le premier œil plafonnait. Sous un T, un V, un F ou un Г, il s'arrêtait vers −100 millièmes quel que soit le réglage, là où un titrage descend à −250. On a cherché pourquoi avant de corriger, et la cause était dans l'entraînement, pas dans le dessin.

- **Une retenue mal comptée.** Pour qu'aucune police ne pèse plus qu'une autre, chaque police pesait 1 en tout, donc chaque paire presque rien. Or la retenue qui empêche les arbres d'apprendre par cœur se compte dans la même monnaie. Face à des poids si petits, elle étouffait tout ce qui ne concerne que quelques polices, les crénages profonds en premier. Les poids sont maintenant ramenés à 1 en moyenne par paire ; chaque police pèse toujours autant qu'une autre.
- **Des millièmes là où il fallait des parts.** C'est le quatrième choix, plus haut : devant un creux, les forêts répondent en parts du creux. Le creux lui-même est mesuré bande par bande ; un creux très profond ne compte pas tout entier, chaque bande est plafonnée, comme dans HT Letterspacer.
- **Une troisième habitude.** L'ampleur moyenne d'un crénage ne dit pas jusqu'où son dessinateur descend dans un creux. La profondeur le dit : la part du creux qu'il prend, mesurée sur ses paires crénées. 37 % pour le maître médian, 57 % et plus pour un maître sur dix.

Le témoin : deux polices du studio aux crénages profonds, crénées à pleine vigueur (`--vigueur 100`), sans rien garder de leur crénage et sans les garde-fous. On voulait que l'outil passe sous −150 là où le dessinateur est entre −180 et −280.

| Paire | Son dessinateur | Le premier œil | Le deuxième œil | L'œil d'aujourd'hui |
| --- | --- | --- | --- | --- |
| Nexum Hairline, « Ve » | −280 | −80 | −210 | −185 |
| « VA » | −240 | −85 | −235 | −200 |
| « Vo » | −280 | −85 | −195 | −175 |
| « Ty » | −220 | −80 | −145 | −110 |
| « Te » | −210 | −75 | −145 | −100 |
| « F. » | −220 | −85 | −150 | −90 |
| Kinovar Stroka, « Гу » | −238 | −85 | −215 | −230 |
| « Гд » | −254 | −95 | −275 | −305 |
| « Го » | −197 | −100 | −240 | −245 |
| « ГА » | −205 | −100 | −220 | −225 |

Avec le deuxième œil, huit paires sur dix passaient la barre ; « Ty » et « Te » s'arrêtaient à −145. Avec l'œil d'aujourd'hui, sept. Dans Kinovar, il va un peu plus loin, jusqu'à dépasser son dessinateur (« Гд » à −305 pour −254). Dans Nexum, il recule : sous la barre du T et après le F, il s'arrête entre −90 et −110. Il lit maintenant l'approche des capitales sur elles-mêmes, et celles de Nexum sont lâches : compté depuis leur approche, le creux est plus petit (voir [Le rythme, casse par casse](#le-rythme-casse-par-casse)).

![Nexum Hairline et Kinovar Stroka : sans crénage, leur dessinateur, le premier œil poussé au maximum, Kern Lab sans réglage, avec --profondeur 100, avec --comme-avant](images/crenages-profonds.png)

*Deux polices du studio. Le premier œil, même poussé au maximum, laissait le trou sous le V et sous le Г. Sans réglage, Kern Lab reste le maître médian ; la profondeur vient avec `--profondeur`, `--vigueur` ou `--comme-avant`.*

**Un effet de bord : l'œil s'est mis à écarter.** Libéré de sa retenue, il proposait de lui-même d'écarter d'au moins 12 millièmes 2 020 paires dans 97 polices jamais vues sur 130, contre 77 paires dans 16 polices pour le premier œil. Beaucoup étaient des demi-mesures, +18 ou +25, et elles rouvraient « fh », « fl », « fk » et « fb » dans une vingtaine de polices, là où 2 dessinateurs seulement écartent. D'où la règle de l'étape 6 : là où deux encres se touchent sans crénage, la quatrième forêt décide seule. Avec le deuxième œil, « fh » n'était plus écarté que dans 2 polices sur 105, « fl » dans 4, « fk » dans 3, « fb » dans 2 ; avec l'œil d'aujourd'hui et sa moyenne de six forêts, dans 1, 5, 1 et 3.

Ce qu'on a essayé et laissé :

- **Mesurer la profondeur sur les seuls grands creux, ou donner à l'œil deux profondeurs** (petits creux, grands creux). Sur un lot jamais vu, aucune des deux variantes ne gagne nettement : à l'aveugle, 5,43 avec une seule profondeur, puis 5,29 et 5,40 ; avec les habitudes connues, 4,45, puis 4,53 et 4,42. Et sur cinq polices du studio, la seconde faisait moins bien. On a gardé le plus simple.
- **Ne garder que les écarts francs**, 30 millièmes ou plus, partout. Sur les cinq lots, l'erreur ne bouge pas à l'aveugle (4,88) et monte d'un centième avec les habitudes connues (4,25 à 4,26). La règle plus étroite de l'étape 6 fait le même travail sans rien coûter.
- **Laisser l'œil rapprocher de plus d'une demi-chasse pour tout le monde.** Quand il veut le faire sur des polices jamais vues, leur dessinateur s'était arrêté à la moitié : la borne reste. Elle ne se desserre que pour imiter les dessinateurs les plus profonds, là où elle éloignait d'eux (673 paires dans 102 polices, l'erreur y passe de 18,9 à 18,1).
- **En imitation, grossir le jugement jusqu'à créner autant de paires que le dessinateur.** Même quand il connaît ses habitudes, l'œil crène moins de paires qu'un dessinateur minutieux : chez les 30 maîtres qui crènent plus d'une paire sur deux (69 % en médiane), il en crène 24 %. Ses valeurs sont des moyennes, et les petites tombent sous le seuil de 12 millièmes. On a essayé de les grossir, police par police, jusqu'à retrouver le compte du dessinateur. L'erreur monte : de 4,03 à 4,19 en ne visant que la moitié de son compte, à 5,06 en visant le compte entier ; et chez ces 30 maîtres, de 10,01 à 10,95 puis 12,16. L'œil ne sait pas lesquelles de ces petites paires le dessinateur a crénées : en créner davantage ajoute plus de fausses que de vraies.

### Le rythme, casse par casse

Un crénage se compte depuis l'approche. Le deuxième œil, celui des crénages profonds, comptait tous les blancs depuis un seul repère : le blanc entre les fûts de deux n. Pour les minuscules, c'est le bon. Pour les capitales, il ne l'est que si elles ont le rythme des minuscules. Deux familles du studio ont montré que ce n'est pas toujours vrai.

- **Des capitales plus lâches que les minuscules.** Dans Nexum, d'un fût à l'autre, deux H sont deux fois plus loin que deux n. Vu depuis le n, tout l'espace entre deux capitales passait pour un creux : du Bold au Black, l'œil rapprochait les trois quarts des paires de fûts, ou plus (« HH » à −15, à −30).
- **Des capitales plus serrées.** Dans les italiques de Contrepied, le même rapport tombe entre 0,55 et 0,71. Vu depuis le n, le creux de « TA » devenait négatif, et l'œil ne posait presque rien : « AT », « TA » et « LT » à 0.

Chez les maîtres, ce rapport va de 0,79 à 1,78 (1,18 en médiane). Les deux familles sont dehors, et rien ne le signalait.

**Le banc.** Pour retrouver ce défaut chez les maîtres, on a déplacé leurs capitales. Même dessin, mêmes paires, même crénage du dessinateur ; mais toutes les capitales sont écartées, de chaque côté, de la moitié du blanc entre deux n, ou resserrées d'un quart. Un crénage se compte depuis l'approche : le bon crénage n'a pas bougé, et un œil juste doit rendre le même. Sur les 130 polices du premier lot, que l'œil n'a jamais vues, à l'aveugle (`entrainement/banc.py rythme`) :

| Erreur | Telles quelles | Capitales écartées | Capitales resserrées |
| --- | --- | --- | --- |
| Aucun crénage | 6,03 | 6,03 | 6,03 |
| Le deuxième œil | 4,76 | 14,64 | 5,12 |
| **L'œil d'aujourd'hui** | **4,74** | **4,74** | **4,74** |

Devant des capitales écartées, le deuxième œil rapprochait toutes les paires de capitales. Entre deux capitales, son erreur passait de 3,9 à 50,7 : bien pire que de ne rien créner. L'œil d'aujourd'hui rend le même crénage dans les trois cas.

**La correction.** L'œil lit l'approche de chaque casse sur elle-même. Pour les minuscules, les chiffres et la ponctuation, c'est toujours le n. Pour les capitales, ce sont celles dont un flanc est un fût droit : B, D, E, F, H, I, K, L, M, N, P, R à gauche, H, I, M, N à droite, et leurs pareilles en cyrillique. Il mesure le blanc de chaque flanc sur toute sa hauteur et garde la médiane. Le blanc d'une paire se compte ensuite depuis l'approche de droite de la casse du premier signe et l'approche de gauche de la casse du second. Entre deux H, le creux est nul, comme entre deux n.

Deux autres lectures ont été essayées sur ce banc, avant de réentraîner :

- **Le H seul, lu au milieu de la hauteur d'x**, comme le n : 4,79, et 6,07 entre une capitale et une minuscule, contre 5,91 pour le deuxième œil. Moins bien.
- **L'approche qui annule le creux d'une capitale droite contre un n** : 4,71, la meilleure des trois. Mais elle dépend du n : un empattement de sortie sur le n déplace toutes les capitales. C'est le cas des italiques de Contrepied, où elle resserrait jusqu'aux fûts.

La lecture retenue donnait 4,72 avant de réentraîner, 4,74 après.

**Ce que ça change chez les maîtres.** Peu, en moyenne : sur les cinq lots, l'erreur à l'aveugle passe de 4,88 à 4,84. Chez eux, les capitales ont presque toujours le rythme des minuscules. Le gain est aux deux bouts, là où elles ne l'ont pas. Voici l'erreur à l'aveugle, du deuxième œil puis de l'œil d'aujourd'hui, selon le blanc que laissent deux capitales droites, rapporté à celui de deux n (comme l'œil d'aujourd'hui les lit) :

| Rapport | Polices | Entre deux capitales | Capitale puis minuscule |
| --- | --- | --- | --- |
| moins de 0,95 | 89 | 5,52 → 5,12 | 7,41 → 7,29 |
| 0,95 à 1,10 | 216 | 4,39 → 4,35 | 5,93 → 5,95 |
| 1,10 à 1,25 | 307 | 3,18 → 3,17 | 4,95 → 4,98 |
| 1,25 à 1,5 | 89 | 3,73 → 3,36 | 6,08 → 6,00 |
| 1,5 et plus | 7 | 3,78 → 2,09 | 5,04 → 4,82 |

**Ce que ça coûte.** Quand les capitales sont plus lâches que les minuscules, le creux sous un T ou contre un V est plus petit compté depuis leur approche que compté depuis le n. Sans réglage, l'œil y serre donc moins. Dans les sept polices de maîtres de la dernière ligne, là où leur dessinateur serre de 60 millièmes ou plus une capitale contre une minuscule (370 paires, −84 en moyenne), le deuxième œil posait −73, l'œil d'aujourd'hui −62. Quand il connaît les habitudes du dessinateur, la différence disparaît (−63 pour les deux). Dans Nexum, on le voit sur le témoin des [crénages profonds](#les-crénages-profonds) : sous le T et après le F, l'œil d'aujourd'hui reste plus court que le deuxième.

### Quand un dessin sort de ce que l'œil a appris

L'œil juge d'après 708 polices. Devant un dessin qui ne ressemble à aucune, il répondait quand même, sans prévenir. Maintenant il prévient.

Sur chaque police, il prend neuf mesures : la hauteur des capitales, le blanc entre deux n, la graisse du fût, la chasse du n, la chasse du o, le contraste (le délié du o sur son plein), l'empattement, la pente, et ce que deux capitales droites laissent de blanc en plus, ou en moins, que deux n. Le modèle garde, pour chacune, la plus petite et la plus grande valeur rencontrées chez les maîtres. Quand une mesure en sort, le compte rendu le dit :

```
  hors de ce que l'œil a appris : contraste 1.09 (chez les maîtres : de 0.06 à 1.07). Résultat à relire de près.
```

L'outil crène quand même. L'alarme ne bloque rien : elle dit où regarder.

**Ce qu'elle vaut.** Chaque police des maîtres a été confrontée à des bornes prises sur les quatre lots où elle n'est pas, et jugée à l'aveugle par un œil qui ne l'a jamais vue.

| | Polices | Erreur | Ce qu'il reste de l'erreur sans crénage |
| --- | --- | --- | --- |
| Dans les bornes | 665 | 4,52 | 80 % |
| Une mesure au moins hors des bornes | 43 | 5,89 | 94 % |
| Deux mesures au moins | 12 | 7,38 | 100 % |

Dans les bornes, l'œil enlève un cinquième de l'erreur qu'il y aurait sans crénage. Quand deux mesures sortent, il n'enlève plus rien.

**Sur les polices du studio.** Sur des copies des 104 polices de [l'essai en grand](#lessai-en-grand), 39 déclenchent l'alarme. Les 18 de Contrepied : son contraste est inversé, le délié du o y est une fois et demie plus épais que son plein, et dans les neuf italiques les capitales sont plus serrées, face aux minuscules, que chez aucun maître. Les 5 de Toteninsel, dont les lettres sont pliées dans un ruban : l'œil y mesure une pente à l'envers, de 11 à 25°. Les 6 de Masswerk et 3 Nexum maigres, pour un contraste juste au-dessus de la borne. 5 autres Nexum, du Medium au Black, parce que leur n se resserre sur la ligne de base au lieu de s'y élargir. 2 Psalter sur 5, pour un o plus étroit que chez aucun maître. Aucune dans Doublure, Echoppe, Fe3C, Kinovar, Last Call, Overshoot et Shkval.

**Ses limites.** Les bornes sont prises mesure par mesure : une police peut tenir dans les neuf et ne ressembler à aucun maître. Echoppe est dans ce cas : une gothique brisée, qui porte un outil à gauche de chaque capitale, passe sans alarme. Et une mesure qui sort ne dit pas que le crénage est raté : elle dit que rien ne permet de le savoir.

## Ce que ça vaut

### L'épreuve

Les familles sont réparties en cinq lots. Les familles sœurs (Roboto, Roboto Slab, Roboto Condensed) restent dans le même lot. Cinq fois de suite, un œil apprend sur quatre lots et juge le cinquième : **chaque famille est jugée par un œil qui ne l'a jamais vue.**

« À l'aveugle » : l'œil ne sait rien du dessinateur, il est réglé comme le maître médian. C'est le réglage par défaut de l'outil. « Habitudes connues » : on lui dit quelle part des paires ce dessinateur crène, de combien, et quelle part du creux il prend ; c'est ce que lit `--comme-avant`.

D'un lot à l'autre, à l'aveugle, l'accord va de 0,64 à 0,70 et l'erreur de 4,5 à 5,3.

### Le banc

Tout le monde est jugé sur les mêmes paires, contre le crénage du dessinateur, après la même mise au propre (rien sous 12 millièmes, arrondi à 5). Les erreurs sont des écarts moyens, en millièmes de cadratin.

| | Accord | Accord par police | Erreur | Erreur sur les paires crénées | Erreur dans le texte courant | Crénées à tort | Oubliées |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Aucun crénage | | | 6,06 | 25,58 | 3,17 | 0 % | 100 % |
| FontForge, calibré | 0,453 | 0,502 | 41,91 | 53,26 | 32,31 | 75,9 % | 6,7 % |
| FontForge, calibré, rapprochements seuls | 0,475 | 0,532 | 27,56 | 45,80 | 15,04 | 33,3 % | 20,0 % |
| FontForge, au mieux | 0,402 | 0,294 | 5,69 | 23,15 | 3,08 | 0,5 % | 83,9 % |
| Consensus des lettres | 0,630 | 0,695 | 5,12 | 17,52 | 2,85 | 5,2 % | 43,3 % |
| **Kern Lab, à l'aveugle** | **0,662** | **0,718** | **4,84** | **16,81** | **2,70** | 4,4 % | 43,0 % |
| Kern Lab, habitudes connues | 0,750 | 0,734 | 4,26 | 14,82 | 2,50 | 4,0 % | 33,2 % |

- **Accord par police** : la corrélation calculée dans chaque police, puis la médiane. **Texte courant** : chaque paire pèse selon sa fréquence dans huit langues (français, anglais, allemand, espagnol, italien, portugais, néerlandais, russe).
- **Crénées à tort** : la part des paires laissées à zéro par le dessinateur que l'on crène quand même. **Oubliées** : la part des paires qu'il a crénées d'au moins 20 millièmes et qu'on laisse à zéro.
- **FontForge, calibré** : son crénage automatique, la séparation réglée pour que « nn » et « HH » restent à zéro. C'est ce que ferait un utilisateur soigneux. **Au mieux** : la séparation qui colle le plus au dessinateur, police par police ; un réglage qu'on ne peut pas trouver en vrai, c'est son plafond.
- **Consensus des lettres** : la moyenne de ce que les autres familles ont posé sur la même paire de lettres, recopiée sans regarder le dessin.

Ce qu'on y lit :

- Le crénage automatique de FontForge éloigne des dessinateurs au lieu d'en rapprocher : il crène presque tout.
- Le consensus des lettres fait déjà les quatre cinquièmes du chemin. Les maîtres crènent d'abord des lettres (AV, To, Ty) ; il n'y a pas de miracle à attendre du dessin seul. L'œil fait mieux sans connaître le nom d'aucune lettre, et lui sait juger une variante, un signe sans nom, un alphabet qu'il n'a jamais vu.
- L'œil est prudent. À l'aveugle, il laisse à zéro 43 % des paires qu'un maître a crénées d'au moins 20 millièmes, et n'en crène à tort que 4 %. `--minutie` déplace ce curseur.
- Connaître les habitudes du dessinateur fait encore gagner : l'erreur passe de 4,84 à 4,26.
- Le premier œil, celui d'avant [les crénages profonds](#les-crénages-profonds), était à 4,90 à l'aveugle et 4,48 avec les habitudes connues. Le deuxième, celui d'avant [le rythme casse par casse](#le-rythme-casse-par-casse), à 4,88 et 4,25. Créner plus profond n'a rien coûté ailleurs. Lire le rythme casse par casse change peu la moyenne : chez les maîtres, les capitales ont presque toujours le rythme des minuscules. Le gain est là où elles ne l'ont pas.

Et sur les crénages profonds eux-mêmes, 120 millièmes ou plus. Deux questions, chaque police comptant pour une dès qu'elle a vingt paires dans le cas. Là où le dessinateur serre autant, que propose-t-on ? Et là où l'on propose de serrer autant, qu'avait-il posé ?

| | Là où le dessinateur serre de 120 ou plus (139 polices, −139 en moyenne), on propose | Là où l'on propose de serrer de 120 ou plus, il avait posé |
| --- | --- | --- |
| FontForge, calibré | −178 | −35 (on propose −171) |
| Consensus des lettres | −51 | on ne le propose nulle part |
| Kern Lab, à l'aveugle | −60 | −121 (on propose −129, dans 5 polices) |
| Kern Lab, habitudes connues | −74 | −141 (on propose −131, dans 30 polices) |

- FontForge serre profond partout, y compris là où le dessinateur n'avait presque rien mis.
- Kern Lab reste en deçà : sur les paires les plus serrées d'un maître, il propose la moitié de ce que le maître a posé. Mais quand il propose un crénage profond, le dessinateur en avait posé un aussi. Il va profond à bon escient, pas assez souvent.

### L'outil entier

L'œil seul ne fait pas tout : l'outil met au propre, écarte ce qui se cogne, passe les garde-fous. On a mesuré chaque étape sur les 130 polices du premier lot, avec un œil qui ne les a jamais vues. Ici toutes les paires des blocs travaillés comptent, pas un échantillon, et la dernière ligne est le vrai programme, lancé sur une copie de chaque fichier, avec `--table-rase` : la copie porte le crénage de son maître, et l'étape 7 en soufflerait une partie à l'outil.

| Étape, à l'aveugle (130 polices) | Erreur | Erreur sur les paires crénées | Accord par police |
| --- | --- | --- | --- |
| Aucun crénage | 5,86 | 29,53 |  |
| 1. Le jugement seul | 4,62 | 17,60 | 0,709 |
| 2. + la mise au propre | 4,61 | 17,47 | 0,707 |
| 3. + ce que la forêt dit d'écarter | 4,61 | 17,45 | 0,706 |
| 4. + les accents qui cognent | 4,64 | 17,47 | 0,706 |

| Sur les 126 polices que le programme a crénées | Erreur | Erreur sur les paires crénées | Accord par police |
| --- | --- | --- | --- |
| Aucun crénage | 5,70 | 29,69 |  |
| L'étape 4 | 4,53 | 17,46 | 0,703 |
| Le vrai programme, sans les garde-fous | 4,53 | 17,48 | 0,703 |
| **Le vrai programme, garde-fous compris** | **4,55** | **17,71** | **0,696** |

| Avec les habitudes du dessinateur (130 polices) | Erreur | Erreur sur les paires crénées | Accord par police |
| --- | --- | --- | --- |
| 2. Le jugement mis au propre | 4,22 | 17,27 | 0,713 |
| Le même, jamais plus serré ni plus de paires que le dessinateur (`--comme-avant`) | 3,98 | 17,62 | 0,748 |

Ce qu'on y lit :

- **Ce qui est écrit dans le fichier est bien ce qui a été mesuré.** Le vrai programme, sans les garde-fous, retombe sur l'étape 4 à un cheveu près. Il a créné 126 polices sur 130 et refusé les 4 autres (leur crénage n'est pas fait de simples paires) ; aucune ne l'a fait planter, et il a relu chaque fichier à l'identique.
- **La mise au propre rapproche un peu des maîtres.**
- **La forêt de ce qui se cogne ne coûte rien.** Elle écarte 1 061 paires dans 82 polices ; leur dessinateur les avait écartées lui aussi 67 fois sur 100 (74 quand elle connaît ses habitudes), de 65 millièmes en médiane, contre 60 pour l'outil. L'erreur sur les paires crénées baisse un peu, l'accord par police ne bouge presque pas.
- **La règle des accents et les garde-fous ne rapprochent pas des maîtres, et ce n'est pas leur but.** La règle des accents écarte 1 570 paires dans 101 polices ; leur dessinateur n'en avait écarté que 24 %, et presque toutes n'existent dans aucun mot (« ïY », « ïV »). Les garde-fous desserrent 118 paires par police autour des apostrophes (la médiane), là où les maîtres rapprochent davantage (« L’ », « ’s »). La première coûte 0,03 millième d'erreur, les seconds 0,007 d'accord par police.
- **Tenir un blanc minimum ne coûte rien.** La règle a été ajoutée après coup, et mesurée alors avec le deuxième œil : avant elle, le vrai programme faisait 4,55 sans les garde-fous et 4,57 avec ; après, les mêmes erreurs, et celle des paires crénées ne bougeait que d'un centième (17,43 puis 17,44 ; 17,67 puis 17,66). Elle desserrait alors jusqu'au double de l'alerte du studio. Elle s'arrête aujourd'hui au blanc à tenir et passe avant les garde-fous : c'est l'étape 4 de l'outil, et ce qu'elle vaut face aux maîtres est dans [Un retour d'essai sur Pontissalia](#un-retour-dessai-sur-pontissalia).
- **Le plafond de `--comme-avant` rapproche du dessinateur.** Sur les cinq lots, l'œil qui connaît les habitudes d'un dessinateur serre plus que sa valeur la plus serrée, sorte de paires par sorte de paires, sur 11 500 paires dans 516 polices sur 708. Borné là, il se trompe deux fois moins sur ces paires : 17,5 millièmes d'erreur, puis 9,2.
- **Son compte de paires aussi, avec un prix.** La part de paires qu'on donne à l'œil est une moyenne sur toute la police : elle ne dit pas que ce dessinateur n'a presque rien créné entre un chiffre et une capitale. Sur les cinq lots, l'œil qui connaît les habitudes crène plus de paires que le dessinateur, dans une sorte de paires ou l'autre, pour 566 polices sur 708. Ramené à son compte, les plus petites valeurs remises à zéro, il crène à tort 2,5 % des paires que le dessinateur avait laissées, contre 4,0 %, et l'erreur passe de 4,22 à 4,03. Le prix : il oublie un peu plus de paires que le dessinateur avait crénées (35 % contre 33 %), et l'erreur sur ces paires monte de 14,8 à 15,0.

Autrement dit : pour coller le plus possible aux maîtres, il faudrait s'arrêter à l'étape 3. On va plus loin parce qu'une encre qui touche l'encre voisine est une faute, même quand la moyenne des maîtres la laisse passer.

### Ce que valent les styles

Tout ce qui suit est mesuré chez les maîtres : 130 polices que l'œil n'avait jamais vues, et des styles tirés des 578 autres. Aucune police du studio n'y entre.

**Un style bien choisi fait près des deux tiers du chemin.** On range chaque police jamais vue dans la famille de son dessinateur, et on lui donne le style de cette famille.

| | Erreur |
| --- | --- |
| Sans réglage | 4,74 |
| Le style de sa famille | 4,50 |
| Les habitudes mêmes de son dessinateur | 4,36 |

**Mal choisi, il coûte.** Le même style donné aux 130 polices, quelle que soit leur famille :

| Style | Chez les maîtres de sa famille : sans réglage, puis avec le style | Donné à toutes (sans réglage : 4,74) |
| --- | --- | --- |
| `sobre` | 3,39 → 3,58 (31 polices) | 4,96 |
| `minutieux` | 4,65 → 4,54 (30) | 4,83 |
| `franc` | 3,76 → 3,54 (36) | 4,77 |
| `genereux` | 7,07 → 6,28 (33) | 5,51 |
| `profond` | 6,02 → 5,85 (43) | 5,00 |

Ce qu'on y lit :

- Le gain vient surtout de `genereux`. Les maîtres qui crènent beaucoup de paires et qui creusent sont ceux que le réglage médian sert le plus mal.
- `sobre` ne gagne rien, même chez les maîtres sobres. Sans réglage, l'œil crène déjà peu de paires ; avec ce style, il oublie 43 % des paires que ces maîtres avaient crénées, contre 28 %.
- Aucun style donné à tout le monde ne fait mieux que pas de style. L'erreur dit à quelle distance on tombe du dessinateur d'une police. Qui choisit un style décide d'une manière : c'est une autre question, et elle se juge à l'œil.

**Créner comme une autre police** (`--comme`), sur les 127 polices jamais vues qui ont une sœur dans leur famille. La sœur de référence : dans la même famille, la police droite dont la graisse est la plus proche du normal.

| | Erreur |
| --- | --- |
| Sans réglage | 4,76 |
| Les habitudes de la sœur | 4,46 |
| + son plafond | 4,42 |
| + son compte de paires (`--comme`) | 4,25 |
| Les habitudes, le plafond et le compte de la police elle-même (`--comme-avant`) | 4,13 |

Une sœur renseigne presque aussi bien que la police elle-même. Une famille cousine, non : avec les habitudes d'une police de la famille d'à côté (Alegreya et Alegreya Sans, Source Sans et Source Serif…), l'erreur monte à 5,83, contre 5,20 sans réglage (55 polices). D'une famille à l'autre, les habitudes changent, même sous un nom voisin : `--comme` est fait pour une même famille.

Si la référence a été crénée par Kern Lab, mieux vaut redonner le même `--style` aux autres graisses : relevées sur un crénage de l'œil, les habitudes sont déjà plus sages que celles qu'on lui avait demandées.

Ce qu'on a essayé et laissé :

- **Deviner le style d'après le dessin** : les huit mesures que l'œil prend sur la police, sa graisse, son genre. De trois façons, l'erreur va de 4,70 à 4,74, pour 4,74 sans réglage. Les habitudes d'un dessinateur ne se lisent pas dans son dessin, à une exception près : la profondeur suit les empattements. Les polices à empattements prennent la moitié du creux, les linéales un tiers.
- **Un style par genre** (linéale, empattements, titrage) : 4,67.
- **Un seul curseur**, l'ampleur et la profondeur au même rang, comme `--vigueur` : 4,87 à 4,93 avec trois, cinq ou dix crans bien choisis, pire que sans réglage. Des trois habitudes, c'est la part de paires qui renseigne le plus : la connaître seule mène à 4,49, la profondeur seule à 4,69, l'ampleur seule à 4,76. Ce curseur ne la règle pas.
- **Plus de familles.** Quatre, cinq ou six familles trouvées par k-moyennes donnent 4,46 à 4,53, comme les quatre retenues (4,50) ; huit et douze, 4,40 et 4,42. On a gardé quatre familles qui se disent en une phrase, et `profond` en plus.

### Les contrôles

`controle.py` compare une police crénée à son fichier d'avant :

- le crénage relu par HarfBuzz, paire par paire (jusqu'à 40 000 paires par police), est celui que l'outil a voulu écrire ;
- toute paire où entre un signe que l'outil ne juge pas a gardé sa valeur d'avant ;
- les accents flottants se posent au même endroit qu'avant ;
- le fichier passe le contrôle OpenType des navigateurs (`ots`) ;
- aucune paire de chiffres tabulaires n'est crénée, sauf un écart que la police portait déjà et que l'outil a gardé : celui-là est compté à part.

Avec l'outil d'aujourd'hui, des copies des 104 polices du studio de [l'essai en grand](#lessai-en-grand) passent les cinq contrôles sans un écart, crénées sans réglage, avec `--style profond` et avec `--comme-avant`. Aucune paire que le crénage rapproche vraiment n'y finit sous le blanc minimum, recalculé à part, ni sous l'alerte du studio, et `stay_away.py` n'a plus rien à y retoucher. Sans réglage et avec `--style profond`, un second passage de l'outil n'y change pas une paire.

Avant le blanc minimum et le cinquième contrôle, le même œil avait passé les quatre autres sur ces 104 polices, avec `--style profond --profondeur 100` en plus. Deux d'entre elles, une latine et une cyrillique, passent aussi les quatre contrôles dans chacun des cinq styles, et deux avec `--profondeur 100` seul, puis à pleine vigueur sans rien garder (`--vigueur 100 --table-rase --sans-garde-fous`).

Avec le deuxième œil, on avait vérifié de même les 104 sans réglage et avec `--comme-avant`, cinq d'entre elles avec `--vigueur 90`, `--vigueur 100` et `--profondeur 100`, puis dans chacun des cinq styles, deux avec `--style profond --plafond 110`, et les trois polices de Kinovar avec `--comme`. Quand les styles ont été ajoutés, l'outil sans style ni plafond écrivait le même crénage qu'avant, à la paire près, sur ces cinq polices.

Les 65 polices recrénées avec le deuxième œil (voir [Le choix d'un réglage, en lecture masquée](#le-choix-dun-réglage-en-lecture-masquée)) passent les quatre contrôles dans l'état où elles sont livrées, sans un écart. Un second passage de l'outil d'alors, au même réglage, n'y changeait pas une paire. Aucune paire rapprochée n'y finit sous l'alerte du studio. Leur crénage est, à la paire près, celui des rangées de la lecture masquée, et leurs WOFF2 portent le même.

L'outil a ses propres essais, 163 vérifications dans `tests/` :

- `test_styles.py`, 52 : un style mal écrit est refusé en disant pourquoi, le plafond tient dans le fichier écrit, créner comme soi-même revient à `--comme-avant`…
- `test_blanc_mini.py`, 50, pour les étapes 4 et 7 : aucun rapprochement ne finit sous le blanc minimum, une paire n'est desserrée que de ce qu'il faut, aucune ne reste pile dessus, `--comme-avant` et `--comme` reprennent le plus petit blanc du crénage qu'ils imitent, un second passage ne change aucune paire…
- `test_conseil.py`, 15 : le conseil paraît sur une police déjà crénée que l'outil sans réglage crène bien plus timidement, et seulement là.
- `test_chiffres.py`, 3 : aucune paire de chiffres tabulaires n'est crénée, même quand l'un d'eux a le flanc d'un chiffre proportionnel.
- `test_controle.py`, 4 : le cinquième contrôle voit un chiffre tabulaire créné, et laisse passer l'écart que la police portait déjà.
- `test_trop_pres.py`, 5, pour l'étape 4 aussi : une variante de dessin n'est plus collée à sa voisine, rien n'est collé non plus sans les garde-fous du studio, une paire trop rapprochée est desserrée et elle seule, l'essai annonce ce que le fichier portera, le compte rendu le dit.
- `test_rythme.py`, 15 : entre deux capitales droites il n'y a pas de creux, écarter toutes les capitales ne change rien à ce que l'œil voit ni au crénage qu'il juge, le trait de sortie du n ne déplace pas les capitales, des rivets sur les fûts ne passent pas pour les fûts…
- `test_alarme.py`, 15 : une mesure hors des bornes est signalée avec ses bornes, une mesure sur la borne ne l'est pas, le modèle livré connaît ses bornes, le compte rendu ne dit rien d'un dessin connu…
- `test_cogne.py`, 4 : la moyenne de plusieurs forêts rend la moyenne de leurs avis, et l'avis de l'entraînement est celui du modèle rangé.

Le tout se lance avec `python3 -m pytest outils/kern-lab/tests`. 25 de ces vérifications font tourner l'outil sur une police du dépôt, et sont sautées si l'on n'a pris que le dossier des outils ; les autres fabriquent leurs propres petites polices. Les quatre de `test_cogne.py` sont sautées sans LightGBM, qui ne sert qu'à l'entraînement.

Avec le premier œil, on avait aussi lancé l'outil sur onze polices du studio choisies parce qu'elles sortent de la norme. Huit passent les quatre contrôles : une manuscrite, une police de 1 168 glyphes faite de ligatures, une italique à 23° que son fichier déclare droite, une police de 744 glyphes. Trois sont refusées, comme il se doit : une chasse fixe, une variable, une gothique.

Ce passage a trouvé deux fautes, corrigées depuis. Sur la gothique, l'œil mesurait une pente de 27° qui n'existait pas, et l'outil retirait le crénage qui tenait ses lettres écartées : elle est maintenant refusée. Sur la police de ligatures, un garde-fou retouchait 41 paires où entre un signe que l'outil ne juge pas : ces retouches sont défaites, et le compte rendu le dit.

### L'essai en grand

On a passé Kern Lab, sans réglage, sur 104 polices de douze familles du studio, toutes déjà crénées, puis comparé avec leur crénage d'avant, à la loupe et paire par paire. Les quatre contrôles passaient partout. À la loupe, on n'a gardé le crénage de Kern Lab que pour deux familles, 19 polices, où il faisait mieux que le crénage en place. Les dix autres ont gardé le leur ; seuls les deux garde-fous y sont passés. C'était le premier passage. Le choix a été repris depuis, avec les styles et en lecture masquée : voir [Le choix d'un réglage, en lecture masquée](#le-choix-dun-réglage-en-lecture-masquée).

Deux choses avaient fait reculer. L'outil a été repris pour chacune.

- **Les écarts positifs.** Echoppe, une gothique, tient ses minuscules séparées par du crénage positif. Kern Lab l'effaçait, et 5 406 paires de lettres et de chiffres se retrouvaient collées, comme dans la police sans crénage. En tout, 28 522 paires se recollaient dans 53 polices sur 104 (« gj », « AA », « cf » en italique). Rien ne le signalait : la forêt de ce qui se cogne laisse les fusions que les maîtres laissent, et les garde-fous ne regardent que les paires rapprochées. L'étape 7 est née de là. Repassé sur les 104 polices avec le deuxième œil, l'outil laissait plus près 602 894 paires que l'ancien crénage écartait : pas une ne se touchait. Dans Echoppe, 22 917 écarts étaient repris.
- **Les crénages profonds.** Sous un T, un V, un F ou un Г, ces familles descendent à −150, −250 millièmes. Le premier œil s'arrêtait vers −100 avec tous ses réglages, et le trou sous la barre se rouvrait. C'est ce qui a mené à [refaire l'entraînement](#les-crénages-profonds).

On a donc refait l'essai avec le deuxième œil, celui des crénages profonds, sur des copies. Trois d'entre elles d'abord, paire par paire ; les quatre dernières colonnes sont les siennes.

| | Son dessinateur | Premier œil, sans réglage | Premier œil, `--comme-avant` | Sans réglage | `--vigueur 100` | `--profondeur 100` | `--comme-avant` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Nexum Hairline, « Ve » | −280 | −65 | −85 | −105 | −210 | −185 | −215 |
| « Ty » | −220 | −65 | −90 | −70 | −145 | −125 | −150 |
| « To » | −180 | −65 | −80 | −65 | −125 | −110 | −135 |
| Kinovar Stroka, « Гу » | −238 | −70 | −95 | −95 | −215 | −195 | −160 |
| « Гд » | −254 | −80 | −100 | −135 | −275 | −250 | −205 |
| « Го » | −197 | −85 | −105 | −115 | −240 | −210 | −170 |
| Overshoot Calm, « To » | −110 | −100 | −120 | −140 | −255 | −230 | −110 |
| « LT » | −105 | −80 | −105 | −160 | −285 | −255 | −110 |

Puis les 104 : l'écart moyen avec leur crénage d'avant, sur les paires de lettres, en millièmes de cadratin. Cet écart mesure une ressemblance, pas une qualité : il dit à quel point l'outil retombe sur le crénage en place, pas lequel des deux est le meilleur.

| | Toutes les paires | Les paires que le dessinateur avait crénées | Là où il serre de 120 ou plus (53 polices, −136 en moyenne), on pose |
| --- | --- | --- | --- |
| Aucun crénage | 21,0 | 38,8 | 0 |
| Premier œil, sans réglage | 17,9 | 31,0 | −57 |
| Deuxième œil, sans réglage | 17,6 | 30,5 | −75 |
| Premier œil, `--comme-avant` | 15,8 | 24,5 | −81 |
| Deuxième œil, `--comme-avant` | 14,5 | 23,5 | −105 |

Ce qu'on y lit :

- **Sans réglage, l'outil reste le maître médian.** Il ne rend pas les crénages profonds de ces familles : −75 là où elles sont à −136. Et il ne sait pas où leur dessinateur s'arrête : Overshoot Calm, une police large tenue à −110, reçoit −140 sous son T.
- **`--vigueur` et `--profondeur` vont profond, mais partout.** Ils referment le trou sous le V de Nexum et sous le Г de Kinovar, et ils poussent toute la police avec : « To » à −255 dans Overshoot, où la paire la plus serrée descend à −375.
- **`--comme-avant` s'arrête où le dessinateur s'arrêtait.** Overshoot reste à −110. Face au premier œil, sur toutes les paires, il est plus près du crénage d'avant dans neuf familles sur douze, à égalité dans une, plus loin dans deux : Contrepied, d'un cheveu (17,1 puis 17,3), et Echoppe (8,8 puis 11,2). Le dessinateur d'Echoppe crène quatre paires sur cinq, de peu. Là où il rapproche de 25 millièmes en moyenne, le deuxième œil en propose 11, sous son seuil : il ne rapproche plus que 31 % de ces paires, le premier œil en rapprochait 78 %.
- **Sous la barre du T de Nexum, on reste court**, même en imitation : −150 pour −220.

Ce qu'on en retient : sans réglage, Kern Lab sert une police sans crénage, ou mal crénée. Face à un crénage en place, le mieux qu'il fasse en l'imitant est de couvrir un tiers du chemin qui sépare l'absence de crénage de ce crénage (21,0 puis 14,5). Mais cet écart ne dit pas lequel des deux il fallait suivre. Pour ça, il a fallu regarder.

### Le choix d'un réglage, en lecture masquée

Ce choix a été fait avec le deuxième œil : c'est son crénage que portent aujourd'hui les polices recrénées. Ce que l'œil d'aujourd'hui y changerait est dit [plus bas](#lœil-daujourdhui-sur-les-mêmes-polices).

On a regardé sans savoir ce qu'on regardait. C'est une lecture masquée : celui qui lit ne sait pas quelle rangée porte quel crénage. (Plus haut, « à l'aveugle » veut dire autre chose : l'outil sans réglage, qui ne sait rien du dessinateur.)

**Les planches.** La même ligne (« Tokyo, Vevey. Wave AVATAR LTD Type », et son pendant en cyrillique) composée plusieurs fois dans une police : le crénage en place, et des réglages de Kern Lab. Les rangées sont mélangées bloc par bloc et nommées A, B, C… ; la clé reste à part.

**Les lectures.** Chaque planche est lue trois fois, séparément. Chaque lecture classe les rangées de chaque bloc et note ce qui se touche et ce qui laisse un trou. Ce ne sont pas trois typographes : c'est une IA qui lit les images, sans la clé, sans les mesures, sans rien savoir d'autre. Cela vaut comme un regard qui ne sait pas ce qu'il regarde, pas comme un jury.

**Premier tour : quel réglage.** 26 blocs : deux polices par famille, prises aux deux bouts (une seule pour Doublure et Echoppe, qui n'en ont qu'une), en cyrillique aussi pour Kinovar et Shkval. Cinq rangées : le crénage en place, `sobre`, sans réglage, `profond`, et `profond` poussé (`--style profond --profondeur 100`). 78 jugements.

- `profond` passe devant « sans réglage » 74 fois sur 78, et derrière 2 fois (dans le cyrillique de la plus grasse de Shkval). Sur des familles de titrage, le maître médian est trop court.
- `profond` poussé passe devant `profond` 58 fois sur 78. C'est le réglage où les lectures signalent le moins de trous, et celui où elles signalent le plus de lettres qui se frôlent.
- Face au crénage en place, `profond` fait jeu égal : 39 à 39. Ce n'est pas du hasard, c'est un partage par famille. Dans six familles (Fe3C, Toteninsel, Masswerk, Kinovar, Doublure, Echoppe), le crénage en place passe devant 34 fois sur 36. Dans cinq (Last Call, Psalter, Contrepied, Overshoot, Shkval), c'est `profond` qui passe devant 34 fois sur 36. Nexum se coupe en deux : en Hairline les trois lectures mettent le crénage en place premier, en Black elles le mettent quatrième sur cinq.

Last Call et Psalter portaient déjà le crénage de Kern Lab sans réglage, depuis le premier passage : pour elles, ce tour compare l'outil à lui-même.

**Second tour : police par police.** Deux polices par famille ne suffisaient pas. Nexum se coupait quelque part entre ses neuf graisses. Contrepied ne répondait pas d'un bloc : en Passe, la plus légère, les trois lectures mettent le crénage en place dernier ; en Canon, la plus grasse, deux sur trois le mettent premier. Et aucune italique n'avait été lue. On a donc relu 22 blocs, à trois rangées (le crénage en place, `profond`, `profond` poussé) : Nexum du Regular au SuperBold, sur deux lignes (la première, et « HAUTE VOLTIGE, Yoyo. Twist PLATEAU Fête ») ; trois romains et trois italiques de Contrepied ; six italiques de Last Call, Overshoot et Shkval. 66 jugements.

- **Nexum, du Bold au SuperBold** : un réglage de Kern Lab passe devant le crénage en place 18 fois sur 18, et `profond` poussé est premier chaque fois.
- **Nexum, Regular et Medium** : 6 à 6, et le partage suit la ligne. Sur « Tokyo, Vevey… Type », les trois lectures mettent le crénage en place premier : il rentre mieux les minuscules sous le T et le V. Sur « HAUTE VOLTIGE… », elles le mettent dernier : ses capitales sont moins égales.
- **Contrepied, romains** (Crochet, Dribble, Frappe) : `profond` poussé premier 9 fois sur 9. Dans le crénage en place, les lectures voient la virgule collée sous le o et des empattements qui se frôlent.
- **Italiques de Last Call, Overshoot et Shkval** : Kern Lab devant 18 fois sur 18. `profond` poussé est le plus souvent premier, mais dans l'italique la plus grasse d'Overshoot et dans celle de Shkval, les trois lectures voient « Ve » près de se toucher.
- **Contrepied, italiques** : 5 à 4 pour le crénage en place. En Canon il est premier trois fois sur trois, en Dribble deux fois sur trois, en Passe dernier trois fois sur trois. Les lectures ne distinguent pas `profond` de `profond` poussé : elles les classent à égalité partout.

**La règle**, arrêtée avant de lire le second tour. On recrène une police si un réglage de Kern Lab passe devant le crénage en place pour deux lectures sur trois au moins, dans chaque bloc qui la montre, et si personne n'y voit de contact. À égalité, le crénage en place reste. Entre `profond` et `profond` poussé, on prend le mieux classé, sauf si une mesure ou un contact l'écarte. Une graisse qu'on n'a pas lue suit ses deux voisines lues quand elles sont d'accord ; sinon elle garde son crénage.

**Ce que les mesures ont ajouté.**

- **Trop près.** Parmi les paires qu'un crénage rapproche, on compte celles qui finissent sous la cible du studio (le double de son alerte). Chez les 114 polices de maîtres qui prennent 48 % du creux ou plus, la médiane est à 1,5 %, et neuf sur dix restent sous 7,1 %. Avec `profond` poussé, Psalter est à 14 %, Shkval à 12 %, Overshoot à 8 % ; avec `profond`, à 3,7 %, 6,6 % et 4,6 % (au plus 8,7 %, 9,8 % et 8,5 % dans une police). Ces trois familles reçoivent donc `profond`. Last Call (0,4 %), Contrepied et Nexum (0 %) supportent `profond` poussé. Le crénage en place de Contrepied, d'Overshoot et de Shkval était à 11 %, 11 % et 9 % : les lectures y voyaient des lettres se frôler.
- **Là où l'œil ne voit pas.** Dans les italiques de Contrepied, chaque minuscule porte un long empattement de sortie, d'un seul côté. Le repère du deuxième œil, le blanc entre les fûts de deux n, y vaut 215 à 376 millièmes : 1,4 à 1,8 fois l'écart entre les fûts de deux H. Dans les polices recrénées, ce rapport va de 0,86 à 1,15, sauf dans Nexum (0,5). Compté depuis ce repère, le creux de « TA » devient négatif (−15 millièmes en Dribble italique), alors qu'au plus près les deux lettres sont à 144 millièmes l'une de l'autre, et deux n à 87. L'outil n'y pose donc presque rien : « AT », « TA » et « LT » à 0, là où le crénage en place est à −75 et −80. En Passe italique, les lectures préfèrent ce crénage très court (« TA » à 0, « LT » à −25 pour −85) à un crénage en place où « TD » se touche ou presque ; ce n'est pas pour autant un crénage réussi. Les neuf italiques gardent le leur, Passe comprise, malgré la règle. C'est ce défaut de lecture qu'on a corrigé depuis : voir [Le rythme, casse par casse](#le-rythme-casse-par-casse).

**Ce qui a été fait.** 65 polices recrénées, 39 laissées.

| Famille | Polices recrénées | Réglage |
| --- | --- | --- |
| Last Call | les 14 | `--style profond --profondeur 100` |
| Psalter | les 5 | `--style profond` |
| Overshoot | les 18 | `--style profond` |
| Shkval | les 18 | `--style profond` |
| Nexum | Bold, ExtraBold, SuperBold, Black | `--style profond --profondeur 100` |
| Contrepied | Passe, Feinte, Crochet, Dribble, Tir, Frappe, en romain | `--style profond --profondeur 100` |

Gardent leur crénage : Fe3C, Toteninsel, Masswerk, Kinovar, Doublure et Echoppe (22 polices) ; Nexum du Hairline au Medium (5) ; dans Contrepied, Volée, Boulet et Canon en romain, et les neuf italiques (12). Dans Contrepied, Feinte et Tir n'ont pas été lues : leurs deux voisines s'accordent, elles les suivent. Volée et Boulet sont entre Frappe et Canon, qui ne s'accordent pas : elles gardent leur crénage. Les contrôles de ces 65 polices sont [plus haut](#les-contrôles).

**Ce que ça laisse voir de l'outil.**

- Il reste plus court que le crénage en place sous le T et le V de Nexum devant une minuscule : en Bold, « Ve » à −200 pour −260, « Ty » à −130 pour −180. C'est ce qui fait gagner le crénage en place sur la première ligne, en Regular et en Medium.
- En revanche il égalise les capitales, que ce crénage laissait flotter : en Nexum Black, « TA » passe de −20 à −155, « LT » de 0 à −135, « HA » de 0 à −120.
- Dans Nexum, les fûts des capitales sont loin du bord, derrière des pointes. Le deuxième œil y voyait du blanc à reprendre entre presque toutes les capitales, fûts compris. Prenons les 48 paires où un fût fait face à un fût : H, I, M ou N, puis B, D, E, F, H, I, K, L, M, N, P ou R. Du Bold au Black, il en rapproche 77 à 94 %, de 28 à 33 millièmes en moyenne (« HH » −15 en Bold, −30 en Black). Les lectures l'ont préféré. Chez les maîtres, c'est rare : sur les 580 polices latines où le dessinateur a créné des capitales entre elles, 91 % ne rapprochent aucune de ces paires ; deux seulement en rapprochent plus de la moitié de 12 millièmes ou plus (Gloock, et l'italique de Sorts Mill Goudy), aucune les trois quarts. Ce que l'outil a fait là tient de l'approche plus que du crénage. L'œil d'aujourd'hui ne le fait presque plus : voir [L'œil d'aujourd'hui sur les mêmes polices](#lœil-daujourdhui-sur-les-mêmes-polices).

### L'œil d'aujourd'hui sur les mêmes polices

Les polices du studio n'ont pas été recrénées avec l'œil d'aujourd'hui. Les 65 portent le crénage du deuxième œil, les 39 autres le leur. On a passé l'œil d'aujourd'hui sur des copies des 104, aux trois réglages de la lecture masquée (sans réglage, `profond`, `profond` poussé), pour mesurer ce qu'il y changerait. Les contrôles de ces copies sont [plus haut](#les-contrôles). Aucune lecture masquée n'a été refaite : ce qui suit dit ce qui bouge, pas lequel des deux crénages est le meilleur.

**Dans les 65 recrénées**, au réglage où chacune est livrée :

| Famille | Paires dont la valeur change | Écart moyen entre deux lettres | Ce qui bouge |
| --- | --- | --- | --- |
| Psalter (5) | 4 % | 0,3 à 0,4 | presque rien : « LT » de −35 à −55 en Lauds, des pas de 5 ou 10 ailleurs |
| Contrepied, romains (6) | 11 à 13 % | 1,1 à 1,9 | les capitales se serrent : en Frappe, « AT » de −35 à −55, « PA » de −85 à −125 |
| Shkval (18) | 13 à 17 % | 1,7 à 2,2 | les mêmes mouvements que dans Overshoot |
| Last Call (14) | 16 à 22 % | 1,4 à 2,7 | des pas de 5 ou 10 ; « L’ » se desserre (−115 puis −90 en Argon) |
| Overshoot (18) | 17 à 19 % | 1,6 à 2,3 | un peu moins profond : en Calm, « LT » de −195 à −165, « F. » de −140 à −120 |
| Nexum, du Bold au Black (4) | 48 à 51 % | 15,2 à 17,9 | une paire sur deux, dans toutes les casses : voir plus bas |

L'écart est en millièmes de cadratin. Dans cinq familles, l'œil d'aujourd'hui rend à peu près le crénage livré : deux millièmes d'écart en moyenne, quelques paires qui bougent de 20 à 40. Dans Nexum, non. Douze de ces 65 polices déclenchent l'alarme : les six romains de Contrepied, les quatre Nexum et deux Psalter (voir [Quand un dessin sort de ce que l'œil a appris](#quand-un-dessin-sort-de-ce-que-lœil-a-appris)).

**Nexum, du Bold au Black.** C'est là que le deuxième œil, poussé, en faisait le plus. Le crénage livré crène plus de deux paires de lettres sur trois, quelle que soit la casse, jusqu'aux plus ordinaires : « HH » de −15 à −30, « nn » à −15 ou −20, « Hn » autour de −60. Il reprend l'approche autant que le crénage. L'œil d'aujourd'hui en crène une sur trois ou moins, laisse « HH », « nn » et « Hn » à 0, et pose moitié moins de paires en tout (20 000 pour 43 000). Des 48 paires où un fût fait face à un fût, il en rapproche 9 ou 10, contre 37 à 45 pour le crénage livré et 1 à 4 pour le crénage d'origine. La moitié ou plus sont devant un D ou un L, dont le fût est en retrait derrière une pointe : « HD » et « HL » vont de −30 en Bold à −80 en Black. Les autres restent entre −10 et −30.

| Paire, du Bold au Black | Le crénage d'origine | Le crénage livré (deuxième œil) | L'œil d'aujourd'hui |
| --- | --- | --- | --- |
| « HH » | 0 | −15 à −30 | 0 |
| « HA » | 0 | −105 à −120 | −30 à −75 |
| « TA » | −20 à −60 | −150 à −155 | −95 à −105 |
| « VA » | −190 à −220 | −235 à −240 | −225 à −240 |
| « To » | −90 à −130 | −120 à −125 | −75 à −80 |
| « Ty » | −140 à −180 | −110 à −130 | −65 à −70 |
| « Ve » | −240 à −260 | −200 à −205 | −160 à −170 |

Entre deux capitales, l'œil d'aujourd'hui revient vers le crénage d'origine. Devant une minuscule, il s'en éloigne : « Ty » et « Ve » sont plus courts que dans le crénage livré, lui-même plus court que l'origine. Les quatre graisses déclenchent l'alarme.

**Dans les 39 laissées**, avec `profond` poussé, à côté du crénage qu'elles portent :

- **Les neuf italiques de Contrepied.** Le deuxième œil n'y posait presque rien. Celui d'aujourd'hui les crène : « AT » entre −45 et −70, là où le crénage en place est entre −65 et −75 et où le deuxième œil restait entre 0 et −30. Il serre aussi là où le crénage en place laisse ouvert : « To » entre −45 et −90 (en place : de +20 à −25), « Ve » entre −75 et −100 (en place : de +15 à −15). Mais les neuf déclenchent l'alarme, pour leur contraste inversé et pour des capitales plus serrées que chez aucun maître. Elles gardent leur crénage.
- **Nexum, du Hairline au Medium.** Les fûts ne sont plus rapprochés : 2 à 10 % des paires, contre 92 à 96 % pour le deuxième œil (leur dessinateur : 15 à 44 %). Sous le T, l'œil reste loin du dessinateur, et plus loin que le deuxième : « To » entre −75 et −85 pour −150 à −180, « Ty » entre −80 et −105 pour −190 à −220. Quatre des cinq déclenchent l'alarme.
- **Echoppe.** Son dessinateur rapproche lui-même 58 % des paires de fûts. Le deuxième œil le suivait sans le savoir (62 %) ; celui d'aujourd'hui n'y touche plus (4 %), et s'éloigne de son crénage : l'écart moyen passe de 10,3 à 13,7 millièmes. Aucune alarme ne le dit.
- **Toteninsel.** En Black, l'œil d'aujourd'hui rapproche 98 % des paires de fûts (35 % dans le crénage en place) et tombe plus loin de ce crénage que l'absence de crénage : 26,1 millièmes d'écart, pour 20,1 sans rien créner et 18,2 avec le deuxième œil. Ici l'alarme sonne, dans les cinq graisses.
- **Ailleurs, peu de chose.** Masswerk, où l'alarme sonne aussi, est un peu plus loin de son crénage (de 8,5 à 9,6 millièmes d'écart, puis de 9,5 à 10,1). Kinovar, Doublure et les trois romains de Contrepied sont un peu plus près, Fe3C à peu près à la même distance.

Rien n'a été recréné d'après ces mesures. Pour les quatre Nexum du Bold au Black, la question est ouverte : leur crénage porte ce que l'œil d'aujourd'hui ne ferait plus, et c'est pourtant lui que les lectures avaient préféré. Elle se tranche à la loupe.

### Un retour d'essai sur Pontissalia

Pontissalia est une famille du studio : des capitales seules, quatre graisses (45, 55, 68, 74), crénées par leur dessinateur. Passée dans Kern Lab avec `--comme-avant`, elle a fait remonter cinq points. Chacun a été repris sur des copies. Rien n'a été appris de son crénage : ce qui pouvait se mesurer l'a été chez les maîtres seulement. Aucun fichier de Pontissalia n'a été modifié pour ce travail.

**1. Des chiffres tabulaires crénés.** C'était une faute. La mise au propre remettait à zéro le crénage entre chiffres tabulaires, puis donnait le même crénage aux signes de même flanc : un chiffre tabulaire qui a le flanc d'un chiffre proportionnel reprenait la moyenne du groupe. Dans Pontissalia, « 61 » et « 81 » en chiffres tabulaires ressortaient à −25 dans deux graisses, à −20 dans une troisième. La remise à zéro passe maintenant en dernier, et l'étape qui écarte ce qui se cogne ne touche plus ces paires. Sur les copies, l'outil d'avant laissait 8, 3, 2 et 0 paires crénées entre chiffres tabulaires ; il n'en reste aucune. `controle.py` ne voyait pas cette faute : il a un cinquième contrôle. Aucune police livrée ne la portait : sur les 104 polices de [l'essai en grand](#lessai-en-grand), 22 ont des chiffres tabulaires, et aucune de ces 22 n'a été recrénée par Kern Lab ; et Pontissalia 1.001, crénée avec l'outil d'avant puis corrigée avant d'être mise en ligne, n'a aucune paire crénée entre chiffres tabulaires.

**2. Le blanc minimum.** `--comme-avant` reprenait trois habitudes, un plafond et un compte de paires. Rien ne disait jusqu'où le dessinateur laissait deux encres s'approcher. À la mesure de l'outil (l'encre en deux dimensions, entre les signes qu'il juge), l'ancien crénage de Pontissalia ne laisse jamais moins de 25, 26, 20 et 26 millièmes entre deux encres qu'il rapproche ; l'outil descendait à 16, 14, 11 et 12. Le blanc minimum est maintenant une règle de l'outil, son étape 4. Il a trois sources :

- sans réglage, un cinquième du blanc entre deux n, de 10 à 20 millièmes (voir le point 3) ;
- avec `--comme-avant`, le plus petit blanc que laissait l'ancien crénage, quand il est plus grand. Chez les maîtres, sur 130 polices jamais vues, cela change 21 paires dans 9 polices : 20 se rapprochent de ce que leur dessinateur avait posé ;
- avec `--comme`, le plus petit blanc de la police de référence : tel quel, ou rapporté au blanc entre deux n quand cela donne moins (une graisse plus forte a moins de blanc partout). Sur les 123 polices jamais vues qui ont une sœur, le blanc de la sœur pris tel quel change 62 paires, dont 47 se rapprochent du dessinateur ; rapporté au blanc entre deux n, 30 paires, dont 27 ; le plus petit des deux, la règle retenue, 25 paires, dont 24.

`--blanc-mini` passe avant ces trois sources. Sur les copies de Pontissalia, avec `--comme-avant`, le blanc tenu vaut 25, 26, 20 et 26 millièmes, et aucune paire rapprochée ne finit en dessous.

**3. L'alerte en gras.** La mesure d'alerte du studio descend à 6 millièmes dans les graisses fortes : deux encres presque collées y passaient sans que rien ne les desserre. On a regardé chez les maîtres, graisse par graisse. Dans leurs 55 polices les plus grasses (moins de 50 millièmes entre deux n), tenir 10 millièmes plutôt que 6 change 67 paires quand l'œil juge à l'aveugle : 50 se rapprochent de ce que le dessinateur avait posé, 13 s'en éloignent ; le compte est bon dans 15 polices, mauvais dans 4. Avec les habitudes du dessinateur : 142 paires, 106 contre 35, 20 polices contre 3. De ces 55 polices, l'œil qui jugeait n'en avait jamais vu 14 : 13 paires sur 15 s'y rapprochent, puis 25 sur 29. Les 41 autres sont jugées par l'œil livré, qui les a vues à l'entraînement et colle davantage à leur dessinateur : cela joue contre un blanc plus grand, pas pour lui.

À 8 millièmes, on ne prend qu'une partie du gain (13 paires à l'aveugle, 12 contre 1). De 10 à 12, on touche 88 polices et l'on perd : à l'aveugle, 83 paires changent, 48 s'éloignent du dessinateur et 35 s'en rapprochent ; avec ses habitudes, 124 paires, 84 contre 40. Le blanc minimum de l'outil va donc de 10 à 20 millièmes. `stay_away.py` n'a pas changé : c'est la règle du studio, son alerte descend toujours à 6, et derrière l'outil il ne trouve plus rien à retoucher. Pour savoir où en est une police, le compte rendu nomme la paire rapprochée la plus proche (« au plus près »).

**4. L'effet de marche.** Deux règles rendaient d'un coup plus qu'il ne fallait.

- Sous l'alerte, l'outil desserrait jusqu'au double de l'alerte, comme `stay_away.py`. Une paire tombée juste dessous ressortait jusqu'à 20 millièmes plus large que sa voisine restée juste au-dessus.
- Quand le nouveau crénage rapprochait trop deux signes que l'ancien écartait, l'ancienne valeur revenait en entier (étape 7). C'est la cause de « LA » : jugé à −15 dans deux graisses, il ressortait à +20 dans l'une et à −15 dans l'autre, pour trois dixièmes de millième de blanc.

Les deux s'arrêtent maintenant au blanc à tenir, cran par cran. Chez les maîtres (130 polices jamais vues), passer du double à juste ce qu'il faut change 93 paires dans 31 polices à l'aveugle : 50 se rapprochent du dessinateur, 43 s'en éloignent ; avec ses habitudes, 154 paires dans 35 polices, 84 contre 69. Avec le blanc minimum à 10 en plus, de l'outil d'avant à celui d'aujourd'hui : 97 paires, 61 contre 36 ; puis 157 paires, 99 contre 57. L'erreur d'ensemble ne bouge pas (4,64 à l'aveugle, 4,01 avec les habitudes) : ce sont peu de paires. La seconde règle ne se mesure pas chez les maîtres : leur crénage est la réponse, on ne peut pas le donner à l'outil.

Sur les copies de Pontissalia, « LA » est à 0 dans les quatre graisses (son dessinateur : +20, +17, +14, +10 ; l'outil d'avant : +20, +17, −15, −15). Et pour deux départs presque pareils, l'ancien crénage et le même à 3 % près, les paires qui ressortent à plus de 17 millièmes l'une de l'autre passent de 117 à 44 dans la graisse 45, de 584 à 434 dans la 74.

Ce qui reste instable avec `--comme-avant` :

- **Le compte de paires.** L'outil ne crène pas plus de paires que l'ancien crénage, sorte de paires par sorte de paires. S'il y en a trop, les plus petites valeurs retournent à zéro, et toutes les paires d'une même valeur ont le même sort. Un départ à peine différent peut donc faire basculer tout un niveau : toutes les paires à −35 d'une sorte. On a essayé de départager sur le jugement d'avant l'arrondi. Chez les maîtres, c'est moins bien : l'erreur monte de 4,009 à 4,027, 79 polices y perdent, 12 y gagnent. La règle est restée.
- **La forêt de ce qui se cogne** répond par oui ou par non, d'après les habitudes qu'on lui donne. Dans la graisse 74, trois de ses décisions changent pour 3 % d'écart au départ, sur des paires où entre un caron : jusqu'à 115 millièmes.

La vérification sur les 104 polices du studio a trouvé deux défauts dans ces corrections mêmes, réparés depuis :

- **Une égalité pile.** Une paire tenue à exactement 20 millièmes se mesurait à 19,999999999999996. L'outil la laissait passer ; `stay_away.py`, qui compare sans tolérance, la renvoyait au double. La marche revenait par là, sur une paire d'Overshoot Light Air. Aucune paire ne reste plus pile sur le blanc minimum.
- **Un second passage qui changeait des paires**, dans cinq polices (trois Toteninsel, deux Masswerk). L'étape 7 avait son propre seuil, pris sur le blanc entre deux fûts et non entre deux n. Une paire jugée entre les deux seuils était desserrée jusqu'à zéro ou moins, et plus rien ne disait, au passage suivant, que son dessinateur l'avait écartée. Il n'y a plus qu'un seuil.

**5. Le conseil.** Sans réglage, l'outil crène comme le maître médian : sur un titrage déjà créné, c'est peu. Le compte rendu le dit maintenant, quand l'outil sans réglage garde moins de 40 % du rapprochement que portait la police, et il nomme quoi essayer. Le seuil vient des maîtres. Parmi les 130 polices jamais vues, 27 sont dans ce cas, de 7 familles. Pour elles, l'erreur sans réglage est de 7,18. Avec les habitudes de leur dessinateur (`--comme-avant`) : 5,91, et c'est mieux pour 89 % d'entre elles. Avec `--style genereux` : 6,08 (93 %). Avec `--style profond` : 6,60 (96 %). Pour les 103 autres, `--comme-avant` aide encore (3,98 puis 3,51), mais un style qui creuse éloigne du dessinateur : 5,40 avec `genereux`, 4,57 avec `profond`, mieux pour 9 % et 14 % d'entre elles seulement. Le conseil ne paraît donc que sous 40 %, et seulement si l'on n'a donné aucun réglage. Sur les copies de Pontissalia, l'outil sans réglage garde 20 à 23 % du rapprochement : le conseil paraît dans les quatre graisses.

### Ce qu'on ne peut pas dire

- **« Le meilleur du marché »** ne se prouve pas ici. Kern On et iKern, les deux références, ne se lancent pas sur cette machine : on n'a pas pu les mesurer. Ce qui est mesuré, c'est l'accord avec les dessinateurs de 183 familles, sur des familles jamais vues, face à ce qu'on a pu faire tourner à côté.
- L'accord avec un maître n'est pas la vérité. Deux maîtres ne crènent pas pareil, et un maître laisse parfois une collision qu'il n'a pas regardée.
- À l'aveugle, l'outil a l'ampleur du maître médian. Sous un T, il prend 37 % du creux, là où un titrage en prend la moitié ou plus : sans réglage, il ne rend pas les crénages profonds d'un titrage. `--vigueur`, `--profondeur` et `--comme-avant` y mènent (voir [L'essai en grand](#lessai-en-grand)), mais les deux premiers poussent toute la police sans savoir où son dessinateur se serait arrêté. Une police qui porte déjà un bon crénage : mieux vaut le lui laisser, et on ne sait qu'il est bon qu'en regardant (voir [Le choix d'un réglage, en lecture masquée](#le-choix-dun-réglage-en-lecture-masquée)).
- La lecture masquée est faite par une IA, pas par des typographes. Trois lectures qui tombent d'accord ne sont pas trois avis : c'est le même regard, trois fois. Elle dit où regarder ; le dernier mot reste à celui qui dessine la police.
- L'œil lit l'approche sur deux repères : le n pour les minuscules, les capitales droites pour les capitales. Là où ces repères ne sont pas de simples fûts, il se trompe. Dans Toteninsel, dont les lettres sont pliées dans un ruban, il rapproche presque toutes les paires de fûts du Black : l'alarme le signale. Dans Echoppe, une gothique brisée, il s'éloigne du crénage de son dessinateur, et aucune alarme ne le dit. L'alarme ne regarde que neuf mesures, une par une.
- Lire les capitales sur elles-mêmes a un prix. Dans un dessin aux capitales lâches, l'œil serre moins sous un T qu'avant : dans Nexum Hairline, à pleine vigueur, « Ty » s'arrête à −110 au lieu de −145, pour −220 chez son dessinateur.
- La forêt de ce qui se cogne tranche mal les cas limites. Sur des familles jamais vues, elle écarte encore « fl » dans DM Serif Display et dans le gras de Newsreader, là où leur dessinateur le laisse fondu.
- Les polices du studio portent le crénage du deuxième œil, ou le leur. Ce que l'œil d'aujourd'hui y changerait est mesuré, pas regardé (voir [L'œil d'aujourd'hui sur les mêmes polices](#lœil-daujourdhui-sur-les-mêmes-polices)).
- L'œil a appris le **latin et le cyrillique**. Il juge un autre alphabet d'après ses formes, sans l'avoir jamais vu : à regarder de près.
- Il a appris sur des polices de texte et de titrage. Une manuscrite, une police à pochoir, un dessin modulaire passent dans l'outil sans rien casser (voir les contrôles), mais son jugement n'y a pas été mesuré.
- Aucun style n'est le bon pour une police donnée. L'outil ne le devine pas, et les mesures ne le disent pas : elles comptent la distance à un dessinateur, pas la qualité d'un crénage.
- Le blanc minimum est une mesure, pas un jugement. Il dit que deux encres rapprochées ne sont pas collées, pas que la paire est bien crénée. Chez les maîtres, il ne change qu'une poignée de paires par police, et l'erreur d'ensemble n'en bouge pas.
- Entre deux encres qui se touchent déjà sans aucun crénage, le blanc vaut zéro, qu'on les rapproche ou non. L'outil ne voit donc pas qu'un rapprochement les fait se recouvrir davantage, et il le laisse : « Ą_ » dans Overshoot Strong Breeze, où l'ogonek touche le souligné. Le compte rendu compte ces paires à part (« déjà sous ce blanc sans crénage ») : c'est là qu'il faut regarder.
- Avec `--comme-avant`, deux départs presque pareils peuvent encore donner deux crénages qui diffèrent sur tout un niveau de valeurs : le compte de paires tranche par niveaux entiers (voir [Un retour d'essai sur Pontissalia](#un-retour-dessai-sur-pontissalia)).
- Le conseil du compte rendu compare deux quantités de rapprochement. Il dit que l'outil sans réglage est plus timide que le crénage en place, pas que ce crénage est le meilleur des deux.
- Il ne remplace pas la loupe. On regarde le résultat avant de livrer.

## Refaire l'entraînement

Tout est dans `entrainement/`. Il faut en plus `lightgbm`, `wordfreq`, `brotli`, `npm` et, pour le banc, FontForge. Compter 3 Go de disque et quelques heures sur quatre cœurs.

```
bash    entrainement/telecharge.sh TRAVAIL          # les 207 familles, depuis Fontsource
python3 entrainement/maitres.py TRAVAIL             # ce que l'œil voit, et le crénage de chaque dessinateur
python3 entrainement/frequences.py TRAVAIL          # les paires du texte courant (8 langues)
python3 entrainement/entraine.py exemples TRAVAIL   # le jeu d'exemples
python3 entrainement/entraine.py final TRAVAIL      # l'œil définitif → modele.npz
python3 entrainement/entraine.py styles TRAVAIL     # les cinq styles → styles/
python3 entrainement/entraine.py epreuve TRAVAIL    # les cinq passes
python3 entrainement/entraine.py rapport TRAVAIL    # le bilan des cinq passes, recompté sans rien réentraîner
python3 entrainement/cogne.py TRAVAIL               # la forêt de ce qui se cogne (six forêts), ajoutée à modele.npz
python3 entrainement/banc.py fontforge TRAVAIL      # le crénage automatique de FontForge
python3 entrainement/banc.py juge TRAVAIL           # le tableau du banc
python3 entrainement/banc.py outil TRAVAIL          # l'outil entier sur des polices jamais vues
python3 entrainement/banc.py rythme TRAVAIL         # les capitales déplacées : le même crénage, quelle que soit l'approche
```

## Les fichiers

```
kern_lab.py            L'outil
oeil.py                Ce que l'œil voit d'un signe et d'une paire
encre.py               Le vrai blanc entre deux signes, en deux dimensions
modele.py              Le jugement : les forêts, relues avec numpy seul
modele.npz             Le modèle entraîné
styles.py              Les styles : trois habitudes qui portent un nom
styles/                Les cinq styles tirés des maîtres
nouveau_style.py       Fabrique un style d'après des polices déjà crénées
controle.py            Les cinq contrôles d'une police crénée
tests/test_styles.py   Les essais des styles (pytest)
tests/test_trop_pres.py  Les essais de ce que le crénage ne doit pas coller, variantes de dessin comprises
tests/test_blanc_mini.py  Les essais du blanc minimum (étapes 4 et 7)
tests/test_chiffres.py   Les essais des chiffres tabulaires
tests/test_conseil.py  Les essais du conseil du compte rendu
tests/test_controle.py  Les essais du cinquième contrôle
tests/test_rythme.py   Les essais du rythme : chaque casse lue sur elle-même
tests/test_alarme.py   Les essais de l'alarme : ce qui sort de ce que l'œil a appris
tests/test_cogne.py    Les essais de la forêt de ce qui se cogne (il y faut LightGBM)
tests/polices_d_essai.py  Les petites polices fabriquées pour ces essais
requirements.txt       Les modules à installer
LICENCE.txt            Gratuit, crédit demandé
images/                Les images de cette page
entrainement/
  familles.txt         Les 207 familles
  telecharge.sh        Les télécharge
  maitres.py           Lit chaque police et son crénage
  frequences.py        Compte les paires du texte courant
  entraine.py          Le jeu d'exemples, l'épreuve, l'œil définitif, les styles
  cogne.py             La forêt de ce qui se cogne
  banc.py              Le banc d'essai
  fontforge_crenage.py Le crénage automatique de FontForge, pour le banc
```

Les deux garde-fous, `something_in_the_way.py` et `stay_away.py`, sont dans le dossier `outils/`, juste au-dessus. Les autres outils du studio sont présentés dans [`outils/README.md`](../README.md).

## D'où viennent les idées

- **HT Letterspacer** (Huerta Tipográfica) : mesurer le blanc le long de lignes horizontales, et ne pas compter tout entier un creux très profond.
- **BubbleKern** (Toshi Omagari) : entourer chaque lettre d'une bulle, et créner en faisant se toucher les bulles.
- **Kern On** (Tim Ahrens) : le dessinateur règle quelques paires, la machine étend au reste. D'où les réglages.
- **iKern** (Igino Marini) : la référence du crénage calculé, qu'on n'a pas pu mesurer ici.
- Les dessinateurs des 183 familles, dont le travail a servi de leçon.

Le code est écrit pour ce dépôt. Aucun de ces outils n'a été copié.

## Licence

Kern Lab est gratuit, pour tout usage, y compris commercial. Une seule condition : le créditer dans le projet qui s'en sert, par exemple ainsi :

> Crénage : Kern Lab, Jonathan Kern, LaFleurStudio — https://github.com/Jonlekern/Fonts

Le texte complet est dans [LICENCE.txt](LICENCE.txt). Une police crénée avec Kern Lab reste à son auteur. Les polices de LaFleurStudio rangées dans ce dépôt gardent chacune leur propre licence. Les familles qui ont servi à l'entraînement sont sous licences libres ; elles ne sont pas redistribuées ici, `telecharge.sh` les reprend à la source.

## In English

**Kern-Lab Pure Version.** Python, for experienced users and AI agents. It runs from the command line, offline once installed, with no AI service behind it: the trained model ships with the code.

Kern Lab kerns a font on its own. It looks at the drawing of each glyph, asks a model what a good type designer would have put between two glyphs, and writes that kerning into the font file (OTF or TTF, class-based `kern` feature).

The model learned from the kerning of 183 open-source families as set by their designers: 708 fonts, 2.9 million pairs. It never reads glyph names, only shapes. On families it has never seen it comes closer to the designer than anything we could run next to it (FontForge's auto-kerning, a per-letter consensus), without matching a designer. All figures, and what failed, are above, in French.

```
pip install -r outils/kern-lab/requirements.txt
python3 outils/kern-lab/kern_lab.py --vers out/ my-font.otf
```

`--vers out/` writes a kerned copy to `out/`; without it the font is changed in place. `--essai` is a dry run. Three knobs, 0 to 100, default 50 (the median designer): `--minutie` sets how many pairs get kerned, `--vigueur` how strongly, `--profondeur` how much of the gap is taken under a T or against a V (it follows `--vigueur` when not given). `--comme-avant` copies the habits of the kerning the font already has, and never kerns tighter than it did, nor more pairs, nor leaves less white between two inks. `--blanc-mini 25` sets that minimum white yourself, in thousandths of an em. `--sans-garde-fous` skips the two LaFleurStudio house rules.

Five named styles set the three knobs at once: `--style sobre`, `minutieux`, `franc`, `genereux` or `profond` (`--styles` lists them). Each is the median of a group of the designers the model learned from, and of nothing else; the model renders them more cautiously than the designers themselves, and it cannot tell which style suits a font. `--plafond 110` never kerns tighter than −110. `--comme Regular.otf` kerns the other weights of a family like a reference font. `nouveau_style.py` builds a style of your own from fonts whose kerning you like.

Kern Lab replaces the font's kerning. The one thing it keeps is positive kerning that held two glyphs apart: where the new value would bring their ink too close, the pair is loosened just enough, never beyond the old value (`--table-rase` turns this off). No pair it tightens is left with less than a minimum white between the two inks: one fifth of the gap between two n, from 10 to 20 thousandths of an em, or the smallest white left by the kerning being imitated (`--comme-avant`, `--comme`) when that is larger. A pair that would fall below is loosened step by step, just enough to hold it, for every glyph the tool judges, alternates without a code point included. Tabular figures are never kerned against each other. The report names the minimum white, the closest pair left, and, on an already kerned font whose tightening the default setting keeps less than 40 % of, which settings to try instead. Use it on a font with no kerning, or with kerning that needs redoing. With no setting it kerns like the median designer and does not reproduce very deep display kerning. The knobs get there (−185/1000 em where the designer of one of our display faces had −280, against −80 for the first version of the model), but they push the whole font. On 104 fonts of the studio that were already kerned, we re-kerned 65 with `--style profond` (some with `--profondeur 100` on top) and left 39 as they were. The choice was made font by font from masked specimen sheets, each read three times by an AI that did not know which row carried which kerning; this is a pointer for the designer's eye, not a jury.

The model reads the rhythm of each case on its own: lowercase, figures and punctuation from the space between two n, capitals from the space their own straight stems leave on each side. The version before this one counted everything from the n, and went wrong wherever capitals are looser or tighter than lowercase. On designers' fonts whose capitals we moved apart on purpose, its error went from 4.76 to 14.64; it is now 4.74 either way. The price: where capitals are loose, it kerns less deeply under a T than before.

The tool also takes nine measurements of the font and says so in its report when one falls outside everything the model saw in training (`hors de ce que l'œil a appris`). It still kerns; the warning tells you where to look. On designers' fonts flagged twice, the model removes none of the error of having no kerning at all.

The 65 re-kerned studio fonts still carry the previous version's kerning. What the current one would change was measured on copies, not looked at: little in five families, half the pairs in four bold weights of one. Known limits: a blackletter whose designer tightens its stems gets further from his kerning without any warning, and the forest that spreads colliding pairs still splits a few "fl" on serif families it has never seen.

Free for any use, including commercial. One condition: credit it in your project ("Kerning: Kern Lab, Jonathan Kern, LaFleurStudio"). See [LICENCE.txt](LICENCE.txt).
