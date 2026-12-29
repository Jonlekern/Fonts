"""Les règles OpenType : crénage par familles, chiffres de tableau (tnum), sans fleurons (ss01), accents posés à la volée (mark, ccmp)."""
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
    P = list(porte); M = E.crenage(P); gl = _groupe(M, 10); A = np.array([M[g].max(0) for g in gl]); gr = _groupe(A.T, 10); B = np.array([A[:, g].max(1) for g in gr]).T
    tous = [x for p in P for x in porte[p]]; cg = {x: i for i, g in enumerate(gl) for m in g for x in porte[P[m]]}; cd = {x: j for j, g in enumerate(gr) for m in g for x in porte[P[m]]}
    V = np.array([[B[cg[a], cd[b]] for b in tous] for a in tous]); pres = E.pres(tous); ex = {}
    for i, j in np.argwhere(pres+V < 40):
        a, b = tous[i], tous[j]
        if J.corps[a] != a or J.corps[b] != b: ex[a, b] = int(np.ceil(48-pres[i, j]))
    L = [f'@G{i} = {_cl([x for m in g for x in porte[P[m]]])};' for i, g in enumerate(gl)]+[f'@D{j} = {_cl([x for m in g for x in porte[P[m]]])};' for j, g in enumerate(gr)]+['feature kern {']
    L += [f'  pos {a} {b} {v};' for (a, b), v in sorted(ex.items())]
    for i in range(len(gl)): L += [f'  pos @G{i} @D{j} {int(B[i, j])};' for j in range(len(gr)) if abs(B[i, j]) >= 7]
    return '\n'.join(L+['} kern;'])


def code_fea(J, E):
    N = list(J.forme); acc = [n for n in N if J.sorte[n] == 'acc' and n != 'caron.alt']; bas = [jeu.nom(chr(m)) for m in DESSOUS]; O = lambda n: E.pose[n][0]; tf = [n[:-3] for n in N if n.endswith('.tf')]; nus = list(jeu.NUS)
    L = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', f'@DESSUS = {_cl([n for n in acc if n not in bas])};', f'@DESSOUS = {_cl(bas)};',
         'lookup POINT { sub iogonek by dotlessi uni0328; } POINT;', 'lookup PLACE { sub i by dotlessi; sub j by uni0237; '+' '.join(f'sub {n} by {n}.nu;' for n in nus)+' } PLACE;',
         'feature ccmp {', "  lookup UN { sub iogonek' lookup POINT @DESSUS; sub iogonek' lookup POINT @DESSOUS @DESSUS; } UN;", f"  lookup DEUX {{ sub [i j {' '.join(nus)}]' lookup PLACE @DESSUS; sub [i j {' '.join(nus)}]' lookup PLACE @DESSOUS @DESSUS; }} DEUX;", '} ccmp;',
         'feature ss01 {', '  featureNames { name "Without finials"; name 3 1 0x40C "Sans fleurons"; };', f'  sub {_cl(nus)} by {_cl([n+".nu" for n in nus])};', '} ss01;', 'feature tnum {', f'  sub {_cl(tf)} by {_cl([n+".tf" for n in tf])};', '} tnum;']
    L += [f'markClass {m} <anchor 0 0> {"@BAS" if m in bas else "@HAUT"};' for m in acc]; L.append('feature mark {')
    for n in J.haut: L.append(f'  pos base {n} <anchor {round(J.haut[n]+O(n))} {round(J.yh[n])}> mark @HAUT <anchor {round(J.bas[n]+O(n))} {min(0, round(J.forme[n].bounds[1]+22))}> mark @BAS;')
    L += ['} mark;', code_kern(J, E), 'table GDEF {', f'  GlyphClassDef {_cl([n for n in N if n not in acc]+["space", "uni00A0"])}, , {_cl(acc)}, ;', '} GDEF;']; return '\n'.join(L)
