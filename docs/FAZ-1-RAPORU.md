# Faz 1 raporu — veri güvenliği, mağaza altyapısı ve belge düzeltmeleri (Aralık 2026)

Önceki faz: [AUDIT-2026-12.md](AUDIT-2026-12.md).

## 1. Yapılanlar ve çözülen bulgular

| ID | Çözüm |
|---|---|
| **B-17** (kritik) | `painting_titles.json` içindeki 273 bozuk girdi kaldırıldı; `painting_title`, `painting_meaning` ve `tr` bozuk veriye dayanıklı. İçe aktarma betikleri `packaging/content_titles.py` ile yalnızca dil sözlüklerini yazıyor. Keşifler mağaza açıklaması çevrildi. |
| B-02 | Her açılışta `PRAGMA integrity_check`; sağlam dosya SQLite backup API ile `backups/` altına alınıyor (son 5 kopya). Bozuk dosyada iletişim kutusu: **Yedekten geri yükle** / **Yeni başla (eskisi saklanır)** / **Çık**. Bozuk dosya hiçbir zaman silinmiyor, `progress.corrupt-<zaman>.sqlite3` adıyla saklanıyor. `user_version` migrasyon çerçevesi (`SCHEMA_VERSION`, `MIGRATIONS`): adımlar sürüm yükseltmesiyle aynı işlemde, öncesinde otomatik yedek. Tek bir hatalı seviye artık açılışı durdurmuyor; atlanıp günlüğe yazılıyor. |
| B-19 | Kayıt klasörü başına tek örnek kilidi (`QLockFile`); ikinci açılış "zaten açık" der. Çöken sürecin kilidi otomatik düşer. |
| B-01 | Manifest `version` > kurulu sürüm ise kart **Güncelleme var**. Değişen seviyeler, boyama ilerlemesi maske dönüşümüyle korunarak güncelleniyor (revizyon numarasından bağımsız). |
| B-03 | **Kaldır**: "ilerlemeyi sakla" seçeneği ilerlemeyi `archived_progress` tablosuna taşır, yeniden kurulumda geri gelir; "ilerlemeyi sil" de var. Çekirdek kaldırılamaz. |
| B-04 | Disk alanı ön kontrolü; 30 sn zaman aşımı; 4 deneme, üstel bekleme; HTTP Range ile devam; **İptal** düğmesi; kurulumdan önce tüm seviyelerin başlığı ve kimliği doğrulanıyor, hata olursa yeni yerleşen dosyalar geri alınıyor; paket ancak **tüm** dosyalar diskteyse "Yüklü"; açılışta `dl-*`/`pack-*`/`*.partial` ve sahipsiz seviye dosyaları temizleniyor; yarım kurulum artık koleksiyona sızmıyor. |
| B-18 | Pencere kapanırken süren indirme iptal ediliyor; süreç arka planda kalmıyor. |
| B-20 | Eksik gelen dosya "bağlantı kesildi" olarak bildiriliyor ve yeniden deneniyor (SHA hatası değil). |
| B-13 | ZIP üye boyutu ve toplam açılmış boyut sınırı, `metadata.json`/`palette.json` okuma sınırları, yinelenen üye ve `\` yolları reddi. |
| B-14 | `User-Agent` `pixel_coloring.__version__`'dan; test pyproject sürümüyle eşleşmeyi doğruluyor. |
| B-11 | `RotatingFileHandler` 1 MB × 3. |
| B-21 | Depo geneli `ruff check` yeşil; CI artık tüm depoyu lint ediyor. |
| B-23 (kısmi) | Paket hata mesajları ve tüm yeni arayüz metinleri 4 dile çevrildi; "bilinen mesaj: ayrıntı" biçimli hatalarda bilinen kısım çevriliyor. |
| B-08 | "900 resim" ifadeleri düzeltildi (LINUX_PACKAGES, WINDOWS, MACOS, GITHUB_SETUP, PARDUS_SUBMISSION, Windows BASLAT.txt, RPM açıklaması, Nix açıklaması); snap ağ cümlesi düzeltildi; Pardus bağlantısı `releases/latest`. |
| B-10 | 74 yeni test (aşağıda). |

**Katalog mimarisi (karar: b — uzak + imzalı):**
`services/catalog_index.py` + saf Python Ed25519 (`services/ed25519.py`, RFC 8032 test vektörleriyle doğrulandı; yeni bağımlılık yok).
Şema kapısı, `serial` ile eskiye dönüş koruması, yerel önbellek, gömülü manifeste geri dönüş; çekirdek paketler uzaktan değiştirilemez; yalnızca `https://`.
Katalog yalnızca mağaza açıldığında indirilir. Araçlar: `tools/catalog/keygen.py`, `tools/catalog/build_index.py`; iş akışı `publish-catalog.yml`.
**`PUBLIC_KEYS` şu an boş, yani uzak katalog kapalı** — anahtar kurulumu kullanıcıda (bkz. §4).

