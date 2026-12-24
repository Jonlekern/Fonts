#!/usr/bin/env python3
"""Les six fontes, dans l'ordre de la planche : nom de famille, module et classe de la structure."""
import importlib

SIX = [('mutz', 'Mutz', 'lettres', 'Mutz'),
       ('waggis', 'Waggis', 'lettres', 'Waggis'),
       ('altidante', 'Alti Dante', 'lettres', 'AltiDante'),
       ('vreneli', 'Vreneli', 'vreneli', 'Vreneli'),
       ('pingu', 'Pingu', 'pingu', 'Pingu'),
       ('globi', 'Globi', 'globi', 'Globi')]
CLES = [s[0] for s in SIX]
FAMILLE = {s[0]: s[1] for s in SIX}


def structure(cle):
    """La structure d'une fonte, prête à dessiner."""
    for c, _, module, classe in SIX:
        if c == cle:
            return getattr(importlib.import_module(module), classe)()
    raise KeyError(cle)
