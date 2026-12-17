# Kurulum dosyası (ApotheonTR-Kurulum.exe)

Kurulum **oyun dosyası içermez**. İçinde yalnızca:

- `yama/**/*.atrp` — çevrilen her dosya için orijinale göre fark (kopyala/ekle komutları + çeviri metni),
- `yama/exe_map.tsv` — exe içindeki 335 metnin çeviri listesi; exe yaması kullanıcının bilgisayarında Mono.Cecil ile üretilir,
- `ApotheonTR.dll` — altyazı ve zırh/silah adları için kendi kodumuz (`araclar/altyazi`),
- `ApotheonTR-Yama.exe` — farkları uygulayan araç (.NET 4, `yamaci/`).

Kurulum sırasında araç:

1. Her dosyanın orijinal sürümle aynı olduğunu SHA-256 ile doğrular (`dosya.orig` varsa onu kullanır). Biri bile uymazsa hiçbir şeye dokunmaz.
2. Yeni dosyaları geçici klasörde üretir ve her birini beklenen SHA-256 ile doğrular.
3. Orijinali `dosya.orig` olarak saklar (zaten varsa dokunmaz) ve yeni dosyayı yazar.

Font XNB dosyaları (LZX + DXT3) için `ATRP2` biçimi kullanılır: araç orijinal dokuyu açar ve
`fonttahmin.py`'deki hesapla mevcut glifleri yeniden üretir; fark dosyası yalnızca eklenen Türkçe harfleri taşır.

## Üretmek

```
dotnet build yamaci -c Release
python3 uret_yama.py <orijinal oyun> <yamalı dosyalar> ../exe-yama/exe_map.json yama yamaci/bin/Release/net40/ApotheonTR-Yama.exe
# arac/ klasörüne: ApotheonTR-Yama.exe(.config), Mono.Cecil.dll, Mono.Cecil.Rocks.dll, UCUNCU-TARAF.txt
makensis kurulum.nsi
```

Üçüncü taraf lisansları: `UCUNCU-TARAF.txt`.
