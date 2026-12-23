# Fabrique toute la famille Nacho Display, en une commande : python3 source/build_all.py
# Sortie : fonts/variable (Italique + Hauteur), fonts/ttf (Regular, Italic), fonts/woff2.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fabrique

SORTIE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts')
v = fabrique.variable(SORTIE); print(os.path.basename(v))
for x in fabrique.fixes(SORTIE, v): print(os.path.basename(x))
