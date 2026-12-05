# Faz 5 raporu: mağaza deneyimi, çeviri ve erişilebilirlik (Aralık 2026)

Önceki faz: [FAZ-4-RAPORU.md](FAZ-4-RAPORU.md). Onay: kullanıcı, 5 Aralık 2026 ("faz 5 geç").

## 1. Yapılanlar ve çözülen bulgular

**B-07 (tamamı kapandı).** Başlık eksikleri Faz 4'te kapanmıştı. Bu fazda eklenenler:

- `i18n.tr` ve `painting_title`, eksik bir çeviriyi `--debug` ile açılan günlüğe anahtar başına bir kez
  yazıyor (`Missing en translation: ...`).
- Yeni testler:
  - Her dilde hiçbir iki resim aynı başlıkla görünmüyor.
  - Spor'da marka başlığı yok.
  - Anlam çevirileri 4 dilde tam.
  - Eksik anahtar günlüğü çalışıyor.
- Var olan testler sürüyor: katalogdaki her resim 5 dilde, her kategori adı ve mağaza açıklaması 4 dilde,
  her `tr('...')` metni çevrili.

**Tekrarlanan ve markalı başlıklar.** `painting_titles.json` artık yalnız ekranda görünen bir Türkçe karşılık
(`"tr"`) taşıyabiliyor. Kimlik, seviye dosyası ve kayıt değişmiyor.

- 28 tekrarlanan başlık ayırt edici hale geldi. Yalnız yabancı dilde çakışan iki başlık da düzeldi
  (Rüzgâr Çiftliği, Hilal Ay). Örnekler: Mitoloji'deki "Sfenks" → "Efsanevi Sfenks",
  Keşifler'deki "Kervansaray" → "İpek Yolu Kervansarayı", Doğa'daki ikinci "Nilüfer Göleti" → "Söğütlü
  Nilüfer Gölü".
- Aynı kategoride tekrarlanan dört başlık, önizlemelerine bakılarak adlandırıldı.
- Spor'daki marka başlıkları da değişti: Ironman → "Uzun Mesafe Triatlonu", Olimpiyat Stadyumu → "Büyük
  Stadyum", Olimpiyat Açılışı → "Açılış Töreni". Görsellerin kendisi yine görsel fazında gözden geçirilecek.
- Uzak katalog dizini (`tools/catalog/build_index.py`) yalnız en/az/es/ru başlıklarını taşıyor. Böylece
  yayımlanmış sürümler dizini reddetmez.

**Mağaza.** 34 kategoriye hazır.

- Kategori arama: büyük/küçük harf, aksan ve noktalı/noktasız i fark etmez.
- Durum filtresi: Tüm paketler, Yüklü, İndirilebilir, Güncelleme var, Yeni.
- "Görünenleri indir": filtrelenmiş paketleri toplam boyutu sorarak sırayla indirir. Herhangi bir kartın
  İptal düğmesi kuyruğu da durdurur.
- Özet satırı: kaç paket yüklü, kaç güncelleme var, kaç yeni paket var.
- Pencere genişliğine göre 2–4 sütun. Hiçbir zaman tek sütun olmaz.
- Önizleme resimleri kart görünür olunca yükleniyor.
- "Yeni" rozeti yalnız son ziyaretten sonra eklenen paketlerde çıkıyor. İlk ziyarette hiçbir paket yeni
  sayılmıyor.
- Çevrimdışı durumda anlaşılır bir not var: "Çekirdek koleksiyon çevrimdışı çalışmaya devam eder".
- Güncelle, kaldır ve iptal düğmeleri Faz 1'den beri vardı. Artık ekran okuyucu için kategori adını da
  söylüyorlar.

**Koleksiyon performansı.**

- Resim arama eklendi. Arama ekrandaki başlıkta ve özgün başlıkta yapılıyor ve yazmaya kısa bir ara
  verilince çalışıyor.
- Kategori çubuğu sığdığı kadar sütunla birden çok satıra kırılıyor. Önceden en fazla iki satırdı ve 20'den
  fazla kategoride taşıyordu.
