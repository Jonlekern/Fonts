# Le crénage autour des apostrophes et des guillemets hauts (’ ' ‘ ” “ ").
#   python3 outils/something_in_the_way.py police/fonts/otf/*.otf
# Corrige les OTF/TTF sur place. Ne touche ni aux WOFF2 ni à la version : voir outils/breed.py.
# Règle : entre une lettre et le signe (prolongé vers le bas d'une demi-hauteur d'x, pour compter aussi la lettre qui se glisse dessous),
# le blanc ne descend jamais sous min(blanc sans crénage, la moitié du blanc entre deux fûts de n).
# Les retouches vont dans une table ajoutée après le crénage existant : rien d'autre ne bouge.
# Ensuite : refaire le zip, changer la version sur la page, repasser les contrôles.
import io,sys,os,unicodedata,uharfbuzz as hb
QUOTES="’'‘”“\""
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.pointPen import SegmentToPointPen
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity
import math
def flat(gs,name):
    pen=DecomposingRecordingPen(gs); gs[name].draw(pen); polys=[];cur=[];
    def bez(p0,pts,n=8):
        out=[]
        if len(pts)==3:
            for i in range(1,n+1):
                t=i/n;m=1-t;out.append((m**3*p0[0]+3*m*m*t*pts[0][0]+3*m*t*t*pts[1][0]+t**3*pts[2][0],m**3*p0[1]+3*m*m*t*pts[0][1]+3*m*t*t*pts[1][1]+t**3*pts[2][1]))
        return out
    for op,a in pen.value:
        if op=='moveTo': cur=[a[0]]
        elif op=='lineTo': cur.append(a[0])
        elif op=='curveTo': cur+=bez(cur[-1],a)
        elif op=='qCurveTo':
            # décompose TrueType
            pts=list(a);p0=cur[-1]
            for i in range(len(pts)-1):
                c=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                for k in range(1,7):
                    t=k/6;m=1-t;cur.append((m*m*p0[0]+2*m*t*c[0]+t*t*e[0],m*m*p0[1]+2*m*t*c[1]+t*t*e[1]))
                p0=e
        elif op in('closePath','endPath'):
            if len(cur)>2: polys.append(cur)
            cur=[]
    if not polys: return None
    g=None
    for p in polys:
        try: q=Polygon(p).buffer(0)
        except Exception: continue
        g=q if g is None else g.symmetric_difference(q)
    return g
class F:
    def __init__(s,path):
        s.t=TTFont(path); t2=TTFont(path); t2.flavor=None; b=io.BytesIO(); t2.save(b)
        s.font=hb.Font(hb.Face(b.getvalue())); s.gs=s.t.getGlyphSet(); s.order=s.t.getGlyphOrder(); s.cache={}
    def shape(s,txt,kern=True):
        buf=hb.Buffer();buf.add_str(txt);buf.guess_segment_properties();hb.shape(s.font,buf,{'kern':kern,'calt':False,'liga':False})
        return [(s.order[i.codepoint],p.x_advance,p.x_offset) for i,p in zip(buf.glyph_infos,buf.glyph_positions)]
    def poly(s,n):
        if n not in s.cache: s.cache[n]=flat(s.gs,n)
        return s.cache[n]
    def dist(s,a,b,kern=True):
        r=s.shape(a+b,kern)
        if len(r)!=2: return None
        A=s.poly(r[0][0]);B=s.poly(r[1][0])
        if A is None or B is None or A.is_empty or B.is_empty: return None
        return A.distance(affinity.translate(B,r[0][1])), r[0][1]-A.bounds[2]+B.bounds[0], r

from fontTools.otlLib.builder import buildPairPosGlyphs,buildValue
from shapely import affinity
from shapely.ops import unary_union
QUOTES="’'‘”“\""
def ombre(P,h):
    return unary_union([P,affinity.translate(P,0,-h)]).convex_hull if P.geom_type=='Polygon' else unary_union([g.union(affinity.translate(g,0,-h)).convex_hull for g in P.geoms])
def corrige(path,ecrit=True):
    f=F(path); t=f.t; cm=t.getBestCmap(); xh=t['OS/2'].sxHeight
    from shapely.geometry import box
    n=f.poly(cm[ord('n')]).intersection(box(-5000,0.3*xh,5000,0.7*xh)); adv_n=f.shape('n',False)[0][1]   # de fût à fût : la bande du milieu, sans les empattements
    nn=n.distance(affinity.translate(n,adv_n)); seuil=0.5*nn
    lettres=[chr(c) for c in cm if unicodedata.category(chr(c))[0]=='L']
    adv={g:w for g,(w,_) in t['hmtx'].metrics.items()}
    pairs={}; pire=None
    for q in QUOTES:
        if ord(q) not in cm: continue
        Q=ombre(f.poly(cm[ord(q)]),0.5*xh)
        for c in lettres:
            L=f.poly(cm[ord(c)])
            if L is None or L.is_empty: continue
            for a,b in((c,q),(q,c)):
                r=f.shape(a+b,True)
                if len(r)!=2: continue
                g1,g2=r[0][0],r[1][0]; k=r[0][1]-adv[g1]
                if k>=0: continue
                A,B=(L,Q) if a==c else (Q,L)
                d=lambda kk:A.distance(affinity.translate(B,adv[g1]+kk))
                besoin=min(d(0),seuil)
                if d(k)>=besoin-1: continue
                lo,hi=k,0                      # le plus petit rapprochement qui respecte le blanc
                for _ in range(12):
                    m=(lo+hi)/2
                    if d(m)>=besoin: hi=m
                    else: lo=m
                nk=int(round(hi))
                if d(nk)<besoin-0.5: nk+=1     # l'arrondi ne doit pas repasser sous le blanc demandé
                pairs[(g1,g2)]=nk-k
                if pire is None or d(k)<pire[1]: pire=(a+b,round(d(k)),round(d(nk)),k,nk)
    if pairs and ecrit:
        from fontTools.ttLib.tables import otTables as ot           # une table ajoutée après le crénage : elle porte seulement l'écart à rattraper
        gpos=t['GPOS'].table; lk=ot.Lookup(); lk.LookupType=2; lk.LookupFlag=0
        lk.SubTable=buildPairPosGlyphs({p:(buildValue({'XAdvance':v}),None) for p,v in pairs.items()},t.getReverseGlyphMap()); lk.SubTableCount=len(lk.SubTable)
        gpos.LookupList.Lookup.append(lk); gpos.LookupList.LookupCount=len(gpos.LookupList.Lookup); vus=set()
        for fr in gpos.FeatureList.FeatureRecord:
            if fr.FeatureTag=='kern' and id(fr.Feature) not in vus:
                vus.add(id(fr.Feature)); fr.Feature.LookupListIndex.append(gpos.LookupList.LookupCount-1); fr.Feature.LookupCount=len(fr.Feature.LookupListIndex)
        t.save(path)
    return len(pairs),round(nn),pire
if __name__=='__main__':
    for p in sys.argv[1:]:
        n,nn,pire=corrige(p); print(os.path.basename(p),'| nn',nn,'| paires corrigées',n,'| pire (paire, avant, après, crénage avant, après)',pire)
