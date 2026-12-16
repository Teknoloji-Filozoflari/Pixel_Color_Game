# Koleksiyon özeti

Piksel Atölyesi toplam **1628** hazır resim içerir (isteğe bağlı Uzay, Spor, Tarih, Masallar, Mitoloji, Keşifler, Bilim Dünyası ve Dünya Mutfağı paketleri dahil). Uygulamanın kullandığı eksiksiz ve makine tarafından okunabilir liste `src/pixel_coloring/resources/paintings/catalog.json` dosyasındadır.

## Kategoriler

| Kategori | Resim sayısı |
|---|---:|
| Doğa | 91 |
| Fantastik | 91 |
| Hayvanlar | 91 |
| Manzaralar | 91 |
| Şehirler | 91 |
| TÜRKİYE | 81 |
| TÜRK MOTİFLERİ | 91 |
| Harikalar | 91 |
| Teknoloji | 91 |
| Araçlar | 91 |
| Uzay | 91 |
| Spor | 91 |
| Tarih ve Uygarlıklar | 91 |
| Masallar ve Efsaneler | 91 |
| Mitoloji | 91 |
| Keşifler | 91 |
| Bilim Dünyası | 91 |
| Dünya Mutfağı | 91 |
| **Toplam** | **1628** |

## Zorluk dağılımı

| Zorluk | Resim sayısı |
|---|---:|
| Çok Kolay | 173 |
| Kolay | 178 |
| Kolay-Orta | 223 |
| Orta | 223 |
| Orta-Zor | 223 |
| Zor | 223 |
| Uzman | 385 |
| **Toplam** | **1628** |

Görseller 48×48 ile 1920×1080 arasında, 2.880 ile 2.073.600 hücre ve 10–60 renk aralığındadır. Katalogdaki kimlikler kayıt ilerlemesini eşleştirdiği için mevcut bir resmin kimliği yayınlar arasında değiştirilmemelidir.

Türk Motifleri koleksiyonundaki 91 görsel 512×512 boyutunda ve en fazla 12 renkli paletle paketlenmiştir. Özgün ad ve anlamlar seviye dosyalarında ve katalogda korunur; koleksiyon ve boyama ekranında beş dilde gösterilir. Tasarımlar geleneksel motiflerden esinlenen çağdaş yorumlardır. Anlamlar kaynak tablodan aktarılmıştır; bağımsız tarihsel doğrulama veya belirli bir boyun belgelenmiş damgası iddiası içermez.

Harikalar koleksiyonu kaynak klasörlerinin yedi zorluk basamağını ve her basamakta 13 resmi korur. Her basamağın içinde görseller renk sınırları ve küçük renk parçalarının yoğunluğuna göre sıralanır. Izgaralar, Doğa koleksiyonunun aynı basamaktaki gerçek ölçü ve palet basamaklarından seçilir; Hayvanlar ve Fantastik koleksiyonlarının piksel sayılarıyla da doğrulanır. Dikey ölçüler yatay çevrilir, toplam piksel sayısı korunur. Kaynak resmin tamamı oranı korunarak ızgaraya sığdırılır; kalan kenarlar dış manzaranın yansıtılmasıyla doldurulur. İlk üç basamakta komşuların çoğunluğuyla uyuşmayan tek piksellik renk parçaları azaltılır. Sabit kimlikler korunur; sürüm 3 güncellemesi mevcut ilerlemeyi yedekleyerek yeni ızgaraya taşır.

| Harikalar zorluğu | Piksel sayısı aralığı | Renk üst sınırları |
|---|---:|---:|
| Çok Kolay | 2.880–5.120 | 10–15 |
| Kolay | 8.000–13.068 | 16–20 |
| Kolay-Orta | 15.680–27.380 | 22–25 |
| Orta | 28.880–44.180 | 26–30 |
| Orta-Zor | 46.080–68.440 | 31–35 |
| Zor | 72.000–118.560 | 36–40 |
| Uzman | 200.000–2.073.600 | 44–60 |

Kaynak pakette eksik olan 018 — Özgürlük Heykeli görseli, kullanıcının isteğiyle aynı stile uygun yeniden üretilmiştir. Kaynak PNG ve üretim istemi `packaging/sources/harikalar/` içindedir. Görseller dünyanın tanınmış yapıları ve doğal harikalarının sanatsal yorumlarıdır.

Teknoloji koleksiyonu envanterdeki yedi seviyede 13'er görseli korur ve Harikalar ile aynı dönüştürme/sıralama yöntemini kullanır. Izgaralar ve palet sınırları yukarıdaki oyun basamaklarından seçilir; özgün kaynak kimlikleri, başlıklar ve kaynak üretim revizyonları korunur. Kaynak PNG'ler değiştirilmez. İlk üç seviyede küçük renk parçaları azaltılır; resimlerin tamamı oranı korunarak hedef ızgaraya sığdırılır. Kategori ve başlıklar beş dilde gösterilir.

Araçlar koleksiyonundaki 91 görsel de aynı oyun basamaklarına uyarlanır; yedi seviyede 13'er görsel korunur ve her seviyede görsel karmaşıklığına göre sıralanır. Otomobil, motosiklet, tren, uçak ve tekne görsellerinin kaynak PNG dosyaları değiştirilmez. Başlıklar beş dilde gösterilir.

Uzay paketinde yedi kademede 13’er görsel bulunur. Mitoloji ve Tarih ve Uygarlıklar paketlerinin her birinde yedi kademede 13’er görsel bulunur. Kaynak PNG’ler özgün palet ve çözünürlükleriyle oyuna aktarılmıştır. Bu seride 4∶3 ızgaralar için Kolay kademesi 7.500, Kolay-Orta 14.700, Orta 27.648, Orta-Zor 43.200 ve Zor 67.500 hücreden başlar. Zor kademesi 120.000 hücreye kadar çıkar.

Spor koleksiyonu 91 görsel içerir; Harikalar basamaklı dağılımını kullanır. İsteğe bağlı indirme paketidir.

Tarih ve Uygarlıklar koleksiyonu 182 görsel içerir; Mezopotamya’dan İpek Yolu’na uzanan uygarlık sahnelerini kapsar. İsteğe bağlı indirme paketidir.

Yeni kategoriler bu kuralları genelleştiren tek hatla hazırlanır: [stil rehberi](docs/STIL-REHBERI.md) (`tools/content/pipeline.py`).
