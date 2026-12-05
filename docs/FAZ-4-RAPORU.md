# Faz 4 raporu: kalan kategoriler (görsel dışı kısım, Aralık 2026)

Önceki faz: [FAZ-3-RAPORU.md](FAZ-3-RAPORU.md). Karar (kullanıcı, 5 Aralık 2026): görseller en sonda
birlikte üretilecek. Bu faz görsel dışındaki her şeyi kapsar. Antik Dünya için karar: Tarih ve
Uygarlıklar'ın boşluklarını doldursun.

## 1. Yapılanlar

| Görev | Sonuç |
|---|---|
| B-07 (4B önkoşulu) | Masallar ve Efsaneler, Mitoloji ve Keşifler'in 273 başlığı en/az/es/ru'ya çevrildi. `KNOWN_UNTRANSLATED` listeleri boşaltıldı. `validate_category.py --all` artık `--allow-missing-translations` olmadan 16/16 geçiyor. |
| 4A Oyuncaklar ve Oyunlar | 91 öğe; geleneksel Türk oyunları, masa oyunları, oyuncaklar. Marka ve karakter yok. [OYUNCAKLAR.md](kategoriler/OYUNCAKLAR.md) |
| 4A Bilim Dünyası | 91 öğe; doğa olayları, yaşam döngüleri, basit deneyler, yer bilimi. Teknoloji ve Uzay ile sınır yazıldı. [BILIM-DUNYASI.md](kategoriler/BILIM-DUNYASI.md) |
| 4A Meslekler | 91 öğe; çocuk dostu, kapsayıcı, klişenin tersine yazılmış roller. [MESLEKLER.md](kategoriler/MESLEKLER.md) |
| 4A Antik Dünya | 91 öğe; günlük yaşam ve zanaat, Göbeklitepe, Çatalhöyük, Frig, Lidya, Urartu, Çin, İndus, Maya, Olmek, And. Mısır, Yunan ve Roma tekrar edilmedi. [ANTIK-DUNYA.md](kategoriler/ANTIK-DUNYA.md) |
| 4A ortak | Her kategori için `content.json`, 91 istem, `pack-entry.json`, README; kategori adı ve mağaza açıklaması 4 dilde; `REMOTE_CATEGORIES` ve `CATEGORY_ORDER` kaydı. Boş paket mağazaya çıkmasın diye manifeste eklenmedi. |
| 4B | Mevcut 6 paketin kapsamı, boşluklar, 3 genişletme paketi önerisi, telif bulguları ve tekrarlanan başlıklar: [MEVCUT-PAKETLER.md](kategoriler/MEVCUT-PAKETLER.md) |
| 4C | Önerilen 10 kategori için hedef, kademe, alt tema, sınır, risk, bilgi kartı ve boyut tablosu: [ONERILEN-KATEGORILER.md](kategoriler/ONERILEN-KATEGORILER.md) |

İstemlerin tek dosya halleri proje dosyalarında: `faz4/oyuncaklar-istemleri.md`,
`bilim-dunyasi-istemleri.md`, `meslekler-istemleri.md`, `antik-dunya-istemleri.md`.

**Bitti tanımının durumu:** Planlar, istemler, 5 dilde başlıklar, mağaza bağlantısı ve belgeler hazır.
"Paket üretildi, mağazadan indirilip oynandı" adımı görseller gelince yapılacak; akış Su Altı testinde
(`tests/test_sualti.py`) provalı ve bu dört kategori için aynıdır.

## 2. Değişen / eklenen dosyalar

- Yeni:
  - `packaging/sources/{oyuncak,bilim,meslek,antik}/` (README, `content.json`, `pack-entry.json`, `prompts/*.txt`)
  - `docs/kategoriler/{OYUNCAKLAR,BILIM-DUNYASI,MESLEKLER,ANTIK-DUNYA,MEVCUT-PAKETLER,ONERILEN-KATEGORILER}.md`
  - `tests/test_category_plans.py` (18 test)
  - bu rapor
- Değişen:
  - `services/packs.py`, `resources/translations.json`, `resources/painting_titles.json`
  - `packaging/sources/{masallar,mitoloji,kasifler}/titles.json`
  - `tools/validate_category.py` (bayrak açıklaması)
  - `tests/test_translations.py`, `tests/test_category_tools.py`

## 3. Komutlar ve sonuçlar

```
ruff check                                   -> All checks passed!
pytest -q                                    -> 355 passed (Faz 3: 337; +18)
pipeline.py check packaging/sources/<4 kategori> --without-images -> her biri 91 öğe, meta veri tamam
pipeline.py prompts … --without-images       -> her biri 91 istem
validate_category.py --all                   -> 16/16 ok (çeviri bayrağı olmadan)
```

Plan sırasında yakalanan ve düzeltilen sorunlar: bir başlıkta marka adı ("Lego"), dört başlığın başka
kategorilerle çakışması, konu cümlelerinde yasak sözcük denetimine takılan "no logo" ifadeleri (kural
kategori bloğuna taşındı).

## 4. Açık riskler ve kullanıcıdan gerekenler

1. **Telif bulguları (karar senin):** Pamuk Prenses, Lambadan Cin, Cin ve Loki yüksek risk; Kupa Gecesi
   ve Çizmeli Kedi orta-yüksek. Öneri: görselleri en sondaki görsel fazında yeniden üret (kimlik aynı,
   `revision` artar, ilerleme korunur). "Ironman Triatlon", "Olimpiyat Stadyumu" ve "Olimpiyat Açılışı"
   başlıkları hemen değiştirilebilir. Ayrıntı: [MEVCUT-PAKETLER.md](kategoriler/MEVCUT-PAKETLER.md).
2. **Genişletme paketleri:** Dünya Masalları, Orta Çağ Dünyası ve Gerçek Gökyüzü önerildi; hiçbiri
   başlatılmadı.
3. **4C:** Hangi önerilen kategorilerin plana alınacağı senin kararın. Önerim Dinozorlar, Türk Mutfağı
   ve Mandala.
4. **Antik Dünya bilgi kartları:** Görseller kesinleşince kaynaklı yazılacak.
5. Yeni başlıkların az/es/ru/en çevirileri yerli konuşur tarafından gözden geçirilmedi (Faz 5).
6. Katalogda 32 tekrarlanan başlık var (28'i iki kategoride, 4'ü aynı kategoride). Faz 5'te
   ayırt edici hale getirilmeli.
7. **364 görsel** (4 × 91) ve Su Altı'nın 91 görseli en sondaki görsel fazını bekliyor.

## 5. Sonraki faz için başlangıç noktası

Faz 5 (mağaza deneyimi, çeviri ve erişilebilirlik). 21 kategoriye çıkan mağaza için `STORE_COLUMNS = 2`
ölçeklenmeli. Çeviri tarafında B-07 kapandı. Kalan işler: tekrarlanan başlıklar ve `i18n.tr` eksik anahtar
günlüğü.
