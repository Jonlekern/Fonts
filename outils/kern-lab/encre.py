"""
L'encre en deux dimensions : le vrai blanc entre deux signes.

Les profils de l'œil (38 bandes, voir oeil.py) suffisent à juger un crénage,
pas à dire si deux signes se touchent : un accent passe par-dessus la lettre
voisine, une queue passe dessous. Ici on mesure la distance entre les contours
eux-mêmes, avec shapely.

    de_l_encre = Encre(vue, police.getGlyphSet())
    de_l_encre.blanc(i, j)                        le blanc entre le signe i et le signe j qui le suit
    de_l_encre.qui_se_cognent(crenage, alerte)    les paires dont le blanc est sous l'alerte
    de_l_encre.le_plus_petit_blanc(crenage, paires)  la paire la plus proche, et son blanc
    de_l_encre.part_qui_se_touche(signes, alerte) la part des paires qui se touchent sans crénage
    de_l_encre.blanc_sans_accents(i, j, ...)      le même blanc, les deux lettres mises à nu
"""
import numpy as np
from shapely import affinity
from shapely.geometry import MultiLineString

import oeil

BLANC_QUI_COGNE = 0.06  # en fûts à fût : sous ce blanc, deux signes se cognent…
BLANC_QUI_COGNE_MAX = 10  # … sans jamais dépasser 10 millièmes de cadratin
BANDES_VOISINES = 3  # deux signes peuvent se toucher de biais : on regarde aussi trois bandes plus haut et plus bas


def alerte(vue, unite):
    """Le blanc sous lequel deux signes se cognent, en unités de la police.
    `unite` : un millième de cadratin, en unités de la police."""
    return min(BLANC_QUI_COGNE * vue["d"], BLANC_QUI_COGNE_MAX * unite)


def _decalage_du_meme_contour(contour, parmi):
    """De combien `contour` est décalé vers la droite quand on le retrouve
    parmi d'autres contours (même largeur, même hauteur, même niveau, à deux
    unités près). None si on ne le retrouve pas."""
    x0, y0, x1, y1 = oeil.bornes([contour])
    for candidat in parmi:
        a0, b0, a1, b1 = oeil.bornes([candidat])
        if max(abs((a1 - a0) - (x1 - x0)), abs(b0 - y0), abs(b1 - y1)) <= 2:
            return float(a0 - x0)
    return None


