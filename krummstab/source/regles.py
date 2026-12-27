"""Les règles de Krummstab : la lettre qui ouvre la phrase, les capitales sobres, le tréma, les formes de manuscrit, le s long, les accents, le crénage."""
import numpy as np
import jeu, signes, espace

ABREV = ['M', 'Mme', 'Mlle', 'MM', 'Dr', 'Pr', 'St', 'Ste', 'Me', 'etc', 'cf', 'vol', 'chap', 'env', 'usw', 'bzw', 'ca', 'Nr', 'Fr', 'Hr', 'Prof', 'Str', 'vgl', 'evtl', 'inkl', 'Mr', 'Mrs', 'Ms', 'vs', 'No', 'Sig', 'Dott', 'ecc', 'pag']
# les langues où deux points sur une lettre ne sont pas un e : elles gardent leurs points
POINTS = ('ESP', 'CAT', 'PTG', 'TRK', 'AZE', 'NLD', 'FIN', 'ETI', 'HUN', 'SKY')


def _cl(l): return '[' + ' '.join(l) + ']'


def familles(F):
    """Le crénage par familles : les lettres dont toute la ligne se ressemble vont ensemble ; la plus prudente décide."""
    P = F.porteurs; n = len(P); M = np.zeros((n, n)); ix = {m: i for i, m in enumerate(P)}
    for (a, b), v in F.kern.items(): M[ix[a], ix[b]] = v
    def groupe(M, tol=7):
        g = []
        for i in range(len(M)):
            for h in g:
                if np.abs(M[h] - M[i]).max() <= tol: h.append(i); break
            else: g.append([i])
        return g
    gl = groupe(M); A = np.array([M[g].max(0) for g in gl]); gr = groupe(A.T); B = np.array([A[:, g].max(1) for g in gr]).T
    return [[P[i] for i in g] for g in gl], [[P[i] for i in g] for g in gr], B


def code_kern(F):
    if F.fea_kern is None:
        porte = {}
        for n in F.R:
            if n in F.marques or n in jeu.CHASSANTS or n.endswith('.tf'): continue
            porte.setdefault(F.corps[n], []).append(n)
        gl, gr, B = familles(F); L = []
        L += [f'@G{i} = {_cl([x for m in g for x in porte[m]])};' for i, g in enumerate(gl)] + [f'@D{j} = {_cl([x for m in g for x in porte[m]])};' for j, g in enumerate(gr)]
        cg = {x: i for i, g in enumerate(gl) for m in g for x in porte[m]}; cd = {x: j for j, g in enumerate(gr) for m in g for x in porte[m]}
        F.exceptions = F.E.accents([x for m in F.porteurs for x in porte[m]], lambda a, b: int(B[cg[a], cd[b]]) if abs(B[cg[a], cd[b]]) >= 5 else 0)
        L.append('feature kern {')
        L += ['  # les accents qui se toucheraient', *(f'  pos {a} {b} {v};' for (a, b), v in sorted(F.exceptions.items()))] if F.exceptions else []
        for i in range(len(gl)): L += [f'  pos @G{i} @D{j} {int(B[i, j])};' for j in range(len(gr)) if abs(B[i, j]) >= 5]
        lettres = [x for m in F.porteurs for x in porte[m]]; av, ap = F.E.mots(lettres)
        L += ['  # entre deux mots', *(f'  enum pos [space uni00A0] {_cl(l)} {v};' for v, l in sorted(av.items())), *(f'  enum pos {_cl(l)} [space uni00A0] {v};' for v, l in sorted(ap.items()))]
        L.append('} kern;'); F.fea_kern = '\n'.join(L); F.nb_kern = (len(gl), len(gr))
    return F.fea_kern


