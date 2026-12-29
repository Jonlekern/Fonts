"""Fabrique Toteninsel en une commande : python3 source/build_all.py [Thin Light Regular Bold Black]  (sortie : fonts/ttf et fonts/woff2)"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from lettres import GRAISSES
def une(style):
    import fabrique
    return fabrique.Fonte(style).ecrit(os.path.join(ICI, '..', 'fonts'))
if __name__ == '__main__':
    with ProcessPoolExecutor() as ex:
        for ps in ex.map(une, sys.argv[1:] or list(GRAISSES)):
            for p in ps: print(os.path.normpath(p), os.path.getsize(p))
