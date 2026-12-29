"""Toute la fabrique en une commande : python3 source/build_all.py  (sortie : fonts/ttf et fonts/woff2 ; une graisse par processus)"""
import os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from graisses import GRAISSES
if __name__ == '__main__':
    if sys.argv[1:2] == ['une']:
        import fabrique
        for p in fabrique.Fonte().ecrit(os.path.join(ICI, '..', 'fonts')): print(os.path.normpath(p), os.path.getsize(p))
    else:
        P = [subprocess.Popen([sys.executable, '-B', os.path.abspath(__file__), 'une'], env=dict(os.environ, MASSWERK=g)) for g in sys.argv[1:] or GRAISSES]
        sys.exit(max(p.wait() for p in P))
