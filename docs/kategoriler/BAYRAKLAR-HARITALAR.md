# Bayraklar ve Haritalar: kategori planı ve yayın adımları

Paket: `cat-harita` · Kaynak: `packaging/sources/harita/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Bayraklar ve Haritalar; ülke bayraklarını, eski harita sahnelerini, küre, pusula ve harita araçlarını,
kıtaları ve Türkiye'nin fiziki bölgelerini kapsar.

**Keşifler** ile sınır: keşif sahneleri orada; burada haritanın ve bayrağın kendisi var.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Japonya Bayrağı, İtalya Bayrağı, Fransa Bayrağı, Almanya Bayrağı, İsveç Bayrağı, Pirinç Pusula, Küre, Kırmızı Raptiye, Dürbün ve Harita, Gana Bayrağı, Finlandiya Bayrağı, Kolombiya Bayrağı, Fener ve Deniz Haritası |
| 2 Kolay | Türkiye Bayrağı, Azerbaycan Bayrağı, İspanya Bayrağı, Kanada Bayrağı, Güney Kore Bayrağı, Norveç Bayrağı, Arjantin Bayrağı, İsviçre Bayrağı, Yunanistan Bayrağı, Kazakistan Bayrağı, Deniz İşaret Bayrakları, Rüzgâr Gülü, Hazine Haritası |
| 3 Kolay-Orta | Bayraklı Gemi, Kıtalar, Okyanuslar, Türkiye Fiziki Haritası, Brezilya Bayrağı, Hindistan Bayrağı, Meksika Bayrağı, Kırgızistan Bayrağı, Özbekistan Bayrağı, Türkmenistan Bayrağı, Kenya Bayrağı, Haritacının Masası, Eski Dünya Haritası |
| 4 Orta | Ada Haritası, Yükselti Haritası, Gökyüzü Haritası, Bayrak Direkleri, Gemide Seyir Haritası, Dağ Patikası Haritası, Metro Ağı, Şehir Haritası, Ülke Bayrakları Şenliği, Eski Usturlap, Kum Saati ve Harita, Dünya Haritası Bulmacası, Bayraklı Kale |
| 5 Orta-Zor | Haritacı Gemisi, Türkiye'nin Kıyıları, Azerbaycan Fiziki Haritası, Avrupa Fiziki Haritası, Güney Amerika Fiziki Haritası, Afrika Fiziki Haritası, Asya Fiziki Haritası, Kutup Haritası, Okyanus Akıntıları, Bayraklarla Dolu Liman, Atlas Sayfaları, Eski Seyir Aletleri, Türk Dünyası Bayrakları |
| 6 Zor | Antik Harita Odası, Kıtalar Arası Uçuş, Küre Atölyesi, Gece Deniz Haritası, Haritacı Ekibi, Okul Spor Günü Flamaları, Dünya Haritası Duvarı, Rüzgârda Bayraklar, Pusulayla Yön Bulmak, Dünya Turu Haritası, Bayraklar Salonu, Eski Liman Haritası, Haritalar ve Gemiler |
| 7 Uzman | Büyük Dünya Haritası, Bayraklar Dünyası, Türkiye Resimli Haritası, Eski Harita Atölyesi, Okyanus Tabanı Haritası, Gökyüzü ve Yeryüzü Haritası, Kıtalar ve Hayvanlar, Bayrak Şenliği Meydanı, Seyir Defteri, Dünya Küreleri Koleksiyonu, Haritaların Dünyası, Kıtalar Panoraması, Bayraklar ve Haritalar |

Alt temalar (etiket sayısı): bayrak 38, harita 34, harita aracı 20, dünya 12, Asya 11, Avrupa 10, deniz 9, Amerika 6, Türkiye 4, Afrika 3, gökyüzü 1, tarih 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- **Yüksek doğruluk riski.** Her bayrak resmî tasarımıyla (oran, renk, amblem yeri) birebir olmalı.
- Haritalar fiziki ya da resimli; siyasi sınır, tartışmalı bölge, ülke adı ve yazı yok.
- **Görselden önce ek adım:** Her bayrak resmî kaynaktan doğrulanmalı. **Bilgi kartı:** Gerekli, kaynaklı.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/harita/` ve paket `cat-harita` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
