# Lit le crénage d'une paire dans le fichier : toutes les tables de la fonction « kern », par classes ou paire par paire.


def kern(f, L, R):
    gp = f['GPOS'].table; tables = sorted({i for r in gp.FeatureList.FeatureRecord if r.FeatureTag == 'kern' for i in r.Feature.LookupListIndex})
    total = 0
    for i in tables:
        for st in gp.LookupList.Lookup[i].SubTable:
            st = getattr(st, 'ExtSubTable', st)
            if L not in st.Coverage.glyphs:
                continue
            if st.Format == 1:
                v = next((p.Value1 for p in st.PairSet[st.Coverage.glyphs.index(L)].PairValueRecord if p.SecondGlyph == R), False)
                if v is False:
                    continue                                # paire absente d'ici : la table suivante peut la donner
            else:
                v = st.Class1Record[st.ClassDef1.classDefs.get(L, 0)].Class2Record[st.ClassDef2.classDefs.get(R, 0)].Value1
            total += getattr(v, 'XAdvance', 0) if v else 0
            break                                           # une seule réponse par table
    return total