class Encre:
    """L'encre des signes d'une vue (oeil.regarde), prête à être mesurée."""

    def __init__(self, vue, jeu_de_glyphes):
        self.vue = vue
        self.jeu_de_glyphes = jeu_de_glyphes
        self.dessins = {}
        self.nues = {}

        # Le plus petit écart que montrent les profils entre deux signes posés
        # côte à côte. Il ne sert qu'à choisir les paires qui valent une vraie
        # mesure : les autres sont trop loin l'une de l'autre pour se toucher.
        droite = np.where(np.isnan(vue["D"]), np.inf, vue["D"])
        gauche = np.where(np.isnan(vue["G"]), np.inf, vue["G"])
        nombre = len(vue["noms"])
        self.d_apres_les_profils = np.full((nombre, nombre), np.inf)
        for decalage in range(-BANDES_VOISINES, BANDES_VOISINES + 1):
            a = droite[:, max(0, decalage): oeil.NB_BANDES + min(0, decalage)]
            b = gauche[:, max(0, -decalage): oeil.NB_BANDES + min(0, -decalage)]
            for i in range(nombre):
                self.d_apres_les_profils[i] = np.minimum(
                    self.d_apres_les_profils[i], (a[i][None, :] + b).min(axis=1)
                )

    def blanc(self, i, j, crenage=0.0):
        """Le blanc entre l'encre du signe i et celle du signe j qui le suit,
        en unités de la police. Zéro : les deux encres se touchent."""
        for g in (i, j):
            if g not in self.dessins:
                self.dessins[g] = MultiLineString(oeil.contour(self.jeu_de_glyphes, self.vue["noms"][g]))
        return self.dessins[i].distance(
            affinity.translate(self.dessins[j], float(self.vue["adv"][i] + crenage))
        )

    def qui_se_cognent(self, crenage, seuil, parmi=None):
        """Les paires (i, j) dont le blanc, une fois le crénage posé, est sous
        le seuil. `crenage` : une matrice signe × signe, en unités ; `parmi` :
        les paires à regarder (toutes par défaut)."""
        suspectes = self.d_apres_les_profils + crenage < seuil + 0.1 * self.vue["d"]
        if parmi is not None:
            suspectes &= parmi
        return [
            (int(i), int(j))
            for i, j in np.argwhere(suspectes)
            if self.blanc(i, j, crenage[i, j]) < seuil
        ]

    def bords(self, g):
        """Le bord gauche et le bord droit de l'encre du signe g, en unités de
        la police, comptés depuis son origine."""
        if g not in self.dessins:
            self.dessins[g] = MultiLineString(oeil.contour(self.jeu_de_glyphes, self.vue["noms"][g]))
        gauche, _, droite, _ = self.dessins[g].bounds
        return gauche, droite

    def qui_se_frolent(self, crenage, seuil, paires):
        """Parmi ces paires (i, j), celles dont le blanc, une fois le crénage
        posé, est sous le seuil.

        Même question que qui_se_cognent, mais le premier tri se fait sur les
        bords de l'encre et non sur les profils : il ne rate rien. Les profils
        voient plus loin l'une de l'autre qu'elles ne sont deux diagonales qui
        se rejoignent sur la ligne de base (la jambe du R et le pied du A). Ce
        tri-ci mesure davantage de paires : à garder pour une liste courte."""
        chasses = self.vue["adv"]
        resultat = []
        for i, j in paires:
            i, j = int(i), int(j)
            valeur = float(crenage[i, j])
            entre_les_bords = chasses[i] + valeur + self.bords(j)[0] - self.bords(i)[1]
            if entre_les_bords < seuil and self.blanc(i, j, valeur) < seuil:
                resultat.append((i, j))
        return resultat

    def le_plus_petit_blanc(self, crenage, paires):
        """Parmi ces paires (i, j), celle dont le blanc, une fois le crénage
        posé, est le plus petit : (ce blanc, la paire). (None, None) s'il n'y a
        aucune paire.

        Le blanc entre les bords des deux encres ne dépasse jamais leur vrai
        blanc : on mesure d'abord les paires dont les bords sont le plus près,
        et l'on s'arrête dès que les bords seuls sont plus loin l'un de l'autre
        que le plus petit blanc déjà trouvé."""
        chasses = self.vue["adv"]
        candidates = []
        for i, j in paires:
            i, j = int(i), int(j)
            valeur = float(crenage[i, j])
            candidates.append((chasses[i] + valeur + self.bords(j)[0] - self.bords(i)[1], i, j, valeur))
        le_plus_petit, paire = None, None
        for entre_les_bords, i, j, valeur in sorted(candidates):
            if le_plus_petit is not None and entre_les_bords >= le_plus_petit:
                break
            blanc = self.blanc(i, j, valeur)
            if le_plus_petit is None or blanc < le_plus_petit:
                le_plus_petit, paire = blanc, (i, j)
        return le_plus_petit, paire

    def part_qui_se_touche(self, signes, seuil):
        """Parmi les paires faites de ces signes, la part de celles dont
        l'encre se touche sans aucun crénage. Un signe suivi de lui-même ne
        compte pas."""
        paires = touchent = 0
        for i in signes:
            for j in signes:
                if i == j:
                    continue
                paires += 1
                if self.d_apres_les_profils[i, j] < seuil + 0.1 * self.vue["d"] and self.blanc(i, j) < seuil:
                    touchent += 1
        return touchent / paires if paires else 0.0

    def lettre_nue(self, g, nue):
        """Le dessin de la lettre nue `nue`, posé là où elle se trouve dans la
        lettre accentuée `g` (un ï est souvent plus large que son i : le fût
        n'y est pas à la même place)."""
        if (g, nue) not in self.nues:
            accentuee = oeil.contour(self.jeu_de_glyphes, self.vue["noms"][g])
            contours = oeil.contour(self.jeu_de_glyphes, self.vue["noms"][nue])
            # On cherche dans la lettre accentuée un contour de la lettre nue,
            # du plus grand au plus petit. Si l'accent est soudé à la lettre
            # (ç, ą), on n'en retrouve aucun : les deux lettres sont alors
            # posées au même endroit.
            decalage = 0.0
            for contour in sorted(contours, key=lambda c: -np.ptp(c[:, 0]) * np.ptp(c[:, 1])):
                trouve = _decalage_du_meme_contour(contour, accentuee)
                if trouve is not None:
                    decalage = trouve
                    break
            self.nues[(g, nue)] = affinity.translate(MultiLineString(contours), decalage)
        return self.nues[(g, nue)]

    def blanc_sans_accents(self, i, j, nue_i, nue_j, crenage=0.0):
        """Le blanc entre les signes i et j une fois chacun remplacé par sa
        lettre nue (`nue_i`, `nue_j` : leurs numéros dans la vue), sans que
        rien d'autre ne bouge."""
        return self.lettre_nue(i, nue_i).distance(
            affinity.translate(self.lettre_nue(j, nue_j), float(self.vue["adv"][i] + crenage))
        )
