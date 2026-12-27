"""Fabrique Doublure en une commande : python3 source/build_all.py  (sortie : fonts/ttf et fonts/woff2)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fabrique
if __name__ == '__main__':
    for p in fabrique.Fonte().tout(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts')): print(os.path.normpath(p), os.path.getsize(p))
