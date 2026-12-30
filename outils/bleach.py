# Toute la police d'un coup d'œil : chaque signe en noir sur blanc, avec son nom, 150 par planche.
#   python3 outils/bleach.py police.ttf dossier_sortie      puis : node outils/nevermind.js dossier_sortie/planche-0.html planche-0.png 2000
# Plus rapide que la loupe (in_bloom.py), pour vérifier qu'aucun signe n'a bougé après une refabrication. La loupe reste obligatoire.
import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

def planches(police, sortie, par=150):
    f = TTFont(police); G = f.getGlyphSet(); L = f['hmtx']; a, d = f['hhea'].ascent, f['hhea'].descent; os.makedirs(sortie, exist_ok=True); T = []
    for n in f.getGlyphOrder():
        p = SVGPathPen(G); G[n].draw(p); t = p.getCommands()
        if t and n != '.notdef': T.append((n, t, max(L[n][0], 1)))
    for k in range(0, len(T), par):
        h = '<meta charset="utf-8"><style>body{margin:8px;background:#fff;font:9px sans-serif;width:1980px}div{display:inline-block;margin:3px;text-align:center}svg{display:block;height:120px;margin:auto;overflow:visible}</style>'
        h += ''.join(f'<div><svg viewBox="0 {-a} {w} {a-d}"><path transform="scale(1,-1)" d="{t}"/></svg>{n}</div>' for n, t, w in T[k:k+par])
        open(os.path.join(sortie, f'planche-{k//par}.html'), 'w', encoding='utf-8').write(h)
    print(len(T), 'signes,', -(-len(T)//par), 'planches dans', sortie)

if __name__ == '__main__': planches(sys.argv[1], sys.argv[2])
