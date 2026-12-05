# Dünya Masalları: kategori planı ve yayın adımları

Paket: `cat-dunyamasal` · Kaynak: `packaging/sources/dunyamasal/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Dünya Masalları, **Masallar ve Efsaneler** paketinin genişletmesidir (ayrı kategori olarak). Azerbaycan
(Məlikməmməd, Cırtdan, Tıq-tıq xanım, Koroğlu), Rus ve Slav (Ateş Kuşu, Kolobok, Kar Kızı, Teremok), İspanyol
ve Latin Amerika (Ratoncito Pérez, Medio Pollito, El Dorado, Popocatépetl), Afrika (Anansi, baobab) ve Asya
(Momotaro, Urashima, Çang'e, Maymun Kral, Pançatantra) halk masallarını kapsar.

**Masallar ve Efsaneler** ile sınır: Avrupa masalları, Binbir Gece ve Türk masalları orada kalır.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Ateş Kuşu Tüyü, Kaçan Çörek, Dev Şalgam, Cırtdan, Örümcek Anansi, Şeftali Çocuk, Diş Faresi, Sihirli Fırça, Aydaki Tavşan, Turnanın Dokuması, Yarım Civciv, Sihirli Turna Balığı, Kaplumbağanın Kabuğu |
| 2 Kolay | Tavuk Ayaklı Kulübe, Kar Kızı, Ayaz Dede, Bambu Prensesi, Urashima ve Kaplumbağa, Melikmemmed, Tık Tık Hanım, Kaplumbağa ve Kuşlar, Maymun ile Timsah, Kırlangıcın Kabağı, Ayda Çang'e, Çoban ve Dokumacı Kız, Körler ve Fil |
| 3 Kolay-Orta | İvan ve Boz Kurt, Sadko, Kambur At, Kuğu Kazlar, Aldar Köse, Kolibri ve Yangın, Güneş ve Ay Kardeşler, Baobab Masalı, Sihirli Nar, Akıllı Tavşan, Popokatepetl ve İztaksiuatl, El Dorado Gölü, Korkusuz Juan |
| 4 Orta | Koroğlu'nun Kıratı, Bilge Vasilisa, Şeftali Çocuğun Dostları, Maymun Kral, Anansi'nin Masal Kutusu, Zürafanın Uzun Boynu, Güneş ile Ay Neden Gökte, Pedro Urdemales, Simurg'un Tüyü, Talihli Çaydanlık, Bir Pirinç Tanesi, Balta Lapası, Kurbağa Göğe Çıkıyor |
| 5 Orta-Zor | Ateş Kuşunun Bahçesi, Kar Kızı ve Bahar, Uçan Gemi, Ejder Kralın Sarayı, Manko Kapak'ın Asası, Jaguarın Ateşi, Mavi Çakal, Tilki ile Turna, Orman Evciği, Kayıp Eldiven, Kaplan ve Kuru Hurma, Dağları Taşıyan İhtiyar, Şelaleyi Aşan Sazan |
| 6 Zor | Baba Yaga'nın Ormanı, Kitej Şehri, Ay Prensesinin Dönüşü, Altın Elma Ağacı, Göygöl Efsanesi, Ketsal'ın Şarkısı, Kaktüs Üstündeki Kartal, Masalcının Ağacı, Filler ve Fareler, On İki Ay, Balina Ada, Elhamra Masalları, Kuzey Işığı Tilkisi |
| 7 Uzman | Ateş Kuşunun Peşinde, Kaşey'in Kalesi, Şeftali Çocuk ve Dev Adası, Maymun Kral Göklerde, İnkaların Altın Bahçesi, Anansi'nin Dünyası, Qız Qalası Efsanesi, Ay Sarayı, Kondorun Yolculuğu, Pançatantra Ormanı, Dünya Masalları Gecesi, Tanuki Şenliği, Dünya Masalları |

Alt temalar (etiket sayısı): rus 23, afrika 10, japonya 10, azerbaycan 9, çin 9, hindistan 7, ispanya 4, latin amerika 4, kore 3, meksika 2, peru 2, karma 2, asya 1, orta asya 1, kolombiya 1, iran 1, vietnam 1, brezilya 1, ukrayna 1, maya 1, slav 1, finlandiya 1, and 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Karakterler özgün tasarlanır; hiçbir film, çizgi film, resimli kitap ya da oyuncak tasarımına dayanmaz.
- Kültürlere saygılı; kalıp yargı ve karikatür yok. Şiddet ve korkutucu yüz yok.
- Yalnız halk masalları kullanıldı; telifli modern masal kitapları dışarıda bırakıldı.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/dunyamasal/` ve paket `cat-dunyamasal` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
