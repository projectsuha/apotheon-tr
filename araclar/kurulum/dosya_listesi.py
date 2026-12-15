# payload/ klasöründeki dosyalardan NSIS kurulum/kaldırma listelerini üretir.
# Kullanım: payload/ içine oyun klasörü yapısında yamalı dosyaları koyun, sonra:
#   python3 dosya_listesi.py && makensis kurulum.nsi
import os
files = sorted(os.path.relpath(os.path.join(d, f), 'payload').replace('/', '\\')
               for d, _, fs in os.walk('payload') for f in fs)
with open('dosyalar_kur.nsh', 'w', encoding='utf-8') as k, open('dosyalar_kaldir.nsh', 'w', encoding='utf-8') as u:
    for rel in files:
        k.write(f'  !insertmacro TRFILE "{os.path.dirname(rel)}" "{os.path.basename(rel)}"\n')
        u.write(f'  !insertmacro TRUNFILE "{rel}"\n')
print(len(files), 'dosya')