**Kategori araçları:** `tools/validate_category.py` (beş dilde başlık dahil), `tools/new_category.py` (iskelet; manifeste dokunmaz), `build_content_packs.py --pack` ve deterministik ZIP.

## 2. Değişen / eklenen dosyalar

- Yeni: `persistence/safety.py`, `ui/recovery.py`, `services/catalog_index.py`, `services/catalog_keys.py`, `services/ed25519.py`, `packaging/content_titles.py`, `tools/catalog/{_common,keygen,build_index}.py`, `tools/validate_category.py`, `tools/new_category.py`, `.github/workflows/publish-catalog.yml`, `tests/test_{translations,pack_lifecycle,save_safety,catalog_index,category_tools}.py`, bu rapor.
- Değişen: `app.py`, `persistence/database.py`, `services/{pack_manager,packs,samples}.py`, `ui/{pack_store,i18n,main_window,collection_browser}.py`, `resources/{painting_titles,translations}.json`, `resources/packs/manifest.json` (`index_url`, `serial`), `packaging/build_content_packs.py`, `packaging/import_*.py`, `.github/workflows/python-package.yml`, belgeler (§1, B-08), `CONTRIBUTING.md`, `docs/CONTENT_PACKS.md`.
- Kayıt şeması: `user_version` hâlâ 1. Yalnızca ek tablolar (`archived_progress`, `bundle_cache`) eklendi; eski sürümler bunları yok sayar, geri dönüş mümkün.

## 3. Komutlar ve sonuçlar

```
ruff check                         -> All checks passed!
pytest -q                          -> 297 passed in 44.9s   (Faz 0: 212; +74 yeni, +11 parametre)
pixel-coloring --smoke-test (x2)   -> exit 0, 0.66 s / 0.46 s; ikinci açılışta backups/ oluştu
build_release.py                   -> Validated 1446 levels without saved progress.
validate_category.py --all         -> 16/16 ok (3 kategoride bilinen başlık eksikliği uyarı)
build_content_packs.py --pack X ×2 -> aynı SHA-256 (deterministik)
```
Gerçek uygulama ile elle doğrulama (offscreen): bozuk veritabanı → kurtarma iletişim kutusu → yedekten geri yükleme → ayarlar geri geldi; İngilizce arayüz + Keşifler kurulu → koleksiyon açıldı (B-17 düzeldi); mağaza kartı "Update available / Update / Go paint / Remove".

## 4. Açık riskler ve kullanıcıdan gerekenler

1. **İmza anahtarı:** `python tools/catalog/keygen.py --out <güvenli yer>` çalıştır, açık anahtarı `catalog_keys.py`'ye ekletip sürüm yayımla, gizli anahtarı `CATALOG_SIGNING_KEY` secret'ı olarak kaydet. O zamana kadar uzak katalog kapalı, her şey bugünkü gibi çalışır.
2. **Lisans metinleri:** `ASSETS_LICENSE.md` ve `TELIF-VE-YAYIN-NOTU.md` "900 koleksiyon görseli yapay zekâ ile üretildi" diyor. Toplam 1446 ve bazı kategoriler (Uzay, Masallar) `generate_sources.py` ile programatik çizilmiş görünüyor. Köken beyanını uydurmamak için bu metinlere dokunmadım; Faz 2 görev 5'te senin bilginle düzeltilmeli.
3. **GitHub depo açıklaması** (elle değiştirmen gerekir), öneri: "Piksel Atölyesi — Türkçe, çevrim dışı numaralı piksel boyama oyunu. 455 resim gömülü, 1446 resim mağazada. Windows, macOS, Linux."
4. Kurtarma iletişim kutusu dil ayarı okunamadığı için yalnız Türkçe.
5. Mağaza önizlemeleri yalnız gömülü paketler için var; uzak katalogla gelen yeni bir kategori önizlemesiz görünür (Faz 3'te ele alınmalı).
6. Wayland (B-05) ve sandbox dışa aktarma (B-06) Faz 6'da.

## 5. Sonraki faz için başlangıç noktası

Faz 2 (görsel üretim hattı): `packaging/import_*.py` betiklerini `tools/content/` altında tek hatta genelleştir; `validate_category.py` ve `build_content_packs.py --pack` hattın son adımları olsun; lisans/köken metinlerini (§4.2) netleştir.
