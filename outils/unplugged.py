# L'accueil, en léger : chaque police des cartes réduite aux seules lettres que la page affiche.
#   python3 outils/unplugged.py              (tout)
#   python3 outils/unplugged.py --largeurs   (seulement la largeur des noms)
#   python3 outils/unplugged.py --essai      (seulement la liste de la barre « Écris ton mot »)
# À relancer après chaque changement de carte (nouvelle police, nouveau nom, nouvel exemple).
# Les versions réduites vont dans shared/accueil/ ; index.html pointe dessus. Les pages des polices et les téléchargements gardent les fichiers complets.
import os, re, sys, glob, json, subprocess, socket, threading, http.server, functools, tempfile
from concurrent.futures import ProcessPoolExecutor
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.pens.boundsPen import BoundsPen
from html import unescape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'shared', 'accueil'); IDX = os.path.join(ROOT, 'index.html')
toujours = set(' 0123456789.,:;·–—-?!’\'"«»()')           # une marge : ponctuation et chiffres, pour qu'un petit changement de texte ne casse rien

def navigateur(script):
    """lance un petit serveur et le navigateur sur l'accueil, rend ce que le script a mesuré"""
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    class Silence(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Silence, directory=ROOT)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory() as td:
        f = os.path.join(td, 't.json')
        subprocess.run(['node', os.path.join(ROOT, 'outils', script), f, f'http://127.0.0.1:{port}/'], check=True)
        srv.shutdown(); return json.load(open(f))

def textes():
    """{pile de polices|graisse|style: caractères}"""
    return navigateur('unplugged-textes.js')

def largeurs():
    """écrit dans chaque carte la largeur de son nom (--l) : sur téléphone, la feuille de style en tire la bonne taille tout de suite, avant que la police arrive.
    Et le réglage du sous-titre (--e) : dans la police d'attente, il prend déjà la place de la vraie, donc la page ne saute pas"""
    L = navigateur('unplugged-largeurs.js'); html = open(IDX).read()
    for classe, var, k in (('name', '--l', 0), ('sample', '--e', 2)):
        i = iter(L)
        def pose(m):
            r = next(i); assert r[k] == unescape(m[3]).strip(), (r[k], m[3]); return f'{m[1]}{var}:{r[k+1]:.3f};{m[2]}{m[3]}'
        html, n = re.subn(rf'(<div class="{classe}[^"]*" style=")(?:{var}:-?[\d.]+;)?([^>]*>)([^<]+)', pose, html); assert n == len(L), (classe, n, len(L))
    open(IDX, 'w').write(html); print('cartes mesurées :', n)

def source(url):
    """le fichier complet derrière une url de l'accueil (complet ou déjà réduit)"""
    if url.startswith('shared/accueil/'):
        c = glob.glob(os.path.join(glob.escape(ROOT), '*', 'fonts', 'woff2', glob.escape(os.path.basename(url))))
        assert len(c) == 1, ('source introuvable', url, c); return os.path.relpath(c[0], ROOT)
    return url

def textes_de(html, fam):
    """les textes que l'accueil écrit dans cette police (nom et sous-titre de sa carte)"""
    return [t for t in re.findall(r"font-family:'" + re.escape(fam) + r"'[^\"]*\">([^<]+)<", html) if t.strip()]

def glyphes_vus(chemin, textes):
    """Police à variantes automatiques (calt) : les glyphes que ces textes affichent vraiment.
    Si un retour à la ligne relance les variantes, la lettre retombe sur une variante gardée : rien ne manque à l'écran."""
    import io, uharfbuzz as hb
    t = TTFont(chemin); t.flavor = None; b = io.BytesIO(); t.save(b)
    font = hb.Font(hb.Face(b.getvalue())); ordre = t.getGlyphOrder(); vus = set()
    for x in textes:
        buf = hb.Buffer(); buf.add_str(x); buf.guess_segment_properties(); hb.shape(font, buf)
        vus |= {ordre[g.codepoint] for g in buf.glyph_infos}
    return vus

