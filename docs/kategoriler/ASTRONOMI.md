# Astronomi: kategori planı ve yayın adımları

Paket: `cat-astronomi` · Kaynak: `packaging/sources/astronomi/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Astronomi, **Uzay** paketinin genişletmesidir (ayrı kategori olarak) ve gerçek gökyüzünü kapsar: Uranüs ve
Neptün, cüce gezegenler, tutulmalar, takımyıldızları, bulutsular, gökadalar, meteor yağmurları ve
gözlemevleri.

**Uzay** ile sınır: roketler, astronotlar ve hayal ürünü sahneler orada; oradaki başlıklar burada tekrar
edilmez. **Gökyüzü ve Hava Olayları** ile sınır: atmosfer olayları orada.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Uranüs, Neptün, Güneş Lekeleri, Kutup Yıldızı, Büyükayı, Avcı Takımyıldızı, Plüton, Ceres, Göktaşı, Dürbünle Ay, Döner Yıldız Haritası, Ay'ın Evreleri, Kızıl Gezegen Mars |
| 2 Kolay | Tam Güneş Tutulması, Ay Tutulması, Halkalı Tutulma, Jüpiter'in Kırmızı Lekesi, Satürn'ün Halkaları, Venüs Geçişi, Ülker, Andromeda Gökadası, Halley Kuyruklu Yıldızı, Perseid Meteor Yağmuru, Gece Göğünde Samanyolu, Kırmızı Dev, Ay Kraterleri |
| 3 Kolay-Orta | Kubbeli Gözlemevi, Radyo Teleskobu, Bahçede Güneş Saati, Orion Bulutsusu, Yengeç Bulutsusu, Halka Bulutsusu, Uranüs'ün Uyduları, Triton Uydusu, Titan'ın Gölleri, Teleskopla Gözlem, Zodyak Işığı, Venüs ve Hilal, Gezegen Dizilimi |
| 4 Orta | Kuzey Göğünün Yıldızları, Güney Haçı, Macellan Bulutları, Yıldız İzleri, Süper Ay, Güneş Püskürtüsü, Kuyruklu Yıldız Çekirdeği, Vesta, Albireo Çift Yıldızı, Beyaz Cüce, Atarca, Çarpışan Gökadalar, Ötegezegen Geçişi |
| 5 Orta-Zor | Dağ Başında Gözlemevi, Tutulmayı İzleyenler, Köy Üstünde Kuyruklu Yıldız, Güneş Sistemi Ailesi, Dış Gezegenler, Karina Bulutsusu, At Başı Bulutsusu, Gökada Kümesi, Küresel Yıldız Kümesi, Neptün'ün Karanlık Lekesi, Dünya Doğuşu, Ay'ın Uzak Yüzü, Eski Gökbilim Aletleri |
| 6 Zor | Samanyolu'nun Kalbi, Dağlar Üstünde Tutulma, Çölde Yıldız Gecesi, Jüpiter'in Büyük Uyduları, Güneşin Katmanları, Bir Yıldızın Yaşamı, Gökada Biçimleri, Kuiper Kuşağı, Mars'ta Gün Batımı, Ay ile Gezegenler Buluşması, Leonid Meteor Fırtınası, Karanlık Gökyüzü Parkı, Gözlemevinin İçi |
| 7 Uzman | Göğün Takımyıldızları, Güneş Sistemi Turu, Yerel Gökada Grubu, Ay Tutulmasının Aşamaları, Samanyolu Altında Gözlemevi, Uranüs ve Neptün, Yıldız Doğumevi, Güneşe Yaklaşan Kuyruklu Yıldız, Derin Alan, Dünya'da Tutulma Gölgesi, Kutup Gecesinin Göğü, Gökbilimin Tarihi, Astronomi |

Alt temalar (etiket sayısı): gezegen 18, ay 10, gözlem 9, gökada 9, yıldız 8, tutulma 7, bulutsu 6, güneş 5, takımyıldız 5, gözlemevi 5, göktaşı 4, kuyruklu yıldız 4, uydu 4, cüce gezegen 3, gökyüzü 2, karma 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Renkler, halka ve uydu düzenleri, takımyıldızı desenleri bilimsel olarak doğru; hayal ürünü dünya yok.
- Etiket, yazı, sayı ve burç figürü yok. Tutulma yalnız tutulma gözlüğüyle izlenir.
- **Bilgi kartı:** Önerilir, kaynaklı.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/astronomi/` ve paket `cat-astronomi` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
