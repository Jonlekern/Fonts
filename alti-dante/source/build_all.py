#!/usr/bin/env python3
"""Fabrique Alti Dante, en une commande :

  python3 source/build_all.py

Sortie : fonts/ttf et fonts/woff2 (la fonte en couleur, puis une fonte par plaque).

Le moteur est le même pour les six fontes de la série (Alti Dante, Mutz, Waggis, Vreneli, Pingu, Globi) : la clé choisit la famille.
La première fabrication est longue (chaque forme est passée à l'encre). Les formes encrées sont gardées dans
source/cache/, qui ne va pas dans le dépôt : les fois suivantes prennent une minute.
"""
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.dont_write_bytecode = True
from fabrique import Fabrique

CLE = 'altidante'

if __name__ == '__main__':
    Fabrique(CLE).tout(os.path.normpath(os.path.join(ICI, '..', 'fonts')))
