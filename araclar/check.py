import json,sys,glob
R=json.load(open('dialog_en.json')); T={}
for f in glob.glob('ceviri/dialog_*.json'): T.update(json.load(open(f)))
pre=sys.argv[1]
need={r['en'] for r in R if r['dosya'].startswith(pre)}
ok=set(chr(c) for c in range(32,127))|set('çÇğĞıİöÖşŞüÜ')
print('eksik:',[x for x in need if x not in T])
print('font dışı:',{c for v in T.values() for c in v if c not in ok})
print('boşluk uyumsuz:',[k for k,v in T.items() if (k[:1]==' ')!=(v[:1]==' ') or (k[-1:]==' ')!=(v[-1:]==' ')])
allneed={r['en'] for r in R}; print('toplam ilerleme: %d/%d'%(len([x for x in allneed if x in T]),len(allneed)))
