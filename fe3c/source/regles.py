"""Les règles OpenType : pieds courts (calt), crénage par familles, chiffres de tableau, capitales simples (ss01), accents posés à la volée."""
import numpy as np
import jeu
from signes import DESSOUS
def _cl(l): return '['+' '.join(l)+']'
def _groupe(M, tol):
    g = []
    for i in range(len(M)):
        for h in g:
            if np.abs(M[h]-M[i]).max() <= tol: h.append(i); break
        else: g.append([i])
    return g


def code_kern(J, E):
    porte = {}
    for n in J.forme:
        if J.sorte[n] == 'acc' or n in [jeu.nom(c) for c in jeu.CHASSANTS] or n.endswith('.tf'): continue
        porte.setdefault(J.corps[n], []).append(n)
    P = list(porte); M = E.crenage(P); gl = _groupe(M, 7); A = np.array([M[g].max(0) for g in gl]); gr = _groupe(A.T, 7); B = np.array([A[:, g].max(1) for g in gr]).T
    tous = [x for p in P for x in porte[p]]; cg = {x: i for i, g in enumerate(gl) for m in g for x in porte[P[m]]}; cd = {x: j for j, g in enumerate(gr) for m in g for x in porte[P[m]]}
    V = np.array([[B[cg[a], cd[b]] for b in tous] for a in tous]); pres = E.pres(tous); ex = {}
    for i, j in np.argwhere(pres+V < 30):
        a, b = tous[i], tous[j]
        if J.corps[a] != a or J.corps[b] != b: ex[a, b] = int(np.ceil(36-pres[i, j]))
    L = [f'@G{i} = {_cl([x for m in g for x in porte[P[m]]])};' for i, g in enumerate(gl)]+[f'@D{j} = {_cl([x for m in g for x in porte[P[m]]])};' for j, g in enumerate(gr)]+['feature kern {']
    L += [f'  pos {a} {b} {v};' for (a, b), v in sorted(ex.items())]
    for i in range(len(gl)): L += [f'  pos @G{i} @D{j} {int(B[i, j])};' for j in range(len(gr)) if abs(B[i, j]) >= 5]
    return '\n'.join(L+['} kern;'])


def code_fea(J, E):
    N = list(J.forme); acc = [n for n in N if J.sorte[n] == 'acc' and n not in ('caron.alt', 'caron.cap')]; bas = [jeu.nom(chr(m)) for m in DESSOUS]; O = lambda n: E.pose[n][0]
    L = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', f'lookup PIED {{ sub {_cl([a for a, _ in J.court])} by {_cl([b for _, b in J.court])}; }} PIED;', 'feature tnum {', f'  sub {_cl(jeu.CHIFFRES)} by {_cl([c+".tf" for c in jeu.CHIFFRES])};', '} tnum;']
    L += ['feature ss01 {', '  featureNames { name "Plain capitals"; name 3 1 0x40C "Capitales simples"; };', f'  sub {_cl([a for a, _ in J.simple])} by {_cl([b for _, b in J.simple])};', '} ss01;']                      # tout en simple, même en capitales
    L += ['feature calt {', '  lookupflag IgnoreMarks;', f"  sub {_cl([a for a, _ in J.court])}' lookup PIED {_cl(J.pieds)};", '} calt;']                                              # deux pieds face à face : le premier se fait court
    L += [f'markClass {m} <anchor 0 0> {"@BAS" if m in bas else "@HAUT"};' for m in acc]; L.append('feature mark {')
    for c in J.LETTRES:
        n = jeu.nom(c); L.append(f'  pos base {n} <anchor {round(J.haut[n]+O(n))} {J.yh[n]}> mark @HAUT;'); L.append(f'  pos base {n} <anchor {round(J.bas[n]+O(n))} {J.yb[n]}> mark @BAS;')
    for c, n in J.court:
        if '.' not in c and n in J.haut: k = 'AMR'.find(c) >= 0; L.append(f'  pos base {n} <anchor {round(J.haut[n]+O(n))} {jeu.YH[k]}> mark @HAUT;'); L.append(f'  pos base {n} <anchor {round(J.bas[n]+O(n))} {jeu.YB[k]}> mark @BAS;')
    L += ['} mark;', code_kern(J, E), 'table GDEF {', f'  GlyphClassDef {_cl([n for n in N if n not in acc]+["space", "uni00A0"])}, , {_cl(acc)}, ;', '} GDEF;']; return '\n'.join(L)
