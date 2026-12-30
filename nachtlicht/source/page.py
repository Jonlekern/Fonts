# La page de Nachtlicht, sa licence et son zip.  python3 source/page.py   (après build_all.py)
import uharfbuzz as hb, html, os, re, zipfile, sys
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; R=os.path.dirname(D[:-1])+'/'
HB={e:hb.Font(hb.Face(hb.Blob.from_file_path(f'{D}fonts/ttf/Nachtlicht-{e}.ttf'))) for e in ('Lustre','Eteinte')}
def larg(t): b=hb.Buffer(); b.add_str(html.unescape(t)); b.guess_segment_properties(); hb.shape(HB['Lustre'],b); return sum(p.x_advance for p in b.glyph_positions)/2048
ECL=['Lustre','Plafonnier','Veilleuse','Eteinte']; PAL=['verre','laiton','givre','cerise','craie']; suf=lambda e:'' if e=='Lustre' else ' '+e
face=lambda fam,f:f'@font-face{{font-family:"{fam}";font-display:swap;src:url("fonts/woff2/{f}.woff2") format("woff2")}}'
CSS='\n'.join([face('Nachtlicht'+suf(e),'Nachtlicht-'+e) for e in ECL]+[face('NL'+suf(e),'Nachtlicht-'+e) for e in ECL]+[face('Nachtlicht Couleur'+suf(e),'NachtlichtCouleur-'+e) for e in ECL]
 +['/* sur un fond sombre, une boîte à l\'encre claire ferait un négatif : la page passe à la version couleur, en Craie */','@media (prefers-color-scheme:dark){']+['  '+face('Nachtlicht'+suf(e),'NachtlichtCouleur-'+e) for e in ECL]+['  :root{font-palette:--craie}','}']
 +[f'@font-palette-values --{p}{{font-family:"{b}{suf(e)}";base-palette:{i}}}' for b in ('Nachtlicht Couleur',) for e in ECL for i,p in enumerate(PAL)]+['@font-palette-values --moi{font-family:"Nachtlicht Couleur";override-colors:0 #fff6f2,1 #f7c9c9,2 #e98a92,3 #cf4f5e,4 #a32a3c,5 #2a0b12,6 #b3243a,7 #f4f1ec,8 #ffffff}']+[f'@font-palette-values --craie{{font-family:"Nachtlicht{suf(e)}";base-palette:4}}' for e in ECL])
def row(l,t,n=None,fam=None,extra=''): s=f"font-size:calc(100cqw/{n or 1.03*larg(t):.2f})"+(f";font-family:'{fam}'" if fam else '')+extra; return f'<div class="row"><small>{l}</small><span style="{s}">{t}</span></div>'
def rows(L):
    n=max(1.03*larg(x[1]) for x in L); n=max(n,2.6); return '\n            '.join(row(x[0],x[1],n,*x[2:]) for x in L)
