"""Fabrique Fe3C en une commande : python3 source/build_all.py [Light Regular Bold]  : les deux familles, avec et sans rivets  (sortie : fonts/ttf et fonts/woff2)"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from lettres import GRAISSES
def une(k):
    import fabrique
    return fabrique.Fonte(*k).ecrit(os.path.join(ICI, '..', 'fonts'))
if __name__ == '__main__':
    with ProcessPoolExecutor() as ex:
        for ps in ex.map(une, [(s, r) for r in (True, False) for s in sys.argv[1:] or GRAISSES]):
            for p in ps: print(os.path.normpath(p), os.path.getsize(p))
