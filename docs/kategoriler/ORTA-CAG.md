# Orta Çağ Dünyası: kategori planı ve yayın adımları

Paket: `cat-ortacag` · Kaynak: `packaging/sources/ortacag/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Orta Çağ Dünyası, **Tarih ve Uygarlıklar** paketinin genişletmesidir (ayrı kategori olarak) ve MS 500–1500
arasını kapsar: Selçuklular, İslam bilim çağı (Bilgelik Evi, usturlap, fil saati), Orta Çağ Avrupası, Mali
(Timbuktu, Cenne), Büyük Zimbabve, Svahili kıyısı, Bizans, Vikingler, Song Çini ve Japonya.

**Tarih ve Uygarlıklar**, **Harikalar** ve **TÜRKİYE** ile sınır: oradaki anıt başlıkları tekrar edilmez.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Usturlap, Şövalye Miğferi, Selçuklu Yıldızı, Mühürlü Mektup, Su Pusulası, Tüy Kalem ve Hokka, Gemi Pruvası Oyması, Bronz Kandil, Çay Kâsesi, Porselen Vazo, Kale Anahtarı, Çiçekli Vitray, Kervan Çanı |
| 2 Kolay | Fil Saati, Viking Uzun Gemisi, Çin Yelkenlisi, Su Değirmeni, Çay Evi, Hattat Masası, Şifalı Bitkiler Bahçesi, Selçuklu Taç Kapısı, Kümbet, Taş Kale, Timbuktu Elyazmaları, Samuray Zırhı, Bizans Mozaik Kuşları |
| 3 Kolay-Orta | Bilgelik Evi, Dev Sekstant, Lonca Atölyesi, Orta Çağ Pazarı, Viking Uzun Evi, Kâğıt Atölyesi, Kumaş Boyacıları, Darüşşifa Avlusu, Mali Altın Kervanı, Süslü Elyazması, Heian Bahçesi, Tahta Kalıp Baskı, Dev Su Çarkı |
| 4 Orta | Turnuva Alanı, Selçuklu Saray Çinileri, Aktar Dükkânı, Cenne Kerpiç Yapıları, Japon Kalesi, Viking Limanı, Bizans Limanı, Büyük Zimbabve, Selçuklu Kervan Yolu, Song Kentinde Köprü, Kule İnşaatı, Çay Töreni, Endülüs Avlusu |
| 5 Orta-Zor | Semerkant Gözlemevi, Selçuklu Hanı Avlusu, Kale Mutfağı, Kuzey Denizinde Yelken, Sankore Ders Halkası, Song Gece Pazarı, Ay Seyri, Endülüs Bilginleri, Hansa Limanı, Tıp Medresesi, Svahili Kıyısı, Bozkır Obası, Kitap Kopyacıları |
| 6 Zor | Selçuklu Şehri, Bağdat Kanalları, Kale Panayırı, Sisli Japon Köyü, Timbuktu, Akdeniz Ticaret Limanı, Viking Kışı, Song İpek Dokuması, Kale ve Köy, Usturlap Atölyesi, Çin Hazine Filosu, Bizans Saray Bahçesi, Muson Rüzgârları |
| 7 Uzman | Orta Çağ'da İpek Yolu, Altın Çağ Bağdat, Orta Çağ Kasabası, Mali İmparatorluğu, Japon Kale Kenti, Selçuklu Başkenti, Vikinglerin Batı Yolculuğu, Song Nehri Tomarı, Büyük Zimbabve Krallığı, Endülüs Şehri, Bizans Başkenti, Orta Çağ Gökbilim Gecesi, Orta Çağ Dünyası |

Alt temalar (etiket sayısı): avrupa 19, islam bilim 15, selçuklu 10, çin 10, japonya 9, viking 7, mali 6, bizans 4, afrika 3, endülüs 3, ipek yolu 2, semerkant 2, karma 2, kuzey afrika 1, orta asya 1, akdeniz 1, hint okyanusu 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Savaş, silah kullanımı ve kan yok; tanınan tarihî kişi ve portre yok.
- Dinî yapılar yalnız mimari olarak çizilir; ibadet sahnesi ve kutsal figür yok.
- Arma, sembollü bayrak ve okunabilir yazı yok.
- **Bilgi kartı:** Önerilir; görseller kesinleşince kaynaklı yazılacak.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/ortacag/` ve paket `cat-ortacag` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
