# Yamali oyun dosyalarindan (payload/) ve orijinallerden yama/ klasorunu uretir.
# Kullanim: python3 uret_yama.py <orijinal oyun klasoru> <yamali klasor> <exe_map.json> <yama cikis> <ApotheonTR-Yama.exe>
#   - Degisen her dosya icin <yol>.atrp fark dosyasi (ATRP1; font XNB icin ATRP2)
#   - Apotheon.exe icin fark yok: exe_map.tsv + exe.txt; exe yamasi kullanicinin bilgisayarinda uretilir
#   - dosyalar_kaldir.nsh: kaldiricinin geri yukleyecegi dosya listesi
import os, sys, hashlib, json, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import farkuret as F
ORIG, P, MAP, O, TOOL = sys.argv[1:6]
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
os.makedirs(O, exist_ok=True); allrel = []; n = 0
for d, _, fs in os.walk(P):
    for f in fs:
        r = os.path.relpath(os.path.join(d, f), P)
        if r in ('Apotheon.exe', 'ApotheonTR.dll'): continue
        allrel.append(r); o = os.path.join(ORIG, r)
        if open(o, 'rb').read() == open(os.path.join(P, r), 'rb').read(): continue
        raw = open(o, 'rb').read(); acik = None
        if raw[:3] == b'XNB' and raw[5] & 0x80:   # LZX ile sikistirilmis: araciyla ac
            tmp = os.path.join(O, '_acik.tmp')
            subprocess.run(([] if os.name == 'nt' else ['mono']) + [TOOL, '--ac', o, tmp], check=True)
            acik = open(tmp, 'rb').read(); os.remove(tmp)
        out = os.path.join(O, r + '.atrp'); os.makedirs(os.path.dirname(out), exist_ok=True)
        F.make(o, os.path.join(P, r), out, acik)
        assert F.apply(o, out, acik) == open(os.path.join(P, r), 'rb').read(), r
        n += 1
open(os.path.join(O, 'exe.txt'), 'w').write(h(os.path.join(ORIG, 'Apotheon.exe')) + '\n' + h(os.path.join(P, 'Apotheon.exe')) + '\n')
esc = lambda s: s.replace('\\', '\\\\').replace('\t', '\\t').replace('\n', '\\n').replace('\r', '\\r')
with open(os.path.join(O, 'exe_map.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    for e in json.load(open(MAP)): f.write(f"{e['m']}\t{e['o']}\t{esc(e['s'])}\t{esc(e['tr'])}\n")
shutil.copy(os.path.join(P, 'ApotheonTR.dll'), os.path.join(O, 'ApotheonTR.dll'))
with open('dosyalar_kaldir.nsh', 'w', encoding='utf-8') as u:
    for r in sorted(allrel + ['Apotheon.exe']): u.write('  !insertmacro TRUNFILE "%s"\n' % r.replace('/', '\\'))
print(n, 'fark dosyasi')
