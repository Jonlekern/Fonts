# Kern-Lab front end : ce qui a été décidé

La version pure (`outils/kern-lab/`) est un programme Python, pour qui a l'habitude et pour les agents IA. Ici, c'est la même cuisine avec une salle : une page web.

## Les règles

- **On ne touche pas à la version pure.** La page en embarque une copie exacte, et rien ne remonte dans l'autre sens.
- **Sans retouche, le crénage de la page est celui de la version pure**, à la valeur près. Un test le vérifie.
- **Les polices ne quittent pas l'appareil.** Aucun serveur, aucun appel au-dehors.
- Les mots de la cuisine sont en anglais, l'explication dessous est en français simple.
- Une police refusée l'est avec la vraie raison, et ressort intacte.
- Une retouche ne passe aux autres graisses que si on le demande.

## Les modes

| Mode | Ce qu'il fait |
|---|---|
| **Batch Cooking** | jusqu'à 150 polices. Full Auto : tout seul. Sous-Chef : il crène, puis montre où regarder, avec les valeurs. |
| **Recipe** | dix recettes et cinq curseurs ; le mot tapé se recalcule en direct. |
| **Chef** | il montre où ; les valeurs, on les pose à la main. |
| **Blind Tasting** | douze assiettes à l'aveugle, dont deux qui reviennent en douce. Il en sort une recette à soi. |
| **Family Dinner** | dans l'atelier : la graisse qui sort de la ligne des autres. |
| **Food Critic** | note la cohérence du crénage qu'une police porte déjà. |
| **Health Inspection** | le contrôle sanitaire : on entoure les défauts de dessin, lettre par lettre, et on sort un rapport. |

## Comment c'est fait

Trois façons étaient possibles : réécrire l'outil en JavaScript (deux outils à tenir d'accord, pour toujours), le faire tourner sur un serveur (les polices partiraient), ou faire tourner le vrai Python dans le navigateur. On a pris la troisième, avec Pyodide.

- `cuisine.py` : le pont. Il appelle la version pure de l'extérieur.
- `fourneau.js` : l'ouvrier, un Python par brûleur.
- `appli.js`, `style.css`, `page.html` : la salle.
- `fabrique.py` : range tout dans `kern-lab/`. Une seule commande.
- **Le fichier unique** se fabrique dans la page : elle se recopie avec ses deux paquets dedans. Il n'est donc pas rangé en double dans le dépôt.

**L'aperçu en direct** donne à la version pure les seules lettres du mot. Les valeurs sont presque toujours celles de la police entière (à 5 millièmes près sur ce qu'on a mesuré) ; la vraie cuisson a le dernier mot.

**La House Recipe** n'est pas un mélange de crénages : c'est un mélange des trois habitudes (part des paires, ampleur, profondeur). C'est donc un vrai style de Kern-Lab, qui se télécharge et marche aussi dans la version pure avec `--style`.

## Food Critic : d'où vient la note

L'œil refait le crénage de la police avec les habitudes de la police elle-même, puis on regarde si les deux vont ensemble (une corrélation, entre lettres). Essayé sur 107 polices de maîtres que l'œil n'avait jamais vues, intactes puis abîmées exprès :

| | 0 étoile | 1 | 2 | 3 |
|---|---|---|---|---|
| le maître, intact | 10 % | 15 % | 24 % | 50 % |
| le même, deux fois plus doux | 11 % | 20 % | 24 % | 45 % |
| le même, deux fois plus fort | 10 % | 17 % | 24 % | 49 % |
| ±12 millièmes au hasard | 20 % | 32 % | 25 % | 23 % |
| ±25 millièmes au hasard | 50 % | 48 % | 3 % | 0 % |
| trois paires sur dix oubliées | 36 % | 59 % | 5 % | 0 % |
| six paires sur dix oubliées | 100 % | 0 % | 0 % | 0 % |
| valeurs mélangées entre les paires | 100 % | 0 % | 0 % | 0 % |

La note juge si le crénage suit les formes, pas s'il est fort ou doux. Deux limites, écrites dans la page : un maître sur dix n'a aucune étoile, et le critique ne note jamais ce que Kern-Lab vient de cuire, puisque c'est le même œil.

## Health Inspection : ce qui a été décidé

Demandé et nommé par Johnny le 2 janvier 2027 (« appelons-le contrôle sanitaire »). Un onglet à part, le Food Critic garde ses étoiles.

- Les cercles sont en millièmes d'em, posés sur la police d'origine, et gardés dans le navigateur par nom et taille de fichier : une police modifiée repart sans cercle.
- Les signes sans touche (ligatures, variantes) sont passés en revue aussi. Chaque signe est dans un seul filtre ; une lettre accentuée est dans *Accents*, pas dans les majuscules.
- Un cercle se prend par son bord, pour pouvoir en poser un petit dans un grand. Grossi, glisser promène la lettre au lieu d'en changer.
- Le rapport est dessiné une seule fois (`feuilles`, dans `sante.js`) et sort par deux plumes, PDF et image. Le PDF est écrit à la main, sans bibliothèque.
- Pour une lettre composée, le rapport nomme ses pièces : le défaut se corrige dans la pièce.
- Le feutre bleu est gardé à part des cercles. Pour une IA, il montre une intention, pas un tracé à recopier.
- Au téléphone, la lettre prend tout l'écran (demande de Johnny) : un doigt change de lettre, ou dessine quand le feutre est pris.