def code_fea(F, k):
    R = F.R; N = list(R)
    base = lambda v: [n[:-len(v)] for n in N if n.endswith(v)] if v else []
    let = [n for n in N if F.sorte[n] in ('min', 'cap', 'deb')]
    chiffres = jeu.CHIFFRES
    caps = [n for n in N if F.sorte[n] == 'cap' and not n.endswith(('.sob', '.sob.tr'))]
    tr = lambda n, v: n[:-3] + v + '.tr' if n.endswith('.tr') else n + v
    deb = [(n, tr(n, '.deb')) for n in caps if tr(n, '.deb') in R]; sob = [(n, tr(n, '.sob')) for n in caps if tr(n, '.sob') in R]
    mins = [n for n in N if F.sorte[n] == 'min' and n not in chiffres and n not in ('c_h', 'c_k')]
    toutes = [n for n in N if F.sorte[n] in ('cap', 'deb')]
    esp = ['space', 'uni00A0']
    milieu = [n for n in let if n not in chiffres] + chiffres + ['comma', 'colon', 'semicolon', 'hyphen', 'endash', 'emdash', 'quoteright', 'quotesingle']
    ouvre = esp + ['parenleft', 'bracketleft', 'guillemotleft', 'guilsinglleft', 'quotedblleft', 'quoteleft', 'quotedblbase', 'quotesinglbase', 'quotedbl', 'quotesingle', 'hyphen', 'endash', 'emdash', 'slash']
    L = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;'] + [f'languagesystem latn {l};' for l in POINTS]
    L += [f'@CAP = {_cl([a for a, _ in deb])};', f'@CAP_DEB = {_cl([b for _, b in deb])};', f'@CAPS = {_cl([a for a, _ in sob])};', f'@CAPS_SOB = {_cl([b for _, b in sob])};', f'@TOUTES = {_cl(toutes)};',
          f'@LETTRE = {_cl(let)};', f'@MIN = {_cl(mins)};', f'@CHIFFRE = {_cl(chiffres)};', f'@ESP = {_cl(esp)};', f'@MILIEU = {_cl(milieu)};', f'@AVANT = {_cl(ouvre)};']
    ss2 = [(n[:-5], n) for n in N if n.endswith('.ss02')] + [(n[:-8] + '.tr', n) for n in N if n.endswith('.ss02.tr')]
    trema = [(n[:-3], n) for n in N if n.endswith('.tr')]
    L += [f'lookup DEB {{ sub @CAP by @CAP_DEB; }} DEB;', f'lookup SOB {{ sub @CAPS by @CAPS_SOB; }} SOB;']
    # une lettre suivie d'un accent combinant sans lettre toute faite : l'i et le j perdent leur point
    hauts = [m for m in F.marques if m not in jeu.DESSOUS and m != 'caron.alt']
    L += [f'@HAUTS = {_cl(hauts)};', "feature ccmp {", "  sub [i j]' @HAUTS by [dotlessi uni0237];", '} ccmp;']
    L += ['feature ss02 {', '  featureNames { name "Manuscript forms"; };', f'  sub {_cl([a for a, _ in ss2])} by {_cl([b for _, b in ss2])};', '} ss02;']
    L += ['lookup LONGS {', "  ignore sub s' f, s' k;", "  sub s' @MIN by longs;", '} LONGS;']
    L += ['feature ss03 {', '  featureNames { name "Long s"; };', '  lookup LONGS;', '} ss03;', 'feature hist {', '  lookup LONGS;', '} hist;']
    L += ['feature liga {', '  sub c h by c_h;', '  sub c k by c_k;', '} liga;']
    L += ['feature calt {', '  lookup DEBUT {', "    ignore sub @LETTRE @CAP';", "    ignore sub [hyphen quoteright quotesingle] @CAP';", "    ignore sub @MILIEU @ESP @CAP';",
          "    ignore sub @MILIEU @ESP [guillemotleft quotedblleft quotedblbase quoteleft parenleft quotedbl] @CAP';", "    ignore sub @MILIEU @ESP guillemotleft @ESP @CAP';",
          "    ignore sub @CHIFFRE period @ESP @CAP';", "    ignore sub @AVANT @TOUTES period @ESP @CAP';", "    ignore sub @CAP_DEB period @ESP @CAP';", "    ignore sub @AVANT @MIN period @ESP @CAP';"]
    for a in ABREV:
        L.append(f"    ignore sub @AVANT {' '.join(a)} period @ESP @CAP';")
        if a[0].isupper(): L.append(f"    ignore sub {' '.join([a[0] + '.deb', *a[1:]])} period @ESP @CAP';")
    L += ["    sub @CAP' lookup DEB;", '  } DEBUT;', '  lookup SOBRE {', "    sub @TOUTES @CAPS' lookup SOB;", '  } SOBRE;', '} calt;']
    L += ['feature ss04 {', '  featureNames { name "Two-crosier capitals"; };', '  lookup DEB;', '} ss04;', 'feature ss05 {', '  featureNames { name "Plain capitals"; };',
          f'  sub {_cl([a for a, _ in sob] + [tr(a, ".deb") for a, _ in sob if tr(a, ".deb") in R])} by {_cl([b for _, b in sob] + [b for a, b in sob if tr(a, ".deb") in R])};', '} ss05;']
    L += [f'lookup POINTS {{ sub {_cl([a for a, _ in trema])} by {_cl([b for _, b in trema])}; }} POINTS;', 'feature ss01 {', '  featureNames { name "Umlaut dots"; };', '  lookup POINTS;', '} ss01;']
    L += ['feature locl {', '  script latn;'] + [f'  language {l}; lookup POINTS;' for l in POINTS] + ['} locl;']
    L += ['feature tnum {', f'  sub {_cl(chiffres)} by {_cl([c + ".tf" for c in chiffres])};', '} tnum;']
    # les accents posés à la volée
    A = []
    dess = [m for m in jeu.DESSOUS]
    for m in hauts: A.append(f'markClass {m} <anchor {round(F.suit(signes.YM, k))} {round(signes.YM)}> @HAUT;')
    for m in dess: A.append(f'markClass {m} <anchor {round(F.suit(signes.YB, k))} {round(signes.YB)}> @BAS;')
    A.append('feature mark {')
    vus = [n for n in N if R[n][0] == 'dessin' and R[n][1] in ('min', 'cap', 'sob', 'deb')]
    for n in vus:
        l = n.split('.')[0]; ox = F.pose[n][0]
        if l in jeu.HAUT: x, y = F.ancre(n, k); A.append(f'  pos base {n} <anchor {round(x + ox)} {round(y)}> mark @HAUT;')
    for n in vus:
        l = n.split('.')[0]; ox = F.pose[n][0]
        if l in jeu.BAS: x, y = F.ancre(n, k, True); A.append(f'  pos base {n} <anchor {round(x + ox)} {round(y)}> mark @BAS;')
    A.append('} mark;')
    hors = [n for n in N if n not in F.marques]
    G = ['table GDEF {', f'  GlyphClassDef {_cl(hors + ["space", "uni00A0"])}, , {_cl([m for m in F.marques if m != "caron.alt"])}, ;', f'  LigatureCaretByPos c_h {F.pose["c_h"][0] + 215};', f'  LigatureCaretByPos c_k {F.pose["c_k"][0] + 215};', '} GDEF;']
    return '\n'.join(L + A + [code_kern(F)] + G)