def step(h,p,L): return f'''
        <div class="step">
          <div>
            <h3>{h}</h3>
            {p}
          </div>
          <div class="demo" aria-label="{h}">
            {L if isinstance(L,str) else rows(L)}
          </div>
        </div>
'''
S=step
MOT='RÄBELIECHTLI'; IF='IFFELEN'
pal=[('Verre','verre','Les verres bleus et verts d’une porte de café.','#ebe6dc'),('Laiton','laiton','Le métal de la lampe.','#dfe3e0'),('Givre','givre','Une vitre en hiver.','#1b2233'),('Cerise','cerise','La lumière d’un bar.','#ebe6dc'),('Craie','craie','Sans couleur, pour les fonds sombres.','#24272c'),('Les tiennes','moi','Neuf couleurs, change celles que tu veux.','#dfe3e0')]
teintes='\n        '.join(f'<div class="teinte"><div class="papier" style="background:{f};font-palette:--{k}"><span class="mot" style="font-size:calc(100cqw/{1.03*larg(IF):.2f})">{IF}</span></div><small><b>{n}</b> · {d}</small></div>' for n,k,d,f in pal)
guet=[('C’EST LE GUET'),('IL A SONNÉ DIX')]; ng=1.03*max(map(larg,guet))
steps=S("D'où elle vient","<p>D'une lampe de café en laiton. Les ampoules sont cachées entre des plaques de métal : on voit surtout la lumière qui s'échappe et les ombres. Et d'une porte vitrée, tout en rectangles.</p><p>On a gardé le principe. Une boîte, une ampoule, et la lettre au milieu, comme un mur.</p>",[('La boîte éteinte, la boîte allumée','■□'),('Le mur, puis l\'ampoule','E',None,";letter-spacing:0")]).replace('<span style="','<span style="')
steps=steps.replace(">E</span></div>","><span style=\"font-family:'Nachtlicht Eteinte';font-size:1em\">E</span>E</span></div>")
steps+=S('Le nom',"<p><strong>Nachtlicht</strong>, c'est l'allemand pour veilleuse. <em>Nacht</em>, la nuit. <em>Licht</em>, la lumière. Le nom est en allemand, les éclairages sont en français : on est en Suisse.</p>",[('La veilleuse','NACHTLICHT','Nachtlicht Veilleuse')])
steps+=S('De la vraie lumière',"<p>Les lettres n'ont que des angles droits. Toutes les diagonales viennent de l'ampoule. Chaque ombre est calculée : là où la lettre bouche la lumière, c'est noir.</p><p>Les Iffelen sont des mitres d'évêque géantes en papier découpé, éclairées de l'intérieur. On les porte sur la tête au Klausjagen, à Küssnacht am Rigi.</p>",[('Le soir du 5 décembre','KLAUSJAGEN'),('Au pied du Rigi','KÜSSNACHT')])
steps+=S('Une lettre qui revient change de lumière',"<p>Chaque lettre a trois places d'ampoule. Quand elle revient dans le mot, la fonte prend la suivante, toute seule. Regarde les A.</p><p>Les minuscules donnent les mêmes capitales, en commençant par une autre lumière.</p>",[('En capitales','LATERNA MAGICA'),('En minuscules','laterna magica')])
steps+=S('Éteindre',"<p>À Küssnacht, à 20 h 15, le village éteint tout. Puis les lanternes arrivent. L'éclairage <strong>Éteinte</strong> fait pareil : la lettre reste, la lumière part. Mêmes largeurs, rien ne bouge.</p><p>En dessous de 30 pixels, prends celui-là : les rayons y deviennent gris.</p>",[('Lustre','20:14'),('Éteinte','20:15','Nachtlicht Eteinte')])
steps+=S('Les lignes s\'empilent',"<p>Avec un interligne de 1, l'air entre deux lignes est le même qu'entre deux lettres. Le texte devient un mur de lampes.</p><p>« C'est le guet, il a sonné dix » : c'est le cri du veilleur de nuit, à la cathédrale de Lausanne.</p>",f'''<div class="row"><small>Interligne 1</small><span style="font-size:calc(100cqw/{ng:.2f});line-height:1">{guet[0]}<br>{guet[1]}</span></div>''')
steps+=S('Les chiffres',"<p>Tous la même largeur, pour les tableaux et les heures. Eux aussi changent de lumière quand ils reviennent.</p>",[('Le guet de Lausanne, attesté depuis','1405'),('Il crie l\'heure','22 H – 2 H'),('Les navets de Richterswil, en 1998','24 TONNES'),('Leurs bougies','40 000')])
steps+=S('Les accents, les signes',"<p>Toutes les langues d'Europe en lettres latines. Sous un accent, la lettre se tasse : la boîte garde sa hauteur.</p>",[('Accents','ÀÉÊÏÖÜÇ'),('Arobase, esperluette, paragraphe','@ &amp; § ?!'),('Monnaies','€ £ $ ¥ ¢'),('Guillemets','« » “ ” ‹ ›')])
H=f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nachtlicht</title>
<meta name="description" content="Nachtlicht : une ampoule dans chaque lettre, et de vraies ombres. Quatre éclairages à la place des graisses, en une couleur ou en couleur. Gratuit en perso. Par LaFleurStudio.">
<link rel="stylesheet" href="../shared/site.css">
<style>
{CSS}
:root{{color-scheme:light dark}}
/* la lettre éteinte pour les titres : elle reste nette en petit */
.brand,section > .wrap > h2,.step h3,.card b,.version b{{font-family:"Nachtlicht Eteinte",var(--sans);font-weight:400;letter-spacing:0;text-transform:none;font-synthesis:none;line-height:1}}
.wrow .sample,.demo .row span{{font-family:"Nachtlicht",var(--sans);font-weight:400;letter-spacing:0;text-transform:none;font-synthesis:none}}
.brand{{font-size:26px}}
section > .wrap > h2{{font-size:clamp(34px,5vw,60px)}}
.step h3{{font-size:clamp(26px,2.9vw,36px);display:flex;flex-direction:column;gap:12px;align-items:flex-start}}
.step h3::before{{font-family:var(--mono);font-size:13px;line-height:1.2}}
.card b{{font-size:clamp(26px,3vw,32px);overflow-wrap:anywhere}}
/* le titre s'allume lettre par lettre */
.panneau{{--p:clamp(14px,3.4vw,48px);max-width:none;margin:34px 0 0;background:#101c2b;padding:var(--p)}}
.hero .panneau h1{{position:relative;width:max-content;margin:0;font-family:"Nachtlicht Couleur",var(--sans);font-palette:--verre;font-weight:400;letter-spacing:0;text-transform:none;font-size:calc((min(100vw,var(--max)) - 2*var(--gutter) - 2*var(--p))/{1.004*larg('NACHTLICHT'):.3f});line-height:1;white-space:nowrap}}
.hero h1 .eteint{{position:absolute;inset:0;font-family:"Nachtlicht Couleur Eteinte"}}
.wrow .sample{{font-size:calc((min(100vw,var(--max)) - 2*var(--gutter) - 170px)/{1.03*larg(MOT):.3f});line-height:1;white-space:nowrap}}
@media (max-width:640px){{.wrow .sample{{font-size:calc((100vw - 2*var(--gutter))/{1.03*larg(MOT):.3f})}}}}
.glyphs div{{font-size:52px;line-height:1.3}}
.demo .row span{{line-height:1;white-space:nowrap}}
.axes{{display:grid;grid-template-columns:repeat(2,1fr);gap:14px 24px;margin:0 0 18px}}
.axes label:last-child{{grid-column:1/-1}}
@media (min-width:720px){{.axes{{grid-template-columns:repeat(6,1fr)}}.axes label{{grid-column:span 2}}.axes label.teint,.axes label.teint:last-child{{grid-column:span 3}}}}
.axes label{{display:flex;flex-direction:column;gap:6px;font-size:14px;color:var(--muted)}}
.axes label b{{color:var(--ink);font-weight:600}}
.axes output{{font-family:var(--mono);font-size:12px}}
.axes input{{width:100%}}
.axes input.encre{{-webkit-appearance:none;appearance:none;height:16px;margin:3px 0;border-radius:999px;border:1px solid var(--line);cursor:pointer}}
.axes input.encre::-webkit-slider-thumb{{-webkit-appearance:none;appearance:none;width:22px;height:22px;border-radius:50%;background:var(--bg);border:2px solid var(--ink)}}
.axes input.encre::-moz-range-thumb{{width:18px;height:18px;border-radius:50%;background:var(--bg);border:2px solid var(--ink)}}
.axes input.encre::-moz-range-track{{background:transparent}}
.feuille{{border-radius:10px;padding:clamp(14px,3vw,30px);background:var(--bg);overflow:hidden}}
#tester-text{{font-family:"NL",var(--sans);line-height:1;min-height:1em;white-space:pre-wrap;overflow-wrap:break-word;letter-spacing:0}}
.teintes{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:14px;margin-bottom:clamp(28px,4vw,48px)}}
.teinte .papier{{border-radius:12px;padding:24px;overflow:hidden}}
.teinte .mot{{display:block;white-space:nowrap;line-height:1;font-family:"Nachtlicht Couleur"}}
.teinte .papier{{container-type:inline-size}}
.teinte small{{display:block;margin-top:8px;font-size:13px;color:var(--muted)}}
.teinte small b{{color:var(--ink);font-weight:600}}
.versions{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:14px}}
.version{{border:1px solid var(--line);border-radius:14px;padding:18px 18px 16px}}
.version b{{display:block;font-size:44px;margin-bottom:14px}}
.version b.c{{font-family:"Nachtlicht Couleur",var(--sans);font-palette:--verre}}
.version b.e{{font-family:"Nachtlicht",var(--sans)}}
.version p{{margin:.4em 0 0}}
.version p strong{{color:var(--ink);font-weight:600}}
</style>
</head>
<body>

