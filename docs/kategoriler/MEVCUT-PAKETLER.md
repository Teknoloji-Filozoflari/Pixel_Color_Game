# Mevcut 6 paketin kapsam raporu (Faz 4B, Aralık 2026)

Uzay, Spor, Tarih ve Uygarlıklar, Masallar ve Efsaneler, Mitoloji ve Keşifler zaten mağazada. Bu rapor
yeni üretimden önce ne olduğunu, nerede boşluk kaldığını ve hangi telif risklerinin bulunduğunu anlatır.
Kaynaklar `resources/paintings/catalog.json`, `painting_titles.json`, `artwork_facts.json` ve paket
manifestidir. Görsel incelemesi `.pcolor` dosyalarının hedef renkleriyle yapıldı.

## Ortak durum

| Paket | Resim | Kademe | Boyut | 5 dilde başlık | Bilgi kartı |
|---|---|---|---|---|---|
| Uzay | 91 | 7 × 13 | 8,8 MB | tamam | yok |
| Spor | 91 | 7 × 13 | 10,0 MB | tamam | yok |
| Tarih ve Uygarlıklar | 91 | 7 × 13 | 10,8 MB | tamam | yok |
| Masallar ve Efsaneler | 91 | 7 × 13 | 8,1 MB | tamam (Faz 4'te kapandı) | yok |
| Mitoloji | 91 | 7 × 13 | 10,5 MB | tamam (Faz 4'te kapandı) | yok |
| Keşifler | 91 | 7 × 13 | 10,3 MB | tamam (Faz 4'te kapandı) | yok |

Bilgi kartı şu an yalnız Harikalar (91) ve TÜRKİYE'de (81) var. Tarih ve Mitoloji'de kart en çok burada
işe yarar. Kartlar kaynaklı olmalı, bu yüzden toplu yazılmadı; Faz 5'e öneri olarak bırakıldı.

## Paket paket kapsam ve boşluklar

**Uzay.** Güneş sistemi (Dünya, Ay, Mars, Venüs, Merkür, Jüpiter, Satürn), roketler, astronotlar,
istasyonlar ve gökyüzü olayları var. Yaklaşık üçte biri hayal ürünü (uzaylılar, uçan daire, solucan
deliği, Dyson sürüsü, mega yapı). Boşluk: Uranüs ve Neptün, tutulmalar, gerçek gözlemevleri ve gökyüzü
gözlemi, takımyıldızlarının kendisi.

**Spor.** Top sporları, raket sporları, su ve kış sporları, dövüş sporları ve büyük arenalar geniş.
Boşluk: geleneksel Türk sporları (cirit, yağlı güreş, aba güreşi), tekerlekli sandalye ve görme engelli
sporları, satranç ve akıl oyunları, mahalle sporları.

**Tarih ve Uygarlıklar.** Mısır, Mezopotamya, Yunan, Roma, Pers, Hitit ve Anadolu antik kentleri; neredeyse
tamamı MS 500 öncesi. Boşluk: Orta Çağ (Selçuklu, İslam bilim çağı, Orta Çağ Avrupası, Mali, Japonya) ve
günlük yaşam. Günlük yaşam ve az bilinen antik uygarlıklar artık Antik Dünya planında.

**Masallar ve Efsaneler.** Avrupa masalları, Binbir Gece ve Türk masalları (Keloğlan, Nasreddin Hoca, Dede
Korkut, Karagöz, Âşık Garip). Boşluk: uygulamanın dillerine ait masallar: Azerbaycan (Məlikməmməd,
Cırtdan), Rus halk masalları (tavuk ayaklı kulübe, ateş kuşu), İspanyol ve Latin Amerika masalları. Ayrıca
Afrika ve Doğu Asya masalları.

**Mitoloji.** Yunan, İskandinav, Mısır ve Türk mitolojisi dengeli (her biri yaklaşık 15–25 resim). Boşluk:
Mezopotamya (Gılgamış), Anadolu (Hitit, Frig), Slav, Japon ve Mezoamerika mitleri. Yaşayan dinlerin
kutsal figürleri bilinçli olarak dışarıda bırakılmalı.

**Keşifler.** Keşif çağı, haritacılık, kutup, çöl ve İpek Yolu. Bakış ağırlıkla Avrupa merkezli. Boşluk:
Piri Reis haritası, Evliya Çelebi'nin ve İbn Battuta'nın yolları (portresiz, harita ve yol sahnesi
olarak), Çin hazine filosu, derin deniz keşfi. Pasifik'te yıldızlarla yön bulma artık Antik Dünya'da.

## Genişletme paketi önerileri (karar senin)

Kullanıcı kararıyla (5 Aralık 2026, "tüm kategoriler için yap") üçü de planlandı. Mağaza bir kategoriye
bir paket varsaydığı için her biri ayrı kategori oldu: **Dünya Masalları** (`cat-dunyamasal`,
[DUNYA-MASALLARI.md](DUNYA-MASALLARI.md)), **Orta Çağ Dünyası** (`cat-ortacag`, [ORTA-CAG.md](ORTA-CAG.md)) ve
**Astronomi** (`cat-astronomi`, [ASTRONOMI.md](ASTRONOMI.md)). İlk öneri tablosu:

| Öneri | Paket | Neden | Hedef |
|---|---|---|---|
| 1 | `cat-masallar-2` Dünya Masalları | Azerbaycanca, Rusça ve İspanyolca konuşan oyuncular kendi masallarını bulur | 91 |
| 2 | `cat-tarih-2` Orta Çağ Dünyası | Tarih MS 500'de bitiyor; Selçuklu ve İslam bilim çağı eksik | 91 |
| 3 | `cat-uzay-2` Gerçek Gökyüzü | Uzay'ın üçte biri hayal ürünü; gerçek astronomi az | 91 |

Spor, Mitoloji ve Keşifler'deki boşluklar tek paket doldurmaya yetmiyor; bunlar ileride 4C
kategorilerine (Mimari, Bayraklar ve Haritalar) dağıtılabilir.

## Telif bulguları (mevcut görseller)

Kimlikler değişmez. Yeni görsel `revision` artışıyla gelir ve oyuncunun ilerlemesi korunur.

**Karar (kullanıcı, 5 Aralık 2026):** Cin, Çizmeli Kedi, Pamuk Prenses ve Lambadan Cin yeniden
çizilmez, yerlerine yeni konular gelir: Altın Balık, Tavşan ile Kaplumbağa, Şahmeran, Ağustos Böceği ile
Karınca. Plan ve istemler `packaging/sources/masallar-yenileme/` altında.

Türkçe başlık seviye dosyasının içinden okunduğu için başlık değişikliği tek başına ekrana yansımaz; yeni
başlık yeni seviye dosyasıyla gelir. Spor'daki üç marka başlığı da bu yüzden görsel fazında yeni seviyeyle
birlikte değişecek.

| Risk | Resim | Kimlik | Bulgu | Öneri |
|---|---|---|---|---|
| Yüksek | Pamuk Prenses | sample-masallar-047 | Disney'in Pamuk Prenses tasarımına (siyah kâkül, mavi-sarı elbise, kırmızı kurdele) çok benziyor | Yeniden üret (Grimm masalındaki gibi, farklı kıyafet ve renkler) |
| Yüksek | Lambadan Cin | sample-masallar-049 | Disney'in mavi, dumandan kuyruklu cinine benziyor | Yeniden üret (insan tenli, sarıklı, Binbir Gece minyatür havası) |
| Yüksek | Cin | sample-masallar-020 | Aynı mavi cin tasarımı ve Agrabah benzeri saray | Aynı şekilde yeniden üret |
| Yüksek | Loki | sample-mitoloji-035 | Uzun kıvrık boynuzlu miğfer ve yeşil-siyah deri giysi Marvel'in Loki kostümüne benziyor | Yeniden üret (mitteki gibi, miğfersiz) |
| Orta-yüksek | Kupa Gecesi | sample-spor-088 | Kupa FIFA Dünya Kupası'na benziyor | Yeniden üret (genel, sade kupa) |
| Orta-yüksek | Çizmeli Kedi | sample-masallar-046 | Turuncu tekir, iri gözler, tüylü şapka ve kılıç DreamWorks karakterini çağrıştırıyor | Yeniden üret (gri ya da siyah kedi, Perrault gravürleri havası) |
| Orta | Formula Pisti | sample-spor-069 | Araç boyaları F1 takımlarını çağrıştırıyor | Yeniden üret (düz renkler, numarasız) |
| Orta | Ironman Triatlon | sample-spor-084 | "Ironman" tescilli marka | Görsel fazında başlığı "Uzun Mesafe Triatlonu" yap |
| Orta | Olimpiyat Stadyumu, Olimpiyat Açılışı | sample-spor-066, -082 | "Olimpiyat" sözcüğü ve halkalar korunuyor | Görsel fazında başlıkları "Büyük Stadyum" ve "Açılış Töreni" yap; görselde halka varsa yeniden üret |
| Düşük | Thor, Mjölnir | sample-mitoloji-038, -003 | Kısa saplı, ilmekli çekiç Marvel tasarımına yakın ama mitteki biçim de bu | Görsel fazında gözden geçir |
| Düşük | Prenses, Alaaddin Sarayı | sample-masallar-043, -074 | Genel masal görünümü; belirgin bir karaktere benzemiyor | İşlem gerekmez |

## Tekrarlanan başlıklar

Katalogda 28 başlık iki kategoride birden geçiyor (ör. Kolezyum, Sfenks, Troya Atı, Dede Korkut, Tepegöz,
Kervansaray, Büyük Kanyon, Bisiklet Turu, Yelkenli, Kürek). Ayrıca aynı kategoride iki kez geçen dört
başlık var: Uçak Hangarı, Minik Kaplumbağa, Saat Kulesi, Nilüfer Göleti. Bu, arama ve koleksiyonda
karışıklık yaratır. Öneri: Faz 5'te başlıkları ayırt edici yap (kimlikler değişmez). Yeni planlar için
bu artık testle engelleniyor (`tests/test_category_plans.py`).
