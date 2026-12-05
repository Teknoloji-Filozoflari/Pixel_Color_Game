# Gökyüzü ve Hava Olayları: kategori planı ve yayın adımları

Paket: `cat-hava` · Kaynak: `packaging/sources/hava/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Gökyüzü ve Hava Olayları; bulutları, gökkuşağını, kutup ışıklarını, sisi, karı, fırtınayı, gün doğumu ve
batımını kapsar.

**Bilim Dünyası** ile sınır: Bulut Çeşitleri, Yıldırım ve Atmosferin Katmanları orada kalır. **Uzay** ve
**Astronomi** ile sınır: gök cisimleri orada.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Pamuk Bulutu, Gökkuşağı Yayı, Yağmur Bulutu, Kar Yağışı, Hilal ve Yıldız, Rüzgâr Tulumu, Doğan Güneş, Batan Güneş, Buz Sarkıtları, Çiy Damlası, Dolunay Gecesi, Rüzgârgülü Kulesi, Sis Bandı |
| 2 Kolay | Yaz Sağanağı, Kümülonimbus, Sirrus Bulutları, Çift Gökkuşağı, Kırağı, Uzaktaki Şimşek, Kar Taneli Pencere, Rüzgârda Yapraklar, Mavi Saat, Şafakta Puslu Göl, Bulutlar Arasında Güneş, Dolu, Bozkırda Rüzgâr |
| 3 Kolay-Orta | Yağmur Sonrası Gökkuşağı Köyü, Kar Kaplı Orman, Kıyıda Fırtına Bulutları, Lentikular Bulut, Halka Hale, Yağmurda Şemsiyeler, Pembe Gün Batımı, Tipi, Sise Gömülen Ağaçlar, Gece Gökyüzü, Bulut Denizi, Rüzgâr Türbinleri ve Gökyüzü, Kuzey Işıkları |
| 4 Orta | Yağmur Perdesi, Kum Fırtınası Uzakta, Donmuş Göl, Sabah Sisi Vadisi, Gece Yağmuru, Mammatus Bulutları, Kar Fırtınası Sonrası, Sıcak Hava Dalgası, Gökkuşağı Şelalesi, Kış Gün Batımı, Bulut Çeşitleri Gökyüzü, Sonbahar Rüzgârı, Yağmur Ormanı Bulutları |
| 5 Orta-Zor | Kutup Gecesi, Gece Yarısı Güneşi, Kar Kristalleri Gökyüzü, Muson Yağmurları, Fırtınadan Sonra Deniz, Gök Gürültülü Akşam, Sis İçinde Köprü, Dağda Hava Değişimi, Gökyüzünde Kuş Sürüsü, Kar Yağarken Şehir, Güneş Tutulması Işığı, Su Hortumu Uzakta, Sıcak Yaz Öğleni |
| 6 Zor | Ay Halesi, Gökyüzü Katmanları, Kıyıda Gün Doğumu, Yağmurdan Önce, Bulutlu Dağ Gölü, Kış Sabahı, Mevsimlerin Gökyüzü, Gün Batımı Bulutları, Kuzey Işıkları Köyü, Gece Fırtınası Uzakta, Rüzgârlı Kumsal, Sis ve Işık, Hava Balonları ve Bulutlar |
| 7 Uzman | Gökyüzü Panoraması, Fırtına ve Gökkuşağı, Kış Masalı Gökyüzü, Gece ve Gündüz, Bulutların Şekilleri, Hava Olayları Dünyası, Okyanus Üstünde Fırtına, Kutup Işıklarının Dansı, Gökyüzünün Renkleri, Yükselen Bulut Kuleleri, Karlı Gece, Gökyüzü Gözlem Tepesi, Gökyüzü ve Hava Olayları |

Alt temalar (etiket sayısı): bulut 16, ışık 14, kar 14, gece 11, güneş 10, rüzgâr 9, fırtına 9, yağmur 8, gökyüzü 8, sis 6, su 2.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Fırtına sahnelerinde kimse tehlikede çizilmez.
- Yazı, sayı ve hava durumu simgesi yok.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/hava/` ve paket `cat-hava` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