<header class="nav">
  <div class="wrap">
    <a class="brand" href="#top">Nachtlicht</a>
    <a class="back" href="../">← Toutes les polices</a>
    <ul>
      <li><a href="#styles">Quatre éclairages</a></li>
      <li><a href="#testeur">Testeur</a></li>
      <li><a href="#couleurs">Couleurs</a></li>
      <li><a href="#caracteres">Caractères</a></li>
      <li><a href="#origine">Comment on l'a faite</a></li>
      <li><a href="#telecharger">Télécharger</a></li>
    </ul>
  </div>
</header>

<main id="top">
  <div class="hero">
    <div class="wrap">
      <p class="label">LaFleurStudio · 2026 · Lumière et ombre</p>
      <div class="wrap panneau"><h1>NACHTLICHT</h1></div>
      <div class="lede">
        <p><strong>Une ampoule dans chaque lettre.</strong> La lettre est un mur. La lumière passe à côté, et les ombres sont vraies.</p>
        <p><strong>Quatre éclairages à la place des graisses.</strong> Un lustre, un plafonnier, une veilleuse, et éteinte.</p>
      </div>
      <div class="facts">
        <span>4 éclairages</span><span>En une couleur</span><span>En couleur, 5 palettes</span><span>Capitales</span><span>Lettres qui changent toutes seules</span><span>Langues d'Europe</span><span>Usage personnel gratuit</span><span>Version 1.000</span>
      </div>
    </div>
  </div>

  <section id="styles">
    <div class="wrap">
      <h2>Quatre éclairages</h2>
      <p class="intro">Les Räbeliechtli, ce sont les lanternes en navet que les enfants de Suisse alémanique creusent en novembre. Leur plus grand cortège est à Richterswil, au bord du lac de Zurich.</p>
      <div class="weights" id="weights"></div>
    </div>
  </section>

  <section id="testeur">
    <div class="wrap">
      <h2>Testeur</h2>
      <p class="intro">Clique et écris. Glisse les curseurs : déplace la lumière, change la couleur, éteins.</p>
      <div class="tester">
        <div class="axes">
          <label><span><b>Éclairage</b> <output id="oe">Lustre</output></span><input id="te" type="range" min="0" max="3" step="1" value="0" aria-label="Éclairage"></label>
          <label><span><b>Taille</b></span><input id="tz" type="range" min="16" max="300" value="96" aria-label="Taille"></label>
          <label><span><b>Couleur</b> <output id="oc">Sans</output></span><input id="tc" type="range" min="0" max="5" step="1" value="0" aria-label="Palette de couleurs"></label>
          <label class="teint"><span><b>Encre</b> <output></output></span><input class="encre" type="range" min="0" max="100" value="0" data-rampe="encre" aria-label="Couleur de l'encre"></label>
          <label class="teint"><span><b>Fond</b> <output></output></span><input class="encre" type="range" min="0" max="100" value="0" data-rampe="fond" aria-label="Couleur du fond"></label>
        </div>
        <div class="feuille" id="feuille"><div id="tester-text" contenteditable="plaintext-only" spellcheck="false">LAFLEURSTUDIO création graphique</div></div>
      </div>
      <p class="hint">Le curseur Encre agit quand Couleur est sur « Sans ».</p>
    </div>
  </section>

  <section id="couleurs">
    <div class="wrap">
      <h2>Couleurs</h2>
      <p class="intro">Cinq palettes, déjà dans la fonte. Une Iffele, c'est une mitre géante en papier découpé, éclairée de l'intérieur.</p>
      <div class="teintes">
        {teintes}
      </div>
      <div class="versions">
        <div class="version">
          <b class="e">Encre</b>
          <p><strong>Nachtlicht</strong>. Une seule couleur, celle de ton texte. La lettre et la lumière sont des trous : on voit le papier au travers. Elle marche partout. Prends une encre foncée sur un fond clair.</p>
        </div>
        <div class="version">
          <b class="c">Couleur</b>
          <p><strong>Nachtlicht Couleur</strong>. La lumière, la nuit, le cadre, la lettre et l'ampoule ont chacun leur couleur. Sur un site, tu les changes toutes.</p>
          <p>Si ton logiciel la montre d'une seule couleur, c'est qu'il ne lit pas les fontes en couleur : prends la version Encre.</p>
        </div>
      </div>
    </div>
  </section>

  <section id="caracteres">
    <div class="wrap">
      <h2>Caractères</h2>
      <p class="intro">Capitales, chiffres, ponctuation, signes, lettres accentuées. Et deux boîtes sans lettre : une éteinte (■), une allumée (□).</p>
      <div class="glyph-controls" id="gw"></div>
      <div class="glyphs" id="glyphs"></div>
    </div>
  </section>

  <section id="origine">
    <div class="wrap">
      <h2>Comment on l'a faite</h2>
      <p class="intro"><strong>Une boîte, une ampoule, un mur.</strong> Les mots d'exemple sont des nuits suisses.</p>

      <div class="steps">
{steps}
      </div>
    </div>
  </section>

  <section id="telecharger">
    <div class="wrap">
      <h2>Télécharger</h2>
      <p class="intro">Gratuite en perso. En commercial, demande d'abord : <a href="mailto:info@lafleurstudio.ch">info@lafleurstudio.ch</a>. Garde la licence avec la police.</p>
      <div class="dl">
        <a class="card" href="Nachtlicht.zip" download><b>Zip</b><span>4 éclairages, en encre et en couleur. En TTF + licence</span></a>
        <a class="card" href="https://github.com/Jonlekern/Fonts/tree/main/nachtlicht/fonts/ttf"><b>TTF</b><span>Pour installer sur ton ordi</span></a>
        <a class="card" href="https://github.com/Jonlekern/Fonts/tree/main/nachtlicht/fonts/woff2"><b>WOFF2</b><span>Pour un site perso</span></a>
      </div>
      <details class="code-web">
