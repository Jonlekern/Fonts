# Après une retouche des fichiers livrés (outils/stay_away.py, outils/endless_nameless.py, outils/something_in_the_way.py) :
#   python3 outils/breed.py --woff2 police ...   refait les WOFF2 de ces polices depuis leurs OTF/TTF (après stay_away.py)
#   python3 outils/breed.py                      pour chaque fichier de police modifié depuis le dernier commit :
#                                                    version + 0.001 (noms 3 et 5, head), puis la page, le README et les zips de sa police
import sys,os,re,glob,subprocess,zipfile
from fontTools.ttLib import TTFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
EXT=('.otf','.ttf','.woff2')
def woff2(polices):
    for d in polices:
        for p in sorted(glob.glob(f'{d}/fonts/otf/*.otf')+glob.glob(f'{d}/fonts/ttf/*.ttf')):
            w=TTFont(p); w.flavor='woff2'; w.save(f'{d}/fonts/woff2/'+os.path.splitext(os.path.basename(p))[0]+'.woff2')
        print(d,'woff2 refaits')
def suivante(v): a,b=v.split('.'); return f'{a}.{int(b)+1:0{len(b)}d}'
def version():
    mod=[l[3:].strip('"') for l in subprocess.run(['git','-c','core.quotepath=off','status','--porcelain'],capture_output=True,text=True).stdout.splitlines() if l[3:].strip('"').lower().endswith(EXT) and '/fonts/' in l]
    fam={}
    for p in mod:
        t=TTFont(p); nm=t['name']; m=re.search(r'Version (\d+\.\d+)',nm.getDebugName(5) or '')
        if not m: print('sans version :',p); continue
        old=m[1]; new=suivante(old)
        for r in nm.names:
            if r.nameID in(3,5):
                s=r.toUnicode()
                if old in s: r.string=s.replace(old,new,1)
        t['head'].fontRevision=float(new); t.save(p); fam.setdefault(p.split('/')[0],{})[old]=new
    for d,v in sorted(fam.items()):
        for f in (d+'/index.html',d+'/README.md'):
            if not os.path.exists(f): continue
            s=open(f,encoding='utf-8').read(); n=0
            for old,new in sorted(v.items(),reverse=True):
                s,k=re.subn(r'(Version\s+|version\s+|\bv)'+re.escape(old)+r'(?!\d)',lambda m:m[1]+new,s); n+=k
            if n: open(f,'w',encoding='utf-8').write(s)
            print(f,'mentions changées :',n)
        fichiers={os.path.basename(p):p for p in glob.glob(d+'/fonts/**/*',recursive=True) if p.lower().endswith(EXT)}
        for z in [x for x in glob.glob(d+'/*') if x.lower().endswith('.zip')]:
            old=zipfile.ZipFile(z); items=[(i,old.read(i.filename)) for i in old.infolist()]; old.close(); k=0
            with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as nz:
                for i,data in items:
                    b=os.path.basename(i.filename)
                    if b in fichiers and not i.is_dir(): data=open(fichiers[b],'rb').read(); k+=1
                    nz.writestr(i,data,zipfile.ZIP_DEFLATED)
            print(z,'fichiers remplacés :',k,'/',len(items))
        print(d,v)
if __name__=='__main__':
    if '--woff2' in sys.argv: woff2([a for a in sys.argv[1:] if a!='--woff2'])
    else: version()
