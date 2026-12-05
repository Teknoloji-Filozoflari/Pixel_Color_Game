# Mimari ve Köprüler: kategori planı ve yayın adımları

Paket: `cat-mimari` · Kaynak: `packaging/sources/mimari/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Mimari ve Köprüler; köprü türlerini, kubbe ve kemeri, kuleleri, geleneksel evleri (Safranbolu, yalı,
taş ev), su yapılarını ve yapı tekniklerini kapsar.

**Harikalar** ve **TÜRKİYE** ile sınır: ünlü anıtlar ve şehir sahneleri orada; burada yapı türü ve teknik
var.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Taş Kemer, Kubbe, Sütun, Kiremit Çatı, Ahşap Pencere, Kapı Tokmağı, Yel Değirmeni, Deniz Feneri Kulesi, Tuğla Duvar, Kütük Ev, Kumtaşı Kule, Taş Köprücük, İgloo |
| 2 Kolay | Kemer Köprü, Asma Köprü, Kirişli Köprü, Kafes Köprü, Açılır Köprü, Vadiyi Aşan Su Kemeri, Safranbolu Evi, Yalı, Kerpiç Ev, Taş Ev, Karadeniz Ahşap Ambarı, Kuleli Kale Kapısı, Çeşme |
| 3 Kolay-Orta | Kemerli Avlu, Kubbeli Hamam, Taş Kervansaray Kapısı, Ahşap Cami Minberi, Saat Kulesi Meydanı, Yüzen Köy, Kayalara Oyulmuş Evler, Çatı Katları, Kanal Evleri, Ahşap Köprü, Taş Merdivenli Sokak, Kemerli Çarşı, Cumbalı Sokak |
| 4 Orta | Kale Surları, Viyadük, Bambu Köprü, Değirmen Çarkı, Kuleli Köşk, Kubbeler ve Minareler, Gotik Pencere, Bahçe Köprüsü, Köy Okulu, Tren Garı, Pazar Halı, Kemerli Liman, Kubbe İnşaatı |
| 5 Orta-Zor | Köprü Yapımı, Dağ Köyü, Saray Bahçesi Köşkü, Kuleler Kenti, Göl Kıyısında Kale, Ahşap Kilise Çatıları, Avlulu Konak, Feribot İskelesi, Kemerli Köprüler Vadisi, Yel Değirmenleri Tepesi, Rıhtım Evleri, Kubbeli Kütüphane, Sütunlu Salon |
| 6 Zor | Dağ Geçidi Köprüsü, Eski Kent Kapıları, Kuleli Liman Kenti, İskele Köprüsü, Kemerli Su Yolu, Kubbeler Şehri, Mimarın Masası, İnşaat İskelesi, Köprüler Şehri, Ahşap Evler Vadisi, Kayadan Oyma Manastır, Kemerler ve Kubbeler, Mimari Zaman Yolu |
| 7 Uzman | Büyük Köprü Gecesi, Dünya Evleri, Eski Şehir Panoraması, Ahşap Konaklar Sokağı, Kale ve Köprü, Su Kemerleri Vadisi, Yüzen Bahçeler Kenti, Kubbeli Çarşı, Dağdaki Köprüler, Liman Kenti Panoraması, Yapıların Dünyası, Taş Köprüler Diyarı, Mimari ve Köprüler |

Alt temalar (etiket sayısı): köprü 20, geleneksel ev 13, kemer 12, su 12, kubbe 8, ev 8, Türkiye 8, yapı 8, kule 6, kale 6, inşaat 4, yapı öğesi 2, geleneksel 2, köşk 2, malzeme 1, tarih 1, sokak 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Yaşayan mimarların telifli özgün binaları yok; genel ya da tarihî yapılar kullanılır.
- Tabela, yazı ve logo yok.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/mimari/` ve paket `cat-mimari` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
