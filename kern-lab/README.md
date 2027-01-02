# Kern-Lab, la page

La cuisine de [Kern-Lab](../outils/kern-lab/), avec une salle : on pose ses polices, on goûte, on repart avec. Tout se calcule dans l'appareil. Aucune police n'est envoyée nulle part.

**[Ouvrir Kern-Lab](https://jonlekern.github.io/Fonts/kern-lab/)** · [Méthode, mesures et limites](https://jonlekern.github.io/Fonts/kern-lab/release/)

## Deux façons de l'avoir chez soi

- **L'appli.** Sur ordi et Android, le bouton *Install* quand le navigateur le propose. Sur iPhone et iPad, dans Safari : Partager, puis « Sur l'écran d'accueil ». Après une première visite, la page marche sans réseau.
- **Un seul fichier.** Sur ordi, le bouton *Download in one file* donne `Kern-Lab.html`, 18 Mo. On l'ouvre dans son navigateur, même sans réseau.

Il faut un navigateur à jour : Chrome, Edge, Firefox, ou Safari 16.4 et plus.

## Essayer sans apporter de police

Le bouton *Test with Overshoot* pose cinq graisses d'Overshoot et les crène. Ce sont des versions d'essai : l'alphabet seulement, et sans leur crénage, pour qu'on voie ce que Kern-Lab en fait. Elles laissent la place dès qu'on pose ses propres polices. Overshoot garde [sa licence](../overshoot/LICENCE.txt).

## Les modes

| Mode | Ce qu'il fait |
|---|---|
| **Batch Cooking** | Jusqu'à 150 polices. *Full Auto* crène tout et rend un zip. *Sous-Chef* crène tout, puis montre où regarder. |
| **Recipe** | Des recettes toutes prêtes et cinq curseurs. Le mot tapé se recalcule en direct. |
| **Chef** | La page montre où regarder. Les valeurs, on les pose à la main. |
| **Blind Tasting** | Douze assiettes à l'aveugle. Il en sort une recette à soi, la *House Recipe*. |
| **Food Critic** | Note le crénage qu'une police porte déjà, de zéro à trois étoiles. |
| **Health Inspection** | Le contrôle sanitaire : les lettres une par une à la loupe, des cercles sur les défauts de dessin, et un rapport pour celui qui corrige. |

*Family Dinner* se trouve dans le Taste Test, dès que quatre graisses d'une famille sont cuites : il montre la graisse qui sort de la ligne des autres.

## Health Inspection, le contrôle sanitaire

On glisse d'une lettre à l'autre, on touche un défaut pour l'entourer, un curseur règle la taille du cercle. Le feutre bleu (*Blue pen*) dessine par-dessus, pour montrer la bonne forme ; le même curseur règle son épaisseur. *Undo* annule le dernier geste, *Remove* enlève ce qu'on a choisi. Au téléphone, la lettre prend tout l'écran : les filtres et l'export sont derrière *Menu*. On peut ne passer en revue qu'une graisse, ou que les majuscules, les minuscules, les accents, les chiffres, les signes spéciaux ou les variantes. Chaque cercle et chaque trait peut porter une note.

- **For the designer** donne un PDF : une feuille par lettre, avec ses cercles et ses traits bleus, chaque défaut en gros et les notes.
- **For an AI** donne un zip : les mêmes feuilles en images, les points exacts du tracé dans chaque cercle, les traits bleus, des consignes de correction, et les polices concernées. Avec *Marked letters only*, les polices du zip ne contiennent que les lettres annotées et leurs pièces : les lettres corrigées sont à remettre ensuite dans la police entière.

L'outil ne cherche pas les défauts tout seul et ne corrige rien : c'est l'œil de celui qui regarde. Les annotations restent gardées dans le navigateur, sur l'appareil.

## Ce qu'il faut savoir

- **Sans retouche, le crénage est celui de la version pure**, à la valeur près.
- **C'est plus lent que la version pure**, environ quatre fois. Une police de 320 signes prend à peu près 40 secondes, une police bourrée de ligatures plusieurs minutes. Pour de gros lots, la version Python reste la bonne adresse.
- **L'aperçu de Recipe est un aperçu.** Il ne regarde que les lettres du mot, et peut s'écarter de quelques millièmes. *Grandma's Recipe* et *Secret Sauce* peuvent aussi montrer une petite valeur que la vraie cuisson laissera à zéro. La cuisson a le dernier mot.
- **Le critique a ses limites.** Il juge si le crénage suit les formes, pas s'il est fort ou doux. Un maître sur dix n'a aucune étoile chez lui.
- Les polices à chasse fixe, les variables, les WOFF et celles qui portent une vieille table `kern` ressortent telles quelles, avec la raison.

## Pour modifier la page

Les sources sont dans [`source/`](source/), et ce qui a été décidé dans [`source/CONCEPTION.md`](source/CONCEPTION.md).

```
pip install -r outils/kern-lab/requirements.txt brotli pillow
python3 kern-lab/source/fabrique.py
python3 -m pytest kern-lab/source/tests
python3 kern-lab/source/tests/navigateur/essaie.py
```

La page de release a ses propres sources, dans [`release/source/`](release/source/). Ses figures et son tableau principal sont recalculés depuis l'épreuve, jamais recopiés :

```
python3 kern-lab/release/source/mesures.py TRAVAIL     # le dossier de l'entraînement, après l'épreuve et FontForge
python3 kern-lab/release/source/specimens.py TRAVAIL   # quatre polices crénées par un œil qui ne les connaît pas
python3 kern-lab/release/source/page.py                # écrit kern-lab/release/index.html
```

La marche à suivre complète est dans [`MARCHE-A-SUIVRE.md`](../MARCHE-A-SUIVRE.md), partie 9. La fabrique recopie la version pure telle quelle. Il faut la relancer après chaque changement de la version pure.

## Crédit

Kern-Lab est gratuit. On demande juste le crédit : **Kern Lab, Jonathan Kern, LaFleurStudio**. La page embarque des logiciels libres, listés dans [`LICENCES.txt`](LICENCES.txt).
