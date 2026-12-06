# Stil rehberi ve görsel üretim hattı

Bu belge yeni koleksiyon görsellerinin nasıl isteneceğini, hangi kurallara uyacağını ve oyuna nasıl
dönüştürüleceğini anlatır. Hat, kullanıcının ürettiği **ham PNG'leri** işler; depoda görsel üretim aracı
veya API anahtarı yoktur ve hat hiçbir dış servise bağlanmaz.

Kısa yol:

```bash
python tools/new_category.py "Su Altı" sualti --description "…" --name-en … --name-az … --name-es … --name-ru …
python tools/content/pipeline.py prompts packaging/sources/sualti --without-images --out packaging/sources/sualti   # her görsel için istem
#   … görselleri üret, packaging/sources/sualti/ içine koy, content.json'u doldur …
python tools/content/pipeline.py check packaging/sources/sualti --without-images   # plan aşaması: meta veri + 5 dilde başlık
python tools/content/pipeline.py check packaging/sources/sualti     # görseller geldikten sonra
python tools/content/pipeline.py build packaging/sources/sualti     # dönüştür + kalite raporu
python tools/content/pipeline.py build packaging/sources/sualti --install
python tools/validate_category.py "Su Altı"
python packaging/build_content_packs.py --pack cat-sualti
```

Denemek için: `python tools/content/make_example.py` 10 görsellik örnek paket hazırlar
(`work/content-example/`), sonra `python tools/content/pipeline.py build work/content-example`.

## 1. Mevcut koleksiyonun ortak dili

1446 resim (16 kategori) incelendi. `.pcolor` dosyaları ve `packaging/sources/` altındaki kaynak
kayıtları (özellikle `harikalar/018-generation.json` istemi) şu ortak dili gösteriyor:

| Özellik | Mevcut koleksiyonda |
|---|---|
| Üslup | Retro piksel-sanat, "hikâye kitabı" havası; doygun gökyüzü, sıcak gün ışığı |
| Renk alanları | Geniş, düz alanlar; kademeli (basamaklı) piksel konturlar |
| Kontur | Ayrı siyah çizgi yok; nesneyi koyu bir ton kümesi çevreler |
| Işık ve gölge | Tek yönlü gün ışığı; renk başına en çok bir gölge tonu |
| Kompozisyon | Tek ana nesne merkezde ve büyük; nesnenin tamamı çerçevede |
| Arka plan | Nesneden sade: gökyüzü, ufuk, birkaç bulut veya basit doku |
| Nesne yoğunluğu | Zorlukla artar: Çok Kolay'da 1–2 nesne, Uzman'da dolu sahne |
| Oran | Çekirdek 5 kategori: 58 yatay + 33 dikey (4:5); paket kategorileri: 4:3 yatay; Türk Motifleri: 512×512 kare |
| Metin, logo, imza | Yok |

**Ölçülen sorun.** Aynı seviyeler ölçüldüğünde (500.000 hücreden küçük 1192 seviye) şunlar çıktı:

- Hücrelerin ortanca **%14,4**'ü tek hücrelik parçalarda (en temiz kategori Türk Motifleri %3,8, en gürültülü Tarih ve Uygarlıklar %21,4).
- Seviyelerin **%72**'sinde Oklab uzaklığı 0,02'den küçük, yani gözle zor ayrılan iki renk var.
- Bu nedenle yeni seviyeler için eşikler mevcut ortancanın **altında** belirlendi (§6). Mevcut seviyelerden yalnızca 27'si yeni tek hücre, küçük parça ve renk uzaklığı eşiklerinin üçünü birden geçiyor.
- Mevcut seviyeler **değiştirilmedi**. Değiştirilirlerse kimlik korunur, `revision` artar ve ilerleme maske dönüşümüyle taşınır (Faz 1, B-01). Yeniden dönüştürme kararı Faz 4/5'e bırakıldı.

## 2. Yeni görseller için kurallar

