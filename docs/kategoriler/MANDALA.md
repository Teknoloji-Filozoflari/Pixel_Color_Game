# Mandala ve Desenler: kategori planı ve yayın adımları

Paket: `cat-mandala` · Kaynak: `packaging/sources/mandala/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Mandala ve Desenler; mandalaları, geometrik desenleri, kaleydoskopu, mozaiği, vitrayı, ebruyu,
kırkyamayı, fraktalları ve optik illüzyonları kapsar.

**TÜRK MOTİFLERİ** ile sınır: elibelinde, koçboynuzu, lale, çintemani gibi geleneksel motifler orada kalır ve
burada kullanılmaz. Burada genel geometri ve doğa desenleri var. Ebru bir teknik olarak burada, ama Türk
motifleri olmadan.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Basit Çiçek Mandalası, Dört Yapraklı Mandala, Kalp Mandalası, Güneş Mandalası, Yıldız Mandalası, Daire İçinde Daire, Dama Deseni, Puantiye, Çizgili Desen, Üçgen Mozaik, Kare Spiral, Yaprak Mandalası, Ay Mandalası |
| 2 Kolay | Altıgen Desen, Gökkuşağı Mandalası, Kelebek Mandalası, Kar Tanesi Mandalası, Zikzak Deseni, Balık Pulu Deseni, Dalgalı Çizgiler, Halkalar Deseni, Tangram Kedisi, Ekose, Kiremit Deseni, Lotus Mandalası, Elmas Deseni |
| 3 Kolay-Orta | Çiçek Bahçesi Mandalası, Kaleydoskop, Optik İllüzyon, Mozaik Kuş, Sarmal Desen, Origami Kuşlar, Yelpaze Deseni, Kâğıt Kesme Kar Tanesi, Vitray Pencere, Kırkyama, Hasır Örgü, Petek Mandalası, Pusula Gülü Mandalası |
| 4 Orta | Doğa Mandalası, Okyanus Mandalası, Orman Mandalası, Mevsimler Mandalası, Kuşlar Mandalası, Çiçekli Kırkyama, On İki Kollu Yıldız, Kaleydoskop Çiçekleri, Gül Pencere, Mozaik Balıklar, Üç Boyutlu Küpler, Ebru Dalgaları, Kaldırım Deseni |
| 5 Orta-Zor | Ayrıntılı Çiçek Mandalası, Tavus Kuşu Mandalası, Deniz Kabuğu Mandalası, Kaleydoskop Kelebekler, Gece Gökyüzü Mandalası, Mozaik Ağaç, Vitray Kuşlar, Kırkyama Hayvanlar, Ebru Çiçekleri, Fraktal Ağaç, Buz Kaleydoskobu, Kafes Pencere, İç İçe Kareler |
| 6 Zor | Bin Yapraklı Mandala, Fraktal Kar Tanesi, Ayçiçeği Sarmalı, Mozaik Şehir, Vitray Orman, Kaleydoskop Bahçe, Ebru Panosu, Yorgan Ustalığı, Optik Tünel, Mercan Mandalası, Gece ve Gündüz Mandalası, Çark Mandalası, Tüy Mandalası |
| 7 Uzman | Büyük Mandala, Fraktal Dünyası, Sonsuz Kaleydoskop, Dört Element Mandalası, Büyük Vitray, Mozaik Dünya, Kuşlar ve Çiçekler Mandalası, Derin Deniz Mandalası, Gece Bahçesi Mandalası, Ayrıntılı Geometrik Yıldız, Hayvanlar Âlemi Mandalası, Ebru Mandalası, Mandala ve Desenler |

Alt temalar (etiket sayısı): mandala 36, geometri 20, doğa 17, çiçek 10, mozaik 6, tekstil 6, kaleydoskop 6, gökyüzü 5, vitray 5, deniz 5, kış 4, optik 4, ebru 4, fraktal 4, kâğıt 2.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Tam simetrik, keskin kenarlı, düz renk alanları; alt kademelerde az renk ve büyük parçalar.
- Yazı, dinî ya da siyasi sembol yok.
- Belirli bir sanatçının döşeme desenlerine (ör. Escher ya da Penrose) dayanan desen yok.
- Desen paketi olduğu için boyut sahne paketlerinden küçük olur (tahmini 4 MB).

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/mandala/` ve paket `cat-mandala` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
