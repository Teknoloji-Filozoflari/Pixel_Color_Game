# Dinozorlar ve Tarih Öncesi: kategori planı ve yayın adımları

Paket: `cat-dinozor` · Kaynak: `packaging/sources/dinozor/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Dinozorlar ve Tarih Öncesi; dinozorları, uçan ve deniz sürüngenlerini, ilk canlıları (Kambriyen,
Devoniyen, ilk ormanlar) ve buzul çağını kapsar.

**Bilim Dünyası** ile sınır: fosil kazısı, müze ve hazırlık odası orada; burada canlılar kendi dünyasında
yaşarken çizilir. **Antik Dünya** ile sınır: Neolitik köyler ve zanaatlar orada; burada insanlar yalnız buzul
çağı sahnelerinde, uzaktan ve küçük görünür. **Su Altı** ile sınır: bugünkü deniz canlıları orada; burada
yalnız soyu tükenmiş deniz canlıları var.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Triseratops, Stegozor, Uzun Boyunlu Dinozor, Dinozor Yumurtası, Pterozor, Ankilozor, Yumurtadan Çıkan Yavru, Tüylü Dinozor, Dinozor Ayak İzi, Yünlü Mamut, Parazorolofus, Kubbe Kafalı Dinozor, Trilobit |
| 2 Kolay | Tiranozor, Diplodokus, Velosiraptor, Pleziozor, Yuvadaki Yumurtalar, Kılıç Dişli Kedi, Dev Yusufçuk, Spinozor, İguanodon, İlk Kuş, Arkelon, Mamut Yavrusu, Eğrelti Ormanı |
| 3 Kolay-Orta | Triseratops Sürüsü, Nehir Kıyısında Sauropodlar, Pterozor Kolonisi, Yuva Alanı, Yavru Tiranozor, Mamut Ailesi, Buzul Çağı Bozkırı, Mağara Ayısı, Bataklık Ormanı, Dev Yer Tembeli, Ankilozor ve Yavrusu, Sıçrayan İktiyozorlar, Çamurdaki İzler |
| 4 Orta | Kretase Ormanı, Jura Ovası, Su Başında, Tüylü Arkadaşlar, Dinozor Göçü, Mağara Ressamları, Triyas Çölü, Kambriyen Denizi, Kutup Dinozorları, Sisli Sabah, Buzulun Kenarında, Kumullarda Protoseratops, Kretase Gecesi |
| 5 Orta-Zor | Kretase Nehri, Yanardağlı Vadi, Sauropod Sürüsü, Kayalıktaki Yuvalar, İlk Memeliler, Jura Denizi, Mamut Bozkırı, Buzul Çağı Gölü, Dinozor Ailesi, Yağmurdan Sonra, Gün Batımında Göl, Patagonya Devleri, Gobi Gecesi |
| 6 Zor | Yağmur Ormanında Dinozorlar, Kretase Deltası, Büyük Göç, Buzul Çağı Vadisi, Kıyı Lagünü, Fırtına Öncesi, İlk Çiçekler, Buzul Çağı Kampı, Devin Gölgesinde, Pterozor Gökyüzü, Devoniyen Denizi, İlk Ormanlar, Ay Işığında Dinozorlar |
| 7 Uzman | Tarih Öncesi Panorama, Kretase Dünyası, Jura Döneminde Bir Gün, Triyas Döneminde Bir Gün, Buzul Çağı Panoraması, Eski Okyanuslar, Yaşamın Zaman Yolu, Büyük Nehir Vadisi, Yanardağlar Diyarı, Yuvalar Vadisi, Gökyüzü, Kara ve Deniz, Kutup Ormanında Gece, Dinozorlar Dünyası |

Alt temalar (etiket sayısı): dinozor 52, buzul çağı 14, yuva 9, ilk canlılar 8, tüylü 7, uçan sürüngen 6, bitki 6, deniz sürüngeni 5, iz 2, insan 2.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Bilimin bugünkü görünümü: küçük etçillerin çoğu tüylü, uzun boyunlar öne uzanır.
- Av, kavga, kan ve açık ağızla kükreme yok; hayvanlar sakin.
- Hiçbir filmin, oyuncağın ya da oyunun dinozor tasarımına dayanmaz. "Jurassic" sözcüğü başlıklarda
  kullanılmadı; "Jura Döneminde Bir Gün" gibi dönem adları kullanıldı.
- Zaman çizelgesi gibi sahnelerde yazı ve rakam yok.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/dinozor/` ve paket `cat-dinozor` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
