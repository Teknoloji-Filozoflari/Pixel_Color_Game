# Antik Dünya: kategori planı ve yayın adımları

Paket: `cat-antik` · Kaynak: `packaging/sources/antik/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Antik Dünya, kullanıcının kararıyla (5 Aralık 2026) **Tarih ve Uygarlıklar'ın boşluklarını doldurur**:
eski çağlarda günlük yaşam ve zanaatlar; Göbeklitepe, Çatalhöyük, Frig, Lidya, Urartu; antik Çin, İndus ve
Ganj, Maya, Olmek, And uygarlıkları (İnka, Nazca, Titikaka); Nubya (Kuş Krallığı, Meroe), Aksum, bozkır, Jomon, Lapita.

**Tarih ve Uygarlıklar** ile sınır: Mısır, Mezopotamya, Yunan, Roma, Pers ve Hitit anıtları orada kalır ve
burada tekrar edilmez (test `test_ancient_world_does_not_repeat_tarih_monuments`). **Harikalar** ile sınır:
Chichén Itzá, Machu Picchu, Çin Seddi ve Göbeklitepe'nin kendisi oradadır. Buradaki Göbeklitepe öğeleri
yapım, ustalar ve şölen gibi yaşam sahneleridir.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Lidya Sikkesi, Bronz Ding Kazanı, Yeşim Disk, Maya Kakao Kabı, İnka Kipusu, T Biçimli Dikilitaş, Obsidyen Ayna, Frig Fibulası, Toprak Asker, İndus Mührü, Bambu Yazı Şeritleri, Cilalı Taş Balta, Mısır Koçanı |
| 2 Kolay | Ağırlıklı Dokuma Tezgâhı, Kil Ekmek Fırını, İpek Böcekleri, Heybeli Lama, Yeşim Maske, Olmek Dev Başı, Bronz Çanlar, Gordion Düğümü, Urartu Kalkanı, Oyuncak Kağnı, Çatalhöyük Duvar Resmi, Nazca Kolibrisi, Boyalı Çanak |
| 3 Kolay-Orta | Antik Çömlekçi, Çatalhöyük Damları, Göbeklitepe Taş Ustaları, Pirinç Ekimi, İnka Tarım Terasları, Maya Pazarı, Paktolos'ta Altın Arayanlar, Frig Tümülüsü, İndus Evi, Kâğıt Yapımı, Bozkır Çadırı, Avcı-Toplayıcı Kampı, Kemik Flüt Çalan Çoban |
| 4 Orta | İpek Dokuma Atölyesi, Maya Top Sahası, İnka Halat Köprüsü, Mohenjo-Daro Büyük Havuzu, Bronz Döküm, Lidya Pazarı, Midas Kaya Anıtı, Urartu Kalesi, Han Köyü, Nubya Piramitleri, Jomon Köyü, Obsidyen Ustası, Maya Kâtibi |
| 5 Orta-Zor | Tikal Tapınakları, İnka Yolu, Harappa Sokakları, Göbeklitepe'de Şölen, Çatalhöyük Evinin İçi, Sardes Altın Atölyesi, Gordion Kalesi, Terakota Ordusu, Maya Mısır Hasadı, Titikaka Sazlık Kayıkları, Aksum Dikilitaşları, Bozkır Atlıları, Lapita Kanoları |
| 6 Zor | Maya Saray Avlusu, Cusco Taş Duvarları, İnka Ambarları, Han Pazar Kenti, Ganj Kıyısında Sabah, Ajanta Mağaraları, Lothal Limanı, Frig Ustaları, Urartu Su Kanalı, Olmek Tören Alanı, Nazca Çölü, Altay Kurganı, Yıldızlarla Yön Bulanlar |
| 7 Uzman | Antik Dünya Çarşısı, Çatalhöyük Kenti, Göbeklitepe'nin Yapılışı, Maya Kenti, İnka Başkenti, Antik Çin Kenti, Mohenjo-Daro, Lidya ve Frigya, Urartu Başkenti, And Dağlarında Bir Gün, Meroe Kenti, Eski Zanaatlar Sokağı, Antik Dünya |

Alt temalar (etiket sayısı): günlük yaşam 27, zanaat 18, Çin 15, Maya 10, İnka 9, Frig 7, İndus 7, Çatalhöyük 6, Lidya 5, Neolitik 5, Göbeklitepe 4, Urartu 4, And 3, bozkır 3, Olmek 2, müzik 2, Nubya 2, Pasifik 2, Hint 2, efsane 1, Japonya 1, Afrika 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- İnsanlar genel ve saygın çizilir, karikatür yok. Savaş ve şiddet yok.
- Okunabilir yazıt ya da uydurma yazı yok, desenler sade.
- Müze eserleri belirli bir sergi fotoğrafı gibi değil, canlandırma olarak çizilir.
- **Bilgi kartı:** Plan bu kategoride bilgi kartı istiyor. Kartlar görseller kesinleşince, kaynaklı
  (`fact.source` https, `source_name`, `checked`) yazılacak, çünkü kart resimde görüneni anlatmalı.
  `content_meta.check_fact` kaynaksız kartı kabul etmez.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/antik/` ve paket `cat-antik` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
