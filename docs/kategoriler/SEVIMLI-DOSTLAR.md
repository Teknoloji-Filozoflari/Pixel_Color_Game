# Sevimli Dostlar: kategori planı ve yayın adımları

Paket: `cat-dostlar` · Kaynak: `packaging/sources/dostlar/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Sevimli Dostlar; bu oyun için uydurulmuş özgün karakterleri kapsar: hayvan arkadaşlar, ev eşyaları, mevsim
ve hava karakterleri. Karakterler kategori boyunca aynı tasarımla tekrar görünür.

**Hayvanlar** ile sınır: gerçekçi hayvanlar orada; burada özgün, sevimli karakterler var.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Pamuk Bulut, Minik Kaktüs Kiki, Gülen Güneş, Uykucu Ay, Çilekli Kek, Minik Kurbağa Bıdık, Damla, Mantar Mimi, Kutup Ayısı Pofi, Yıldızcık, Armut Pıtı, Salyangoz Sakin, Çaydanlık Tıfıl |
| 2 Kolay | Kirpi Diken, Penguen Paytak, Bulut ve Yağmur Damlaları, Tavşan Fıstık, Ayıcık Bal, Kedi Mırmır, Köpek Hav, Ahtapot Sekiz, Kuşcuk Cik, Bal Arısı Vız, Tost ve Reçel, Şemsiye Şıpşıp, Fil Pıtpıt |
| 3 Kolay-Orta | Pamuk Bulut Uçuyor, Kiki'nin Saksı Bahçesi, Bıdık ve Nilüfer, Pofi Kayakta, Mimi'nin Orman Evi, Mırmır'ın Uykusu, Hav Top Peşinde, Paytak Balık Tutuyor, Fıstık'ın Havuç Bahçesi, Bal ve Arılar, Sekiz'in Mercan Evi, Cik'in Yuvası, Kahvaltı Masası Dostları |
| 4 Orta | Pıtpıt'ın Köpük Banyosu, Diken'in Elma Hasadı, Yıldızcık ve Ay, Sakin'in Yağmurlu Günü, Dostlar Piknikte, Birlikte Kardan Adam, Dostlar Bahçede, Ağaç Ev, Dostlar Denizde, Pasta Günü, Kitap Okuma Köşesi, Uçurtma Tepesi, Gece Kampı |
| 5 Orta-Zor | Çay Saati, Dostlar Pazarı, Bulut Treni, Yağmurdan Sonra Dostlar, Kış Akşamı, Bahar Şenliği Dostlar, Dostlar Okulu, Mercan Altında Saklambaç, Kar Küresinin İçi, Fener Alayı Dostlar, Dostlar Orkestrası, Sonbahar Ormanında, Dostlar Limanı |
| 6 Zor | Yıldız Seyri, Dostlar Köyü, Büyük Piknik, Mevsimler Boyu Dostlar, Bulut Şatosu Gezisi, Dostlar Sirki, Gece Bahçesi, Kayak Tepesi, Dostlar Treni Yolculuğu, Denizaltı Macerası, Dostlar Festivali, Ağaç Ev Köyü, Bulutların Üstünde |
| 7 Uzman | Kış Şenliği, Dostlar Kütüphanesi, Bahçede Bir Gün, Gece Yarısı Atıştırması, Dostlar Şehri, Gökkuşağı Köprüsü, Büyük Kutlama, Dostlar Haritası, Mevsim Şenliği, Sevimli Dostlar Albümü, Dostların Tren İstasyonu, Dostlar Bahçe Partisi, Sevimli Dostlar |

Alt temalar (etiket sayısı): karakter 91, hayvan 25, gökyüzü 11, yiyecek 7, kış 7, bitki 4, eşya 2, sonbahar 2, doğa 1, yaz 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- **Yüksek telif riski.** Hiçbir maskota, çizgi film, oyun ya da oyuncak karakterine benzememeli (Sanrio,
  Pokémon, Studio Ghibli, Miffy, Pusheen, Kirby ve benzeri görünüm yok).
- **Görselden önce ek adım:** Önce bir karakter sayfası çizilip benzerlik kontrolünden geçmeli; sonra
  sahneler bu sayfaya göre üretilmeli.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/dostlar/` ve paket `cat-dostlar` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