# ---- la barre « Écris ton mot » : chaque carte écrit le mot dans la police complète de son titre ----
PAQUETS = ['esai ', 'nrtl', 'uodc', 'mpvg', 'fbhq', 'yxjz', 'kwéè', 'àêçô', 'ùûâî', 'ïëüö', 'äœæß', 'ESAI', 'NRTL', 'UODC', 'MPVG', 'FBHQ', 'YXJZ', 'KWÉÈ', 'ÀÊÇÔ', 'ÙÛÂÎ', 'ÏËÜÖ', 'ÄŒÆ', '0123', '4567', '89.,', "’'-!", '?:;&', '()«»', '+/=%', '€@°·', '–—“”…']

def plage(codes):
    """[32, 33, 34, 65] → « U+20-22,U+41 »"""
    L = []
    for c in sorted(codes):
        if L and c == L[-1][1] + 1: L[-1][1] = c
        else: L.append([c, c])
    return ','.join(f'U+{a:X}' + (f'-{b:X}' if b > a else '') for a, b in L)

def paquet(a):
    """une police en images réduite à quelques signes, sans ses variantes automatiques (elles ne marchent pas d'un paquet à l'autre)"""
    src, dst, signes = a; o = subset.Options(); o.layout_features = []; o.notdef_outline = True; o.flavor = 'woff2'; f = TTFont(src, recalcTimestamp=False)
    s = subset.Subsetter(o); s.populate(unicodes=[ord(c) for c in signes]); s.subset(f); subset.save_font(f, dst, o)

def essais():
    """écrit shared/accueil/essai.json : pour chaque carte, la police complète de son titre, les signes qu'elle a et la hauteur de ses capitales (pour que les mots aient tous la même taille à l'œil).
    Une police en images pèse plusieurs mégaoctets : elle est coupée en petits paquets de lettres (shared/accueil/essai/), et la page ne charge que ceux du mot."""
    html = open(IDX, encoding='utf-8').read(); dos = os.path.join(OUT, 'essai'); os.makedirs(dos, exist_ok=True); D = {}; gardes = {}
    faces = [(m[1], m[2], m[3], html.rfind('@supports', 0, m.start()) > html.rfind('\n', 0, m.start())) for m in re.finditer(r'@font-face\{font-family:"([^"]+)";([^}]*?)src:url\(([^)]+)\)', html)]
    def coupe(src, nom, signes): gardes[nom] = (os.path.join(ROOT, src), os.path.join(dos, nom), signes); return [f'shared/accueil/essai/{nom}', plage([ord(c) for c in signes])]
    for carte, style in re.findall(r'<a class="font-card" href="([^"/]+)/".*?<div class="name[^"]*" style="([^"]*)"', html, re.S):
        fam = re.search(r"font-family:'([^']+)'", style)[1]; w = int((re.search(r'font-weight:(\d+)', style) or [0, 400])[1]); d = {}
        for moz in (False, True):
            L = [(p, u) for n, p, u, m in faces if n == fam and m == moz]
            if not L: continue
            def ecart(x):
                g = re.search(r'font-weight:(\d+)(?: (\d+))?', x[0])
                return 0 if not g or (g[2] and int(g[1]) <= w <= int(g[2])) else abs(int(g[1]) - w)
            pose, url = min(L, key=ecart); src = source(url).replace('-Apercu.', '-Regular.'); f = TTFont(os.path.join(ROOT, src)); c = f.getBestCmap(); base = os.path.basename(src)[:-6]
            if any(k in f for k in ('sbix', 'CBDT', 'SVG ')) and os.path.getsize(os.path.join(ROOT, src)) > 1e6:
                lots = [''.join(x for x in p if ord(x) in c) for p in PAQUETS]; lots = [''.join(lots)] if moz else [x for x in lots if x]
                F = [coupe(src, f'{base}-{i:02d}.woff2', x) for i, x in enumerate(lots, 1)]
            else: F = [[src, plage(k for k in c if k >= 32 and not 0xE000 <= k <= 0xF8FF)]]
            if moz: d['moz'] = F; continue
            g = re.search(r'font-weight:([\d ]+)', pose); gs = f.getGlyphSet()
            b = BoundsPen(gs); gs[c[ord('H')]].draw(b); h = b.bounds[3] if b.bounds else f['OS/2'].sCapHeight
            d.update(w=g[1] if g else '400', h=round(h / f['head'].unitsPerEm, 3), faces=F)
        D[carte] = d
    with ProcessPoolExecutor(4) as ex: list(ex.map(paquet, gardes.values()))
    for n in set(os.listdir(dos)) - set(gardes): os.remove(os.path.join(dos, n))
    with open(os.path.join(OUT, 'essai.json'), 'w', encoding='utf-8') as s: s.write('{\n' + ',\n'.join(f'{json.dumps(k)}:{json.dumps(v, separators=(",", ":"))}' for k, v in D.items()) + '\n}\n')
    print(f'barre de test : {len(D)} polices, {len(gardes)} paquets, {sum(os.path.getsize(os.path.join(dos, n)) for n in gardes)/1e6:.1f} Mo')

