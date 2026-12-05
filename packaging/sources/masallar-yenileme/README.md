# Masallar ve Efsaneler: telif riskli dört resmin yenilenmesi

Kullanıcı kararı (5 Aralık 2026): stüdyo karakterlerine benzeyen dört masal resmi yeniden çizilmez,
yerlerine yeni konular gelir. Kimlik, kademe, ızgara boyutu ve renk sayısı aynı kalır; oyuncunun yeri
korunur ve yeni resim `revision` artışıyla gelir.

| Kimlik | Eski | Yeni |
|---|---|---|
| sample-masallar-020 | Cin | Altın Balık |
| sample-masallar-046 | Çizmeli Kedi | Tavşan ile Kaplumbağa |
| sample-masallar-047 | Pamuk Prenses | Şahmeran |
| sample-masallar-049 | Lambadan Cin | Ağustos Böceği ile Karınca |

Türkçe başlık seviye dosyasının içinden okunur, bu yüzden yeni başlık ancak yeni resimle birlikte
görünür. Görseller gelince:

1. `prompts/<id>.txt` istemleriyle görselleri üret; PNG'leri `content.json`'daki `file` adlarıyla bu klasöre koy.
2. `python tools/content/pipeline.py build packaging/sources/masallar-yenileme --install --replace`.
   Kısmi güncelleme olduğu için kategorinin sırası ve mağaza önizlemeleri korunur.
3. `python packaging/build_content_packs.py --pack cat-masallar` ve paket sürümünü artır.

Prova: `tests/test_masal_replacements.py`.