<summary class="label">Installation sur un site web</summary>
<pre><code>@font-face {{ font-family: "Nachtlicht"; src: url("Nachtlicht-Lustre.woff2") format("woff2"); }}
@font-face {{ font-family: "Nachtlicht Couleur"; src: url("NachtlichtCouleur-Lustre.woff2") format("woff2"); }}
/* les autres éclairages : Plafonnier, Veilleuse, Eteinte */

/* les lignes s'empilent à 1 */
h1 {{ font-family: "Nachtlicht"; line-height: 1; }}

/* les palettes : 0 Verre, 1 Laiton, 2 Givre, 3 Cerise, 4 Craie */
@font-palette-values --givre {{ font-family: "Nachtlicht Couleur"; base-palette: 2; }}
h2 {{ font-family: "Nachtlicht Couleur"; font-palette: --givre; line-height: 1; }}

/* tes couleurs : 0 à 4 la lumière, de près à loin ; 5 la nuit ; 6 le cadre ; 7 la lettre ; 8 le cœur de l'ampoule */
@font-palette-values --moi {{ font-family: "Nachtlicht Couleur"; override-colors: 5 #24272c, 7 #ebe6dc; }}</code></pre>
</details>
    </div>
  </section>
</main>

<footer>
  <div class="wrap">
    <span>Nachtlicht © 2026 LaFleurStudio · Jonathan Kern · <a href="LICENCE.txt">Licence : usage personnel gratuit, commercial sur autorisation</a></span>
    <span>Construite en Python (fontTools, shapely).</span>
  </div>
</footer>

<script>
window.SPECIMEN = {{
  family: "Nachtlicht",
  sample: "{MOT}",
  styles: [{{n: "Lustre", w: 400, label: "chaque lettre a son ampoule"}}, {{n: "Plafonnier", w: 400, fam: "Nachtlicht Plafonnier", label: "la lumière vient d'en haut"}}, {{n: "Veilleuse", w: 400, fam: "Nachtlicht Veilleuse", label: "la lumière vient d'en bas"}}, {{n: "Éteinte", w: 400, fam: "Nachtlicht Eteinte", label: "la lettre seule, pour le petit"}}],
  glyphs: "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789" +
    "ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŒŸẞ" +
    ".,:;!?¡¿'\\"‘’‚“”„«»‹›()[]{{}}/\\\\|-–—_…·•*#@&%$¢£¥€°ªº+−×÷=<>~^§¶©®™†‡№⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉¼½¾‰■□",
  glyphChips: [0, 1, 2, 3],
  glyphDefault: 0
}};
</script>
<script src="../shared/specimen.js"></script>
<script src="../shared/titres.js"></script>
<script>
/* le titre : éteint, puis il s'allume lettre par lettre */
(async () => {{
  const h = document.querySelector(".hero h1"), n = h.firstChild, mot = n.data;
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  try {{ await Promise.all(['"Nachtlicht Couleur"', '"Nachtlicht Couleur Eteinte"'].map(f => document.fonts.load("40px " + f, mot))); }} catch {{ return; }}
  const boite = h.getBoundingClientRect(), bords = [...mot].map((_, i) => {{ const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); return (r.getBoundingClientRect().right - boite.left) / boite.width * 100; }});
  const nuit = Object.assign(document.createElement("span"), {{className: "eteint", textContent: mot}}); nuit.setAttribute("aria-hidden", "true"); h.append(nuit);
  bords.forEach((x, i) => setTimeout(() => {{ if (i === mot.length - 1) nuit.remove(); else nuit.style.clipPath = `inset(0 0 0 ${{x}}%)`; }}, 500 + 170 * i));
}})();
/* le testeur : en encre, la couleur du texte ; en couleur, une des palettes de la fonte */
(() => {{
  const SOMBRE = matchMedia("(prefers-color-scheme: dark)");
  const RAMPES = {{encre: [[0, "#24272c"], [20, "#1b2233"], [40, "#4a2230"], [60, "#1d3f36"], [80, "#5a616b"], [100, "#121110"]],
    fond: [[0, "#f4f1ec"], [15, "#ebe6dc"], [30, "#dfe3e0"], [45, "#dbe5ea"], [60, "#ecd9dc"], [75, "#1b2233"], [88, "#2b3036"], [100, "#121110"]]}};
  const PALETTES = ["Sans", "Verre", "Laiton", "Givre", "Cerise", "Craie"];
  const $ = i => document.getElementById(i), S = window.SPECIMEN.styles, t = $("tester-text"), feuille = $("feuille"), e = $("te"), z = $("tz"), c = $("tc");
  const encres = [...document.querySelectorAll("input.encre")], rvb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const teinte = (nom, x) => {{
    const R = RAMPES[nom]; let i = 0; while (i < R.length - 2 && x > R[i + 1][0]) i++;
    const [a, ca] = R[i], [b, cb] = R[i + 1], k = Math.min(1, Math.max(0, (x - a) / (b - a))), p = rvb(ca), q = rvb(cb);
    return "#" + p.map((n, j) => Math.round(n + (q[j] - n) * k).toString(16).padStart(2, "0")).join("");
  }};
  encres.forEach(i => {{ i.style.background = "linear-gradient(to right," + RAMPES[i.dataset.rampe].map(([a, h]) => `${{h}} calc(11px + (100% - 22px) * ${{a / 100}})`).join(",") + ")"; }});
  const dit = (o, i, m) => {{ $(o).textContent = m; i.setAttribute("aria-valuetext", m); }};
  const apply = () => {{
    encres.forEach(i => {{ const h = teinte(i.dataset.rampe, +i.value); i.closest("label").querySelector("output").textContent = h; i.setAttribute("aria-valuetext", h);
      if (i.dataset.rampe === "fond") feuille.style.background = h; else t.style.color = t.style.caretColor = h; }});
    const s = S[+e.value], p = PALETTES[+c.value], fin = +e.value ? " " + ["", "Plafonnier", "Veilleuse", "Eteinte"][+e.value] : "";
    dit("oe", e, s.n); dit("oc", c, p);
    t.style.fontFamily = `"${{+c.value ? "Nachtlicht Couleur" : "NL"}}${{fin}}",var(--sans)`; t.style.setProperty("font-palette", +c.value ? "--" + p.toLowerCase() : "normal");
    if (+c.value) t.style.caretColor = "#7fa655";
    t.style.fontSize = z.value + "px";
  }};
  z.value = Math.min(110, Math.max(16, Math.floor((t.clientWidth || 340) / {1.01*larg('LAFLEURSTUDIO'):.2f})));   /* le mot le plus long tient sur une ligne */
  if (SOMBRE.matches) {{ c.value = 1; encres[1].value = 100; }}
  [...encres, e, z, c].forEach(i => i.addEventListener("input", apply)); apply();
}})();
</script>
</body>
</html>
'''
open(D+'index.html','w').write(H)
L=open(R+'masswerk/LICENCE.txt').read(); L=L.replace('Masswerk et Masswerk Vitrail','Nachtlicht et Nachtlicht Couleur').replace('Masswerk and Masswerk Vitrail','Nachtlicht and Nachtlicht Couleur').replace('MASSWERK','NACHTLICHT').replace('Masswerk','Nachtlicht'); assert 'asswerk' not in L; open(D+'LICENCE.txt','w').write(L)
with zipfile.ZipFile(D+'Nachtlicht.zip','w',zipfile.ZIP_DEFLATED) as z:
    z.write(D+'LICENCE.txt','Nachtlicht/LICENCE.txt')
    for s,d in (('Nachtlicht','Encre'),('NachtlichtCouleur','Couleur')):
        for e in ECL: z.write(f'{D}fonts/ttf/{s}-{e}.ttf',f'Nachtlicht/{d}/{s}-{e}.ttf')
print(os.path.getsize(D+'Nachtlicht.zip'))
