# Les espaces insécables qui manquent : U+00A0 (insécable) et U+202F (fine insécable, celle d'avant ; ! ? »).
#   python3 outils/endless_nameless.py police/fonts/*/*        ajoute sur place, dans chaque fichier (OTF, TTF, WOFF2, variable)
# U+00A0 : le même dessin que l'espace. U+202F : l'espace fine de la police si elle en a une (U+2009) ;
# sinon un signe neuf « uni202F », vide, large de 6 dixièmes de l'espace. Chasse fixe et polices en photo : le même dessin que l'espace.
# Ne touche pas à la version : voir outils/breed.py.
import sys,os
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.misc.psCharStrings import T2CharString
def pose(t,code,nom):
    for st in t['cmap'].tables:
        if st.isUnicode() and st.format in (4,12,13) and (code<0x10000 or st.format!=4): st.cmap[code]=nom
def ajoute(path):
    t=TTFont(path); cm=t.getBestCmap(); fait=[]
    if 0x20 not in cm: return os.path.basename(path),'pas d’espace'
    esp=cm[0x20]; large=t['hmtx'][esp][0]
    if 0xA0 not in cm: pose(t,0xA0,esp); fait.append('00A0=espace')
    if 0x202F not in cm:
        photo=any(k in t for k in('sbix','CBDT','SVG '))
        if 0x2009 in cm: pose(t,0x202F,cm[0x2009]); fait.append('202F=fine')
        elif t['post'].isFixedPitch or photo: pose(t,0x202F,esp); fait.append('202F=espace')
        else:
            nom='uni202F'; w=int(round(large*0.6)); ordre=list(t.getGlyphOrder()); assert nom not in ordre
            for k in t.keys(): t[k]                           # tout lire avant d'ajouter un signe
            if 'glyf' in t:
                t['glyf'][nom]=Glyph()
                if 'gvar' in t: t['gvar'].variations[nom]=[]
            else:
                top=t['CFF '].cff.topDictIndex[0]; cs=top.CharStrings; pr=top.Private if hasattr(top,'Private') else top.FDArray[0].Private
                c=T2CharString(program=([] if w==pr.defaultWidthX else [w-pr.nominalWidthX])+['endchar'],private=pr,globalSubrs=cs.globalSubrs)
                cs.charStringsIndex.append(c); cs.charStrings[nom]=len(cs.charStringsIndex)-1; top.charset.append(nom)
            t.setGlyphOrder(ordre+[nom]); t['hmtx'][nom]=(w,0)
            if 'vmtx' in t: t['vmtx'][nom]=t['vmtx'][esp]
            if 'HVAR' in t:                                   # la largeur varie comme celle de l'espace
                h=t['HVAR'].table
                if h.AdvWidthMap is None:
                    from fontTools.varLib import builder
                    h.AdvWidthMap=builder.buildVarIdxMap([i for i in range(len(ordre))]+[ordre.index(esp)],ordre+[nom])
                else: h.AdvWidthMap.mapping[nom]=h.AdvWidthMap.mapping[esp]
            if 'GDEF' in t and t['GDEF'].table.GlyphClassDef and esp in t['GDEF'].table.GlyphClassDef.classDefs: t['GDEF'].table.GlyphClassDef.classDefs[nom]=t['GDEF'].table.GlyphClassDef.classDefs[esp]
            pose(t,0x202F,nom); fait.append(f'202F=neuf({w})')
    if fait: t.save(path)
    return os.path.basename(path),' '.join(fait) or 'rien à faire'
if __name__=='__main__':
    for p in sys.argv[1:]: print(*ajoute(p),sep=' | ')
