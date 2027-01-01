# Les outils

Les outils communs à toutes les polices. Chacun porte le nom d'un morceau ou d'un disque de Nirvana, choisi pour ce qu'il fait. Un seul fait exception : Kern Lab.
Le moteur propre à une police est dans son dossier `source/`.

| Outil | En une phrase |
|---|---|
| [`in_bloom.py`](#in_bloom) | La loupe : chaque lettre en très grand |
| [`negative_creep.py`](#negative_creep) | Cherche les défauts du dessin |
| [`come_as_you_are.py`](#come_as_you_are) | Fait un gros plan sur chaque défaut trouvé |
| [`bleach.py`](#bleach) | Toute la police d'un coup d'œil |
| [`nevermind.js`](#nevermind) | Transforme une planche en image |
| [`kern-lab/`](#kern-lab) | Crène une police d'après le dessin de ses lettres |
| [`something_in_the_way.py`](#something_in_the_way) | Décolle l'apostrophe et les guillemets des lettres |
| [`stay_away.py`](#stay_away) | Écarte les lettres qui se collent |
| [`endless_nameless.py`](#endless_nameless) | Ajoute les espaces qu'on ne voit pas |
| [`breed.py`](#breed) | Refait les fichiers web, les versions et les zips |
| [`lithium.js`](#lithium) | Vérifie une page sur ordi et téléphone, claire et sombre |
| [`radio_friendly_unit_shifter.js`](#radio_friendly_unit_shifter) | Essaie tous les curseurs d'une page |
| [`unplugged.py`](#unplugged) | Allège les polices de l'accueil |

Toutes les commandes se lancent depuis la racine du dépôt. `police` est le dossier d'une police, par exemple `nachtlicht`.

## Regarder les lettres

### in_bloom

**À quoi il sert.** C'est la loupe. Elle montre chaque lettre en très grand, pour voir ce que l'œil rate en petit : un bord qui tremble, une jonction sale, un accent mal posé.

**Comment il marche.** Il range les lettres par 6 sur des planches. Les traits gris montrent la place que prend la lettre et la ligne sur laquelle elle est posée. Si deux morceaux de la lettre se chevauchent encore, l'endroit sort en blanc : impossible de le rater.

```
python3 outils/in_bloom.py police.otf dossier            toute la police
python3 outils/in_bloom.py police.otf dossier a g Q é    seulement ces lettres
```

**Ce qu'il donne.** Des images `loupe-001.png`, `loupe-002.png`…

**À savoir.** Obligatoire sur chaque police, chaque graisse et chaque style. On regarde toutes les cases.

**Le nom.** *In Bloom*, « en fleur ». La lettre s'ouvre, comme la maison.

### negative_creep

**À quoi il sert.** Il cherche tout seul les défauts trop petits pour être vus.

**Comment il marche.** Il passe sur chaque lettre et relève trois choses :

- l'**écharde** : un bout d'encre trop fin ;
- la **fente** : un blanc trop étroit qui entre dans l'encre ;
- la **marche** : un petit décrochement sur un bord qui devrait filer droit.

```
python3 outils/negative_creep.py police.otf 5 defauts.json          toute la police
python3 outils/negative_creep.py police.otf 5 defauts.json a g R    seulement ces lettres
```

Le `5` règle la finesse : il signale ce qui fait moins de 10 unités de large (deux fois 5).

**Ce qu'il donne.** Le nombre de défauts, et leur liste avec leur place dans `defauts.json`.

**À savoir.** Une pointe ou une marche voulue par le dessin est signalée aussi. C'est à l'œil de décider, avec `come_as_you_are`.

**Le nom.** *Negative Creep*. Le blanc qui rampe dans l'encre.

### come_as_you_are

**À quoi il sert.** À juger les défauts trouvés par `negative_creep` : vrai problème, ou dessin voulu ?

**Comment il marche.** Il lit `defauts.json`, zoome sur chaque endroit signalé et l'entoure en rouge, avec le nom de la lettre et le type de défaut. 36 gros plans par planche.

```
python3 outils/come_as_you_are.py police.otf defauts.json planche                  tous les défauts
python3 outils/come_as_you_are.py police.otf defauts.json planche fente            seulement les fentes
python3 outils/come_as_you_are.py police.otf defauts.json planche fente,marche R   seulement sur le R
```

**Ce qu'il donne.** Des images `planche-0.png`, `planche-1.png`…

**À savoir.** Sans liste de lettres, il saute le tilde et les signes nommés par leur code (`uni0123`). Pour les voir, il faut les nommer.

**Le nom.** *Come as You Are*. La lettre telle qu'elle est, sans tricher.

### bleach

**À quoi il sert.** À voir toute la police d'un coup, pour vérifier que rien n'a bougé après une refabrication.

**Comment il marche.** Il pose tous les signes en noir sur blanc, avec leur nom, 150 par planche.

```
python3 outils/bleach.py police.ttf dossier
node outils/nevermind.js dossier/planche-0.html planche-0.png 2000
```

**Ce qu'il donne.** Des planches HTML. `nevermind` en fait des images.

**À savoir.** Plus rapide que la loupe, mais il ne la remplace pas.

**Le nom.** *Bleach*, le premier disque. Du noir sur du blanc.

### nevermind

**À quoi il sert.** À prendre la photo d'une planche : une planche d'essai écrite en HTML devient une image qu'on peut envoyer.

**Comment il marche.** Il ouvre la planche dans un navigateur, attend que les polices soient chargées et photographie toute la hauteur.

```
node outils/nevermind.js planche.html image.png          1500 px de large
node outils/nevermind.js planche.html image.png 2000 2   2000 px de large, avec deux fois plus de détail
```

**Ce qu'il donne.** Une image PNG.

**Le nom.** *Nevermind*. Le disque dont tout le monde connaît la photo.

## Corriger les fichiers

Ces cinq outils modifient les fichiers de la police. On regarde le résultat avant de le publier.

### kern-lab

**À quoi il sert.** À créner une police : poser le bon blanc entre deux lettres, comme dans « AV » ou « To », sans régler les paires une par une.

**Comment il marche.** Il regarde le dessin de chaque signe et demande à un modèle ce qu'un bon dessinateur aurait posé entre les deux. Le modèle a appris sur le crénage de 183 familles libres. Ensuite l'outil passe lui-même `something_in_the_way` et `stay_away`, desserre ce qu'il a trop rapproché entre des signes que ces deux-là ne voient pas (les variantes de dessin), écarte les signes dont l'encre se touche, garde les écarts que l'ancien crénage tenait entre deux encres, écrit le crénage dans le fichier et se relit.

```
python3 outils/kern-lab/kern_lab.py --essai police/fonts/otf/*.otf          montre ce qui changerait, sans rien écrire
python3 outils/kern-lab/kern_lab.py --vers essai/ police/fonts/otf/*.otf    écrit des copies crénées dans essai/
python3 outils/kern-lab/kern_lab.py police/fonts/otf/*.otf                  remplace le crénage sur place
python3 outils/kern-lab/kern_lab.py --styles                                montre les styles
python3 outils/kern-lab/kern_lab.py --style profond --vers essai/ police/fonts/otf/*.otf    crène dans un style
python3 outils/kern-lab/controle.py avant.otf apres.otf                     contrôle une police crénée
```

**Ce qu'il donne.** Pour chaque fichier : le nombre de paires crénées avant et après, quelques paires connues, ce que les deux garde-fous ont desserré, et les accents qui cognent leurs voisins.

**À savoir.** Il remplace tout le crénage de la police : on commence par `--essai` ou `--vers`, et on regarde. Il est fait pour une police sans crénage, ou mal crénée. Sans réglage, il crène comme le dessinateur médian : sous un T, un V ou un Г, il reste en deçà d'un titrage. `--vigueur` et `--profondeur` l'y mènent, en poussant toute la police ; `--comme-avant` reprend les habitudes du crénage en place, sans serrer plus que lui ni créner plus de paires. Cinq styles tirés des maîtres règlent les trois habitudes d'un coup (`--style sobre`, `minutieux`, `franc`, `genereux`, `profond`) : on choisit à l'œil, sur une épreuve, l'outil ne devine pas lequel convient. `--plafond 110` empêche de serrer une paire de plus de 110 millièmes, et `--comme AUTRE.otf` crène à la manière d'une autre police de la même famille. Sur une police déjà crénée, on ne sait lequel des deux crénages est le meilleur qu'en regardant : sur 104 polices du studio, 65 ont été recrénées et 39 ont gardé le leur (là, `something_in_the_way` et `stay_away` suffisent). Il refuse les polices variables, les chasses fixes, les écritures liées et les gothiques serrées. Il ne refait ni les WOFF2 ni la version : c'est le travail de `breed`. Comment il a appris, ce qu'il vaut et ce qui a raté : tout est dans [`kern-lab/README.md`](kern-lab/README.md). Il est gratuit pour tout le monde, à condition de le créditer.

**Le nom.** Le seul qui ne vient pas de Nirvana. « Kern », c'est le crénage en anglais, et c'est le nom de celui qui dessine les polices du studio. « Lab », parce que tout y est mesuré.

### something_in_the_way

**À quoi il sert.** À décoller l'apostrophe et les guillemets de la lettre d'à côté, comme dans « L'été » ou « d'or ».

**Comment il marche.** Il essaie chaque lettre avant et après chaque apostrophe et chaque guillemet haut. Quand le crénage a laissé trop peu de blanc, il en remet : la moitié du blanc entre deux n suffit. Il ne touche à aucune autre paire.

```
python3 outils/something_in_the_way.py police/fonts/otf/*.otf
```

**Ce qu'il donne.** Pour chaque fichier : le blanc entre deux n, le nombre de paires corrigées et la pire. Les OTF et les TTF sont corrigés sur place.

**À savoir.** Il est fait pour les polices dont on n'a plus le moteur. Si le moteur existe, on corrige dans `source/` ; tant que ce n'est pas fait, on le repasse après chaque fabrication, avant `stay_away`. Il ne refait ni les WOFF2 ni la version : c'est le travail de `breed`. `stay_away` et `kern-lab` se servent aussi de ce fichier : ne pas le supprimer.

**Le nom.** *Something in the Way*. Il y a quelque chose au milieu.

### stay_away

**À quoi il sert.** À séparer les signes que le crénage a trop rapprochés : « peut-être » qui se lit « peutêtre », le F soudé au l de « Fleur ».

**Comment il marche.** Il essaie toutes les paires de lettres, de chiffres, de signes et de ponctuation. Quand deux dessins se touchent presque, il les écarte juste assez. Il n'écarte jamais plus que l'espacement normal de la police.

```
python3 outils/stay_away.py --mesure police/fonts/otf/*.otf    compte sans rien changer
python3 outils/stay_away.py police/fonts/otf/*.otf             corrige
```

**Ce qu'il donne.** Pour chaque fichier : le blanc entre deux n, le nombre de paires collées et les pires exemples.

**À savoir.** Toujours commencer par `--mesure`. Il ne refait ni les WOFF2 ni la version : c'est le travail de `breed`. Pas pour les polices larges comme Calebard.

**Le nom.** *Stay Away*. Garde tes distances.

### endless_nameless

**À quoi il sert.** À ajouter les deux espaces insécables. Elles empêchent un « ! » ou un « » » de partir seul à la ligne. Sans elles, le logiciel va chercher l'espace dans une autre police.

**Comment il marche.** L'insécable normale prend la largeur de l'espace. La fine (celle d'avant ; ! ? ») prend l'espace fine de la police si elle existe, sinon 6 dixièmes de l'espace normale.

```
python3 outils/endless_nameless.py police/fonts/*/*
```

**Ce qu'il donne.** Pour chaque fichier, ce qu'il a ajouté, ou « rien à faire ».

**À savoir.** On peut le relancer sans risque : il n'ajoute que ce qui manque. Il ne change pas la version.

**Le nom.** *Endless, Nameless*, le morceau caché du disque. Un signe qu'on ne voit pas.

### breed

**À quoi il sert.** À tout remettre d'accord après une retouche : les fichiers web, le numéro de version, la page, la fiche et le zip.

**Comment il marche.** En deux temps. Avec `--woff2`, il refait les WOFF2 depuis les OTF et les TTF. Sans rien, il cherche les fichiers de police modifiés depuis le dernier commit et monte leur version de 0.001. Il écrit le nouveau numéro sur la page et dans le README, puis remplace les fichiers dans le zip.

```
python3 outils/breed.py --woff2 police    1. les fichiers web
python3 outils/breed.py                   2. les versions, la page, la fiche et les zips
```

**Ce qu'il donne.** La liste de ce qu'il a changé, police par police.

**À savoir.** La deuxième commande se lance **une seule fois, avant le commit**. Relancée, elle monterait encore la version. Elle compte fichier par fichier : si une seule graisse a été retouchée, `--woff2` refait quand même les WOFF2 de toute la famille. Les autres graisses se retrouvent alors avec un WOFF2 en 1.001 et un TTF resté en 1.000. Dans ce cas, on remet leurs WOFF2 d'avant (`git checkout`) avant la deuxième commande.

**Le nom.** *Breed*. Les fichiers se multiplient.

## Vérifier le site

### lithium

**À quoi il sert.** À vérifier qu'une page est propre partout, sans l'ouvrir quatre fois.

**Comment il marche.** Il ouvre la page sur ordi (1280 px) et sur téléphone (390 px), en clair et en sombre. Il signale les mots qui débordent, les erreurs et les fichiers introuvables. Sur l'accueil, il recompte aussi les cartes de chaque filtre.

```
node outils/lithium.js                        l'accueil
node outils/lithium.js nachtlicht/            une page
node outils/lithium.js nachtlicht/ dossier    la même, avec 4 images de la page
```

**Ce qu'il donne.** Une ligne par vue. Tout va bien quand il écrit « rien ne déborde | aucune erreur ».

**À savoir.** Il mesure, il ne juge pas si c'est beau. On regarde les images quand même.

**Le nom.** *Lithium*. La même chanson, calme puis à fond.

### radio_friendly_unit_shifter

**À quoi il sert.** À vérifier que chaque curseur du testeur fait vraiment quelque chose.

**Comment il marche.** Il pousse chaque curseur au minimum, puis au maximum, et compare les deux images du texte. Si elles sont pareilles, le curseur est mort.

```
node outils/radio_friendly_unit_shifter.js nachtlicht/
node outils/radio_friendly_unit_shifter.js nachtlicht/ masswerk/
```

**Ce qu'il donne.** La liste des curseurs de chaque page, avec « NE CHANGE RIEN » à côté de ceux qui sont morts.

**Le nom.** *Radio Friendly Unit Shifter*. Il décale tout ce qui se décale.

### unplugged

**À quoi il sert.** À faire charger l'accueil vite. Les polices entières pèsent trop lourd pour afficher seulement un nom et une phrase.

**Comment il marche.** Il ouvre l'accueil, note les lettres que chaque carte affiche, et fabrique une mini-police avec ces lettres-là seulement. Il mesure aussi la largeur de chaque nom, pour que la page ne saute pas pendant le chargement. Il appelle `unplugged-textes.js` (les lettres) et `unplugged-largeurs.js` (les largeurs) : on ne les lance jamais à la main.

**La barre « Écris ton mot ».** Là, il faut toutes les lettres. L'outil écrit `shared/accueil/essai.json` : pour chaque carte, la police complète de son titre et les signes qu'elle a. The Forever Font et Typefive pèsent plusieurs mégaoctets : il les coupe en petits paquets de lettres (`shared/accueil/essai/`), et le téléphone ne charge que ceux du mot tapé. La barre elle-même est dans `shared/essai.js`.

```
python3 outils/unplugged.py               tout
python3 outils/unplugged.py --largeurs    seulement la largeur des noms
python3 outils/unplugged.py --essai       seulement la barre « Écris ton mot »
```

**Ce qu'il donne.** Les mini-polices dans `shared/accueil/`, et `index.html` mis à jour.

**À savoir.** À relancer après chaque changement de carte. Les pages des polices et les téléchargements gardent les polices entières.

**Le nom.** *MTV Unplugged in New York*. Les mêmes morceaux, en version légère.

## Dans quel ordre

**Une nouvelle police, ou une police refabriquée**

1. `negative_creep`, puis `come_as_you_are` sur ce qu'il a trouvé
2. `in_bloom` sur toutes les lettres
3. `something_in_the_way`, puis `stay_away`
4. `breed --woff2`
5. `endless_nameless`
6. `breed`
7. `unplugged`, si la carte de l'accueil a changé
8. `lithium` sur la page et sur l'accueil, puis `radio_friendly_unit_shifter` sur la page

`bleach` et `nevermind` servent quand on veut, pour vérifier ou pour montrer.
`kern-lab` sert quand une police n'a pas de crénage, ou un crénage à refaire : à la place de l'étape 3, puisqu'il passe `stay_away` lui-même.
La méthode complète est dans [`MARCHE-A-SUIVRE.md`](../MARCHE-A-SUIVRE.md).

## Installer

```
pip install fonttools shapely numpy scipy pillow uharfbuzz brotli
npm install playwright
npx playwright install chromium
```
