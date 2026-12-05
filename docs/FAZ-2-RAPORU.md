# Faz 2 raporu: görsel üretim hattı ve stil rehberi (Aralık 2026)

Önceki faz: [FAZ-1-RAPORU.md](FAZ-1-RAPORU.md).

## 1. Yapılanlar

| Görev | Sonuç |
|---|---|
| 1. Stil rehberi | [STIL-REHBERI.md](STIL-REHBERI.md). Mevcut koleksiyonun ortak dili, 1192 seviyenin ölçümüyle birlikte. KOLEKSIYON.md kuralları (13'er dağılım, merdiven, tek piksel azaltma, kenar yansıtma) hat adımlarına bağlandı. |
| 2. İstem şablonu | `tools/content/templates/base-prompt.txt` + `content.json` → `prompt_block` + zorluk değişkeni (`COMPOSITION`, 7 basamak). Metin, logo, imza, filigran, gerçek kişi, marka, karakter ve yaşayan sanatçı üslubu yasakları sabit. Korumalı içerik çağrıştıran `subject` reddediliyor. |
| 3. Dönüşüm hattı | `importer/pipeline.py`: yükleme, ızgara, yansıtma, Oklab niceleme (`quantization.py` yeniden kullanıldı), yakın renk birleştirme, tek piksel ve küçük parça temizliği, seyrek renk katlama, yeniden deneme. `importer/quality.py`: 6 ölçüt, basamak eşikleri, eşik altı seviye elenir. Deterministik. |
| 4. Meta veri | `content.json` şeması: `id`, kategori, **5 dilde başlık zorunlu** (B-07), zorluk, etiketler, üretim notu, kaynaklı bilgi kartı (https kaynağı yoksa hata). Eski envanter biçimi de okunuyor. |
| 5. Telif | [TELIF-KONTROL-LISTESI.md](TELIF-KONTROL-LISTESI.md). `TELIF-VE-YAYIN-NOTU.md`, `ASSETS_LICENSE.md` ve `THIRD_PARTY.md` güncellendi: kategori kategori köken tablosu (1306 YZ + 140 programatik = 1446) ve kod için YZ beyanı. Flathub kuralı güncel resmî belgeden okundu. |
| 6. Tek komut | `python tools/content/pipeline.py build <kaynak> [--install]`; ayrıca `check` ve `prompts`. `new_category.py` artık `content.json` iskeleti açıyor. |

**Bitti tanımı:**

- **10 örnek ham görsel** `.pcolor`'a dönüştü (10/10 geçti).
- Gerçek oyun penceresinde açıldılar (offscreen): her birinde bir bölge boyandı, ekran görüntüsü alındı.
- Kalite raporu (`report.md`/`report.json` + kontak sayfası) çıkıyor.
- Beş dilde başlık denetimi çalışıyor: bir dil eksikse hiçbir şey dönüştürülmüyor (test var).
- Örneklerden biri depodaki gerçek ham YZ görseli (`harikalar/018`). Diğer 9'u mevcut seviyelerden **simüle edilmiş** ham görseldir (büyütme + bulanıklık + gürültü), çünkü ortamda görsel üretim aracı yok. Bu durum `make_example.py` başında yazılıdır.

**Bulgu (yeni):** Mevcut koleksiyonda hücrelerin ortanca %14,4'ü tek hücrelik parçalarda. Seviyelerin %72'sinde gözle zor ayrılan iki renk var. 1192 seviyeden yalnızca 27'si yeni eşiklerin üçünü birden geçiyor. Mevcut seviyelere dokunulmadı (kimlik ve ilerleme kuralı).

## 2. Değişen / eklenen dosyalar

- Yeni:
  - `src/pixel_coloring/importer/{cleanup,pipeline,quality}.py`
  - `tools/content/{pipeline,content_meta,content_prompts,content_report,make_example}.py`
  - `tools/content/templates/base-prompt.txt`
  - `docs/STIL-REHBERI.md`, `docs/TELIF-KONTROL-LISTESI.md`, bu rapor
  - `tests/test_content_pipeline.py` (33 test)
- Değişen:
  - `packaging/import_wonders.py`: tek piksel temizliği ortak modülden geliyor; çıktı aynı.
  - `tools/new_category.py`
  - `TELIF-VE-YAYIN-NOTU.md`, `ASSETS_LICENSE.md`, `THIRD_PARTY.md`
  - `CONTRIBUTING.md`, `KOLEKSIYON.md`, `docs/CONTENT_PACKS.md`
- Kayıt şeması, katalog, seviye dosyaları ve manifest değişmedi.

## 3. Komutlar ve sonuçlar

```
ruff check                                        -> All checks passed!
pytest -q                                         -> 331 passed in 48.1s (Faz 1: 298; +33)
python tools/content/make_example.py              -> 10 ham görsel ve content.json
python tools/content/pipeline.py build work/content-example -> 10/10 seviye geçti (18 s)
offscreen oyun penceresi, 10 seviye               -> opened 10 of 10, her birinde bölge boyandı
pixel-coloring --smoke-test                       -> exit 0
```

## 4. Açık riskler ve kullanıcıdan gerekenler

1. **Flathub (Faz 7 engeli olabilir).** Güncel resmî kural şunları söylüyor:
   - YZ ile üretilmiş kod, belge ve diğer materyal kapsamıyla beyan edilmeli.
   - **Flathub manifesti YZ ile yazılamaz.**
   - **YZ ajanları gönderim PR'ını açamaz, commit mesajı ve yanıt yazamaz.**
   - Ayrıca disclosed içerik inceleyicinin takdirine kalır ve reddedilebilir.

   Bu projede kodun büyük kısmı (69 commit'in 53'ü) ve görsellerin 1306'sı YZ ile üretildi. Faz 7'de manifesti ve gönderimi senin elle yapman gerekecek. Bu kural Faz 7 planındaki "ajan manifest yazar" adımıyla çelişiyor. Snap Store için resmî bir YZ kuralı bulunamadı (doğrulanamadı).
2. Spor, Tarih, Mitoloji ve Keşifler için kullanılan YZ aracının adı depoda yok. Lisans notu "aracın adı depoda kayıtlı değil" diyor. Biliyorsan eklenebilir.
3. Eşikler yeni içerik için mevcut koleksiyondan sıkı. Mevcut seviyelerin yeniden dönüştürülmesi Faz 4/5 kararı: kimlik korunur, `revision` artar, ilerleme taşınır.
4. Hat 4:3 yatay hedefliyor. Çekirdek kategorilerdeki dikey 4:5 oran desteklenmiyor; gerekirse eklenebilir.
5. Faz 1'den açık kalanlar: imza anahtarı ve GitHub depo açıklaması.

## 5. Sonraki faz için başlangıç noktası

Faz 3 (pilot: Su Altı):

1. `tools/new_category.py "Su Altı" sualti …` çalıştır.
2. `content.json`'a 91 öğe ekle (7 basamak × 13; beş dilde başlık).
3. `pipeline.py prompts` ile istemleri üret. Görselleri senin üretmen gerekiyor.
4. `pipeline.py build --install`, sonra `validate_category.py` ve `build_content_packs.py --pack cat-sualti`; ardından mağazadan indirip oyna.
