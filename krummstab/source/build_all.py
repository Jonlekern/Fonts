#!/usr/bin/env python3
"""Refait toute la police : python3 -B build_all.py [dossier de sortie]"""
import os, sys, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fabrique

if __name__ == '__main__':
    t = time.time(); sortie = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', 'fonts')
    F = fabrique.Fonte(); print(len(F.ordre), 'glyphes', round(time.time() - t, 1), 's')
    v = fabrique.variable(F, sortie); print(v, os.path.getsize(v) // 1024, 'Ko, crénage par familles', F.nb_kern, 'et', len(F.exceptions), 'exceptions')
    for p in fabrique.fixes(sortie, v): print(p, os.path.getsize(p) // 1024, 'Ko')
    print(round(time.time() - t, 1), 's')
