import os,sys,json
sys.path.insert(0,'.')
from dlg import parse,rebuild
root=sys.argv[1]; rows=[]; nfiles=0
for d,_,fs in sorted(os.walk(root)):
  for f in sorted(fs):
    p=os.path.join(d,f); b=open(p,'rb').read()
    if not f.endswith('.xnb') or b'DialoguePipeline' not in b[:300]: continue
    st=parse(b); nfiles+=1
    # gidiş-dönüş testi: aynı metinlerle yeniden kur, bayt bayt aynı mı
    same=rebuild(b,st,{s:t for fl,s,e,t in st if fl in('Subtitle','PreviewText') and t})
    assert same==b,p
    for fl,s,e,t in st:
      if fl in('Subtitle','PreviewText') and t and t.strip():
        rows.append({'dosya':os.path.relpath(p,root).replace(os.sep,'/'),'alan':fl,'en':t})
json.dump(rows,open('dialog_en.json','w'),ensure_ascii=False,indent=1)
print(nfiles,'dosya',len(rows),'satır',len({r['en'] for r in rows}),'benzersiz',sum(len(r['en'].split()) for r in rows),'kelime')
import collections; print(collections.Counter(r['alan'] for r in rows))
