# Mevsimler ve Özel Günler: kategori planı ve yayın adımları

Paket: `cat-mevsim` · Kaynak: `packaging/sources/mevsim/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Mevsimler ve Özel Günler; dört mevsimi, bayramları, yılbaşını, Nevruz'u, Hıdırellez'i, doğum gününü, karne
gününü ve aile kutlamalarını kapsar.

**Doğa** ile sınır: mevsim manzaraları orada; burada kutlama, gelenek ve mevsimin gündelik hali var.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Atkılı Kardan Adam, Bahar Lalesi, Dondurma Külahı, Sonbahar Yaprağı, Doğum Günü Pastası, Hediye Kutusu, Şemsiye, Bayram Şekeri Kâsesi, Nevruz Semenisi, Kandil Işığı, Kar Tanesi, Güneş Gözlüğü ve Şapka, Kar Küresi |
| 2 Kolay | Kızakla Kayan Çocuk, Çiçek Açan Ağaç, Kumda Kale, Balkabakları, Uçurtma Günü, Yılbaşı Ağacı, Hıdırellez Dilek Ağacı, Karne Günü, Yağmurda Botlar, Yaz Karpuzu, Kış Çorabı, Fener Alayı Feneri, Lale Sepeti |
| 3 Kolay-Orta | Bahar Temizliği, Nevruz Ateşi, Bayram Ziyareti, Kar Topu Oyunu, Yaz Tatili, Sonbahar Parkı, Mevsim Meyveleri, Doğum Günü Partisi, Okulun İlk Günü, Hasat Zamanı, Kış Penceresi, Bahar Pikniği, Ramazan Bayramı Sabahı |
| 4 Orta | Kurban Bayramı Sofrası, Kandil Simidi, Yılbaşı Gecesi, Nevruz Sofrası, Boyalı Yumurtalar, Annelere Çiçek, Babaya Hediye, Öğretmene Çiçek, 23 Nisan Uçurtmaları, Yaz Gecesi, Bağbozumu Şenliği, İlk Kar, Kış Pazarı |
| 5 Orta-Zor | Hıdırellez Gecesi, Çocuk Bayramı, Yaz Şenliği, Sonbahar Yağmuru, Kış Tatili, Bayram Arifesi, Lale Festivali, Mezuniyet Günü, Düğün Bahçesi, Kına Gecesi, Mevsimlerin Döngüsü, Bayram Sabahı Mahalle, Yılbaşı Meydanı |
| 6 Zor | Nevruz Şenliği, Ramazan Akşamı Sokağı, Bahar Bayramı Kırları, Yaz Kampı, Sonbahar Hasat Pazarı, Kışın Kayak Merkezi, Yıl Dönümü Kutlaması, Doğa Günü, Mevsimler Bahçesi, Bayram Panayırı, Fener Alayı, Dört Mevsim Köyü, Yılbaşı Akşamı Evi |
| 7 Uzman | Bayram Sofrası Mahalle, Nevruz Meydanı, Hıdırellez Şenliği, Yaz Akşamı Sahil, Sonbahar Ormanı Yürüyüşü, Kış Masalı Kasabası, İlkbaharın Gelişi, Bayramlar Takvimi, Mevsimler Şehri, Büyük Aile Bayramı, Gökyüzünde Fişekler, Bahar Bayramı Panoraması, Mevsimler ve Özel Günler |

Alt temalar (etiket sayısı): özel gün 18, kış 15, bayram 13, ilkbahar 12, sonbahar 10, çocuk 10, aile 10, yaz 9, mevsimler 7, Nevruz 6, yılbaşı 5, Hıdırellez 3, gelenek 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Dinî günler saygılı ve kapsayıcı çizilir; ibadet ve kutsal figür yok.
- Ticari karakter (markalı Noel Baba tasarımları gibi) yok; yazı ve tarih yok.
- **Bilgi kartı:** Geleneğin anlamı için önerilir; görseller kesinleşince kaynaklı yazılacak.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/mevsim/` ve paket `cat-mevsim` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
