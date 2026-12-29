"""Les six graisses. Elles portent les noms des six saints patrons agenouillés sur la mosaïque de la Porte dorée, du plus ancien au plus récent.
On choisit la graisse avant d'importer le reste : MASSWERK=Veit python3 …  (Wenzel si on ne dit rien)."""
import os
#            classe, pierre T, remplage t, moulure G ; les mêmes pour les minuscules : TB, f_, GB
GRAISSES = {'Veit':      (200,  54, 19, 10,  46, 16,  9),
            'Sigismund': (300,  84, 27, 14,  70, 22, 12),
            'Ludmila':   (350, 104, 31, 16,  87, 26, 13),
            'Wenzel':    (400, 124, 36, 18, 104, 30, 15),
            'Adalbert':  (600, 148, 38, 20, 124, 32, 16),
            'Prokop':    (700, 172, 40, 22, 144, 33, 18)}
GRAISSE = os.environ.get('MASSWERK', 'Wenzel')
CLASSE, T, t, G, TB, f_, GB = GRAISSES[GRAISSE]
q_ = T/124                                   # combien de fois la pierre de Wenzel
def e_(x): """une barre, un trait de signe"""; return x*q_**.75
def c_(x): """la hauteur d'une corniche, d'une plinthe"""; return x*q_**.7
def k_(x): """la sculpture : une feuille, un bouton, un point"""; return x*q_**.4
def d_(x): """la saillie d'un socle, un médaillon"""; return x*q_**.4
def l_(h): """la demi-largeur d'une capitale : les grasses s'ouvrent un peu"""; return h+(.35 if T > 124 else .1)*(T-124)
def lb(h): """la même chose pour une minuscule"""; return h+(.35 if TB > 104 else .1)*(TB-104)
def jour(h, h0, e=T, e0=124): """ce qui reste de jour à côté du pilier, comparé à Wenzel"""; return min(1.15, (h-e)/(h0-e0))
GRAS = max(0, T-124)                         # de combien la pierre dépasse celle de Wenzel
MH, MX = 22+.46*(T-124), 18+.46*(TB-104)     # de combien l'axe d'une ogive reste sous la ligne : sa pointe dépasse à peine plus dans les grasses que dans les fines
