import json,sys,glob
R=json.load(open('xml_en.json')); T={}
for f in glob.glob('ceviri/*.json'): T.update(json.load(open(f)))
pre=sys.argv[1]
need=[r['en'] for r in R if r['dosya'].startswith(pre)]
ok=set(chr(c) for c in range(32,127))|set('çÇğĞıİöÖşŞüÜ\n\r\t')
print('eksik:',len([x for x in set(need) if x not in T]), [x for x in set(need) if x not in T][:5])
bad={c for v in T.values() for c in v if c not in ok}; print('font dışı:',bad)
allx={r['en'] for r in R}; print('XML ilerleme: %d/%d'%(len([x for x in allx if x in T]),len(allx)))
