import json,re,sys
R=json.load(open('ldstr.json'))
T={
# ana menu / duraklatma
"Continue":"Devam Et","Campaign":"Kampanya","Online":"Çevrimiçi","Local":"Yerel","Options":"Ayarlar","Credits":"Jenerik","Quit":"Çıkış",
"Load Game":"Yükle","New Game":"Yeni Oyun","Restart":"Baştan Al","Back":"Geri","BACK":"GERİ","Resume":"Devam Et","Inventory":"Envanter",
"World Map":"Harita","Local Map":"Bölge","Save Game":"Kaydet","Last Save":"Son Kayıt","Controls":"Kontroller","Craft":"Üretim",
"Select Class":"Sınıf Seç","Select Team":"Takım Seç","Settings":"Ayarlar","Start":"Başla","Difficulty":"Zorluk","Chapter Select":"Bölüm Seç",
"OPTIONS":"AYARLAR","Set Controls":"Tuş Ayarları","Gamepad":"Oyun Kolu","Advanced":"Gelişmiş","Apply":"Uygula","Main":"Genel","Movement":"Hareket",
"Reset All":"Hepsini Sıfırla","Select":"Seç","Enter IP":"IP Gir","Refresh":"Yenile","Player Setup":"Oyuncu Ayarları","Host":"Oyun Kur","Join":"Katıl",
"Switch map":"Harita Değiştir","Bots":"Botlar","Skin":"Görünüm","Servers":"Sunucular","Local Game":"Yerel Oyun","Local Settings":"Yerel Ayarlar",
"Host Game":"Oyun Kur","MP Options":"Çok Oyunculu Ayarlar","Select Slot":"Yuva Seç","Slot":"Yuva",
# secenek etiketleri
"Send Stats:":"İstatistik Gönder:","Effects:":"Efektler:","Music:":"Müzik:","Voice:":"Seslendirme:","Ingame Subtitles:":"Oyun İçi Altyazı:",
"Resolution:":"Çözünürlük:","FullScreen:":"Tam Ekran:","Shadows:":"Gölgeler:",
"Resolution: ":"Çözünürlük: ","FullScreen: ":"Tam Ekran: ","Fullscreen: ":"Tam Ekran: ","VSync: ":"VSync: ","Shadows: ":"Gölgeler: ",
"Ingame Subtitles: ":"Oyun İçi Altyazı: ","Small":"Küçük","Large":"Büyük","Font Size: ":"Yazı Boyutu: ","Send Stats: ":"İstatistik Gönder: ",
"Bot Difficulty: ":"Bot Zorluğu: ","Difficulty: ":"Zorluk: ","Hold to Jump: ":"Zıplamak İçin Basılı Tut: ","Mouse Control: ":"Fare Kontrolü: ",
"Double Tap Roll: ":"Çift Dokunuşla Yuvarlan: ","Name: ":"Ad: ","Color: ":"Renk: ","Team: ":"Takım: ","Class: ":"Sınıf: ","Map: ":"Harita: ",
"Bots: ":"Botlar: ","Player Limit: ":"Oyuncu Sınırı: ","Frag Limit: ":"Leş Sınırı: ","Time Limit: ":"Süre Sınırı: ","Mode: ":"Mod: ",
"Weapons: ":"Silahlar: ","Gamepad: ":"Oyun Kolu: ","Music:  ":"Müzik:  ","SFX:  ":"Efekt:  ","Voice:  ":"Seslendirme:  ","In Air Roll: ":"Havada Yuvarlanma: ",
"Health: ":"Can: ",
"On":"Açık","Off":"Kapalı","Warrior":"Savaşçı","Champion":"Şampiyon","Olympian":"Olimposlu","Wheel Up":"Tekerlek Yukarı","Wheel Down":"Tekerlek Aşağı",
# mesaj kutulari
"Yes":"Evet","No":"Hayır","Okay":"Tamam","okay":"tamam","Exit current game?":"Mevcut oyundan çıkılsın mı?","Exit to desktop?":"Masaüstüne çıkılsın mı?",
"Travel to ":"Şuraya gidilsin mi: ","?":"?","No Altar of Zephyr discovered in ":"Burada keşfedilmiş Zephyros Sunağı yok: ",
"Cannot travel while a save operation is taking place.":"Kayıt işlemi sürerken seyahat edilemez.",
"Cannot travel while a save operation is taking place":"Kayıt işlemi sürerken seyahat edilemez",
"Can't change difficulty in Olympian mode":"Olimposlu modunda zorluk değiştirilemez","No Controller Detected":"Oyun Kolu Bulunamadı",
"Two Controllers Required":"İki Oyun Kolu Gerekli","Cannot save during combat":"Savaş sırasında kayıt yapılamaz","Cannot save during dialog":"Konuşma sırasında kayıt yapılamaz",
"Could not play video":"Video oynatılamadı","Game Complete":"Oyun Tamamlandı","Gigantomachy Local Arena Unlocked\nOlympian Difficulty Unlocked":"Gigantomakhia Yerel Arenası Açıldı\nOlimposlu Zorluğu Açıldı",
"Error occured. Hit 'continue' to keep playing. If this happens repeatedly, try restarting game or loading an older saved game":"Bir hata oluştu. Oynamaya devam etmek için 'devam et'e bas. Bu tekrar tekrar olursa oyunu yeniden başlatmayı ya da daha eski bir kaydı yüklemeyi dene",
"Altar of Zephyr":"Zephyros Sunağı"," found":" bulundu"," added to inventory":" envantere eklendi",
"Not available in alpha":"Alfa sürümünde yok","Enter IP address":"IP adresini gir",
"No servers online. Host a game to start one":"Çevrimiçi sunucu yok. Bir tane başlatmak için oyun kur",
"Set your name / skin in Player Options before hosting a game":"Oyun kurmadan önce Oyuncu Ayarları'ndan adını / görünümünü belirle",
"Set your name / skin in Player Options before joining a game":"Bir oyuna katılmadan önce Oyuncu Ayarları'ndan adını / görünümünü belirle",
"For best online experience join a server in your country or near - or host your own game.":"En iyi çevrimiçi deneyim için ülkendeki ya da yakındaki bir sunucuya katıl - veya kendi oyununu kur.",
"No Servers Found.":"Sunucu Bulunamadı.","Server is full":"Sunucu dolu","Could not connect to master server.":"Ana sunucuya bağlanılamadı.",
# konsol / hud
"Cannot switch to torch/shield with bow in hand":"Elde yay varken meşaleye/kalkana geçilemez","Press Start to craft more":"Daha fazla üretmek için Start'a bas",
"No health nectars in inventory":"Envanterde şifa nektarı yok","Max 4 spawned followers":"En fazla 4 çağrılmış takipçi","Can't spawn here":"Buraya çağrılamaz",
"Game Saved":"Oyun Kaydedildi","Cannot save here":"Burada kayıt yapılamaz","Cannot save when in combat":"Savaşırken kayıt yapılamaz",
"A save operation is already in progress":"Zaten bir kayıt işlemi sürüyor","Objective Complete":"Görev Tamamlandı","Press C to craft useful items.":"Faydalı eşyalar üretmek için C'ye bas.",
"Press Start to go into craft menu.":"Üretim menüsüne girmek için Start'a bas.","Craft Greek Fire to break open cracked wall":"Çatlak duvarı kırmak için Grejuva üret",
"New Objectives":"Yeni Görevler","New Objective":"Yeni Görev","Controller 1 and 2 not connected":"1. ve 2. oyun kolu bağlı değil","Controller 1 not connected":"1. oyun kolu bağlı değil",
"Controller 2 not connected":"2. oyun kolu bağlı değil","No Controller connected":"Bağlı oyun kolu yok","Cannot travel when in combat":"Savaşırken seyahat edilemez",
"Plume of Hera Required":"Hera'nın Tüyü Gerekli","Door is sealed":"Kapı mühürlü","No lockpicks in inventory":"Envanterde maymuncuk yok","Controls Reset":"Kontroller Sıfırlandı",
"Remember the animals that are carved on the wall. Proceed through the one that is missing":"Duvara oyulmuş hayvanları hatırla. Eksik olanın kapısından geç",
"Can't use item on horseback":"At üstündeyken eşya kullanılamaz","Use bone dust to spawn soldiers":"Asker çağırmak için kemik tozu kullan",
"Press      to view map":"Harita için      tuşuna bas","Press      to view objectives":"Görevler için      tuşuna bas",
"Discovered Altar of Zephyr in ":"Zephyros Sunağı keşfedildi: ","Switch offhand with ":"Meşale kullanmak için ikinci eli değiştir: "," to use torch":"",
"New Recipe - ":"Yeni Tarif - "," coins needed to buy ":" sikke gerekli: "," Recipe":" Tarifi"," difficulty selected":" zorluğu seçildi",
"You do not have the ingredients to craft ":"Gerekli malzemeler yok: ","Max Inventory of ":"Envanter sınırı ",
" for ":": ",
# esya bilgisi
" damage":" hasar"," damage (":" hasar ("," Level ":" Seviye ","\n-Lasts for ":"\n-Süre: "," seconds.":" saniye.","\n-Repairs ":"\n-Onarır: "," armour.":" zırh.",
"\n-Restores ":"\n-Yeniler: "," health.":" can."," max":" en fazla","\n-Armor: +":"\n-Zırh: +","-Armor: +":"-Zırh: +","\n\nIngredients: ":"\n\nMalzemeler: ",
"Upgrade to ":"Yükselt: ","Switch to ":"Geç: "," Difficulty":" Zorluğu","Stay on ":"Kal: ","Sell Price: ":"Satış Fiyatı: ","Cost: ":"Fiyat: ","Max ":"En fazla ",
"OBJECTIVES":"GÖREVLER","POWERS":"GÜÇLER","Objectives Complete":"Görevler Tamamlandı","Loading":"Yükleniyor",
"Connected - Loading Level":"Bağlandı - Bölüm Yükleniyor","Disconnected. Can't connect to ":"Bağlantı koptu. Bağlanılamıyor: ","Disconnected. Connecting to ":"Bağlantı koptu. Bağlanılıyor: ",
"Deathmatch":"Ölüm Maçı","Elimination":"Eleme","Team Deathmatch":"Takım Ölüm Maçı",
# kod karsilastirmalari (Karakter adlari)
"Dionysus":"Dionysos","Nymph":"Peri","Asclepian":"Asklepios Rahibi",
}
deny={'Dictionary`2::get_Item','Keybind::.ctor','String::op_Equality','String::op_Inequality','String::Contains','Engine::Switchmap','field:KeyString',
 'String::ToLower','List`1::Add','Engine::SelectSpawnpoint','ApotheonGame::DrawScoreboard','ICollection`1::Add','Engine::AddLevelTrigger','Engine::AddWorldTrigger',
 'Engine::IsTriggered','Engine::PlaySound','SoundBank::PlayCue','BloomSettings::.ctor','field:TeamColor','field:CharacterColorName','field:Title','ScreenTable::AddColumn','ContentManager::Load'}
