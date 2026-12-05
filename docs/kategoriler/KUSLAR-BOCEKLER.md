# Kuşlar ve Böcekler: kategori planı ve yayın adımları

Paket: `cat-kus` · Kaynak: `packaging/sources/kus/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Kuşlar ve Böcekler; Türkiye kuşlarını, göçmen kuşları, kelebekleri, arıları ve böcek dünyasını yakından
kapsar.

**Hayvanlar** ile sınır: oradaki kuş ve böcek başlıkları burada tekrar edilmez. **Bilim Dünyası** ile sınır:
yaşam döngüleri orada.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Serçe, Kırlangıç Kuşu, Kızılgerdan, Saksağan, Bal Arısı, Gelincik Kelebeği, Uğurböceği Yakından, Yusufçuk, Saka, Karga, Ateşböceği, Tırtıl, Baykuş Yavrusu |
| 2 Kolay | Leylek, Flamingo, Yalıçapkını, Kırkayak, Çekirge, Kırmızı Mektupçu, Peygamberdevesi, Tavuskuşu Kelebeği, Kırlangıç Kuyruklu Kelebek, Ağaçkakan, Martı, Mavi Kanatlı Kuş, Gergedan Böceği |
| 3 Kolay-Orta | Kuş Yemliği, Ördek Ailesi Gölde, Arı Kovanı Önü, Kelebek Bahçesi Çiçekleri, Karınca Yolu, Turnalar, Pelikan, İbibik, Gece Kelebeği, Su Kızı, Örümcek Ağı ve Çiy, Kumru, Dağ Kartalı |
| 4 Orta | Kızıl Şahin, Bülbül, Sinekkapan, Kelebeğin Doğuşu, Gölde Balıkçıl, Kuğular, Çayırda Böcekler, Kuş Göçü, Ağaç Kovuğunda Baykuş, Bataklık Kuşları, Kelebek Göçü, Gece Böcekleri, Kuş Yuvası |
| 5 Orta-Zor | Su Böcekleri, Kuşcennetinde Sabah, Flamingo Gölü, Kayalıkta Deniz Kuşları, Arıların Çiçek Tarlası, Kış Kuşları, Ormanın Sesleri, Böcek Oteli, Kanyonda Akbabalar, Bahar Kelebekleri, Sazlıkta Kamışbülbülü, Kuşcenneti Gölü, Böceklerin Gizli Dünyası |
| 6 Zor | Kelebekler Vadisi, Leylek Köyü, Gece Ormanında Baykuşlar, Bataklıkta Yusufçuklar, Kuş Gözlem Kulesi, Ağaç Tepesinde Yuvalar, Yaz Çayırı Böcekleri, Kış Göçmenleri, Arılar ve Petekler, Kuşlar ve Böcekler Bahçesi, Büyük Göç Yolu, Yağmur Ormanı Kuşları, Kelebek Koleksiyonu |
| 7 Uzman | Göl Kıyısında Bir Gün, Kuşların Şarkısı, Toprak Altı ve Üstü, Kuşcennetinin Panoraması, Böcek Krallığı, Kelebekler Bahçesi, Kıyıda Kuş Sürüleri, Gece ve Gündüz Kanatları, Dağların Yırtıcı Kuşları, Dört Mevsim Kuşları, Göçmenlerin Yolculuğu, Ormanın Katları ve Kanatlılar, Kuşlar ve Böcekler |

Alt temalar (etiket sayısı): kuş 55, böcek 30, kelebek 11, Türkiye 10, göçmen 10, deniz 3, kış 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Türler gerçek renk ve desenleriyle çizilir; avlanma ve ürkütücü görüntü yok.
- **Bilgi kartı:** Tür adı için önerilir, kaynaklı.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/kus/` ve paket `cat-kus` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
