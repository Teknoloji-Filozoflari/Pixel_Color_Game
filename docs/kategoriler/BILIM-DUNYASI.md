# Bilim Dünyası: kategori planı ve yayın adımları

Paket: `cat-bilim` · Kaynak: `packaging/sources/bilim/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Bilim Dünyası; doğa olaylarını, yaşam döngülerini, basit sınıf deneylerini, yer bilimini ve müze ile
saha araştırmasını kapsar.

**Teknoloji** ile sınır: ekranlar, robotlar, çipler ve gelecek teknolojisi Teknoloji'de kalır. Burada klasik
cam malzeme, el aletleri ve doğa olayları var. **Uzay** ile sınır: gezegenler, Ay ve gökyüzü gözlemi
Uzay'dadır. Burada uzay yok. **Su Altı** ile sınır: deniz canlıları orada, burada yalnız gelgit gibi olaylar
var.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Mıknatıs, Deney Tüpü, Erlenmeyer, Prizma, Atom Modeli, DNA Sarmalı, Termometre, Kuvars Kristali, Ammonit Fosili, Düşen Damla, Pil, Ampul, Kar Kristali |
| 2 Kolay | Bitki Hücresi, Mıknatıs ve Çiviler, Dev Köpük, Soda Yanardağı, Çimlenen Fasulye, Basit Devre, Kelebek Kanadı Yakından, Bal Peteği, Yaprak Damarları, Eski Terazi, Huni ve Süzgeç, Damladaki Canlılar, Renk Çarkı |
| 3 Kolay-Orta | Kelebeğin Yaşam Döngüsü, Kurbağanın Yaşam Döngüsü, Su Döngüsü, Fotosentez, Gölge Deneyi, Mercek ve Işık, Bardakta Gökkuşağı, Kristal Büyütme, Kayaç Koleksiyonu, Fosil Kazısı, Statik Elektrik, Yoğunluk Kulesi, Kaldıraç |
| 4 Orta | Makara Sistemi, Besin Zinciri, Arılar ve Tozlaşma, Tohumdan Ağaca, Mantar Ağı, Toprağın Katmanları, Sarkıtlar ve Dikitler, Yerin Katmanları, Yanardağ Kesiti, Bulut Çeşitleri, Yıldırım, Ses Dalgaları, Herbaryum |
| 5 Orta-Zor | Okul Bilim Fuarı, Kimya Tezgâhı, Fide Serası, Doğa Tarihi Galerisi, Gölette Örnek Toplama, Kelebek Evi, Kovanın İçi, Karınca Yuvası Kesiti, Jeot, Fosilli Kaya Katmanları, Yağmur Ormanının Katları, Kar Kristalleri Albümü, Dört Mevsim Ağacı |
| 6 Zor | Bilim Merkezi Salonu, Büyük Sarkaç, Kuş Gözlem Kulübesi, Yanardağ Gözlemi, Buzul Araştırması, Mağara Bilimcileri, Tohum Bankası, Orman Tepesi Yürüyüş Yolu, Kıvılcım Makinesi, Işık ve Renk Odası, Palmiye Serası, Gelgit, Fosil Hazırlama Odası |
| 7 Uzman | Doğa Bilimleri Müzesi, Canlıların Soy Ağacı, Bir Damlada Dünya, Göl Ekosistemi, Orman Ekosistemi, Mineraller Salonu, Bilim Şenliği, Eski Laboratuvar, Yerin Derinliklerine, Göç Yolları, Atmosferin Katmanları, Doğanın Desenleri, Bilim Dünyası |

Alt temalar (etiket sayısı): biyoloji 29, deney 18, yer bilimi 15, fizik 9, kimya 8, ışık 8, su 8, ekoloji 7, fosil 6, elektrik 6, döngü 5, müze 5, desen 3, hava 3.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Gerçek bilim insanlarının portresi yok; insanlar küçük, genel ya da arkadan çizilir.
- Çocuklar deneyleri bir yetişkin yanındayken, güvenli biçimde yapar.
- Şemalar yazısız, rakamsız ve etiketsiz bir resim olarak çizilir.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/bilim/` ve paket `cat-bilim` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
