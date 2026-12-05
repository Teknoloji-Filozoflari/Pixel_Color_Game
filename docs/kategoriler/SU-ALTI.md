# Su Altı: kategori planı ve yayın adımları

Paket: `cat-sualti` · Kaynak: `packaging/sources/sualti/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Sınır kuralı

**Hayvanlar** kara ve hava ağırlıklıdır. **Su Altı** ise su ortamında geçen sahnelerdir: suyun altındaki canlılar,
resifler, batıklar, dalgıçlar, denizaltılar ve gerekiyorsa yarısı su altında kalan kıyı sahneleri.
Bir deniz canlısı tek başına, suyun dışında (kayada fok, buzda penguen) çiziliyorsa Hayvanlar'a girer.
Su içinde, çevresiyle çiziliyorsa Su Altı'na girer.

Hayvanlar'da su altında geçen eski seviyeler var ("Mercanların Yolcusu", "Ahtapotun Sığınağı",
"Denizatı Bahçesi" gibi). Bunlar kimlik ve ilerleme kuralı gereği yerinde kalır. Su Altı başlıkları başka
kategorilerdeki başlıkları tekrar etmez (test `test_titles_are_unique_and_do_not_repeat_other_categories`).
Deniz feneri birçok kategoride zaten var; Su Altı'nda yalnız bir kez ve suyun altıyla birlikte geçer
("Fenerin Altında").

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Palyaço Balığı, Deniz Yıldızı, Denizatı, Denizanası, Deniz Kabuğu, Balon Balığı, Ahtapot, Yengeç, Mercan Dalı, İnci İstiridyesi, Deniz Kaplumbağası Yavrusu, Batık Çapa, Kabarcık Üfleyen Balık |
| 2 Kolay | Anemondaki Palyaço Balığı, Yüzen Deniz Kaplumbağası, Yunus, Mavi Cerrah Balığı, Vatoz, Kumdaki Deniz Yıldızları, Üç Denizanası, Dalgıç Kaskı, Hazine Sandığı, Deniz Kestanesi, Küçük Denizaltı, Kırmızı Mercan, Keşiş Yengeci |
| 3 Kolay-Orta | Mercan Resifi Köşesi, Kayalıkta Ahtapot, Denizatı Çifti, Yunus Ailesi, Balık Sürüsü, Akdeniz Foku, Kalkan Balığı, Kuma Gömülü Vatoz, Batık Kayık, Dalgıç ve Balık, Yosun Ormanının Kenarı, Deniz Çayırı, Fener Balığı |
| 4 Orta | Resif Üstünde Kaplumbağa, Kambur Balina, Balina Köpekbalığı, Mercanlar Arasında Dalgıç, Batık Çapa ve Zincir, Ege Süngerleri, Karadeniz Yunusları, Işıldayan Denizanaları, Kaya Havuzu, Ahtapot ve Amfora, Papağan Balığı, Oyuncu Deniz Aslanı, Mini Denizaltı |
| 5 Orta-Zor | Mercan Resifi, Yosun Ormanı, Batık Gemi, Mağara Dalışı, Orka Ailesi, Resif Köpekbalığı, Fenerin Altında, Ege'nin Amforaları, Kaplumbağaların Göçü, Kılıç Balığı, Derin Deniz Balıkları, Denizaltı Penceresi, Karadeniz Hamsisi |
| 6 Zor | Hareketli Resif, Batık Kalyon, Balina Göçü, Hidrotermal Bacalar, Dalgıç Ekibi, Sualtı Laboratuvarı, Akdeniz Resifi, Sardalya Girdabı, Ahtapot Kenti, Kutup Buzunun Altı, Gece Resifi, Deniz Çayırında Dugong, Mercan Mağarası |
| 7 Uzman | Resif Panoraması, Batık Liman, Okyanus Katmanları, Derin Deniz Keşfi, Yosun Katedrali, Büyük Beslenme, Ege Kıyısı: Üstü ve Altı, Karadeniz Derinlikleri, Antik Batık, Mercan Fidanlığı, Kutup Denizinin Altı, Plankton Işıltısı, Su Altı Dünyası |

Alt temalar (etiket sayısı): balık 16, mercan 14, batık 10, dalgıç 7, derin deniz 6, balina 6,
Akdeniz 5, Ege 5, Karadeniz 4, denizaltı 5, yosun 5, ahtapot 4, kaplumbağa 4, yunus 4, denizanası 3,
deniz yıldızı 2, denizatı 2, fener 1 (diğerleri: kabuklu, vatoz, köpekbalığı, deniz memelisi, kutup).
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

Kategoriye özel kurallar (`prompt_block`):

- Işık yukarıdan, iki ya da üç düz mavi bant halinde gelir.
- Köpekbalıkları asla tehditkâr çizilmez.
- Dalgıçların yüzü görünmez.
- Gerçek türler kendi renk ve biçimleriyle, sadeleştirilerek çizilir.

## Görseller gelince: yayın adımları

1. `packaging/sources/sualti/prompts/<id>.txt` istemleriyle görselleri üret. PNG'yi `content.json`'daki
   `file` adıyla bu klasöre koy; `note.tool`, `note.date` ve `prompt_sha256` alanlarını doldur.
   [Telif kontrol listesini](../TELIF-KONTROL-LISTESI.md) uygula.
2. `python tools/content/pipeline.py build packaging/sources/sualti`. Elenen görseller için raporda
   "Öneri" satırı istemde neyin değişeceğini söyler; yeniden üret ve tekrar çalıştır.
3. `python tools/content/pipeline.py build packaging/sources/sualti --install`. Bu adım seviyeleri,
   katalog girdilerini, başlıkları ve 4 mağaza önizlemesini (`packs/previews/cat-sualti/`) oyuna ekler.
4. `pack-entry.json` girdisini `painting_ids` ile `manifest.json`'a ekle, sonra
   `python tools/validate_category.py "Su Altı"` çalıştır.
5. `python packaging/build_content_packs.py --pack cat-sualti` → `pack-sualti-v1.zip`, bytes ve sha256.
6. ZIP'i `content-v1` sürümüne yükle. İki yol var:
   - Uygulamanın yeni sürümüyle yayımla (gömülü manifest).
   - İmza anahtarı kurulduysa `publish-catalog` iş akışıyla yeni seri numarası ver; mevcut kurulumlar
     da kategoriyi uygulama güncellemesi olmadan görür.

Bu adımların hepsi testte provalı: `tests/test_sualti.py::test_new_category_store_flow_end_to_end`.
Test sentetik görsellerle şu zinciri çalıştırır: hat → paket → imzalı katalog → mağazadan indirme →
koleksiyon → boyama ve kayıt → güncelleme (aynı kimlik, yeni görsel, ilerleme korunur) → kaldırma →
yeniden kurulumda ilerlemenin geri gelmesi.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
