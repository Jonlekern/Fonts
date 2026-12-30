"""Cherche où mettre l'ampoule dans chaque boîte, et l'écrit dans places.json : python3 source/places.py
melange : trois places par lettre, éloignées l'une de l'autre ; haut, bas : la meilleure place de ce côté."""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from math import hypot
from shapely.geometry import Point, box
import jeu
from lumiere import note, places, eclaire, BORD
from formes import H
ICI = os.path.dirname(os.path.abspath(__file__)); COTES = ('haut', 'bas')
# les places choisies à l'œil
MAIN = {'L': [(262, 560), (262, 230)], 'A': [(215, 120)], 'F': [(292, 170)], 'E': [(382, 400)], 'U': [(215, 640), (215, 205)], 'S': [(300, 576)], 'T': [(58, 520)], 'I': [(-86, 250)], 'O': [(215, 520), (215, 300)], 'D': [(205, 270)], 'R': [(188, 150)]}


def cherche(n):
    J = jeu.Jeu(); f, K = J.forme[n], J.boite[n]; x0, y0, x1, y1 = K.bounds
    if f.is_empty: c = ((x0+x1)/2, H/2); return n, {'melange': [c, (c[0], H*.74), (c[0], H*.26)], 'haut': (c[0], H*.8), 'bas': (c[0], H*.2)}
    b = f.bounds; P = places(f, K); I = K.buffer(-BORD); r = {}
    for a in P:
        s = note(f, K, a); dedans = b[0] < a[0] < b[2] and b[1] < a[1] < b[3]; e = eclaire(f, K, a); sort = e.distance(I.exterior) < 2
        r[a] = s+(.22 if dedans else 0)+(.10 if dedans and sort else 0)
    T = sorted(P, key=lambda a: (-r[a], a)); m = [tuple(a) for a in MAIN.get(n, [])]
    for loin in (230, 150, 90, 40):
        for a in T:
            if len(m) < 3 and all(hypot(a[0]-u, a[1]-v) > loin for u, v in m): m.append(a)
    R = {'melange': m[:3]}; h = y1-y0
    for c in COTES:
        d = {'haut': lambda a: (y1-a[1])/h, 'bas': lambda a: (a[1]-y0)/h}[c]
        for lim in (.36, .42, .5, 1):
            Q = [a for a in P if d(a) <= lim]
            if Q: break
        R[c] = max(Q, key=lambda a: (r[a]-.25*d(a), a))
    return n, R


if __name__ == '__main__':
    N = sys.argv[1:] or list(jeu.Jeu().lar); p = os.path.join(ICI, 'places.json'); D = json.load(open(p)) if os.path.exists(p) and sys.argv[1:] else {}
    with ProcessPoolExecutor() as ex: D |= dict(ex.map(cherche, N, chunksize=4))
    open(p, 'w').write('{\n'+',\n'.join(f'{json.dumps(n)}: {json.dumps(D[n])}' for n in D)+'\n}\n'); print(len(D))
