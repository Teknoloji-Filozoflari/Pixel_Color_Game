# Türk Mutfağı: kategori planı ve yayın adımları

Paket: `cat-mutfak` · Kaynak: `packaging/sources/mutfak/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Türk Mutfağı; kahvaltıyı, sokak lezzetlerini, yöresel sofraları (Karadeniz, Ege, Güneydoğu, yayla),
tatlıları, içecekleri, pazarları ve mutfakta geçen gelenekleri (salça günü, keşkek, iftar, bayram) kapsar.

**TÜRKİYE** ile sınır: şehir ve yer manzaraları orada; burada yemek, sofra ve mutfak. **Meslekler** ile
sınır: fırıncı ve aşçı mesleği orada; burada yemeğin kendisi. TÜRK MOTİFLERİ'ndeki "Baklava" motifiyle
karışmasın diye başlık "Fıstıklı Baklava" oldu.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Simit, Çay Bardağı, Türk Kahvesi, Lokum, Fıstıklı Baklava, Pide, Gözleme, Ayran, Mantı, Maraş Dondurması, Pişmaniye, Zeytin Tabağı, Cezve |
| 2 Kolay | Kahvaltı Tabağı, Menemen, Çaydanlık, Lahmacun, Biber Dolması, Yaprak Sarma, Mercimek Çorbası, Künefe, Aşure, Fırın Sütlaç, Su Böreği, Kestane Kebap, Közde Mısır |
| 3 Kolay-Orta | Simit Tablası, Çay Bahçesi, Baharat Tezgâhı, Köyde Tandır, Yufka Açmak, Pekmez Kazanı, Kumda Kahve, Tencere Yemekleri, Döner, Adana Kebabı, Kumpir, Balık Ekmek, Midye Dolma |
| 4 Orta | Serpme Kahvaltı, Sarma Sarmak, Fırından Pide, Karadeniz Sofrası, Ege Zeytinyağlıları, Güneydoğu Sofrası, Lokumcu Dükkânı, Baklavacı Tezgâhı, Kahve Kavurma, Pestil Kurutma, Erişte Kurutma, Salça Günü, Bayram Şekerleri |
| 5 Orta-Zor | Mahalle Pazarı, Pazar Kahvaltısı, İftar Sofrası, Keşkek Dövme, Kış Sokak Lezzetleri, Boza Akşamı, Hamsi Mevsimi, Yayla Mutfağı, Kebap Ocağı, Tatlıcı Vitrini, Peynir Yapımı, Zeytin Hasadı, Bağ Bozumu |
| 6 Zor | Baharat Çarşısı, Ramazan Pidesi Sırası, Düğün Kazanları, Hıdırellez Pikniği, Bayram Sabahı, Kahvehane, Lokanta Mutfağı, Konak Mutfağı, Helvahane, Tahin Değirmeni, Kıyıda Piknik, Yöresel Ekmekler, Testi Kebabı |
| 7 Uzman | Yedi Bölgenin Sofrası, Büyük Kahvaltı Sofrası, Ramazan Akşamı, Baharat Yolu Çarşısı, Saray Mutfağı, Bayram Sofrası, Sokak Lezzetleri Şenliği, Bağ Evinde Hasat, Yayla Şenliği, Ege Pazarı, Güneydoğu Çarşısı, Mutfakta Üç Kuşak, Türk Mutfağı |

Alt temalar (etiket sayısı): yöresel 20, tatlı 14, sokak lezzeti 11, ekmek 10, içecek 10, aile 10, kahvaltı 7, bayram 7, ana yemek 6, pazar 6, zeytinyağlı 5, kebap 4, deniz 4, çorba 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Marka, ambalaj, tabela, logo ve okunur yazı yok. "İskender" adı tescilli olduğu için kullanılmadı.
- Yemekler gerçek biçim ve renkleriyle, iştah açıcı çizilir; alkol yok.
- İnsanlar küçük, genel ya da arkadan; yakın planda yalnız eller görünür.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/mutfak/` ve paket `cat-mutfak` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
