# Önerilen 10 kategori: plan tablosu (Faz 4C, Aralık 2026)

Bu tablo karar içindi. Artık 10 kategorinin de planı ve istemleri hazır (aşağıdaki karar bölümü). Onaylanan kategori, Su
Altı ve Faz 4 kategorileriyle aynı yoldan geçer: `tools/new_category.py` → `content.json` (91 öğe, 5
dilde başlık) → istemler → görseller en sonda.

Ortak varsayımlar:

- **Hedef ve kademe:** Hepsi 91 resim, 7 kademe × 13 (Çok Kolay → Uzman). Mandala ve Desenler'de de aynı
  merdiven kullanılır; yalnız alt kademeler daha az renkle başlar.
- **Tahmini boyut:** Mevcut 91 resimlik sahne paketleri 8,1–10,8 MB (ortalama yaklaşık 9,6 MB). Düz desen
  paketi TÜRK MOTİFLERİ 3,4 MB. Tahminler buna göre verildi; gerçek boyut görsellere bağlıdır.
- **Bilgi kartı:** "Gerekli" yazan kategorilerde her kartın https kaynağı, kaynak adı ve kontrol tarihi
  olur (`content_meta.check_fact`).

| # | Kategori | Alt temalar | Sınır kuralı | Telif ve doğruluk riski | Bilgi kartı | Tahmini boyut |
|---|---|---|---|---|---|---|
| 1 | Dinozorlar ve Tarih Öncesi | Otçul ve etçil dinozorlar, uçan ve deniz sürüngenleri, buz çağı memelileri, ilk insanların yaşamı, yanardağlı manzaralar | Fosil kazısı ve müze Bilim Dünyası'nda; burada yaşayan canlılar kendi dünyasında. Antik Dünya'nın Neolitik sahneleri burada tekrar edilmez | Düşük-orta: film dinozorlarına (ör. tanınan film tasarımları) benzememeli; bilimsel olarak güncel görünüm (tüylü türler) | Önerilir: tür adı ve dönem, kaynaklı | ~10 MB |
| 2 | Türk Mutfağı ve Lezzetler | Kahvaltı, sokak lezzetleri, bölge yemekleri, tatlılar, çay ve kahve, pazar ve fırın | TÜRKİYE'deki şehir sahneleri orada; burada yemek ve sofra | Düşük: marka ambalajı ve tabela yok | Önerilir: yemeğin yöresi, kaynaklı | ~9 MB |
| 3 | Müzik ve Enstrümanlar | Türk çalgıları (bağlama, ney, kanun, ud, davul-zurna), dünya çalgıları, orkestra, mehter, sokak müziği | Meslekler'deki müzisyen sahneleri orada; burada çalgının kendisi ve müzik toplulukları | Düşük: marka logosu, tanınan müzisyen yok | İsteğe bağlı | ~9 MB |
| 4 | Mevsimler ve Özel Günler | Dört mevsim, bayramlar, yılbaşı, Nevruz, Hıdırellez, doğum günü, karne günü | Doğa'nın mevsim manzaraları orada; burada kutlama ve gelenek | Orta: dinî günler saygılı ve kapsayıcı çizilmeli; ticari karakter (Noel Baba'nın marka tasarımı) yok | Önerilir: geleneğin anlamı | ~9 MB |
| 5 | Mimari ve Köprüler | Köprü türleri, kubbe ve kemer, yel değirmenleri, geleneksel evler (Safranbolu, yalı), modern yapılar | Harikalar'daki ünlü anıtlar ve TÜRKİYE'deki şehirler tekrar edilmez; burada yapı türü ve teknik | Orta: telifli modern binalar (yaşayan mimarların özgün tasarımları) yerine genel ya da tarihî yapılar | Önerilir | ~10 MB |
| 6 | Sevimli Dostlar | Özgün karakterler: hayvan arkadaşlar, ev eşyaları, mevsim karakterleri | Hayvanlar'daki gerçekçi hayvanlar orada; burada özgün, sevimli karakterler | Yüksek: bilinen maskotlara ve "kawaii" marka karakterlerine benzeme riski. Karakter sayfası ve benzerlik kontrolü şart | Gerekmez | ~8 MB |
| 7 | Mandala ve Desenler | Mandala, geometrik desenler, kaleydoskop, mozaik, doğa desenleri | TÜRK MOTİFLERİ'ndeki geleneksel motifler (lale, çintemani, rumi) burada tekrar edilmez; burada genel geometri | Düşük | Gerekmez | ~4 MB |
| 8 | Bayraklar ve Haritalar | Bayraklar, eski haritalar, pusula gülü, kıtalar, Türkiye'nin bölgeleri | Keşifler'deki keşif sahneleri orada; burada harita ve bayrağın kendisi | Yüksek doğruluk riski: bayrak oranları ve renkleri kesin olmalı; tartışmalı sınırlar ve siyasi haritalar yok. Öneri: bayrakları resmî kaynaktan doğrula, sınırsız fiziki haritalar kullan | Gerekli | ~6 MB |
| 9 | Kuşlar ve Böcekler | Türkiye kuşları, göçmen kuşlar, kelebekler, arılar, böcek dünyası yakından | Hayvanlar'ın alt koleksiyonu: Hayvanlar'daki kuş ve böcek başlıkları tekrar edilmez; Bilim Dünyası'ndaki yaşam döngüleri orada | Düşük: tür doğruluğu | Önerilir: tür adı | ~10 MB |
| 10 | Gökyüzü ve Hava Olayları | Bulutlar, gökkuşağı, kutup ışıkları, sis, kar, fırtına, gün doğumu ve batımı | Bilim Dünyası'nda Bulut Çeşitleri, Yıldırım ve Atmosferin Katmanları var; bu kategori onaylanırsa bu üç öğe henüz yayımlanmadığı için yer değiştirebilir. Uzay'daki gökyüzü cisimleri orada | Düşük | İsteğe bağlı | ~9 MB |

## Öneri ve karar

Önerim 1 (Dinozorlar), 2 (Türk Mutfağı) ve 7 (Mandala) idi: çocuklar için çekici, telif riski düşük,
mevcut kategorilerle az çakışıyor. Kullanıcı bunları onayladı (5 Aralık 2026); üçünün planı hazır:
[DINOZORLAR.md](DINOZORLAR.md), [TURK-MUTFAGI.md](TURK-MUTFAGI.md), [MANDALA.md](MANDALA.md).

Kullanıcı ardından "tüm kategoriler için yap, hazırda promtları bulunsun" dedi (5 Aralık 2026). Kalan
yedisinin planı ve 91'er istemi hazır: [MUZIK.md](MUZIK.md), [MEVSIMLER.md](MEVSIMLER.md),
[MIMARI.md](MIMARI.md), [SEVIMLI-DOSTLAR.md](SEVIMLI-DOSTLAR.md),
[BAYRAKLAR-HARITALAR.md](BAYRAKLAR-HARITALAR.md), [KUSLAR-BOCEKLER.md](KUSLAR-BOCEKLER.md),
[GOKYUZU-HAVA.md](GOKYUZU-HAVA.md).

6 (Sevimli Dostlar) ve 8 (Bayraklar ve Haritalar) en riskli olanlar. İstemleri hazır, ama görsel üretiminden
önce ek bir kontrol adımı şart: Sevimli Dostlar için önce karakter sayfası ve benzerlik kontrolü, Bayraklar
için her bayrağın resmî kaynaktan doğrulanması.
