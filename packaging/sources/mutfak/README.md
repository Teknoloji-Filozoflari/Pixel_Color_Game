# Dünya Mutfağı — kaynaklar

Bu klasör `Dünya Mutfağı` kategorisinin ham görsellerini ve `content.json` dosyasını tutar.
Kurallar ve ayrıntılar: docs/STIL-REHBERI.md ve docs/TELIF-KONTROL-LISTESI.md.

1. `content.json` içine her görsel için bir öğe ekle: `id` (sample-mutfak-NNN), `file`, `tier` (1–7),
   beş dilde `titles` (tr/en/az/es/ru), `subject` (İngilizce konu), `note.tool`.
2. `python tools/content/pipeline.py prompts packaging/sources/mutfak` → istemler `work/content/mutfak/prompts/`.
3. Görselleri üret, PNG'leri bu klasöre koy, telif kontrol listesini doldur.
4. `python tools/content/pipeline.py build packaging/sources/mutfak --install` → seviyeler, katalog, başlıklar
   ve kalite raporu (`work/content/mutfak/report.md`).
5. `pack-entry.json` girdisini seviye kimlikleriyle `manifest.json`'a ekle;
   `python tools/validate_category.py "Dünya Mutfağı"` hatasız geçmeli.
6. `python packaging/build_content_packs.py --pack cat-mutfak` → ZIP ve manifest bytes/sha256.
7. ZIP'i içerik sürümüne yükle; `publish-catalog` iş akışıyla yeni seri numarasıyla katalogu imzala.
