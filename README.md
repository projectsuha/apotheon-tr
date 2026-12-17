# Apotheon Türkçe Yama

**Apotheon** (Alientrap, 2015) için gayriresmi Türkçe çeviri — hayran yaması.
*Unofficial Turkish fan translation of Apotheon.*

Oyunun tamamı Türkçe: diyaloglar, eşya ve görev metinleri, harita, ipuçları,
menüler ve açılış videosu altyazıları. Fontlara Türkçe harfler (ç ğ ı İ ö ş ü) eklendi.
Steam sürümünde denendi.

Bu depoda **oyun dosyası yoktur**: yalnızca çeviri metinleri ve yamayı üreten
betikler bulunur. Yamayı üretmek için oyunun kendi kopyanız gerekir.

Anahtar kelimeler: Apotheon Türkçe yama, Apotheon Türkçe çeviri, Apotheon Turkish patch.

## İndir ve kur

1. [Releases](https://github.com/projectsuha/apotheon-tr/releases/latest) sayfasından **ApotheonTR-Kurulum-1.1.zip** dosyasını indirin ve açın.
2. Oyunu kapatın, **ApotheonTR-Kurulum-1.1.exe**'yi çalıştırın. Kurulum Steam'deki oyun klasörünü kendisi bulur.
   Dosya imzasız olduğu için Windows SmartScreen uyarı verebilir: *Ek bilgi → Yine de çalıştır*.
3. Kaldırmak için: Denetim Masası → Programlar → *Apotheon Türkçe Yama* ya da oyun klasöründeki `ApotheonTR-Kaldir.exe`.

Kurulum **oyun dosyası içermez**; bilgisayarınızdaki orijinal dosyaları doğrular, çeviriyi onların üzerine uygular ve
orijinalleri `.orig` olarak saklar. Dosyalar beklenen sürümle eşleşmezse hiçbir şeyi değiştirmeden durur.
Steam sürümü (Windows) ile denenmiştir. Ayrıntılar: [`araclar/kurulum/OKUBENI.md`](araclar/kurulum/OKUBENI.md).

## Ne çevrildi

| Bölüm | Kaynak | Durum |
|---|---|---|
| Diyaloglar (643 satır, 93 dosya) | `Dialog/conversations/**/*.xnb` | Tamam |
| Eşya, tabela, karakter, görev, harita metinleri (971) | `Content/{GameObjects,Characters,Settings}/*.xml` | Tamam |
| Yükleme ekranı ipuçları | `Content/Settings/Misc.xml` | Tamam |
| Menüler, mesaj kutuları, eşya bilgisi kalıpları (335) | `Apotheon.exe` içindeki metinler | Tamam |
| Zırh / silah yükseltme türü adları | `Apotheon.exe` + `ApotheonTR.dll` | Tamam |
| Açılış videosu altyazıları (11 satır) | `Content/Videos/opening_720p.wmv` üstüne çizilen katman | Tamam |
| Türkçe harfler (ç ğ ı İ ö ş ü) | `Content/Fonts`, `Content`, `Dialog` fontları | Tamam |

Bilerek İngilizce bırakılanlar: tuş ayarları eylem adları (kayıtlı tuş
atamalarında anahtar olarak kullanılıyor), çok oyunculu sunucu listesi sütunları,
jenerik videosu.

## Klasörler

- `ceviri/` — Çeviri tabloları. Her dosya `{"İngilizce metin": "Türkçe metin"}` biçiminde.
  - `dialog_*.json` diyaloglar, `misc_tips.json` ipuçları,
    `xml_characters.json`, `xml_settings.json`, `xml_go1.json`, `xml_go2.json` XML metinleri.
- `araclar/` — Yamayı üreten betikler.
  - `extract.py`, `dlg.py`, `apply.py` — diyalog XNB dosyalarını okur / yazar.
  - `xmltext.py` — XML'lerdeki yalnızca görüntülenen alanları çıkarır / değiştirir
    (kimlik alanlarına dokunmaz).
  - `check.py`, `checkx.py` — eksik çeviri ve fontta olmayan karakter denetimi.
  - `buildfont.py`, `verify.py`, `render.py`, `render2.py` — SpriteFont'lara Türkçe harf ekler, doğrular, önizler.
  - `xnb/` — XNB paketleme / açma (Node.js, `xnb` npm paketi).
  - `exe-yama/` — Mono.Cecil ile `Apotheon.exe` yamalayıcı (`patcher.csproj`),
    menü çeviri tablosu (`exe_tr.py`) ve üretilen eşleme (`exe_map.json`).
  - `altyazi/` — Açılış videosu altyazı kütüphanesi `ApotheonTR.dll` kaynağı (.NET Framework 4.0)
    ve görünüm önizleme betiği.
  - `ceviri-uretim/` — Uzun XML metinlerinin çevirisinin yazıldığı betikler (kayıt amaçlı).

## Gereksinimler

- Python 3 + Pillow
- Node.js + `npm install xnb@1.3.0-a`
  (`decomp.mjs` için `xnb` paketinin `xnb.module.js` dosyası `xnbx.mjs` adıyla kopyalanıp
  sonuna `export { Presser, BufferReader }` eklenmelidir; bu kopya depoya konmadı)
- .NET SDK 8 (yamalayıcı ve `ApotheonTR.dll` derlemesi için)

## Yamanın yapısı (oyun klasörüne göre)

```
Apotheon.exe                    menüler + karakter adı düzeltmeleri + altyazı katmanı + zırh türleri
ApotheonTR.dll                  altyazı zamanlaması ve tür adları (exe ile aynı klasörde olmalı)
Content/Fonts/*.xnb             Türkçe harfli fontlar (Capitalis fontlarında i -> İ)
Content/{dialogueFont,font}.xnb, Content/Particles/Textures/menufont.xnb
Content/{Characters,GameObjects,Settings}/**/*.xml
Dialog/dialogueFont.xnb, Dialog/conversations/**/*.xnb
```

Kurulumda her dosyanın orijinali yanına `.orig` olarak yedeklenir. Steam'in dosya
doğrulaması yamayı geri alır.

## Önemli notlar

- Kod üç karakteri adıyla tanır (`Dionysus`, `Nymph`, `Asclepian`). XML'de bu adlar
  çevrildiği için exe'deki karşılaştırmalar da Türkçe adlara (`Dionysos`, `Peri`,
  `Asklepios Rahibi`) çevrildi. XML yaması exe yaması olmadan kullanılmamalı.
- `CapitalisTypOasis` fontları yalnızca büyük harf çizer; Türkçe için küçük `i`
  glifi `İ` ile değiştirildi.
- Açılış videosundaki İngilizce yazı görüntüye gömülüdür; exe'ye eklenen kod oynatma
  sırasında o şeridi hemen üstündeki görüntüyle örter ve Türkçe satırı oyunun fontuyla
  çizer. Eklenen kod try/catch içindedir; hata olursa video altyazısız oynar.
- Fontlarda â/î/û yoktur, bu yüzden "hâlâ" yerine "hala" yazıldı.

Apotheon ve tüm oyun içeriği Alientrap'e aittir. Bu proje resmi değildir.
