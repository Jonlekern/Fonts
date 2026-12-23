# Une planche d'essai : python3 source/planche.py sortie.png "TEXTE|TEXTE" [pente hauteur]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from fontTools.pens.recordingPen import RecordingPen
from glyphes import GLYPHES, nom_de, crenage_paire, APP


def polys(p):
    rp = RecordingPen(); p.draw(rp); out = []; cur = []
    for o, a in rp.value:
        if o == 'moveTo': cur = [a[0]]
        elif o == 'lineTo': cur.append(a[0])
        elif o == 'curveTo':
            p0 = cur[-1]
            for i in range(1, 13):
                t = i / 12; cur.append(tuple((1 - t) ** 3 * p0[k] + 3 * t * (1 - t) ** 2 * a[0][k] + 3 * t * t * (1 - t) * a[1][k] + t ** 3 * a[2][k] for k in (0, 1)))
        elif o == 'qCurveTo':
            p0 = cur[-1]
            for i in range(1, 9):
                t = i / 8; cur.append(tuple((1 - t) ** 2 * p0[k] + 2 * t * (1 - t) * a[0][k] + t * t * a[1][k] for k in (0, 1)))
        elif o == 'closePath': out.append(cur); cur = []
    return out


def aire(q):
    return sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))


def ligne(txt, s, K=3):
    x = 40; pos = []; prec = None
    for c in txt:
        n = nom_de(c)
        if n is None or n not in GLYPHES: continue
        p, ch = GLYPHES[n]
        if prec: x += crenage_paire(prec, n)
        pos.append((p, x)); x += ch; prec = n
    im = Image.new('L', (int((x + 40) * s * K), int(1200 * s * K)), 255); d = ImageDraw.Draw(im)
    for p, x0 in pos:
        ps = polys(p); ps.sort(key=lambda q: -abs(aire(q)))
        for q in ps:                      # l'extérieur tourne dans le sens des aiguilles (aire négative), les vides dans l'autre
            d.polygon([((x0 + a) * s * K, (930 - b) * s * K) for a, b in q], fill=0 if aire(q) < 0 else 255)
    return im.resize((im.size[0] // K, im.size[1] // K), Image.LANCZOS)


if __name__ == '__main__':
    rows = [ligne(t, float(os.environ.get('ECH', 0.3))) for t in sys.argv[2].split('|')]
    out = Image.new('L', (max(r.size[0] for r in rows), sum(r.size[1] for r in rows)), 255); y = 0
    for r in rows: out.paste(r, (0, y)); y += r.size[1]
    out.save(sys.argv[1])
