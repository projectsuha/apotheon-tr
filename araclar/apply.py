# Kullanım: apply.py <ham_xnb_kök> <çıktı_kök> <çeviri.json>... ; yalnızca en az bir satırı çevrilen dosyaları yazar
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dlg import parse,rebuild
src,out=sys.argv[1],sys.argv[2]; T={}
for j in sys.argv[3:]: T.update(json.load(open(j)))
nf=nl=0; missing=0
for d,_,fs in sorted(os.walk(src)):
  for f in sorted(fs):
    p=os.path.join(d,f); b=open(p,'rb').read()
    if not f.endswith('.xnb') or b'DialoguePipeline' not in b[:300]: continue
    st=parse(b); repl={}
    for fl,s,e,t in st:
      if fl in('Subtitle','PreviewText') and t and t.strip():
        if t in T: repl[s]=T[t]
        else: missing+=1
    if not repl: continue
    nb=rebuild(b,st,repl); st2=parse(nb)  # yeniden ayrıştırarak doğrula
    got=[t for fl,s,e,t in st2 if fl in('Subtitle','PreviewText') and t and t.strip()]
    assert all(g in T.values() or g not in T for g in got)
    o=os.path.join(out,os.path.relpath(p,src)); os.makedirs(os.path.dirname(o),exist_ok=True); open(o,'wb').write(nb)
    nf+=1; nl+=len(repl)
print('yazılan dosya',nf,'çevrilen satır',nl,'çevrilmemiş satır',missing)
