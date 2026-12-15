# Görseller ve mağaza yayını

Kontrol tarihi: 18 Ekim 2026; köken tablosu ve yapay zekâ beyanı 5 Aralık 2026.

Koleksiyonda 16 kategoride 1719 görsel var. İlk 1446 görselin hiçbiri stok fotoğraf sitelerinden indirilmedi. Kullanıcının örnek oyun ekran görüntüleri koleksiyon içeriği olarak dağıtılmamıştır. Köken şöyledir:

| Kategoriler | Görsel | Üretim yolu | Dayanak |
|---|---:|---|---|
| Doğa, Hayvanlar, Fantastik, Manzaralar, Şehirler, TÜRKİYE, Türk Motifleri, Harikalar, Teknoloji, Araçlar | 900 | OpenAI görsel üretimi (Harikalar 018 eksik olduğu için yeniden üretildi; istemi `packaging/sources/harikalar/` içinde) | 18 Ekim 2026 notu |
| Spor, Tarih ve Uygarlıklar, Mitoloji, Keşifler | 364 | Yapay zekâ görsel üretimi; aracın adı depoda kayıtlı değil | Proje sahibinin beyanı, 5 Aralık 2026 |
| Uzay, Masallar ve Efsaneler | 182 | Her birinde 21 yapay zekâ önizlemesi + 70 programatik (Python/Pillow) çizim | `packaging/sources/{uzay,masallar}/generate_sources.py` |
| Uzay, Mitoloji, Tarih ve Uygarlıklar (92–182) | 273 | Üretim yöntemi belirtilmedi | Kullanıcının sağladığı PNG dosyaları ve katalogdaki SHA-256 özetleri |
| **Toplam** | **1719** | 1306 yapay zekâ, 140 programatik, 273 yöntemi belirtilmemiş | |

İlk 1446 görselin hiçbiri piksel piksel elle çizilmedi. Hepsi `.pcolor` oyun verisine algoritmayla dönüştürüldü. Yeni görseller [stil rehberi](docs/STIL-REHBERI.md) hattıyla üretilir ve [telif kontrol listesi](docs/TELIF-KONTROL-LISTESI.md) ile denetlenir.

**Yapay zekâ beyanı (mağazalar için).** Kaynak kodun ve belgelerin büyük bölümü de yapay zekâ kodlama ajanlarıyla yazıldı. Git geçmişinde 5 Aralık 2026 itibarıyla 69 commit'in 53'ünün yazarı Cursor Agent, cursor[bot], Codex veya Claude'dur; geri kalanı proje sahibine aittir. Flathub'ın güncel kuralı YZ ile üretilmiş kod, belge ve diğer materyalin kapsamıyla beyan edilmesini ister; Flathub manifestinin ise YZ ile yazılmamış olmasını şart koşar (bkz. kontrol listesi §E).

Bu kaynak bilgisi, bütün görseller için kesin bir “telifsizdir” veya üçüncü kişi haklarını ihlal etmez güvencesi değildir. Her görsele yönelik bağımsız bir hak sahipliği incelemesi yapılmamıştır.

[OpenAI kullanım koşulları](https://openai.com/policies/row-terms-of-use/) kapsamında, kanunun izin verdiği ölçüde OpenAI ile kullanıcı arasındaki çıktı hakları kullanıcıya aittir. Ticari kullanım bu koşullara tabidir; çıktılar benzersiz olmayabilir ve üçüncü kişi haklarına uygunluktan kullanıcı sorumludur. Koşullar ihlal etmeme garantisi vermez.

Sözleşmeyle hak devri, her ülkede çıktının otomatik olarak münhasır telif korumasına sahip olması anlamına gelmez. Örneğin [ABD Telif Ofisi](https://www.copyright.gov/newsnet/2025/1060.html), insanın yaratıcı katkısı ile yalnızca yapay zekânın belirlediği ifade unsurlarını ayırır. Diğer ülkelerde değerlendirme farklı olabilir.

Mağaza yayını öncesinde görsellerin tanınmış karakter, marka ve mevcut eserlerle benzerlik açısından gözden geçirilmesi ve seçilen mağazanın güncel yapay zekâ içeriği bildirim kurallarının kontrol edilmesi uygundur. Yazılım bağımlılıklarının lisansları ayrıca THIRD_PARTY belgesinde ele alınır. Bu not hukuki uygunluk onayı değildir.
