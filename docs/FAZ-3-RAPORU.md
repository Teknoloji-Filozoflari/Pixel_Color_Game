# Faz 3 raporu: pilot kategori Su Altı (görsel dışı kısım, Aralık 2026)

Önceki faz: [FAZ-2-RAPORU.md](FAZ-2-RAPORU.md). Karar (kullanıcı, 5 Aralık 2026): görsel üretimi en
sona bırakıldı ve kullanıcıyla birlikte yapılacak. Bu faz görsel dışındaki her şeyi kapsar.

## 1. Yapılanlar

| Görev | Sonuç |
|---|---|
| 1. İçerik planı | 91 öğe, 7 kademe × 13, `packaging/sources/sualti/content.json`. Plan istenen tüm alt temaları kapsıyor (mercan, balık, kaplumbağa, denizatı, ahtapot, deniz yıldızı, denizanası, balina/yunus, derin deniz, batık ve fener, dalgıç ve denizaltı, yosun ormanı, Akdeniz/Ege/Karadeniz). Tablo: [kategoriler/SU-ALTI.md](kategoriler/SU-ALTI.md). |
| 2. Sınır kuralı | "Hayvanlar = kara/hava ağırlıklı; Su Altı = su ortamı sahneleri" belgelendi. Başka kategorilerdeki başlıklarla çakışma testle engellendi. |
| 3. İstemler | 91 istem `packaging/sources/sualti/prompts/` altında; tek dosya halinde de var. Elenen görsel için kalite raporu artık "Öneri" satırı yazıyor (istemde ne değişmeli). |
| 4. Kategori bağlantısı | `REMOTE_CATEGORIES` ve `CATEGORY_ORDER` içinde "Su Altı". `translations.json`'a kategori adı ve mağaza açıklaması 4 dilde eklendi; 91 başlık 5 dilde hazır. Hat artık 4 mağaza önizlemesi üretip kuruyor. `pack-entry.json` hazır. Manifest girdisi, ZIP ve önizlemeler gerçek görseller gelince üretilecek: boş bir paketin mağazaya çıkmaması için şimdilik eklenmedi. |
| 5. Uçtan uca test | `tests/test_sualti.py`: sentetik görsellerle hat → paket ZIP → imzalı uzak katalog → mağazada görünür → indir → koleksiyonda → boya ve kaydet → güncelleme (aynı kimlik, yeni görsel, `revision` 2, ilerleme korunur) → kaldır (ilerleme arşivde) → yeniden kur (ilerleme geri gelir). |

Hat eklemeleri:

- Plan aşaması için `--without-images` (`check` / `prompts`).
- Tekrarlanan uyarılar özetleniyor.
- `content.json` → `pack_id`.
- Mağaza önizlemeleri `--install` ile `packs/previews/<pack_id>/` altına kopyalanıyor. Bu, Faz 1'deki "yeni kategori önizlemesiz" riskinin yarısını çözüyor; uzak katalogla gelen önizleme hâlâ Faz 5 konusu.

**Bitti tanımının durumu:** Mağazada görünme, indirme, oynama, güncelleme ve kaldırma akışı testte
kanıtlandı ve belgelendi. Gerçek Su Altı paketi **henüz yayımlanmadı**, çünkü 91 görsel bekleniyor.

## 2. Değişen / eklenen dosyalar

- Yeni:
  - `packaging/sources/sualti/` (README, `content.json`, `pack-entry.json`, `prompts/*.txt`)
  - `docs/kategoriler/SU-ALTI.md`
  - `tests/test_sualti.py` (6 test)
  - bu rapor
- Değişen:
  - `services/packs.py`, `resources/translations.json`
  - `tools/content/{pipeline,content_meta,content_report}.py`
  - `docs/STIL-REHBERI.md`
  - `tests/test_content_pipeline.py`

## 3. Komutlar ve sonuçlar

```
ruff check                                   -> All checks passed!
pytest -q                                    -> 337 passed in 51.1s (Faz 2: 331; +6)
pipeline.py check packaging/sources/sualti --without-images -> 91 öğe, meta veri tamam (5 dilde başlık)
pipeline.py prompts … --without-images       -> 91 istem
validate_category.py --all --allow-missing-translations -> 16/16 ok
```

## 4. Açık riskler ve kullanıcıdan gerekenler

1. **91 görsel** senin üretimin. İstemler: `su-alti-istemleri.md`. Akış: [SU-ALTI.md](kategoriler/SU-ALTI.md) §"Görseller gelince".
2. Başlıkların az/es/ru/en çevirileri yerli konuşur tarafından gözden geçirilmedi (Faz 5).
3. Yeni kategoriyi uygulama güncellemesi olmadan yayımlamak için imza anahtarı gerekiyor (Faz 1'den açık).
4. Hayvanlar'da su altı sahneleri var. Taşınmaları kimlik kuralını bozar, o yüzden yerinde kaldılar.

## 5. Sonraki faz için başlangıç noktası

Faz 4 (kalan kategoriler), görsel dışı kısım:

1. Önce mevcut 6 paket kategorisinin kapsamını raporla.
2. B-07'nin önkoşulu olan Keşifler, Masallar ve Mitoloji başlık çevirilerini kapat.
3. Yeni kategorilerin planlarını ve istemlerini Su Altı'yla aynı biçimde hazırla.

Görseller en sonda birlikte üretilecek.