1. **Oran ve boyut:** 4:3 yatay, yaklaşık 1448×1086 piksel, tamamen opak PNG. Başka oranlar kabul edilir ama kenarları yansıtılarak doldurulur ve raporda uyarı çıkar.
2. **Düz renk alanları:** Gradyan, doku, gren, ditherleme ve fotoğraf dokusu yok. Bir yüzey bir ana ton ve en çok bir gölge tonundan oluşur.
3. **Kontur:** Saf siyah çizgi yok. Kenarı nesnenin koyu tonu belirler; kontur basamaklı ve en az 1 hedef hücre kalınlığında olmalı.
4. **Kompozisyon:** Ana nesne büyük ve ortada olur. Her kenarda yaklaşık %6 boşluk kalır. Silüet hedef ızgarada (Çok Kolay'da yaklaşık 73×55) okunabilir kalmalı.
5. **Arka plan:** Nesneden sade ve daha az ayrıntılı olur. Nesnenin rengi arka planla karışmamalı.
6. **Palet:** Hedef renk sayısı kadar, birbirinden açıkça ayrılan renkler. Çok yakın iki ton hat tarafından birleştirilir.
7. **Nesne yoğunluğu (zorluk değişkeni):**

| Basamak | Zorluk | Sahne | Izgara (hat) | Renk |
|---|---|---|---|---|
| 1 | Çok Kolay | 1–2 büyük nesne, düz tek renkli arka plan | 66×50 – 79×59 | 10–15 |
| 2 | Kolay | 1 ana nesne + 2–3 büyük yardımcı biçim | 107×80 – 132×99 | 15–20 |
| 3 | Kolay-Orta | Ana nesne + birkaç yardımcı öğe, net zemin | 145×109 – 191×143 | 21–25 |
| 4 | Orta | Küçük sahne: 3–5 ikincil öğe, 2 arka plan katmanı | 200×150 – 239×179 | 26–30 |
| 5 | Orta-Zor | Birçok öğe, katmanlı arka plan | 248×186 – 302×226 | 31–35 |
| 6 | Zor | Ön, orta ve arka planı belli ayrıntılı sahne | 314×236 – 394×296 | 36–40 |
| 7 | Uzman | Çerçeveyi dolduran zengin sahne, yine düz alanlardan | 520×390 – 800×600 | 44–60 |

8. **Yasaklar** (telif ve güvenlik): metin, harf, rakam, imza, filigran, logo ve marka yok. Gerçek veya tanınabilir kişi, ünlü, kulüp, takım ve lig amblemi yok. Film, çizgi film, kitap ve oyun karakteri yok. Yaşayan bir sanatçının üslubu ve var olan bir eserin veya fotoğrafın kopyası da yok. Ayrıntılar: [TELIF-KONTROL-LISTESI.md](TELIF-KONTROL-LISTESI.md).

## 3. Kaynak paketi ve meta veri

Her kategori `packaging/sources/<slug>/` altında durur: ham PNG'ler ve `content.json`. Şemanın tamamı
`tools/content/content_meta.py` başında yazılıdır. Zorunlu alanlar:

- `id`: `sample-<slug>-NNN` biçiminde olur ve **yayından sonra hiç değişmez**, çünkü kayıtlar bu kimliğe bağlıdır.
- `file`, `tier` (1–7).
- `titles`: `tr`, `en`, `az`, `es`, `ru`. **Beşi de zorunludur** (B-07). Biri eksikse hiçbir şey dönüştürülmez.
- `subject`: istemde kullanılan İngilizce konu cümlesi.

İsteğe bağlı alanlar:

- `tags`
- `note`: üretim notu. Araç, tarih, istem özeti (`prompt_sha256`) ve elle düzeltme yapılıp yapılmadığı (`edited`) yazılır.
- `fact`: bilgi kartı (`artwork_facts.json` biçimi). `fact` yazılırsa `source` (https), `source_name` ve `checked` tarihi zorunludur. **Kaynaksız iddia yazılmaz.**
- `grid` / `colors`: zorunlu durumlarda ızgara veya renk sayısını elle belirler.

Eski kategoriler (`91-gorsel-envanteri.json` + `titles.json`) aynı hatla okunur. Böylece tek hat bütün
kategorilere hizmet eder.

## 4. İstem şablonu

- Ana şablon: `tools/content/templates/base-prompt.txt`.
- Kategori eki: `content.json` → `prompt_block`.
- Zorluk değişkeni: `tools/content/content_prompts.py` → `COMPOSITION`.

`pipeline.py prompts` her öğe için `work/content/<slug>/prompts/<id>.txt` yazar. Sabitler şunlardır:
üslup, sade ışık, sınırlı palet, kenar boşluğu, merkez nesne ve §2.8'deki yasak listesi. `subject`
alanında marka, ünlü, "in the style of" gibi korumalı içerik çağrıştıran sözcükler varsa `check`
hata verir.

**Bir resim, bir konu.** Oyundaki Uzman resimlerinde (Kar Kaplanı, Lokomotif Deposu) tek bir ana konu
ya da tek bir mekân büyük durur, zenginliği kendi çevresi verir. Kolaj, pano, bölünmüş görünüm ve
"hepsi bir arada" finaller kullanılmaz; `check` bunları `subject_scope_problems` ile yakalar. 1–2.
kademe (~70x55 ve ~120x90 hücre) kareyi dolduran tek büyük nesnedir: ince çizgi, minik nokta, soluk ya
da uzak öğe küçük ızgarada kaybolur (`subject_legibility_problems`). Uzman kademesinin ızgarası oyundaki
merdiveni izler (500x400'den 1920x1080'e); istem görseli ızgaranın kendi oranında ister (`output_size`).

Kategori eki örneği (Su Altı): *"Underwater scenes in clear tropical water: fish, corals, sea turtles,
shipwreck silhouettes. Light from above as two or three flat blue bands; no caustics or light rays."*

## 5. Dönüşüm hattı

Kod: `src/pixel_coloring/importer/pipeline.py` (`convert`), `cleanup.py`, `quality.py`.

| Adım | Kural | Kaynak |
|---|---|---|
| 1. Yükleme | EXIF yönü düzeltilir, saydamlık beyaz zeminle birleştirilir | `image_importer.load_image` |
| 2. Sıralama | Her basamakta görseller karmaşıklığa göre dizilir; sade olan önce gelir ve küçük ızgarayı alır | KOLEKSIYON.md (basamaklı 13'er dağılım) |
| 3. Izgara | Basamağın hücre ve renk aralığından, sıradaki yerine göre seçilir (§2 tablo) | KOLEKSIYON.md (renk/hücre merdiveni) |
| 4. Sığdırma | Görselin tamamı oranı korunarak BOX ile küçültülür, boş kenarlar yansıtılır | KOLEKSIYON.md (kenar yansıtma) |
| 5. Niceleme | Oklab algısal niceleme, ditherleme yok | `quantization.quantize_image` |
| 6. Yakın renkler | Basamak eşiğinden yakın iki renkten seyrek olanı yaygın olana katılır | yeni |
| 7. Tek pikseller | İlk üç basamakta komşuların çoğunluğuyla uyuşmayan tek pikseller azaltılır | KOLEKSIYON.md (tek piksel azaltma) |
| 8. Küçük parçalar | Basamağın alt sınırından küçük parçalar en yaygın komşu renge katılır; her rengin en büyük parçası korunur | yeni |
| 9. Seyrek renkler | Neredeyse hiç yer kaplamayan renk en yakın renge katılır (alt renk sınırının altına inilmez) | yeni |
| 10. Yeniden deneme | Renk sayısı basamağın altına düşerse daha büyük bütçeyle yeniden nicelenir | yeni |
| 11. Ölçüm | §6 eşikleri; geçemeyen seviye **elenir** ve raporda nedeni yazar | yeni |

Aynı PNG her zaman aynı seviyeyi verir (deterministik).

## 6. Kalite eşikleri

`quality.GATES`. Ölçütlerin anlamı şöyle:

- **Tek hücre:** tek hücrelik parçalardaki hücre oranı.
- **≤3 hücre:** en çok 3 hücrelik parçalardaki hücre oranı.
- **Renk payı:** en az kullanılan rengin tuvaldeki payı.
- **Oklab:** en yakın iki rengin algısal uzaklığı.

| Basamak | Tek hücre ≤ | ≤3 hücre ≤ | Renk payı ≥ | Oklab ≥ | Mevcut koleksiyonda tek hücre (ortanca) |
|---|---:|---:|---:|---:|---:|
| 1 | %2 | %5 | %0,10 | 0,030 | %7,7 |
| 2 | %3 | %8 | %0,06 | 0,026 | %10,2 |
| 3 | %4 | %10 | %0,04 | 0,022 | %13,1 |
| 4 | %6 | %14 | %0,03 | 0,018 | %15,6 |
| 5 | %8 | %18 | %0,02 | 0,015 | %18,6 |
| 6 | %10 | %22 | %0,01 | 0,012 | %20,9 |
| 7 | %12 | %25 | %0,002 | 0,010 | %4,3 |

Ayrıca hücre ve renk sayısı basamağın aralığında olmalıdır. Rapor `work/content/<slug>/report.md` ve
`report.json` dosyalarına yazılır. Yanında `contact-sheet.png` önizlemesi de oluşur.
`--install`, elenen seviye varken kurulum yapmaz (`--allow-rejected` ile yalnız geçenleri kurar).

## 7. Eski içe aktarma betikleri

`packaging/import_*.py` betikleri yayımlanmış seviyeleri **yeniden üretmek** için olduğu gibi duruyor.
Tek piksel temizliği artık ortak `importer/cleanup.py` içinde. Yeni kategoriler yalnızca
`tools/content/pipeline.py` ile hazırlanır.
