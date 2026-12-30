"""Toute la fabrique en une commande : python3 source/build_all.py  (sortie : fonts/ttf et fonts/woff2 ; un éclairage par processus)"""
import os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fabrique
if __name__ == '__main__':
    if sys.argv[1:2] == ['un']:
        for p in fabrique.Fonte(sys.argv[2]).ecrit(os.path.join(ICI, '..', 'fonts')): print(os.path.normpath(p), os.path.getsize(p))
    else:
        P = [subprocess.Popen([sys.executable, '-B', os.path.abspath(__file__), 'un', e]) for e in sys.argv[1:] or fabrique.ECLAIRAGES]
        sys.exit(max(p.wait() for p in P))