- Ölçeklenmiş küçük resimler önbellekte tutuluyor. Küçük resimler zaten görünür oldukça yükleniyordu.
- 3.000 resimlik deneme ölçümü:

  | İşlem | Önce | Sonra |
  |---|---|---|
  | Aramayı temizleyip her şeyi yeniden dizmek | yaklaşık 3,3 sn | 0,25 sn |
  | Sayfanın ilk açılışı | 1,4 sn | 1,06 sn |

  Bu ölçüm bir bulut makinesinde, ekransız (offscreen) yapıldı. Gerçek makinede sayılar farklı olabilir.

**Erişilebilirlik.**

- Görünür her düğme, kutu, kaydırıcı ve arama alanının bir adı var. Koleksiyon, mağaza, ayarlar ve boyama
  ekranları 3 dilde testle denetleniyor.
- Klavyeyle oynama:
  - Ok tuşları resmi kaydırır ve ortada işaretli bir kare gösterir.
  - **Boşluk** o kareyi boyar.
  - **[ ]** önceki ve sonraki rengi seçer.
  - **Ctrl+F** koleksiyonda ve mağazada aramaya geçer.
  - Kısayollar "Fare ve klavye kullanımı" penceresinde de yazılı.
- Palet, seçili rengi ekran okuyucuya bildiriyor: "Renk 5 · 120 hücre kaldı".
- Renk körlüğü: palette ve hücrelerde zaten numara var; seçim renge bağlı değil. Ek bir şey gerekmedi.
- Ayarlar > Erişilebilirlik:
  - **Yüksek kontrast**: siyah-beyaz, sarı odak çerçevesi; hemen uygulanır.
  - **Arayüz boyutu**: %100, %115, %130 veya %150. `QT_SCALE_FACTOR` ile bütün arayüzü büyütür ve yeniden
    başlatınca uygulanır.

**B-12 (karar: olduğu gibi kalsın).** Çekirdek resimlerin kullanıcı klasörüne kopyalanması değişmedi.
Nedenleri ve ileride değiştirmek için gereken adımlar `docs/ARCHITECTURE.md` içinde ("Çekirdek resimlerin
kopyası").

## 2. Değişen ve eklenen dosyalar

- Arayüz: `ui/pack_store.py`, `ui/collection_browser.py`, `ui/main_window.py`, `ui/game.py`,
  `ui/controls_help.py`, `ui/theme.py`, `ui/i18n.py`
- Diğer kod: `rendering/canvas.py`, `app.py`, `tools/catalog/build_index.py`
- Veri: `resources/painting_titles.json` (33 resmin başlığı), `resources/translations.json` (24 yeni metin)
- Testler:
  - Yeni: `tests/test_store_experience.py` (7), `tests/test_accessibility.py` (7)
  - Güncellenen: `tests/test_translations.py` (+5 test), `tests/test_category_plans.py`, `tests/test_cars.py`,
    `tests/test_wonders.py`
- Belgeler: `docs/ARCHITECTURE.md`, bu rapor

## 3. Komutlar ve sonuçlar

```
ruff check     -> All checks passed!
pytest -q      -> 434 passed (Faz 4 sonu: 411)
```

## 4. Açık riskler ve kullanıcıdan gerekenler

1. **Önerilen küçük özellikler onay bekliyor:** günün resmi, kategori tamamlama rozetleri ve sakin mod
   (ses ve animasyon kapalı, yumuşak renkler). Hiçbiri yapılmadı.
2. **Yüksek kontrast kısmi.** Genel tema tamamen değişiyor. Bazı kartların kendi renkleri (mağaza kartı,
   kategori çubuğu) hâlâ kendi koyu temalarını kullanıyor. Okunur durumdalar ama tam siyah-beyaz değiller.
3. Ekran okuyucuyla (Orca veya NVDA) gerçek bir deneme yapılmadı. Testler yalnız adların varlığını denetliyor.
4. Yeni başlık çevirileri ana dili konuşan biri tarafından gözden geçirilmedi.
5. Mağazanın "Yeni" rozeti yalnız imzalı uzak katalogla gelen paketlerde anlam kazanır. İmza anahtarı hâlâ
   boş (`services/catalog_keys.py`).

## 5. Sonraki faz için başlangıç noktası

Faz 6 (çoklu işletim sistemi sertleştirmesi). Arayüz boyutu `QT_SCALE_FACTOR` ile geldiği için Windows ve
macOS'ta yüksek DPI ile birlikte denenmeli. Klavye kısayolları ("[ ]", Boşluk) farklı klavye
düzenlerinde, özellikle Türkçe Q ve F'de kontrol edilmeli.
