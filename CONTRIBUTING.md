# Katkı rehberi

Katkılar hata düzeltmesi, performans iyileştirmesi, erişilebilirlik, çeviri ve belge güncellemesi olarak yapılabilir.

## Geliştirme ortamı

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

Linux'ta Qt'nin offscreen testleri için `libegl1` sistem paketi gerekir
(`sudo apt install libegl1`). Test edilen sürümler `requirements-tested.txt` içindedir.

Tam test paketi, mağazanın 13 ZIP dosyasını geçici olarak indirir ve SHA-256 ile doğrular. Test sonunda yalnızca testin eklediği dosyalar kaldırılır. Çevrimdışı çalıştırmak için ZIP arşivlerinin bulunduğu klasörü `PIXEL_STORE_FIXTURES` ile belirtin. Normal oyunda bu adıma gerek yoktur.

Değişiklik göndermeden önce:

```bash
PIXEL_STORE_DOWNLOAD=1 python -m pytest -q
python -m ruff check
QT_QPA_PLATFORM=offscreen python run.py --smoke-test --data-dir /tmp/piksel-atolyesi-smoke
```

Yeni koleksiyon dosyalarında `catalog.json` kaydı ile `.pcolor` metadata bilgileri aynı olmalıdır. Mevcut resim kimlikleri kullanıcı ilerlemesiyle eşleştiği için değiştirilmemelidir. Yeni görseller [stil rehberine](docs/STIL-REHBERI.md) uyar, `tools/content/pipeline.py` hattından geçer ve [telif kontrol listesi](docs/TELIF-KONTROL-LISTESI.md) doldurulur. Yeni kategori için `tools/new_category.py` ile başla ve yayımlamadan önce `python tools/validate_category.py "<Kategori>"` hatasız geçsin; ayrıntılar [içerik paketleri](docs/CONTENT_PACKS.md) belgesinde.

Kayıt veritabanı şeması değişecekse `persistence/database.py` içinde `SCHEMA_VERSION` değerini artır ve `MIGRATIONS[eski_sürüm]` adımını ekle; adım, sürüm yükseltmesiyle aynı işlemde çalışır ve öncesinde otomatik yedek alınır. Yalnızca yeni tablo eklemek (eski sürümlerin yok sayacağı) sürüm artırmayı gerektirmez. Migrasyon için test yaz.

Katkı göndererek değişikliklerinin projenin GNU GPL 3.0 veya sonraki sürümleri lisansı altında yayımlanmasını kabul etmiş olursun. Üçüncü taraf içerikleri yalnızca dağıtım hakkı açıkça doğrulanmışsa ekle.
