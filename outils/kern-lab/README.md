# Kern Lab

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
  habitudes imitées : minutie 50, vigueur 50 : 19 % des paires, ampleur 0.052, 33 % du creux
  paires crénées : 46863 avant, 12665 après (17.0 % des paires jugées)
  avant → après : AV -95 → -80  To -95 → -95  Ty -95 → -70  LT -110 → -100  r. -105 → -80  f) 15 → 0  ’a -50 → -30  L’ -15 → -75  F, -105 → -75  Va -65 → -65  Te -95 → -95  P. -105 → -95  y, -100 → -55  Yo -95 → -90  «A -40 → 0
  la paire la plus serrée : -110
  garde-fous, apostrophes : 86 paires desserrées
  garde-fous, collisions : 59 paires desserrées
  paires écartées parce qu'elles se cognaient : 135, dont 135 à cause d'un accent
  écarts de l'ancien crénage gardés : 32 paires (sans eux, leurs encres se rapprochaient trop)
  fichier : 129 ko
```

Les valeurs sont en millièmes de cadratin : en corps 100, un millième vaut un dixième de point.

L'outil est fait pour une police qui n'a pas de crénage, ou dont le crénage est à refaire. Sur une police déjà crénée, rien ne dit d'avance lequel des deux crénages est le meilleur : il faut regarder. Sur 104 polices du studio, on en a recréné 65 et laissé 39 : voir [L'essai en grand](#lessai-en-grand) et [Le choix d'un réglage, en lecture masquée](#le-choix-dun-réglage-en-lecture-masquée).

Compter moins d'une minute pour une police de 270 signes, et quelques minutes pour une police de mille signes : le travail grandit comme le carré du nombre de signes.

| Réglage | Ce qu'il fait |
| --- | --- |
| `--style NOM` | Les trois habitudes d'un coup : `sobre`, `minutieux`, `franc`, `genereux`, `profond`, ou le fichier d'un style à soi. Voir [Les styles](#les-styles). |
| `--styles` | Montre les styles connus et s'arrête là. |
| `--minutie 50` | La part des paires crénées. 50 : réglé comme le maître médian, qui crène 19 % des paires. 75 : comme un maître minutieux. 25 : comme un maître sobre. |
| `--vigueur 50` | L'ampleur des valeurs, sur la même échelle. |
| `--profondeur 50` | La part du creux que prend le crénage là où le dessin est creux : sous la barre d'un T, contre un V, après un F. 50 : un tiers du creux, comme le maître médian. 90 : plus de la moitié. Sans ce réglage, la profondeur suit `--vigueur`. |
| `--plafond 110` | Aucune paire n'est serrée de plus de 110 millièmes. |
| `--comme-avant` | Reprend les habitudes du crénage que la police porte déjà : sa part de paires crénées, son ampleur, sa profondeur. Ne serre jamais plus que lui, et ne crène jamais plus de paires que lui. |
| `--comme POLICE` | La même chose, mais la leçon vient d'une autre police : une autre graisse de la même famille, déjà crénée. |
| `--table-rase` | Ne garde rien de l'ancien crénage, pas même les écarts qui tenaient deux encres séparées (étape 7, plus bas). |
| `--vers DOSSIER` | Écrit des copies dans `DOSSIER`. |
| `--essai` | N'écrit rien, montre ce qui changerait. |
| `--sans-garde-fous` | Saute les deux garde-fous du studio (étape 4, plus bas). |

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
| *(sans style)* | le maître médian | 19 % | 0,052 | 33 % |
| `sobre` | peu de paires, peu de creux (167 polices) | 13 % | 0,052 | 26 % |
| `minutieux` | beaucoup de paires, de petites valeurs, peu de creux (186) | 29 % | 0,042 | 26 % |
| `franc` | peu de paires, de grandes valeurs, du fond (186) | 11 % | 0,076 | 45 % |
| `genereux` | beaucoup de paires, du fond (167) | 32 % | 0,051 | 45 % |
| `profond` | ceux qui prennent le plus de creux (142) | 19 % | 0,068 | 57 % |

![Kinovar Stroka et Last Call Argon : sans crénage, Kern Lab sans réglage, puis les styles sobre, minutieux, franc, généreux et profond](images/styles.png)

*Deux polices du studio, sur des copies : sans crénage, Kern Lab sans réglage, puis les cinq styles.*

**L'œil rend ces manières en plus sage.** Ses valeurs sont des moyennes : il crène moins de paires que le maître qu'on lui demande d'imiter, et il ne prend qu'une partie du fond qu'on lui demande. Voici ce qu'il rend sur 130 polices de maîtres qu'il n'avait jamais vues, quand on donne le même style à toutes. Ce sont des médianes ; leurs dessinateurs, eux, crènent 18 % des paires et prennent 37 % du creux. Les styles de cette mesure sont tirés des 578 autres polices : à peu de chose près, ceux du tableau du dessus.

| Style | Paires crénées | Ampleur | Part du creux |
| --- | --- | --- | --- |
| *(sans style)* | 11 % | 0,064 | 30 % |
| `sobre` | 7 % | 0,056 | 23 % |
| `minutieux` | 13 % | 0,062 | 29 % |
| `franc` | 10 % | 0,067 | 32 % |
| `genereux` | 20 % | 0,071 | 36 % |
| `profond` | 15 % | 0,075 | 38 % |

Les styles se distinguent, dans le bon sens, mais moins que les maîtres entre eux. `sobre` allège. `genereux` et `profond` creusent, et crènent plus de paires. `franc` et `minutieux` restent près du crénage sans réglage.

**Un réglage donné en plus remplace l'habitude du style, et elle seule.** `--style profond --profondeur 100` garde la part de paires et l'ampleur du style, et descend dans les creux comme le maître le plus profond. Avec un style, la profondeur ne suit plus `--vigueur` : elle reste celle du style.

**Un plafond.** `--plafond 110` : aucune paire n'est serrée de plus de 110 millièmes. C'est pour une police large, où l'œil descend sous un T plus bas qu'on ne le veut. Un style peut porter le sien (`"plafond": 110` dans son fichier) ; celui de la ligne de commande passe avant. Le plafond vaut pour les paires que l'outil juge.

**Son propre style.** Un style tient dans un petit fichier du dossier `styles/`. On peut l'écrire à la main :

```
{
  "en_bref": "peu de paires, de grandes valeurs, du fond",
  "part": 0.109,
  "ampleur": 0.076,
  "profondeur": 0.449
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

1. **Il regarde** (`oeil.py`). Chaque signe est coupé en 38 bandes horizontales, calées sur la police : 8 sous la ligne de base, 16 dans la hauteur d'x, 8 jusqu'à la hauteur des capitales, 6 au-dessus. Dans chaque bande, il note où s'arrête l'encre, à gauche et à droite. Une italique est redressée d'abord. Tout est compté en hauteurs d'x, et les blancs à partir du blanc entre deux fûts de « n » : un Thin et un Black se lisent pareil.
2. **Il juge** (`modele.py`). Pour chaque paire, 164 nombres décrivent ce que l'œil voit : le blanc bande par bande, les deux flancs, la casse, le contraste et la graisse de la police. S'y ajoute le **creux** de la paire : le blanc qu'elle a en trop par rapport à deux fûts, nul entre deux n, grand sous la barre d'un T. Trois forêts d'arbres de décision répondent à trois questions : « de combien un maître crénerait-il ? », « la crénerait-il ? », « s'il la crène, de combien ? ». Devant un creux, elles ne répondent pas en millièmes mais en parts du creux. Le crénage est la moyenne de la première réponse et du produit des deux autres.
3. **Il met au propre.** Deux signes au même flanc reçoivent le même crénage (o, c, e). Une lettre accentuée suit sa lettre nue quand l'accent ne change rien au flanc (é suit e ; ï garde son propre jugement, son tréma déborde). Les chiffres tabulaires restent en colonnes. Un rapprochement ne dépasse jamais la moitié de la chasse du plus étroit des deux signes (les quatre cinquièmes quand on imite un dessinateur très profond). Rien sous 12 millièmes, le reste arrondi à 5. Avec `--comme-avant` ou `--comme`, deux bornes de plus, pour chaque sorte de paires (capitale et minuscule, ponctuation et capitale…) : aucune valeur n'est plus serrée que la plus serrée du crénage qu'on imite, et l'on ne crène pas plus de paires que lui. S'il y en a trop, les plus petites valeurs retournent à zéro. Un plafond donné avec `--plafond`, ou porté par le style, borne toutes les paires de la même façon.
4. **Il passe les deux garde-fous du studio.** `outils/something_in_the_way.py` et `outils/stay_away.py` existaient avant lui : ce sont les règles de LaFleurStudio. Ils mesurent l'encre en deux dimensions et desserrent ce que le crénage a trop rapproché, autour des apostrophes (« l’atelier ») et partout où deux encres se frôlent (« peut-être »). Autour de l'apostrophe, ils sont plus prudents que les maîtres, exprès ; `--sans-garde-fous` les saute.
5. **Il desserre ce qu'il a lui-même trop rapproché.** Les deux garde-fous ne regardent que les signes qu'on peut taper. Une variante de dessin (`ss01`, `swsh`…) n'a pas de code : l'outil la crène comme les autres, et eux ne la voient pas. Hors de ce dépôt, ils ne sont pas là du tout. L'outil reprend donc la règle de `stay_away.py` pour tous les signes qu'il juge : quand un rapprochement laisse entre deux encres moins d'un cinquième du blanc entre deux n (6 millièmes au moins, 20 au plus), il le desserre, cran par cran, jusqu'au double de cette mesure, sans dépasser le blanc de la police sans crénage. Il n'écarte pas : au pire, la paire revient à zéro. Le compte rendu dit combien de paires sont dans ce cas, et combien avec une variante de dessin.
6. **Il écarte ce qui se cogne** (`encre.py`). Quand l'encre de deux signes se touche, deux raisons d'écarter. Une quatrième forêt dit qu'un maître le ferait : « f) », « (j », « fT » ; elle laisse « fh » et « fl », où le crochet du f se fond exprès dans la lettre suivante. Sur ces paires, elle décide seule : ce que les trois premières forêts proposaient d'écarter ne compte pas. Ou bien c'est un accent qui cogne la lettre voisine (« ľk », « Tï ») : là, on écarte toujours. L'outil rend alors le blanc que les maîtres laissent en pareil cas : 15 % du blanc entre deux fûts, 25 millièmes au plus. Dans une police serrée exprès, où plus de 15 % des paires de minuscules se touchent sans aucun crénage, il n'écarte rien.
7. **Il garde ce que l'ancien crénage tenait écarté.** C'est la seule chose qu'il reprend de l'ancien crénage. Quand la police écartait deux signes (une valeur positive), que le nouveau crénage les laisse plus près, et que leur blanc tombe alors sous 20 % du blanc entre deux fûts (6 millièmes au moins, 20 au plus), l'ancienne valeur revient. Le dessinateur avait vu que ces deux encres se gênaient : l'outil ne le contredit pas. Le compte rendu dit combien de paires sont dans ce cas ; `--table-rase` coupe cette règle.
8. **Il écrit et se relit.** Tout le crénage va dans une seule table, rangée par classes, à la place de l'ancienne. Le placement des accents (`mark`, `mkmk`) et les autres fonctions ne bougent pas. L'outil relit ensuite ce qu'il vient d'écrire : si ce n'est pas exactement ce qu'il voulait écrire, il remet le fichier comme il était et le dit.

## Ce qu'il laisse tranquille

- Les **polices variables** : l'œil ne juge qu'un dessin à la fois.
- Les **polices à chasse fixe** : leurs signes doivent rester en colonnes. L'outil mesure les chasses lui-même, il ne se fie pas à ce que le fichier déclare.
- Les **écritures liées et les gothiques serrées** : quand plus de 30 % des paires de minuscules se touchent sans aucun crénage, l'œil est devant un dessin qu'il n'a jamais appris. Chez les maîtres, la police la plus serrée en est à 20 % ; une gothique du studio, Krummstab, à 42 %.
- Les polices qui portent une ancienne table `kern`, et celles dont le crénage n'est pas fait de simples paires.
- Les fichiers WOFF et WOFF2 : l'outil travaille sur l'OTF ou le TTF.
- Les **signes qu'il n'a jamais appris à regarder** : symboles, flèches, chiffres en exposant ou en indice. Toute paire où entre un de ces signes garde son crénage d'avant, à l'unité près, même quand un garde-fou voudrait la retoucher.
- Les **écarts que la police portait déjà** entre deux encres qui, sans eux, se gêneraient (étape 7).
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

Les polices des maîtres ne sont pas dans ce dépôt, et aucune de leurs valeurs non plus : `modele.npz` (0,9 Mo) ne contient que des arbres de décision.

L'œil n'a rien appris des polices du studio : aucune n'est dans la liste. Elles n'ont servi qu'à essayer l'outil.

### Quatre choix qui comptent plus que le reste

1. **Chaque police pèse autant qu'une autre**, quel que soit le nombre de paires que son dessinateur a crénées.
2. **Un zéro n'est pas toujours un jugement.** Quatre polices sur dix n'ont aucun crénage entre une minuscule et une capitale : personne n'a regardé « aT ». On range donc les paires en 16 blocs (minuscule, capitale, chiffre ou ponctuation, pour chacun des deux signes) et, police par police, on ne retient que les blocs que le dessinateur a travaillés.
3. **Les maîtres n'ont pas les mêmes habitudes.** L'un crène 7 % des paires, l'autre 37 % ; l'un prend un cinquième du creux sous la barre d'un T, l'autre le creux entier. L'œil reçoit ces trois habitudes (la part des paires crénées, l'ampleur moyenne, la part du creux) comme trois réglages. À l'usage, c'est nous qui les choisissons : ce sont `--minutie`, `--vigueur` et `--profondeur`.
4. **Le creux pour unité.** Devant un creux, les forêts n'apprennent pas des millièmes mais la part du creux que le maître a prise. Chez eux elle ne bouge presque pas : un tiers, que le creux fasse 0,1 ou 0,5 hauteur d'x. C'est ce qui permet à l'œil de créner profond quand le dessin est profond (voir [Les crénages profonds](#les-crénages-profonds)).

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

Ces essais ont été faits avant les trois corrections qui suivent, et avant que l'œil apprenne à créner profond. Les mesures définitives sont dans [Ce que ça vaut](#ce-que-ça-vaut).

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
| fh | 158 | 24 | 3 |
| fl | 159 | 25 | 5 |
| fk | 160 | 25 | 4 |
| fb | 168 | 27 | 3 |
| KA | 177 | 12 | 0 |
| f) | 188 | 140 | 169 |
| (j | 211 | 142 | 176 |
| fT | 143 | 74 | 100 |
| f’ | 129 | 102 | 123 |
| f? | 122 | 73 | 105 |

Sur l'ensemble : 55 % des paires qu'elle propose d'écarter l'ont été par le dessinateur, et elle retrouve 31 % de celles qu'il a écartées (68 % et 42 % quand on lui donne ses habitudes). Elle se trompe encore, mais du bon côté : elle laisse les fusions voulues.

![Newsreader et DM Serif Display : « fh » reste fondu, « f) », « (j » et « fT » sont écartés](images/se-cognent.png)

*Deux familles jamais vues. « Kaufhaus » et « aufhören » restent fondus ; « f) », « (j » et « fT » sont écartés, comme chez leur dessinateur.*

Quand un maître écarte, il rend à peu près le blanc que l'outil rend. « fT » dans Newsreader, en romain normal et en gras : l'outil calcule qu'il faut +110 et +115 ; le dessinateur a posé +108 et +118. Dans le maigre et l'italique de la même famille, le dessinateur écarte aussi (+80, +104) et l'outil non : la forêt n'y voit qu'un maître sur trois écarter.

**Les accents qui cognent.** Pour eux, la forêt ne suffit pas. Les maîtres n'ont été lus qu'avec les accents du français, de l'allemand et de l'espagnol : elle ne sait rien de ľ, ď, ť ou ī. Et sur les accents qu'elle connaît, elle a surtout vu des paires qui n'existent dans aucun mot (« ïY », « ïV »), que les maîtres laissent se toucher. Or dans une police dont un accent dépasse, ce sont de vrais mots qui se cognent : « veľký », « loďka », « île », « Rīga ». D'où une seconde règle, toute géométrique : si les deux lettres ne se toucheraient pas sans leurs accents, c'est l'accent qui cogne, et on écarte toujours.

Ici l'outil s'écarte des maîtres exprès, et ça se voit dans les mesures (plus bas) : sur leurs polices, ils n'avaient écarté eux-mêmes qu'un quart des paires que cette règle écarte.

### Les crénages profonds

Le premier œil plafonnait. Sous un T, un V, un F ou un Г, il s'arrêtait vers −100 millièmes quel que soit le réglage, là où un titrage descend à −250. On a cherché pourquoi avant de corriger, et la cause était dans l'entraînement, pas dans le dessin.

- **Une retenue mal comptée.** Pour qu'aucune police ne pèse plus qu'une autre, chaque police pesait 1 en tout, donc chaque paire presque rien. Or la retenue qui empêche les arbres d'apprendre par cœur se compte dans la même monnaie. Face à des poids si petits, elle étouffait tout ce qui ne concerne que quelques polices, les crénages profonds en premier. Les poids sont maintenant ramenés à 1 en moyenne par paire ; chaque police pèse toujours autant qu'une autre.
- **Des millièmes là où il fallait des parts.** C'est le quatrième choix, plus haut : devant un creux, les forêts répondent en parts du creux. Le creux lui-même est mesuré bande par bande ; un creux très profond ne compte pas tout entier, chaque bande est plafonnée, comme dans HT Letterspacer.
- **Une troisième habitude.** L'ampleur moyenne d'un crénage ne dit pas jusqu'où son dessinateur descend dans un creux. La profondeur le dit : la part du creux qu'il prend, mesurée sur ses paires crénées. Un tiers pour le maître médian, plus de la moitié pour un maître sur dix.

Le témoin : deux polices du studio aux crénages profonds, crénées à pleine vigueur (`--vigueur 100`), sans rien garder de leur crénage et sans les garde-fous. On voulait que l'outil passe sous −150 là où le dessinateur est entre −180 et −280.

| Paire | Son dessinateur | Le premier œil | L'œil d'aujourd'hui |
| --- | --- | --- | --- |
| Nexum Hairline, « Ve » | −280 | −80 | −210 |
| « VA » | −240 | −85 | −235 |
| « Vo » | −280 | −85 | −195 |
| « Ty » | −220 | −80 | −145 |
| « Te » | −210 | −75 | −145 |
| « F. » | −220 | −85 | −150 |
| Kinovar Stroka, « Гу » | −238 | −85 | −215 |
| « Гд » | −254 | −95 | −275 |
| « Го » | −197 | −100 | −240 |
| « ГА » | −205 | −100 | −220 |

Huit paires sur dix passent la barre ; « Ty » et « Te » s'arrêtent à −145. Sous la barre du T de Nexum, l'œil ne va pas aussi loin que son dessinateur.

![Nexum Hairline et Kinovar Stroka : sans crénage, leur dessinateur, le premier œil poussé au maximum, Kern Lab sans réglage, avec --profondeur 100, avec --comme-avant](images/crenages-profonds.png)

*Deux polices du studio. Le premier œil, même poussé au maximum, laissait le trou sous le V et sous le Г. Sans réglage, Kern Lab reste le maître médian ; la profondeur vient avec `--profondeur`, `--vigueur` ou `--comme-avant`.*

**Un effet de bord : l'œil s'est mis à écarter.** Libéré de sa retenue, il proposait de lui-même d'écarter d'au moins 12 millièmes 2 020 paires dans 97 polices jamais vues sur 130, contre 77 paires dans 16 polices pour le premier œil. Beaucoup étaient des demi-mesures, +18 ou +25, et elles rouvraient « fh », « fl », « fk » et « fb » dans une vingtaine de polices, là où 2 dessinateurs seulement écartent. D'où la règle de l'étape 5 : là où deux encres se touchent sans crénage, la quatrième forêt décide seule. « fh » n'est plus écarté que dans 2 polices sur 105, « fl » dans 4, « fk » dans 3, « fb » dans 2.

Ce qu'on a essayé et laissé :

- **Mesurer la profondeur sur les seuls grands creux, ou donner à l'œil deux profondeurs** (petits creux, grands creux). Sur un lot jamais vu, aucune des deux variantes ne gagne nettement : à l'aveugle, 5,43 avec une seule profondeur, puis 5,29 et 5,40 ; avec les habitudes connues, 4,45, puis 4,53 et 4,42. Et sur cinq polices du studio, la seconde faisait moins bien. On a gardé le plus simple.
- **Ne garder que les écarts francs**, 30 millièmes ou plus, partout. Sur les cinq lots, l'erreur ne bouge pas à l'aveugle (4,88) et monte d'un centième avec les habitudes connues (4,25 à 4,26). La règle plus étroite de l'étape 5 fait le même travail sans rien coûter.
- **Laisser l'œil rapprocher de plus d'une demi-chasse pour tout le monde.** Quand il veut le faire sur des polices jamais vues, leur dessinateur s'était arrêté à la moitié : la borne reste. Elle ne se desserre que pour imiter les dessinateurs les plus profonds, là où elle éloignait d'eux (761 paires, l'erreur y passe de 18,6 à 17,6).
- **En imitation, grossir le jugement jusqu'à créner autant de paires que le dessinateur.** Même quand il connaît ses habitudes, l'œil crène moins de paires qu'un dessinateur minutieux : chez les 30 maîtres qui crènent plus d'une paire sur deux (69 % en médiane), il en crène 23 %. Ses valeurs sont des moyennes, et les petites tombent sous le seuil de 12 millièmes. On a essayé de les grossir, police par police, jusqu'à retrouver le compte du dessinateur. L'erreur monte : de 4,03 à 4,16 en ne visant que la moitié de son compte, à 5,07 en visant le compte entier ; et chez ces 30 maîtres, de 10,0 à 10,9 puis 11,9. L'œil ne sait pas lesquelles de ces petites paires le dessinateur a crénées : en créner davantage ajoute plus de fausses que de vraies.

## Ce que ça vaut

### L'épreuve

Les familles sont réparties en cinq lots. Les familles sœurs (Roboto, Roboto Slab, Roboto Condensed) restent dans le même lot. Cinq fois de suite, un œil apprend sur quatre lots et juge le cinquième : **chaque famille est jugée par un œil qui ne l'a jamais vue.**

« À l'aveugle » : l'œil ne sait rien du dessinateur, il est réglé comme le maître médian. C'est le réglage par défaut de l'outil. « Habitudes connues » : on lui dit quelle part des paires ce dessinateur crène, de combien, et quelle part du creux il prend ; c'est ce que lit `--comme-avant`.

D'un lot à l'autre, à l'aveugle, l'accord va de 0,63 à 0,70 et l'erreur de 4,5 à 5,4.

### Le banc

Tout le monde est jugé sur les mêmes paires, contre le crénage du dessinateur, après la même mise au propre (rien sous 12 millièmes, arrondi à 5). Les erreurs sont des écarts moyens, en millièmes de cadratin.

| | Accord | Accord par police | Erreur | Erreur sur les paires crénées | Erreur dans le texte courant | Crénées à tort | Oubliées |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Aucun crénage | | | 6,06 | 25,58 | 3,17 | 0 % | 100 % |
| FontForge, calibré | 0,453 | 0,502 | 41,91 | 53,26 | 32,31 | 75,9 % | 6,7 % |
| FontForge, calibré, rapprochements seuls | 0,475 | 0,532 | 27,56 | 45,80 | 15,04 | 33,3 % | 20,0 % |
| FontForge, au mieux | 0,402 | 0,294 | 5,69 | 23,15 | 3,08 | 0,5 % | 83,9 % |
| Consensus des lettres | 0,630 | 0,695 | 5,12 | 17,52 | 2,85 | 5,2 % | 43,3 % |
| **Kern Lab, à l'aveugle** | **0,659** | **0,716** | **4,88** | **16,79** | **2,70** | 4,6 % | 42,4 % |
| Kern Lab, habitudes connues | 0,751 | 0,733 | 4,25 | 14,77 | 2,47 | 4,1 % | 33,1 % |

- **Accord par police** : la corrélation calculée dans chaque police, puis la médiane. **Texte courant** : chaque paire pèse selon sa fréquence dans huit langues (français, anglais, allemand, espagnol, italien, portugais, néerlandais, russe).
- **Crénées à tort** : la part des paires laissées à zéro par le dessinateur que l'on crène quand même. **Oubliées** : la part des paires qu'il a crénées d'au moins 20 millièmes et qu'on laisse à zéro.
- **FontForge, calibré** : son crénage automatique, la séparation réglée pour que « nn » et « HH » restent à zéro. C'est ce que ferait un utilisateur soigneux. **Au mieux** : la séparation qui colle le plus au dessinateur, police par police ; un réglage qu'on ne peut pas trouver en vrai, c'est son plafond.
- **Consensus des lettres** : la moyenne de ce que les autres familles ont posé sur la même paire de lettres, recopiée sans regarder le dessin.

Ce qu'on y lit :

- Le crénage automatique de FontForge éloigne des dessinateurs au lieu d'en rapprocher : il crène presque tout.
- Le consensus des lettres fait déjà les quatre cinquièmes du chemin. Les maîtres crènent d'abord des lettres (AV, To, Ty) ; il n'y a pas de miracle à attendre du dessin seul. L'œil fait mieux sans connaître le nom d'aucune lettre, et lui sait juger une variante, un signe sans nom, un alphabet qu'il n'a jamais vu.
- L'œil est prudent. À l'aveugle, il laisse à zéro 42 % des paires qu'un maître a crénées d'au moins 20 millièmes, et n'en crène à tort que 5 %. `--minutie` déplace ce curseur.
- Connaître les habitudes du dessinateur fait encore gagner : l'erreur passe de 4,88 à 4,25.
- Le premier œil, celui d'avant [les crénages profonds](#les-crénages-profonds), était à 4,90 à l'aveugle et 4,48 avec les habitudes connues. Créner plus profond n'a rien coûté ailleurs.

Et sur les crénages profonds eux-mêmes, 120 millièmes ou plus. Deux questions, chaque police comptant pour une dès qu'elle a vingt paires dans le cas. Là où le dessinateur serre autant, que propose-t-on ? Et là où l'on propose de serrer autant, qu'avait-il posé ?

| | Là où le dessinateur serre de 120 ou plus (139 polices, −139 en moyenne), on propose | Là où l'on propose de serrer de 120 ou plus, il avait posé |
| --- | --- | --- |
| FontForge, calibré | −178 | −35 (on propose −171) |
| Consensus des lettres | −51 | on ne le propose nulle part |
| Kern Lab, à l'aveugle | −60 | −122 (on propose −128, dans 8 polices) |
| Kern Lab, habitudes connues | −74 | −145 (on propose −130, dans 34 polices) |

- FontForge serre profond partout, y compris là où le dessinateur n'avait presque rien mis.
- Kern Lab reste en deçà : sur les paires les plus serrées d'un maître, il propose la moitié de ce que le maître a posé. Mais quand il propose un crénage profond, le dessinateur en avait posé un aussi. Il va profond à bon escient, pas assez souvent.

### L'outil entier

L'œil seul ne fait pas tout : l'outil met au propre, écarte ce qui se cogne, passe les garde-fous. On a mesuré chaque étape sur les 130 polices du premier lot, avec un œil qui ne les a jamais vues. Ici toutes les paires des blocs travaillés comptent, pas un échantillon, et la dernière ligne est le vrai programme, lancé sur une copie de chaque fichier, avec `--table-rase` : la copie porte le crénage de son maître, et l'étape 6 en soufflerait une partie à l'outil.

| Étape, à l'aveugle (130 polices) | Erreur | Erreur sur les paires crénées | Accord par police |
| --- | --- | --- | --- |
| Aucun crénage | 5,86 | 29,53 |  |
| 1. Le jugement seul | 4,65 | 17,58 | 0,715 |
| 2. + la mise au propre | 4,64 | 17,46 | 0,713 |
| 3. + ce que la forêt dit d'écarter | 4,64 | 17,43 | 0,712 |
| 4. + les accents qui cognent | 4,67 | 17,45 | 0,712 |

| Sur les 126 polices que le programme a crénées | Erreur | Erreur sur les paires crénées | Accord par police |
| --- | --- | --- | --- |
| Aucun crénage | 5,70 | 29,69 |  |
| L'étape 4 | 4,55 | 17,42 | 0,710 |
| Le vrai programme, sans les garde-fous | 4,55 | 17,44 | 0,709 |
| **Le vrai programme, garde-fous compris** | **4,57** | **17,66** | **0,702** |

| Avec les habitudes du dessinateur (130 polices) | Erreur | Erreur sur les paires crénées | Accord par police |
| --- | --- | --- | --- |
| 2. Le jugement mis au propre | 4,22 | 17,24 | 0,713 |
| Le même, jamais plus serré ni plus de paires que le dessinateur (`--comme-avant`) | 3,97 | 17,60 | 0,744 |

Ce qu'on y lit :

- **Ce qui est écrit dans le fichier est bien ce qui a été mesuré.** Le vrai programme, sans les garde-fous, retombe sur l'étape 4 à un cheveu près. Il a créné 126 polices sur 130 et refusé les 4 autres (leur crénage n'est pas fait de simples paires) ; aucune ne l'a fait planter, et il a relu chaque fichier à l'identique.
- **La mise au propre rapproche un peu des maîtres.**
- **La forêt de ce qui se cogne ne coûte rien.** Elle écarte 1 073 paires dans 86 polices ; leur dessinateur les avait écartées lui aussi 65 fois sur 100 (74 quand elle connaît ses habitudes), de 65 millièmes en médiane, contre 55 pour l'outil. L'erreur sur les paires crénées baisse un peu, l'accord par police ne bouge presque pas.
- **La règle des accents et les garde-fous ne rapprochent pas des maîtres, et ce n'est pas leur but.** La règle des accents écarte 1 570 paires dans 101 polices ; leur dessinateur n'en avait écarté que 24 %, et presque toutes n'existent dans aucun mot (« ïY », « ïV »). Les garde-fous desserrent 112 paires par police autour des apostrophes (la médiane), là où les maîtres rapprochent davantage (« L’ », « ’s »). La première coûte 0,03 millième d'erreur, les seconds 0,007 d'accord par police.
- **Desserrer ce que l'outil a lui-même trop rapproché ne coûte rien.** C'est l'étape 5 de l'outil, ajoutée après coup. Avant elle, le vrai programme faisait 4,55 sans les garde-fous et 4,57 avec ; après, les mêmes erreurs, et celle des paires crénées ne bouge que d'un centième (17,43 puis 17,44 ; 17,67 puis 17,66).
- **Le plafond de `--comme-avant` rapproche du dessinateur.** Sur les cinq lots, l'œil qui connaît les habitudes d'un dessinateur serre plus que sa valeur la plus serrée, sorte de paires par sorte de paires, sur 12 000 paires dans 530 polices sur 708. Borné là, il se trompe deux fois moins sur ces paires : 17,7 millièmes d'erreur, puis 9,3.
- **Son compte de paires aussi, avec un prix.** La part de paires qu'on donne à l'œil est une moyenne sur toute la police : elle ne dit pas que ce dessinateur n'a presque rien créné entre un chiffre et une capitale. Sur les cinq lots, l'œil qui connaît les habitudes crène plus de paires que le dessinateur, dans une sorte de paires ou l'autre, pour 562 polices sur 708. Ramené à son compte, les plus petites valeurs remises à zéro, il crène à tort 2,5 % des paires que le dessinateur avait laissées, contre 4,0 %, et l'erreur passe de 4,22 à 4,03. Le prix : il oublie un peu plus de paires que le dessinateur avait crénées (35 % contre 33 %), et l'erreur sur ces paires monte de 14,7 à 14,9.

Autrement dit : pour coller le plus possible aux maîtres, il faudrait s'arrêter à l'étape 3. On va plus loin parce qu'une encre qui touche l'encre voisine est une faute, même quand la moyenne des maîtres la laisse passer.

### Ce que valent les styles

Tout ce qui suit est mesuré chez les maîtres : 130 polices que l'œil n'avait jamais vues, et des styles tirés des 578 autres. Aucune police du studio n'y entre.

**Un style bien choisi fait la moitié du chemin.** On range chaque police jamais vue dans la famille de son dessinateur, et on lui donne le style de cette famille.

| | Erreur |
| --- | --- |
| Sans réglage | 4,76 |
| Le style de sa famille | 4,55 |
| Les habitudes mêmes de son dessinateur | 4,35 |

**Mal choisi, il coûte.** Le même style donné aux 130 polices, quelle que soit leur famille :

| Style | Chez les maîtres de sa famille : sans réglage, puis avec le style | Donné à toutes (sans réglage : 4,76) |
| --- | --- | --- |
| `sobre` | 3,29 → 3,40 (25 polices) | 4,99 |
| `minutieux` | 4,70 → 4,65 (27) | 4,86 |
| `franc` | 3,93 → 3,77 (42) | 4,81 |
| `genereux` | 6,76 → 6,13 (36) | 5,67 |
| `profond` | 6,18 → 6,02 (39) | 5,16 |

Ce qu'on y lit :

- Le gain vient surtout de `genereux`. Les maîtres qui crènent beaucoup de paires et qui creusent sont ceux que le réglage médian sert le plus mal.
- `sobre` ne gagne rien, même chez les maîtres sobres. Sans réglage, l'œil crène déjà peu de paires ; avec ce style, il oublie 44 % des paires que ces maîtres avaient crénées, contre 26 %.
- Aucun style donné à tout le monde ne fait mieux que pas de style. L'erreur dit à quelle distance on tombe du dessinateur d'une police. Qui choisit un style décide d'une manière : c'est une autre question, et elle se juge à l'œil.

**Créner comme une autre police** (`--comme`), sur les 127 polices jamais vues qui ont une sœur dans leur famille. La sœur de référence : dans la même famille, la police droite dont la graisse est la plus proche du normal.

| | Erreur |
| --- | --- |
| Sans réglage | 4,79 |
| Les habitudes de la sœur | 4,46 |
| + son plafond | 4,42 |
| + son compte de paires (`--comme`) | 4,25 |
| Les habitudes, le plafond et le compte de la police elle-même (`--comme-avant`) | 4,13 |

Une sœur renseigne presque aussi bien que la police elle-même. Une famille cousine, non : avec les habitudes d'une police de la famille d'à côté (Alegreya et Alegreya Sans, Source Sans et Source Serif…), l'erreur monte à 6,25, contre 5,19 sans réglage (55 polices). D'une famille à l'autre, les habitudes changent, même sous un nom voisin : `--comme` est fait pour une même famille.

Si la référence a été crénée par Kern Lab, mieux vaut redonner le même `--style` aux autres graisses : relevées sur un crénage de l'œil, les habitudes sont déjà plus sages que celles qu'on lui avait demandées.

Ce qu'on a essayé et laissé :

- **Deviner le style d'après le dessin** : les huit mesures que l'œil prend sur la police, sa graisse, son genre. De trois façons, l'erreur va de 4,71 à 4,78, pour 4,76 sans réglage. Les habitudes d'un dessinateur ne se lisent pas dans son dessin, à une exception près : la profondeur suit les empattements. Les polices à empattements prennent la moitié du creux, les linéales moins d'un tiers.
- **Un style par genre** (linéale, empattements, titrage) : 4,68.
- **Un seul curseur**, l'ampleur et la profondeur au même rang, comme `--vigueur` : 4,95 à 5,03 avec trois, cinq ou dix crans bien choisis, pire que sans réglage. Des trois habitudes, c'est la part de paires qui renseigne le plus : la connaître seule mène à 4,57, la profondeur seule à 4,69, l'ampleur seule à 4,78. Ce curseur ne la règle pas.
- **Plus de familles.** Quatre, cinq ou six familles trouvées par k-moyennes donnent 4,54 à 4,55, comme les quatre retenues ; huit et douze, 4,48 et 4,46. On a gardé quatre familles qui se disent en une phrase, et `profond` en plus.

### Les contrôles

`controle.py` compare une police crénée à son fichier d'avant :

- le crénage relu par HarfBuzz, paire par paire (jusqu'à 40 000 paires par police), est celui que l'outil a voulu écrire ;
- toute paire où entre un signe que l'outil ne juge pas a gardé sa valeur d'avant ;
- les accents flottants se posent au même endroit qu'avant ;
- le fichier passe le contrôle OpenType des navigateurs (`ots`).

Les 104 polices du studio de [l'essai en grand](#lessai-en-grand) passent les quatre contrôles sans un écart, crénées sans réglage comme avec `--comme-avant`. Un second passage de l'outil sans réglage n'y change plus une paire. Cinq d'entre elles, quatre latines et une cyrillique, les passent aussi avec `--vigueur 90`, `--vigueur 100` et `--profondeur 100`, puis dans chacun des cinq styles, où un second passage ne change pas non plus une paire. Deux les passent avec `--style profond --plafond 110`, et les trois polices de Kinovar avec `--comme`.

Les 65 polices recrénées depuis (voir [Le choix d'un réglage, en lecture masquée](#le-choix-dun-réglage-en-lecture-masquée)) passent les quatre contrôles dans l'état où elles sont livrées, sans un écart. Un second passage de l'outil, au même réglage, n'y change pas une paire. Aucune paire rapprochée n'y finit sous l'alerte du studio. Leur crénage est, à la paire près, celui des rangées de la lecture masquée, et leurs WOFF2 portent le même.

Les styles ont leurs propres essais, `tests/test_styles.py` : 51 vérifications sur le programme lui-même (un style mal écrit est refusé en disant pourquoi, le plafond tient dans le fichier écrit, créner comme soi-même revient à `--comme-avant`…). L'étape 5 a les siens, `tests/test_trop_pres.py` : 5 vérifications (une variante de dessin n'est plus collée à sa voisine, rien n'est collé non plus sans les garde-fous du studio, une paire trop rapprochée est desserrée et elle seule, l'essai annonce ce que le fichier portera, le compte rendu le dit). Le tout se lance avec `python3 -m pytest outils/kern-lab/tests` ; 24 de ces 56 vérifications font tourner l'outil sur une police du dépôt, et sont sautées si l'on n'a pris que le dossier des outils. Sans style ni plafond, l'outil écrit le même crénage qu'avant, à la paire près, sur ces cinq polices.

Avec le premier œil, on avait aussi lancé l'outil sur onze polices du studio choisies parce qu'elles sortent de la norme. Huit passent les quatre contrôles : une manuscrite, une police de 1 168 glyphes faite de ligatures, une italique à 23° que son fichier déclare droite, une police de 744 glyphes. Trois sont refusées, comme il se doit : une chasse fixe, une variable, une gothique.

Ce passage a trouvé deux fautes, corrigées depuis. Sur la gothique, l'œil mesurait une pente de 27° qui n'existait pas, et l'outil retirait le crénage qui tenait ses lettres écartées : elle est maintenant refusée. Sur la police de ligatures, un garde-fou retouchait 41 paires où entre un signe que l'outil ne juge pas : ces retouches sont défaites, et le compte rendu le dit.

### L'essai en grand

On a passé Kern Lab, sans réglage, sur 104 polices de douze familles du studio, toutes déjà crénées, puis comparé avec leur crénage d'avant, à la loupe et paire par paire. Les quatre contrôles passaient partout. À la loupe, on n'a gardé le crénage de Kern Lab que pour deux familles, 19 polices, où il faisait mieux que le crénage en place. Les dix autres ont gardé le leur ; seuls les deux garde-fous y sont passés. C'était le premier passage. Le choix a été repris depuis, avec les styles et en lecture masquée : voir [Le choix d'un réglage, en lecture masquée](#le-choix-dun-réglage-en-lecture-masquée).

Deux choses avaient fait reculer. L'outil a été repris pour chacune.

- **Les écarts positifs.** Echoppe, une gothique, tient ses minuscules séparées par du crénage positif. Kern Lab l'effaçait, et 5 406 paires de lettres et de chiffres se retrouvaient collées, comme dans la police sans crénage. En tout, 28 522 paires se recollaient dans 53 polices sur 104 (« gj », « AA », « cf » en italique). Rien ne le signalait : la forêt de ce qui se cogne laisse les fusions que les maîtres laissent, et les garde-fous ne regardent que les paires rapprochées. L'étape 6 est née de là. Repassé sur les 104 polices, l'outil d'aujourd'hui laisse plus près 602 894 paires que l'ancien crénage écartait : pas une ne se touche. Dans Echoppe, 22 917 écarts sont repris.
- **Les crénages profonds.** Sous un T, un V, un F ou un Г, ces familles descendent à −150, −250 millièmes. Le premier œil s'arrêtait vers −100 avec tous ses réglages, et le trou sous la barre se rouvrait. C'est ce qui a mené à [refaire l'entraînement](#les-crénages-profonds).

On a donc refait l'essai avec l'œil d'aujourd'hui, sur des copies. Trois d'entre elles d'abord, paire par paire.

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
| Sans réglage | 17,6 | 30,5 | −75 |
| Premier œil, `--comme-avant` | 15,8 | 24,5 | −81 |
| `--comme-avant` | 14,5 | 23,5 | −105 |

Ce qu'on y lit :

- **Sans réglage, l'outil reste le maître médian.** Il ne rend pas les crénages profonds de ces familles : −75 là où elles sont à −136. Et il ne sait pas où leur dessinateur s'arrête : Overshoot Calm, une police large tenue à −110, reçoit −140 sous son T.
- **`--vigueur` et `--profondeur` vont profond, mais partout.** Ils referment le trou sous le V de Nexum et sous le Г de Kinovar, et ils poussent toute la police avec : « To » à −255 dans Overshoot, où la paire la plus serrée descend à −375.
- **`--comme-avant` s'arrête où le dessinateur s'arrêtait.** Overshoot reste à −110. Face au premier œil, sur toutes les paires, il est plus près du crénage d'avant dans neuf familles sur douze, à égalité dans une, plus loin dans deux : Contrepied, d'un cheveu (17,1 puis 17,3), et Echoppe (8,8 puis 11,2). Le dessinateur d'Echoppe crène quatre paires sur cinq, de peu. Là où il rapproche de 25 millièmes en moyenne, l'œil d'aujourd'hui en propose 11, sous son seuil : il ne rapproche plus que 31 % de ces paires, le premier œil en rapprochait 78 %.
- **Sous la barre du T de Nexum, on reste court**, même en imitation : −150 pour −220.

Ce qu'on en retient : sans réglage, Kern Lab sert une police sans crénage, ou mal crénée. Face à un crénage en place, le mieux qu'il fasse en l'imitant est de couvrir un tiers du chemin qui sépare l'absence de crénage de ce crénage (21,0 puis 14,5). Mais cet écart ne dit pas lequel des deux il fallait suivre. Pour ça, il a fallu regarder.

### Le choix d'un réglage, en lecture masquée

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
- **Là où l'œil ne voit pas.** Dans les italiques de Contrepied, chaque minuscule porte un long empattement de sortie, d'un seul côté. Le repère de l'œil, le blanc entre les fûts de deux n, y vaut 215 à 376 millièmes : 1,4 à 1,8 fois l'écart entre les fûts de deux H. Dans les polices recrénées, ce rapport va de 0,86 à 1,15, sauf dans Nexum (0,5). Compté depuis ce repère, le creux de « TA » devient négatif (−15 millièmes en Dribble italique), alors qu'au plus près les deux lettres sont à 144 millièmes l'une de l'autre, et deux n à 87. L'outil n'y pose donc presque rien : « AT », « TA » et « LT » à 0, là où le crénage en place est à −75 et −80. En Passe italique, les lectures préfèrent ce crénage très court (« TA » à 0, « LT » à −25 pour −85) à un crénage en place où « TD » se touche ou presque ; ce n'est pas pour autant un crénage réussi. Les neuf italiques gardent le leur, Passe comprise, malgré la règle.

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
- Dans Nexum, les fûts des capitales sont loin du bord, derrière des pointes. L'œil y voit du blanc à reprendre entre presque toutes les capitales, fûts compris : du Bold au Black, 74 à 89 % des paires de fûts sont rapprochées, de 26 à 33 millièmes en moyenne (« HH » −15 en Bold, −30 en Black). Les lectures l'ont préféré. Chez les maîtres, c'est rare : 82 % des polices ne crènent aucune paire de fûts de capitales, et 6 sur 559 en crènent autant. Ce que l'outil fait là tient de l'approche plus que du crénage.

### Ce qu'on ne peut pas dire

- **« Le meilleur du marché »** ne se prouve pas ici. Kern On et iKern, les deux références, ne se lancent pas sur cette machine : on n'a pas pu les mesurer. Ce qui est mesuré, c'est l'accord avec les dessinateurs de 183 familles, sur des familles jamais vues, face à ce qu'on a pu faire tourner à côté.
- L'accord avec un maître n'est pas la vérité. Deux maîtres ne crènent pas pareil, et un maître laisse parfois une collision qu'il n'a pas regardée.
- À l'aveugle, l'outil a l'ampleur du maître médian. Sous un T, il prend un tiers du creux, là où un titrage en prend la moitié ou plus : sans réglage, il ne rend pas les crénages profonds d'un titrage. `--vigueur`, `--profondeur` et `--comme-avant` y mènent (voir [L'essai en grand](#lessai-en-grand)), mais les deux premiers poussent toute la police sans savoir où son dessinateur se serait arrêté. Une police qui porte déjà un bon crénage : mieux vaut le lui laisser, et on ne sait qu'il est bon qu'en regardant (voir [Le choix d'un réglage, en lecture masquée](#le-choix-dun-réglage-en-lecture-masquée)).
- La lecture masquée est faite par une IA, pas par des typographes. Trois lectures qui tombent d'accord ne sont pas trois avis : c'est le même regard, trois fois. Elle dit où regarder ; le dernier mot reste à celui qui dessine la police.
- L'œil compte tout depuis le blanc entre deux n. Quand ce blanc ne donne pas le rythme de la police, il se trompe, et l'outil ne le signale pas. Dans une italique dont les minuscules portent un long empattement de sortie, il ne voit plus les creux et ne pose presque rien (les italiques de Contrepied). Dans un dessin dont les capitales tiennent leurs fûts loin du bord, il rapproche jusqu'aux paires de fûts (Nexum).
- L'œil a appris le **latin et le cyrillique**. Il juge un autre alphabet d'après ses formes, sans l'avoir jamais vu : à regarder de près.
- Il a appris sur des polices de texte et de titrage. Une manuscrite, une police à pochoir, un dessin modulaire passent dans l'outil sans rien casser (voir les contrôles), mais son jugement n'y a pas été mesuré.
- Aucun style n'est le bon pour une police donnée. L'outil ne le devine pas, et les mesures ne le disent pas : elles comptent la distance à un dessinateur, pas la qualité d'un crénage.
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
python3 entrainement/cogne.py TRAVAIL               # la forêt de ce qui se cogne, ajoutée à modele.npz
python3 entrainement/banc.py fontforge TRAVAIL      # le crénage automatique de FontForge
python3 entrainement/banc.py juge TRAVAIL           # le tableau du banc
python3 entrainement/banc.py outil TRAVAIL          # l'outil entier sur des polices jamais vues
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
controle.py            Les quatre contrôles d'une police crénée
tests/test_styles.py   Les essais des styles (pytest)
tests/test_trop_pres.py  Les essais de l'étape 5 : rien n'est collé par le crénage (pytest)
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

Kern Lab kerns a font on its own. It looks at the drawing of each glyph, asks a model what a good type designer would have put between two glyphs, and writes that kerning into the font file (OTF or TTF, class-based `kern` feature).

The model learned from the kerning of 183 open-source families as set by their designers: 708 fonts, 2.9 million pairs. It never reads glyph names, only shapes. On families it has never seen it comes closer to the designer than anything we could run next to it (FontForge's auto-kerning, a per-letter consensus), without matching a designer. All figures, and what failed, are above, in French.

```
pip install -r outils/kern-lab/requirements.txt
python3 outils/kern-lab/kern_lab.py --vers out/ my-font.otf
```

`--vers out/` writes a kerned copy to `out/`; without it the font is changed in place. `--essai` is a dry run. Three knobs, 0 to 100, default 50 (the median designer): `--minutie` sets how many pairs get kerned, `--vigueur` how strongly, `--profondeur` how much of the gap is taken under a T or against a V (it follows `--vigueur` when not given). `--comme-avant` copies the habits of the kerning the font already has, and never kerns tighter than it did, nor more pairs. `--sans-garde-fous` skips the two LaFleurStudio house rules.

Five named styles set the three knobs at once: `--style sobre`, `minutieux`, `franc`, `genereux` or `profond` (`--styles` lists them). Each is the median of a group of the designers the model learned from, and of nothing else; the model renders them more cautiously than the designers themselves, and it cannot tell which style suits a font. `--plafond 110` never kerns tighter than −110. `--comme Regular.otf` kerns the other weights of a family like a reference font. `nouveau_style.py` builds a style of your own from fonts whose kerning you like.

Kern Lab replaces the font's kerning. The one thing it keeps is positive kerning that held two glyphs apart: where the new value would bring their ink too close, the old value stays (`--table-rase` turns this off). It also loosens whatever its own kerning brought too close, for every glyph it judges, alternates without a code point included. Use it on a font with no kerning, or with kerning that needs redoing. With no setting it kerns like the median designer and does not reproduce very deep display kerning. The knobs get there (−210/1000 em where the designer of one of our display faces had −280, against −80 for the first version of the model), but they push the whole font. On 104 fonts of the studio that were already kerned, we re-kerned 65 with `--style profond` (some with `--profondeur 100` on top) and left 39 as they were. The choice was made font by font from masked specimen sheets, each read three times by an AI that did not know which row carried which kerning; this is a pointer for the designer's eye, not a jury. The model counts every gap from the space between two n: where that space does not give the rhythm of the font (an italic whose lowercase carry a long exit serif on one side), it stops seeing the gaps and kerns next to nothing, without saying so.

Free for any use, including commercial. One condition: credit it in your project ("Kerning: Kern Lab, Jonathan Kern, LaFleurStudio"). See [LICENCE.txt](LICENCE.txt).
