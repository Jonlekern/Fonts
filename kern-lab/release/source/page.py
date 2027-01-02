#!/usr/bin/env python3
"""La page de release : ../index.html, d'un seul tenant.

    python3 kern-lab/release/source/page.py

Le texte est dans page.html. Les nombres entre {{…}} et les figures viennent de
mesures.json et de specimens.json, que mesures.py et specimens.py recalculent.
"""
import hashlib
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.join(ICI, "..", "..", "..")
sys.path.insert(0, os.path.join(DEPOT, "kern-lab", "source"))
from fabrique import police  # noqa: E402

lis = lambda *c: open(os.path.join(ICI, *c), encoding="utf-8").read()  # noqa: E731
M, S = json.loads(lis("mesures.json")), json.loads(lis("specimens.json"))


def fr(v, n=0):
    return ("−" if round(v, n) < 0 else "") + f"{abs(v):,.{n}f}".replace(",", "\u202f").replace(".", ",")


def deux(dessin):
    """La même figure deux fois : pour un écran large, pour un téléphone."""
    return dessin(880, "gr") + dessin(354, "pet")


def svg(l, h, classe, dedans, dit):
    return f'<svg class="c {classe}" viewBox="0 0 {l} {h}" role="img" aria-label="{dit}">{dedans}</svg>'


