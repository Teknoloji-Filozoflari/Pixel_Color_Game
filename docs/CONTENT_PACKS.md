# İçerik paketleri (downloadable category packs)

Piksel Atölyesi çekirdek koleksiyonu uygulamayla birlikte gelir. Ek kategoriler
GitHub Releases üzerinden isteğe bağlı ZIP paketleri olarak indirilir.

## Çekirdek (bundled, çevrimdışı)

- Doğa
- Hayvanlar
- Fantastik
- Manzaralar
- Şehirler

İnternet olmadan bu beş kategori tam oynanır.

## İsteğe bağlı (downloadable)

- TÜRKİYE
- TÜRK MOTİFLERİ
- Harikalar
- Araçlar
- Teknoloji
- Uzay
- Spor
- Tarih ve Uygarlıklar
- Masallar ve Efsaneler
- Mitoloji
- Keşifler
- Bilim Dünyası
- Dünya Mutfağı

Uygulama içi **Mağaza** ekranından bir dokunuşla indirilir; tarayıcı açılmaz.

Kaynak koddan çalıştırırken `python packaging/build_content_packs.py --pack cat-uzay --pack cat-mitoloji --pack cat-tarih` komutu üç genişletilmiş paketi hazırlar. Mağaza, `dist/content-packs/` içindeki ZIP dosyasının SHA-256 özeti katalogla eşleşirse paketi yerelden kurar. Diğer durumlarda indirme adresini kullanır.

## Mağazada paket yaşam döngüsü

- **İndir:** önce boş disk alanı (paket boyutu × 3 + 64 MB) kontrol edilir. İndirme 30 sn okuma
  zaman aşımıyla yapılır; bağlantı koparsa üstel beklemeyle 4 kez denenir ve HTTP `Range` ile
  kaldığı yerden devam eder. Eksik gelen dosya "bağlantı kesildi" olarak bildirilir.
  **İptal** düğmesi indirmeyi durdurur; pencere kapanırken süren indirme de iptal edilir.
- **Kurulum:** SHA-256 doğrulanır, ZIP üye adları ve boyutları sınırlanır, her seviyenin başlığı
  okunup kimliği kontrol edilir. Dosyalar ancak bunlardan sonra `paintings/` altına yerleşir;
  yarıda kalan kurulum yeni koyduğu dosyaları geri alır. Paket ancak `pack.meta.json` yazıldığında
  ve **bütün** seviye dosyaları diskte olduğunda "Yüklü" sayılır.
- **Güncelle:** manifestteki `version`, kurulu `pack.meta.json` sürümünden büyükse kart
  "Güncelleme var" gösterir. Değişen seviyeler, boyama ilerlemesi maske dönüşümüyle korunarak
  (`bundle_update.install_updated_sample`, önceki dosyanın yedeğiyle) güncellenir.
- **Kaldır:** "Kaldır, ilerlemeyi sakla" boyama ilerlemesini `archived_progress` tablosuna taşır;
  paket yeniden kurulunca geri gelir. "Kaldır ve ilerlemeyi sil" ilerlemeyi de siler.
  Çekirdek beş kategori kaldırılamaz.
- **Çökme sonrası temizlik:** açılışta `dl-*` / `pack-*` hazırlık klasörleri, `*.partial` dosyaları
  ve yarım kurulumdan kalan, hiçbir paket veya kayıtla eşleşmeyen seviye dosyaları silinir.

## Uzak imzalı katalog

Yeni kategori veya paket güncellemesi için uygulama sürümü gerekmez. Mağaza açıldığında
(yalnızca o zaman) uygulama `manifest.json` içindeki `index_url` adresinden
`catalog-index.json` ve `catalog-index.json.sig` dosyalarını indirir.

- İmza: Ed25519, dosyanın ham baytları üzerinde; `.sig` base64. Açık anahtarlar
  `src/pixel_coloring/services/catalog_keys.py` içinde. **Liste boşsa uzak katalog kapalıdır**
  ve uygulama yalnızca gömülü manifesti kullanır.
- Şema kapısı: `schema` uygulamanın desteklediğinden büyükse katalog yok sayılır.
- Geri dönüş koruması: `serial` daha önce kabul edilenden küçükse reddedilir.
- Çekirdek paketler ve çekirdek kategoriler uzaktan değiştirilemez; adresler `https://` olmalıdır.
- Son geçerli katalog `<veri dizini>/catalog/` altında saklanır; açılışta yeniden doğrulanır.
  Herhangi bir hata olursa gömülü manifest geçerli kalır, çekirdek oyun etkilenmez.
- Katalog; paketleri, uzak resimlerin katalog girdilerini, başlık çevirilerini, kategori
  sırasını ve kategori adı / mağaza açıklaması çevirilerini taşır.

### Yayımlama ve güven

[Mağaza deposu](https://github.com/Teknoloji-Filozoflari/Pixel_Color_Game_Store) paketleri üretir ve oyun istemcisiyle indirip doğrular. Anahtar yalnızca mağaza deposunun Actions Secrets bölümünde tutulur. İmzalama etkinleşince uygulamanın güveneceği açık anahtarı bağımsız olarak doğrulayıp `catalog_keys.py` dosyasına sabitleyin. Uygulama indirilen bir anahtara otomatik olarak güvenmez.

Yeni kategoriler mağazanın `store/` klasörüne eklenir. Yeni bir şema veya imzalama anahtarı gerektiğinde oyun sürümü de güncellenir. Gömülü liste, çevrimdışı kullanım ve geri dönüş için son doğrulanmış paketleri içerir.

## Manifest

`src/pixel_coloring/resources/packs/manifest.json`

- `base_url` — GitHub Release asset kökü
  örn. `https://github.com/Teknoloji-Filozoflari/Pixel_Color_Game_Store/releases/download/content-v1/`
- `release_tag` — asset’lerin yayınlandığı tag (`content-v1`)
- `index_url` — imzalı katalog adresi; `serial` — gömülü manifestin seri numarası
- Her pack: `id`, `category`, `bundled`, `version`, `bytes`, `sha256`, `file`, `painting_ids`

## Pack ZIP üretimi

Kaynak ağaçta tüm `.pcolor` dosyaları durur (içerik testleri ve pack üretimi için).
Dağıtım paketlerinden (AppImage/Snap/Windows/macOS) yalnızca çekirdek kategorilerin
`.pcolor` dosyaları bırakılır.

```bash
python3 packaging/build_content_packs.py --out-dir dist/content-packs
python3 packaging/build_content_packs.py --pack cat-uzay   # yalnız bir paket
```

ZIP'ler deterministiktir (sabit zaman damgası, sıralı üyeler): içeriği değişmeyen paketin
SHA-256'sı değişmez. Komut manifestteki `bytes` / `sha256` alanlarını günceller.

## Yayınlama

İndirilebilir içerik için mağaza deposundaki **Publish store** iş akışını kullanın. Eski ZIP dosyalarını değiştirmeyin. Paket değişince sürüm numarasını ve dosya adını birlikte güncelleyin.

## Snap

Snap paketinde `network` plug’u vardır; mağaza ve katalog indirmeleri için gerekir.
Network yokken çekirdek beş kategori çalışmaya devam eder.
