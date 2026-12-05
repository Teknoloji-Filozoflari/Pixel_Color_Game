# Müzik ve Enstrümanlar: kategori planı ve yayın adımları

Paket: `cat-muzik` · Kaynak: `packaging/sources/muzik/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Müzik ve Enstrümanlar; Türk çalgılarını (bağlama, ney, kanun, ud, kemençe, davul-zurna), dünya çalgılarını,
orkestra ve toplulukları (mehter, fasıl, koro, sokak müziği) ve müzik yapılan yerleri kapsar.

**Meslekler** ile sınır: müzisyen bir meslek sahnesi olarak orada; burada çalgının kendisi ve müzik
toplulukları var.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Bağlama, Davul, Ney, Darbuka, Keman, Akordeon, Trompet, Zil Takımı, Metronom, Ksilofon Tokmakları, Flüt, Kastanyet, Mızıka |
| 2 Kolay | Ud, Kanun, Kemençe, Zurna, Tar, Gitar, Piyano Tuşları, Çello, Klarnet, Saksafon, Gong, Kalimba, Balalayka |
| 3 Kolay-Orta | Sokak Müzisyeni Kemanı, Davul Zurna, Mehter Davulu, Ney Üfleyen, Piyano Başında, Bateri, Arp, Akordeoncu, Kaval Çalan Çoban, Gramofon, Plak ve Pikap, Müzik Kutusu, Çan Kulesi |
| 4 Orta | Rüzgâr Çanı, Telli Çalgılar Atölyesi, Fasıl Heyeti, Caz Üçlüsü, Yaylı Dörtlüsü, Bando Yürüyüşü, Halk Dansı ve Müzik, Sokak Bandosu, Flamenko Gitarı, Mugam Gecesi, Davul Atölyesi, Çocuk Korosu, Müzik Dersi |
| 5 Orta-Zor | Çalgı Dükkânı, Konser Salonu, Açık Hava Konseri, Mehter Takımı, Opera Sahnesi, Tango Akşamı, Gamelan, Kırsalda Düğün Müziği, Kayıt Stüdyosu, Org Salonu, Steel Pan Grubu, Büyük Orkestra, Müzik Festivali |
| 6 Zor | Çalgılar Dünyası Müzesi, Saz Evi, Gece Yarısı Cazı, Rüzgâr Orkestrası, Davullar Şenliği, Müzikli Tren İstasyonu, Sahnenin Arkası, Akşam Ezgisi, Çalgı Yapım Ustası, Konservatuvar Koridoru, Kıyıda Gün Batımı Konseri, Müzik Ağacı, Dünya Orkestrası |
| 7 Uzman | Büyük Konser Gecesi, Türk Müziği Panoraması, Sokak Müziği Şenliği, Çalgılar Atlası, Opera Binası Gecesi, Müzik Şehri, Bayram Bandosu, Köy Düğünü, Ses Dalgaları Konseri, Gece Bahçesinde Müzik, Müziğin Yolculuğu, Bayram Konseri Meydanı, Müzik ve Enstrümanlar |

Alt temalar (etiket sayısı): topluluk 25, Türk çalgısı 20, telli 13, klasik 13, vurmalı 11, üflemeli 11, dünya çalgısı 11, tuşlu 6, çocuk 6, müzik 5, sokak 5, dans 5, Azerbaycan 2, tarih 2, zanaat 2, ses 2.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Çalgılarda marka, logo ve üretici etiketi yok; okunabilir nota yok.
- Ünlü ya da gerçek müzisyen yok; insanlar genel, küçük ya da arkadan çizilir.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/muzik/` ve paket `cat-muzik` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
