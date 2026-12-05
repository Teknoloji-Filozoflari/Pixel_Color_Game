# Meslekler: kategori planı ve yayın adımları

Paket: `cat-meslek` · Kaynak: `packaging/sources/meslek/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Meslekler; çalışan insanları, araç gereçlerini ve iş yerlerini kapsar. Sağlık, mutfak, acil durum,
eğitim, zanaat, sanat, ulaşım, inşaat, doğa ve bilim meslekleri dengeli dağıtıldı.

Kapsayıcılık için konu cümleleri bazı meslekleri bilinçli olarak klişenin tersiyle yazar (kadın itfaiyeci,
pilot, elektrikçi, marangoz; erkek hemşire, öğretmen, kütüphaneci). Kalan sahnelerde cinsiyet, yaş ve ten
rengi karışık bırakılır.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Doktor Çantası, Aşçı Şapkası, İtfaiyeci Kaskı, Ressam Paleti, Çekiç ve İngiliz Anahtarı, Makas ve Tarak, Postacı Çantası, Fırıncı Sepeti, Bahçıvan Eldivenleri, Baret, Terzi Mezurası, Tebeşir ve Kara Tahta, Pilot Şapkası |
| 2 Kolay | Doktor, Hemşire, Aşçı, İtfaiyeci, Postacı, Fırıncı, Bahçıvan, Öğretmen, Veteriner, Pilot, Kuaför, Balıkçı, Terzi |
| 3 Kolay-Orta | Çiftçi, Arıcı, Marangoz, Çömlekçi, Kütüphaneci, Eczacı, Diş Hekimi, Elektrikçi, Tesisatçı, Ayakkabı Tamircisi, Fotoğrafçı, Sokak Müzisyeni, Orman Bekçisi |
| 4 Orta | Çocuk Doktoru, Restoran Mutfağı, İtfaiye Merkezi, İnşaat Alanı, Fırın Dükkânı, Veteriner Kliniği, Sınıf, Çiçekçi, Manav Tezgâhı, Saatçi, Arkeolog, Deniz Biyoloğu, Hayvan Bakıcısı |
| 5 Orta-Zor | Ambulans Ekibi, Yangın Tatbikatı, Matbaa, Tekne Ustaları, Çay Hasadı, Kilim Dokuyucusu, Cam Ustası, Uçuş Kulesi, Kütüphanede Masal Saati, Bisiklet Atölyesi, Vapur Kaptanı, Hayvan Barınağı, Çiftlikte Sabah |
| 6 Zor | Çocuk Hastanesi, Film Seti, Tiyatro Kulisi, Kalabalık Lokanta, Liman İşçileri, Bir Ev Yapılıyor, Arama Köpeği Eğitimi, Haber Stüdyosu, Posta Ayırma, Çini Atölyesi, Orkestra Provası, Şehri Temizleyenler, Dağ Kurtarma Ekibi |
| 7 Uzman | Meslekler Kasabası, Havalimanında Bir Gün, Çarşı Esnafı, Büyük Şantiye, Okulda Bir Gün, Tiyatro Gecesi, Tarladan Pazara, Gece Vardiyası, Balıkçı Limanında Sabah, Atölyeler Sokağı, Şenlik Hazırlığı, Hayalimdeki Meslek, Meslekler Dünyası |

Alt temalar (etiket sayısı): zanaat 15, araç gereç 13, sağlık 10, hizmet 10, doğa 10, sanat 8, eğitim 8, hayvan 8, mutfak 7, acil 7, inşaat 6, ulaşım 6, Türkiye 4, şehir 4, bilim 2, iletişim 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Üniformalarda arma, rozet, bayrak, logo ve yazı yok.
- Kimse yaralı ya da tehlikede çizilmez. Acil durum meslekleri tatbikat ve hazırlık anında gösterilir.
- Hiçbir grup için kalıp yargı ya da şaka yok.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/meslek/` ve paket `cat-meslek` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
