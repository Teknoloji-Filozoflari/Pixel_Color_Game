# Bayraklar ve Haritalar — kaynaklar

Bu klasör `Bayraklar ve Haritalar` kategorisinin ham görsellerini ve `content.json` dosyasını tutar.
Kurallar ve ayrıntılar: docs/STIL-REHBERI.md ve docs/TELIF-KONTROL-LISTESI.md.

1. `content.json` içine her görsel için bir öğe ekle: `id` (sample-harita-NNN), `file`, `tier` (1–7),
   beş dilde `titles` (tr/en/az/es/ru), `subject` (İngilizce konu), `note.tool`.
2. `python tools/content/pipeline.py prompts packaging/sources/harita` → istemler `work/content/harita/prompts/`.
3. Görselleri üret, PNG'leri bu klasöre koy, telif kontrol listesini doldur.
4. `python tools/content/pipeline.py build packaging/sources/harita --install` → seviyeler, katalog, başlıklar
   ve kalite raporu (`work/content/harita/report.md`).
5. `pack-entry.json` girdisini seviye kimlikleriyle `manifest.json`'a ekle;
   `python tools/validate_category.py "Bayraklar ve Haritalar"` hatasız geçmeli.
6. `python packaging/build_content_packs.py --pack cat-harita` → ZIP ve manifest bytes/sha256.
7. ZIP'i içerik sürümüne yükle; `publish-catalog` iş akışıyla yeni seri numarasıyla katalogu imzala.