def txt(x, y, t, a="start", c=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" class="{c}">{t}</text>'


METHODES = [("rien", "Aucun crénage"), ("ff_mieux", "FontForge, réglé après coup"), ("consensus", "Consensus des lettres"), ("aveugle", "Kern-Lab, à l’aveugle"), ("informe", "Kern-Lab, habitudes connues")]


def fig_erreur(l, c):
    pet = l < 500
    g, pas, haut = (8, 54, 30) if pet else (262, 40, 30)
    d = l - 64
    x = lambda v: g + (v - 3.5) / 3.5 * (d - g)  # noqa: E731
    bas = haut + pas * len(METHODES)
    o = "".join(f'<path d="M{x(v):.1f} {haut - 8}V{bas}" stroke="var(--l)"/>' + txt(x(v), bas + 20, fr(v), "middle") for v in (4, 5, 6, 7))
    for i, (cle, nom) in enumerate(METHODES):
        b, y = M["banc"][cle], haut + pas * i + (34 if pet else 20)
        k = "var(--r)" if cle in ("aveugle", "informe") else "var(--ink)"
        bulle = f"{nom}\nErreur {fr(b['erreur'], 2)}\nIntervalle à 95 % : {fr(b['ic_erreur'][0], 2)} à {fr(b['ic_erreur'][1], 2)}"
        o += txt(0, y - 14 if pet else y + 5, nom, "start", "k" + (" f" if cle == "aveugle" else ""))
        o += f'<path d="M{x(b["ic_erreur"][0]):.1f} {y}H{x(b["ic_erreur"][1]):.1f}" stroke="{k}" stroke-width="2"/><circle cx="{x(b["erreur"]):.1f}" cy="{y}" r="5.5" fill="{k}" stroke="var(--bg)" stroke-width="2"/>' + txt(l, y + 5, fr(b["erreur"], 2), "end", "k" + (" f" if cle == "aveugle" else ""))
        o += f'<rect x="0" y="{y - 16}" width="{l}" height="32" fill="transparent" data-t="{bulle}"/>'
    return svg(l, bas + 50, c, o + txt((g + d) / 2, bas + 44, "Erreur moyenne, en millièmes de cadratin", "middle"), "Erreur moyenne de chaque méthode, avec son intervalle à 95 %")


def repere(l, g, h, bx, by, tx, ty, nx, ny):
    """Le cadre d'un graphique carré : les axes, leurs graduations, leurs noms."""
    x = lambda v: g + (v - bx[0]) / (bx[1] - bx[0]) * (l - g - 6)  # noqa: E731
    y = lambda v: 34 + (1 - (v - by[0]) / (by[1] - by[0])) * (h - 34 - 46)  # noqa: E731
    o = "".join(f'<path d="M{g} {y(v):.1f}H{l - 6}" stroke="var(--l)"/>' + txt(g - 9, y(v) + 5, fr(v), "end") for v in ty)
    o += "".join(f'<path d="M{x(v):.1f} 34V{h - 46}" stroke="var(--l)"/>' + txt(x(v), h - 26, fr(v), "middle") for v in tx)
    return x, y, o + txt(0, 14, ny) + txt(l - 6, h - 4, nx, "end")


def fig_valeurs(l, c):
    k, h = M["carte"], min(l, 560) + 46
    l0 = min(l, 620)
    x, y, o = repere(l0, 46, h, (-205, 65), (-205, 65), (-200, -150, -100, -50, 0, 50), (-200, -150, -100, -50, 0, 50), "Posé par le dessinateur", "Proposé par Kern-Lab, en millièmes de cadratin")
    cx, cy, cases = x(-195) - x(-205), y(-205) - y(-195), {}
    for i, ligne in enumerate(k["poids"]):
        for j, p in enumerate(ligne):
            n = round(p ** 0.4 * 12)
            if n:
                cases.setdefault(n, []).append(f"M{x(k['x0'] + 10 * i):.1f} {y(k['x0'] + 10 * j + 10):.1f}h{cx:.1f}v{cy:.1f}h-{cx:.1f}z")
    o += "".join(f'<path d="{"".join(v)}" fill="var(--l2)" opacity="{n / 12 * .85:.2f}"/>' for n, v in sorted(cases.items()))
    o += f'<path d="M{x(-205):.1f} {y(-205):.1f}L{x(65):.1f} {y(65):.1f}" stroke="var(--ink)" stroke-dasharray="4 4"/>'
    q = k["quartiles"]
    o += "".join(f'<path d="M{x(v):.1f} {y(a):.1f}V{y(b):.1f}" stroke="var(--r)" stroke-width="1.5"/>' for v, a, _, b, _ in q)
    o += "".join(f'<circle cx="{x(v):.1f}" cy="{y(m):.1f}" r="4" fill="var(--r)" stroke="var(--bg)" stroke-width="1.5"/>' for v, _, m, _, _ in q)
    o += "".join(f'<rect x="{x(v) - cx / 2:.1f}" y="34" width="{cx:.1f}" height="{h - 80}" fill="transparent" data-t="Le dessinateur pose {fr(v)}\nKern-Lab propose {fr(m)} en médiane\nLa moitié des paires : de {fr(a)} à {fr(b)}\n{fr(n)} paires"/>' for v, a, m, b, n in q)
    return svg(l, h, c, o, "Valeur proposée par Kern-Lab selon la valeur posée par le dessinateur")


def fig_polices(l, c):
    p, l0 = M["par_police"], min(l, 620)
    h = min(l, 560) + 46
    x, y, o = repere(l0, 34, h, (0, 26), (0, 26), (0, 5, 10, 15, 20, 25), (0, 5, 10, 15, 20, 25), "Erreur sans crénage", "Erreur avec Kern-Lab, en millièmes de cadratin")
    o += f'<path d="M{x(0):.1f} {y(0):.1f}L{x(26):.1f} {y(26):.1f}" stroke="var(--ink)" stroke-dasharray="4 4"/>'
    o += txt(x(13.2), y(20.6), "Kern-Lab fait pire", "end") + txt(x(25.5), y(6), "Kern-Lab fait mieux", "end")
    for (a, b), nom in zip(p["points"], p["noms"]):
        mieux = b < a
        o += f'<circle cx="{x(a):.1f}" cy="{y(b):.1f}" r="2.6" fill="{"var(--l2)" if mieux else "var(--r)"}" fill-opacity=".8" stroke="transparent" stroke-width="7" data-t="{nom}\nSans crénage : {fr(a, 2)}\nKern-Lab : {fr(b, 2)}"/>'
    return svg(l, h, c, o, "Erreur de chaque police, sans crénage et avec Kern-Lab")


def tableau_banc():
    o = "<thead><tr><th>Méthode<th>Accord<th>Erreur<th>Intervalle<br>à\u00a095\u00a0%<th>Paires crénées<th>Texte courant<th>Crénées à tort<th>Oubliées</tr></thead><tbody>"
    for cle, nom in [METHODES[0], ("ff_calibre", "FontForge, calibré")] + METHODES[1:]:
        b = M["banc"][cle]
        o += f'<tr{" class=n" if cle == "aveugle" else ""}><th scope="row">{nom}<td>{"" if b["correlation"] is None else fr(b["correlation"], 3)}<td>{fr(b["erreur"], 2)}<td class="n2">{fr(b["ic_erreur"][0], 2)} à {fr(b["ic_erreur"][1], 2)}<td>{fr(b["erreur_paires_crenees"], 2)}<td>{fr(b["erreur_texte_courant"], 2)}<td>{fr(100 * b["crenees_a_tort"], 1)} %<td>{fr(100 * b["oubliees"], 1)} %</tr>'
    return f'<div class="def"><table class="gd">{o}</tbody></table></div>'


def specimens():
    l = max(t["l"] for p in S["polices"] for t in p["lignes"])
    o = ""
    for p in S["polices"]:
        o += f"<div class='sp'><h4>{p['titre']}</h4>" + "".join(f'<div><span>{n}</span><svg viewBox="0 -800 {l:.0f} 1070" role="img" aria-label="{S["texte"]}"><path d="{t["d"]}"/></svg></div>' for n, t in zip(("Sans crénage", "Dessinateur", "Kern-Lab"), p["lignes"])) + "</div>"
    return o


def boutons():
    b = lambda n, v, t: f'<button type="button" data-{n}="{v}">{t}</button>'  # noqa: E731
    groupe = lambda nom, dedans: f'<fieldset><legend>{nom}</legend><div class="s">{dedans}</div></fieldset>'  # noqa: E731
    return groupe("Police", "".join(b("p", i, p["titre"]) for i, p in enumerate(S["polices"]))) + groupe("Paire", "".join(b("k", i, q["paire"]) for i, q in enumerate(S["polices"][0]["paires"]))) + groupe("Crénage appliqué", b("m", "non", "Aucun") + b("m", "des", "Dessinateur") + b("m", "kl", "Kern-Lab"))


def typographie(page):
    """Les apostrophes courbes et les espaces insécables, partout sauf dans les balises et le code."""
    morceaux, code = re.split(r"(<[^>]+>)", page), False
    for i, t in enumerate(morceaux):
        if t.startswith("<"):
            code = code and not re.match(r"</(pre|code)>", t) or bool(re.match(r"<(pre|code)>", t))
        elif not code:
            morceaux[i] = re.sub(r" ([:;?!»%])", "\u00a0\\1", t.replace("'", "’").replace("« ", "«\u00a0"))
    return "".join(morceaux)


def valeur(m):
    """{{chemin.dans.mesures|décimales}}, « 0% » pour une part, « 2a » sans le signe."""
    chemin, n = m[1].split("|")
    v = M
    for c in chemin.split("."):
        v = v[int(c)] if isinstance(v, list) else v[c]
    if n.endswith("%"):
        return fr(100 * v, int(n[:-1])) + "\u00a0%"
    return fr(abs(v) if n.endswith("a") else v, int(n.rstrip("a")))


def page():
    logo = lis(DEPOT, "outils", "kern-lab", "logo", "logo-clair.svg").replace("#141414", "var(--ink)").replace("#c8402e", "var(--r)")
    texte = typographie(lis("page.html"))
    donnees = [{k: v for k, v in p.items() if k != "lignes"} for p in S["polices"]]
    pour = {
        "STYLE": lis("page.css").replace("@@F4@@", police("Albula")).replace("@@F6@@", police("Rigi")),
        "SCRIPT": lis("page.js").replace("@@DONNEES@@", json.dumps(donnees, ensure_ascii=False, separators=(",", ":"))),
        "LOGO": logo, "BOUTONS": boutons(), "SPECIMENS": specimens(), "TABLEAU_BANC": tableau_banc(),
        "FIG_ERREUR": deux(fig_erreur), "FIG_VALEURS": deux(fig_valeurs), "FIG_POLICES": deux(fig_polices),
        "EMPREINTE": hashlib.sha256(open(os.path.join(DEPOT, "outils", "kern-lab", "modele.npz"), "rb").read()).hexdigest(),
    }
    return re.sub(r"@@([A-Z_]+)@@", lambda m: pour[m[1]], re.sub(r"\{\{([^}]+)\}\}", valeur, texte))


def main():
    with open(os.path.join(ICI, "..", "index.html"), "w", encoding="utf-8") as f:
        f.write(page())
    print(f"index.html : {os.path.getsize(f.name) / 1000:.0f} Ko")


if __name__ == "__main__":
    main()
