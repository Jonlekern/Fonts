"""Les règles OpenType : pieds droits (calt), crénage par familles, chiffres de tableau, tout au calme (ss01), accents posés à la volée."""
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
    for i, j in np.argwhere(pres+V < 44):
        a, b = tous[i], tous[j]
        if J.corps[a] != a or J.corps[b] != b: ex[a, b] = int(np.ceil(52-pres[i, j]))
    L = [f'@G{i} = {_cl([x for m in g for x in porte[P[m]]])};' for i, g in enumerate(gl)]+[f'@D{j} = {_cl([x for m in g for x in porte[P[m]]])};' for j, g in enumerate(gr)]+['feature kern {']
    L += [f'  pos {a} {b} {v};' for (a, b), v in sorted(ex.items())]
    for i in range(len(gl)): L += [f'  pos @G{i} @D{j} {int(B[i, j])};' for j in range(len(gr)) if abs(B[i, j]) >= 7]
    return '\n'.join(L+['} kern;'])


def code_calt(J):
    """deux crosses de pied face à face laissent un trou : la première patte se fait droite (RA, AA, AJ), ou la seconde quand la première est la lettre même (LA, QA)"""
    B = J.corps; P = J.pieds; d = [(n, v['d']) for n, v in P.items()]; g = [(n, v['g']) for n, v in P.items() if 'g' in v]+[(v['d'], v['gd']) for v in P.values() if 'gd' in v]
    gauche = [n for n in J.forme if n in P and 'g' in P[n] or n in ('AE', 'ae', 'J', 'j', 'uni0237')]; droite = [n for n in J.forme if (B[n] in 'LlQq' or n in ('Lslash', 'lslash')) and J.sorte[n] == 'cap']
    return [f'lookup PIED_D {{ sub {_cl([a for a, _ in d])} by {_cl([b for _, b in d])}; }} PIED_D;', f'lookup PIED_G {{ sub {_cl([a for a, _ in g])} by {_cl([b for _, b in g])}; }} PIED_G;',
            'feature calt {', '  lookup UN { lookupflag IgnoreMarks;', f"    sub {_cl([a for a, _ in d])}' lookup PIED_D {_cl(gauche)};", '  } UN;', '  lookup DEUX { lookupflag IgnoreMarks;', f"    sub {_cl(droite)} {_cl([a for a, _ in g])}' lookup PIED_G;", '  } DEUX;', '} calt;']


def code_fea(J, E):
    N = list(J.forme); acc = [n for n in N if J.sorte[n] == 'acc' and n not in ('caron.alt', 'caron.cap')]; bas = [jeu.nom(chr(m)) for m in DESSOUS]; O = lambda n: E.pose[n][0]; tf = [n[:-3] for n in N if n.endswith('.tf')]
    c = J.calme+[(a+'.tf', b+'.tf') for a, b in J.calme if a in tf]
    L = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'feature ss01 {', '  featureNames { name "Without gold"; name 3 1 0x40C "Sans or"; };', f'  sub {_cl([a for a, _ in c])} by {_cl([b for _, b in c])};', '} ss01;', 'feature tnum {', f'  sub {_cl(tf)} by {_cl([n+".tf" for n in tf])};', '} tnum;', *code_calt(J)]
    L += [f'markClass {m} <anchor 0 0> {"@BAS" if m in bas else "@HAUT"};' for m in acc]; L.append('feature mark {')
    for n in [n for n in J.haut]: L.append(f'  pos base {n} <anchor {round(J.haut[n]+O(n))} {round(jeu.YH)}> mark @HAUT;'); L.append(f'  pos base {n} <anchor {round(J.bas[n]+O(n))} {jeu.YB}> mark @BAS;')
    L += ['} mark;', code_kern(J, E), 'table GDEF {', f'  GlyphClassDef {_cl([n for n in N if n not in acc]+["space", "uni00A0"])}, , {_cl(acc)}, ;', '} GDEF;']; return '\n'.join(L)