# ozel: karsilastirmalar (hepsi birlikte degismeli)
special=[ # (string, type suffix, method prefix) -> izin ver
 ("okay","MessageBoxScreen",".ctor"),("Local","MenuScreen","LoadContent"),
 ("Dionysus","Human",None),("Nymph","AIDialog",None),("Asclepian","Apollo",None),
]
skiptypes=re.compile(r'Apotheon\.Edit|Editor|CommandConsole|Physics|Lidgren|DialogueSystemSample')
onlytypes={ # bu kelimeler sadece bu tiplerde
 "Dionysus":{"Human"},"Nymph":{"AIDialog"},"Asclepian":{"Apollo"},"On":{"MiscFunc"},"Off":{"MiscFunc"},
 "Deathmatch":{"Engine"},"Elimination":{"Engine"},"Team Deathmatch":{"Engine"},"Start":{"MenuScreen","ApotheonGame"},
 "Main":{"MenuScreen"},"Local":{"Start","MenuScreen"},"Small":{"MenuScreen","MenuEntry"},"Large":{"MenuScreen","MenuEntry"},
 "?":{"WorldmapScreen"}," for ":{"CraftScreen"},"Max ":{"ApotheonGame"}," max":{"ApotheonGame"}," damage":{"ApotheonGame"},"Altar of Zephyr":{"LevelObjects"},
 " found":{"InventoryFunc"}," added to inventory":{"InventoryFunc"},"Loading":{"LoadingScreen"},"Okay":{"PlayVideo"},"okay":{"MessageBoxScreen"},
}
out=[]; rep={}
for r in R:
    s=r['s']
    if s not in T: continue
    tfull=r['m'].split('::')[0].split(' ')[-1]; tname=tfull.split('.')[-1].split('/')[0]; mname=r['m'].split('::')[1]
    if skiptypes.search(tfull): continue
    if s in onlytypes and tname not in onlytypes[s]: continue
    sp=[x for x in special if x[0]==s and tname==x[1] and (x[2] is None or mname.startswith(x[2]))]
    if r['c'] in deny and not sp: continue
    if s=="?" and not mname.startswith('HandleInput'): continue
    out.append({"m":r['m'],"o":r['o'],"s":s,"tr":T[s]})
    rep.setdefault(s,[]).append(f"{tname}.{mname.split('(')[0]}<{r['c']}>")
json.dump(out,open('exe_map.json','w'),ensure_ascii=False)
print(len(out),'oge;', 'kullanilmayan:',[k for k in T if k not in rep])
for s,v in rep.items(): print(repr(s)[:40].ljust(40),len(v),'|',' '.join(sorted(set(v)))[:150])
