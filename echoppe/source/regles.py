"""Les règles d'Échoppe : les outils qui alternent, les capitales nues, le s long, les chiffres de tableau, les accents, le crénage."""
import numpy as np
import jeu

PORTEE = 6                       # jusqu'où une capitale se souvient de son dernier outil


def _cl(l): return '[' + ' '.join(l) + ']'


def _groupe(M, tol):
    g = []
    for i in range(len(M)):
        for h in g:
            if np.abs(M[h] - M[i]).max() <= tol: h.append(i); break
        else: g.append([i])
    return g


def code_kern(F):
    """Le crénage par familles : les lettres dont toute la ligne se ressemble vont ensemble ; la plus prudente décide."""
    if F.fea_kern: return F.fea_kern
    J = F.J; porte = {}
    for n in J.lettre:
        if J.sorte[n] == 'acc' or n in jeu.CHASSANTS or n.endswith('.tf'): continue
        porte.setdefault(J.corps[n], []).append(n)
    P = list(porte); M = F.E.crenage(P)
    gl = _groupe(M, 7); A = np.array([M[g].max(0) for g in gl]); gr = _groupe(A.T, 7); B = np.array([A[:, g].max(1) for g in gr]).T
    tous = [x for p in P for x in porte[p]]; cg = {x: i for i, g in enumerate(gl) for m in g for x in porte[P[m]]}; cd = {x: j for j, g in enumerate(gr) for m in g for x in porte[P[m]]}
    V = np.array([[B[cg[a], cd[b]] for b in tous] for a in tous]); pres = F.E.pres(tous); ex = {}
    for i, j in np.argwhere(pres + V < 20):
        a, b = tous[i], tous[j]
        if J.corps[a] != a or J.corps[b] != b: ex[a, b] = int(np.ceil(26 - pres[i, j]))
    L = [f'@G{i} = {_cl([x for m in g for x in porte[P[m]]])};' for i, g in enumerate(gl)] + [f'@D{j} = {_cl([x for m in g for x in porte[P[m]]])};' for j, g in enumerate(gr)]
    L.append('feature kern {')
    if ex: L += ['  # les accents qui se toucheraient', *(f'  pos {a} {b} {v};' for (a, b), v in sorted(ex.items()))]
    for i in range(len(gl)): L += [f'  pos @G{i} @D{j} {int(B[i, j])};' for j in range(len(gr)) if abs(B[i, j]) >= 5]
    L.append('} kern;'); F.fea_kern = '\n'.join(L); F.nb_kern = (len(gl), len(gr), len(ex)); return F.fea_kern


def code_fea(F):
    J = F.J; N = list(J.lettre); acc = [n for n in N if J.sorte[n] == 'acc' and n != 'caron.alt']; hauts = [m for m in acc if m not in jeu.DESSOUS]
    L = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;']
    L += ['feature ccmp {', f"  sub [i j]' {_cl(hauts)} by [dotlessi uni0237];", '} ccmp;']
    # Une capitale prend son second outil quand sa dernière apparition, dans les PORTEE signes d'avant, avait le premier.
    regles = []; toutes = N + ['space', 'uni00A0']
    for f in dict.fromkeys(J.famille.values()):
        un = [n for n in N if J.famille.get(n) == f and n + '.t2' in J.lettre]; vues = {n for n in N if J.famille.get(n) == f}
        L += [f'@U_{f} = {_cl(un)};', f'@V_{f} = {_cl([n + ".t2" for n in un])};', f'@R_{f} = {_cl([n for n in toutes if n not in vues])};']
        regles += [f"    sub @U_{f} {f'@R_{f} ' * d}@U_{f}' by @V_{f};" for d in range(PORTEE)]
    L += ['feature calt {', '  lookup OUTILS {', '    lookupflag IgnoreMarks;', *regles, '  } OUTILS;', '} calt;']
    deux = [n for n in N if n + '.t2' in J.lettre]; nues = [n for n in N if n + '.ss01' in J.lettre]
    L += ['feature ss01 {', '  featureNames { name "Plain capitals"; };', f'  sub {_cl(nues + [n + ".t2" for n in deux])} by {_cl([n + ".ss01" for n in nues + deux])};', '} ss01;']
    L += ['feature ss02 {', '  featureNames { name "Swap tools"; };', f'  sub {_cl(deux + [n + ".t2" for n in deux])} by {_cl([n + ".t2" for n in deux] + deux)};', '} ss02;']
    mins = [n for n in N if J.sorte[n] == 'min']
    L += ['lookup LONG {', "  ignore sub s' f, s' k;", f"  sub s' {_cl(mins)} by longs;", '} LONG;', 'feature ss03 {', '  featureNames { name "Long s"; };', '  lookup LONG;', '} ss03;', 'feature hist {', '  lookup LONG;', '} hist;']
    z4 = [n for n in N if n.endswith('.ss04')]; L += ['feature ss04 {', '  featureNames { name "Latin z"; };', f'  sub {_cl([n[:-5] for n in z4])} by {_cl(z4)};', '} ss04;']
    L += ['feature tnum {', f'  sub {_cl(jeu.CHIFFRES)} by {_cl([c + ".tf" for c in jeu.CHIFFRES])};', '} tnum;']
    # les accents posés à la volée
    for m in acc: L.append(f'markClass {m} <anchor 0 {round(jeu.YB if m in jeu.DESSOUS else jeu.YM)}> {"@BAS" if m in jeu.DESSOUS else "@HAUT"};')
    L.append('feature mark {')
    base = [n for n in N if J.corps[n] == n and J.sorte[n] in ('min', 'cap') and n not in ('i', 'j')]
    for n in base:
        l = n.split('.')[0]; x = jeu.milieu(l, J.lettre[n]) + F.E.pose[n][0]; y = jeu.YM + (jeu.MONTE if J.sorte[n] == 'cap' or l in ('b', 'd', 'f', 'h', 'k', 'l', 'longs', 'germandbls', 'hbar', 'dcroat', 'lslash', 'thorn', 'eth') else 60 if l == 't' else 0)
        L.append(f'  pos base {n} <anchor {round(x)} {round(y)}> mark @HAUT;')
    for n in [n for n in N if J.corps[n] == n and J.sorte[n] in ('min', 'cap') and n.split('.')[0] in jeu.BAS]:
        L.append(f'  pos base {n} <anchor {round(jeu.BAS[n.split(".")[0]] + F.E.pose[n][0])} {round(jeu.YB)}> mark @BAS;')
    L += ['} mark;', code_kern(F), 'table GDEF {', f'  GlyphClassDef {_cl([n for n in N if n not in acc] + ["space", "uni00A0"])}, , {_cl(acc)}, ;', '} GDEF;']
    return '\n'.join(L)
