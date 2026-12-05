# Oyuncaklar ve Oyunlar: kategori planı ve yayın adımları

Paket: `cat-oyuncak` · Kaynak: `packaging/sources/oyuncak/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Oyuncaklar ve Oyunlar; genel oyuncakları, geleneksel Türk çocuk oyunlarını (seksek, mendil kapmaca, aşık,
çember çevirme), masa oyunlarını (satranç, tavla, mangala, dama, domino) ve oyun yerlerini kapsar.

**Teknoloji** ile sınır: ekranlı cihazlar, konsollar ve robotlar Teknoloji'de kalır. Burada yalnız kurmalı
teneke robot gibi klasik oyuncaklar var. **Spor** ile sınır: yarışma ve sahalar Spor'dadır. Burada sokakta ve
evde oynanan çocuk oyunları var.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Topaç, Tahta At, Kırmızı Top, Uçurtma, Bilye, Oyuncak Ayı, Küp Bloklar, Çıngırak, Kâğıt Gemi, Yo-Yo, Fırıldak, Oyuncak Tren, Matruşka |
| 2 Kolay | Satranç Atı, Tavla, Domino Taşları, Hacıyatmaz, Sabun Köpüğü, Uçan Balon, Oyuncak Robot, Bez Bebek, Ksilofon, Kum Kovası, Uçak Maketi, Zıp Zıp Top, Kukla |
| 3 Kolay-Orta | Seksek, Çember Çevirme, Mendil Kapmaca, İp Atlama, Aşık Kemiği, Satranç Tahtası, Mangala, Oyuncak Kalesi, Dönme Dolap Oyuncağı, Kumdan Kale, Kardan Adam, Bilye Yolu, Yapboz |
| 4 Orta | Oyuncak Bebek Evi, Salıncak, Tahterevalli, Saklambaç, Körebe, Uzun Eşek, Oyuncak Tren Yolu, Tavla Partisi, Oyun Halısı, Kukla Tiyatrosu, Oyun Parkı, Uçurtma Yarışı, Tak-Çıkar Bloklar |
| 5 Orta-Zor | Masa Futbolu, Oyuncakçı Dükkânı, Mahalle Oyunları, Çatı Katında Oyuncaklar, Satranç Turnuvası, Bahçede Piknik Oyunları, Lunapark, Karlı Bayır Kızağı, Mozaik Taşları, Atlıkarınca, Oyuncak Rafı, Bayram Yeri, Tahta Oyuncak Atölyesi |
| 6 Zor | Masa Oyunu Gecesi, Su Oyunları, Kâğıt Uçak Yarışı, Oyuncak Şehri, Okul Bahçesi Teneffüsü, Kış Masalı Oyun Odası, Tren Seti Panoraması, Bayram Şenliği, Oyuncak Müzesi, Büyük Satranç Bahçesi, Kum Havuzu, Çocuk Şenliği, Lunapark Gecesi |
| 7 Uzman | Hayal Oyun Odası, Kızak Şenliği, Mahalle Panoraması, Oyuncak Fabrikası, Oyun Salonu, Plaj Oyunları, Bahar Şenliği, Oyuncak Kasabası, Büyük Oyun Parkı, Satranç Ülkesi, Geleneksel Oyunlar Meydanı, Oyuncak Dünyası, Oyun Bitti, Uyku Vakti |

Alt temalar (etiket sayısı): oyuncak 32, geleneksel 29, oyun 20, masa oyunu 13, Türk oyunu 12.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Marka, logo, lisanslı karakter ya da tanınan ticari ürün yok. "Lego benzeri" yerine "Tak-Çıkar Bloklar"
  başlığı kullanıldı; konu cümlesi "generic interlocking bricks" diyor.
- Çocuklar arkadan ya da küçük ve genel çizilir, tanınmaz.
- Masa oyunlarında yazı ya da rakam yok, yalnız düz semboller var.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/oyuncak/` ve paket `cat-oyuncak` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
