# Le crénage qui colle deux signes (« peut-être » lu « peutêtre », le F soudé au l, le î qui cogne le F).
#   python3 outils/stay_away.py police/fonts/otf/*.otf             corrige sur place
#   python3 outils/stay_away.py --mesure police/fonts/otf/*.otf    compte seulement
# Pour chaque paire de signes que le crénage rapproche : si l'encre des deux arrive à moins d'un cinquième du blanc
# entre deux n (20 millièmes de cadratin au plus), on desserre jusqu'aux deux cinquièmes de ce blanc (40 millièmes au plus),
# sans jamais dépasser le blanc de la police sans crénage.
# Les retouches vont dans une table ajoutée après le crénage existant : aucune autre paire ne bouge.
# Ne touche ni aux WOFF2 ni à la version : voir outils/breed.py.
import sys,os,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from something_in_the_way import F
from fontTools.ttLib.tables import otTables as ot
from fontTools.otlLib.builder import buildPairPosGlyphs,buildValue
from shapely import affinity
from concurrent.futures import ProcessPoolExecutor
def corrige(path,ecrit=True):
    f=F(path); t=f.t; cm=t.getBestCmap(); u=t['head'].unitsPerEm/1000
    adv={g:w for g,(w,_) in t['hmtx'].metrics.items()}
    ref='n' if ord('n') in cm else 'H'; n=f.poly(cm[ord(ref)]); g=n.distance(affinity.translate(n,adv[cm[ord(ref)]]))
    alerte=min(max(6*u,0.2*g),20*u); cible=min(max(12*u,0.4*g),40*u)      # plafonds : dans une police large, le blanc entre deux n n'est plus une mesure du contact
    signes=[c for c in sorted(cm) if unicodedata.category(chr(c))[0] in 'LNPS']
    P={}
    for c in signes:
        try: p=f.poly(cm[c])
        except Exception: continue                    # un contour sans point d'appui : on ne mesure pas ce signe
        if p is not None and not p.is_empty: P[c]=(cm[c],p,p.bounds)
    pairs={}; ex=[]
    for a,(ga,A,ba) in P.items():
        for b,(gb,B,bb) in P.items():
            r=f.shape(chr(a)+chr(b),True)
            if len(r)!=2 or r[0][0]!=ga or r[1][0]!=gb: continue
            k=r[0][1]-adv[ga]
            if k>=0 or adv[ga]+k+bb[0]-ba[2]>alerte: continue
            d=lambda kk:A.distance(affinity.translate(B,adv[ga]+kk))
            dk=d(k)
            if dk>=alerte: continue
            besoin=min(d(0),cible)
            if dk>=besoin-1: continue
            lo,hi=k,0
            for _ in range(12):
                m=(lo+hi)/2
                if d(m)>=besoin: hi=m
                else: lo=m
            nk=int(round(hi))
            if d(nk)<besoin-0.5: nk+=1
            nk=min(nk,0)
            if nk>k: pairs[(ga,gb)]=nk-k; ex.append((dk,chr(a)+chr(b)))
    if pairs and ecrit:
        gpos=t['GPOS'].table
        lk=ot.Lookup(); lk.LookupType=2; lk.LookupFlag=0
        lk.SubTable=buildPairPosGlyphs({p:(buildValue({'XAdvance':v}),None) for p,v in pairs.items()},t.getReverseGlyphMap()); lk.SubTableCount=len(lk.SubTable)
        gpos.LookupList.Lookup.append(lk); gpos.LookupList.LookupCount=len(gpos.LookupList.Lookup); i=gpos.LookupList.LookupCount-1
        vus=set()
        for fr in gpos.FeatureList.FeatureRecord:
            if fr.FeatureTag=='kern' and id(fr.Feature) not in vus:
                vus.add(id(fr.Feature)); fr.Feature.LookupListIndex.append(i); fr.Feature.LookupCount=len(fr.Feature.LookupListIndex)
        t.save(path)
    ex.sort()
    return os.path.basename(path),round(g),len(pairs),' '.join(x for _,x in ex[:40])
if __name__=='__main__':
    a=sys.argv[1:]; ecrit='--mesure' not in a; a=[x for x in a if x!='--mesure']
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(corrige,a,[ecrit]*len(a)): print(*r,sep=' | ',flush=True)