def main():
    html = open(IDX).read(); T = textes(); os.makedirs(OUT, exist_ok=True)
    faces = re.findall(r'@font-face\{font-family:"([^"]+)";[^}]*?src:url\(([^)]+)\)', html)
    avant = apres = 0; fait = {}
    for fam, url in faces:
        src = source(url)
        chars = set(toujours)
        for k, v in T.items():
            pile = [x.strip().strip('"\'') for x in k.split('|')[0].split(',')]
            if fam in pile: chars |= set(v)
        chars |= {c.upper() for c in chars} | {c.lower() for c in chars}
        dst = os.path.join(OUT, os.path.basename(src))
        if dst not in fait:
            f = TTFont(os.path.join(ROOT, src)); n0 = os.path.getsize(os.path.join(ROOT, src))
            o = subset.Options(); o.layout_features = ['*']; o.name_IDs = ['*']; o.name_languages = ['*']; o.notdef_outline = True; o.glyph_names = True; o.flavor = 'woff2'; o.drop_tables = []
            images = any(k in f for k in ('sbix', 'CBDT', 'SVG '))
            if images and 'GSUB' in f and textes_de(html, fam):
                # police en images, avec des variantes de chaque lettre : on ne garde que les variantes que l'accueil montre
                vus = glyphes_vus(os.path.join(ROOT, src), textes_de(html, fam))
                o.layout_closure = False
                juste = set(''.join(textes_de(html, fam))) | {' '}          # sans marge : chaque lettre en trop pèse plusieurs kilo-octets
                s = subset.Subsetter(o); s.populate(unicodes=[ord(c) for c in juste], glyphs=sorted(vus)); s.subset(f)
            else:
                s = subset.Subsetter(o); s.populate(unicodes=[ord(c) for c in chars]); s.subset(f)
            subset.save_font(f, dst, o); n1 = os.path.getsize(dst); fait[dst] = 1
            if n1 >= n0:                                      # rien à gagner : on garde le fichier complet
                os.remove(dst); n1 = n0; dst_url = src
            else: dst_url = os.path.relpath(dst, ROOT)
            avant += n0; apres += n1; fait[dst] = dst_url
            print(f'{n0/1e3:7.0f} Ko → {n1/1e3:6.0f} Ko  {len(chars):3d} car.  {src}')
        html = html.replace(f'src:url({url})', f'src:url({fait[dst]})')
    open(IDX, 'w').write(html); largeurs(); essais()
    print(f'polices de l\'accueil : {avant/1e6:.2f} Mo → {apres/1e6:.2f} Mo')

if __name__ == '__main__': largeurs() if '--largeurs' in sys.argv else essais() if '--essai' in sys.argv else main()
