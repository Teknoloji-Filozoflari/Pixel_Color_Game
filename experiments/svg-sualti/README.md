# Su Altı: elle çizilmiş SVG denemesi

Görsel üretim aracı olmadan kategori görseli hazırlanabilir mi diye yapılan deneme.
5 konu, Su Altı planından (docs/kategoriler/SU-ALTI.md) beş farklı kademeden seçildi ve düz renkli SVG
olarak elle çizildi. **Kategori mağazaya ve kataloğa eklenmedi**; seviyeler yalnızca `work/` altında oluşur.

| Dosya | Kademe | Izgara | Renk aralığı |
|---|---|---|---|
| `svg/001-palyaco-baligi.svg` | 1 Çok Kolay | 73×55 | 10–15 |
| `svg/016-yunus.svg` | 2 Kolay | 119×89 | 15–20 |
| `svg/041-kambur-balina.svg` | 4 Orta | 221×166 | 26–30 |
| `svg/055-batik-gemi.svg` | 5 Orta-Zor | 276×207 | 31–35 |
| `svg/066-hareketli-resif.svg` | 6 Zor | 356×267 | 36–40 |

## Çalıştırma

```sh
pip install cairosvg
python experiments/svg-sualti/render.py                       # SVG -> PNG (ızgaraya oturtulmuş)
python tools/content/pipeline.py build experiments/svg-sualti --out work/content/svg-sualti
python experiments/svg-sualti/preview.py work/content/svg-sualti work/content/svg-sualti/karsilastirma
QT_QPA_PLATFORM=offscreen python experiments/svg-sualti/app_shot.py work/content/svg-sualti/levels work/content/svg-sualti/oyunda
```

`--install` bilerek kullanılmaz.

## Çizim kuralları (denemeden çıkanlar)

- `viewBox="0 0 800 600"`, kök öğede `shape-rendering="crispEdges"`. Yumuşatma kapalıyken çizim
  yalnızca kendi renklerini kullanır; kenarlarda ara renk oluşmaz.
- `render.py` SVG'yi **seviyenin kendi ızgarasında** (content.json `grid`) piksele çevirir, sonra tam sayı
  katıyla büyütür. Hat BOX küçültmesinde her blok tam bir hücreye düşer. 1448×1086'dan doğrudan
  küçültmek ince konturları gri ara renklere ve tek hücrelere çeviriyordu (ilk denemede palyaço balığının
  gözü ve konturu kayboldu).
- En ince ayrıntı ≈ 2 hücre: kademe 1'de ~22 birim, kademe 6'da ~5 birim.
- Renk sayısı kademenin aralığında olmalı (kademe 1 için en az 10). Az renkli sade çizimler bu yüzden
  elenir; zemine ışık bantları, kum tonları gibi büyük alanlar eklenerek aralığa girilir.
- Çok küçük renkli parçalar (göz gibi) aynı rengin başka yerde de kullanılmasıyla en az renk payını geçer.
