# İstem sadeleştirme: tek görselde tek konu

Tarih: 6 Aralık 2026. Kapsam: planlanan 18 kategorinin istemleri (`packaging/sources/<klasör>/`).
Görsel yok; yalnız `subject` metinleri, beş başlık ve zorluk metni değişir.

## Sorun

oktay ilk 13 istemi denedi, sonuçlar iyi. 91. istem ("grand underwater scene combining reef, kelp,
wreck, whales and divers") tek görsele beş ayrı konu sığdırmaya çalışıyor. Bu kalıp her kategorinin
91. istemindedir ("grand finale ...") ve 6–7. kademedeki pek çok istemde de vardır: kolaj, dört
mevsim panoları, bölünmüş görünüm, zaman yolu, "her türden", 5–6 ayrı meslek ya da hayvanın sayıldığı
kalabalık listeler.

## Oyundaki kategorilerden çıkan kural

Oyuna gömülü 16 kategorinin 7. kademesine bakıldı (`resources/paintings/catalog.json`, önizlemeler):
Kar Kaplanı, Kozanın İpek Haritası, Kanatların Dansı, Lokomotif Deposu, Karanlık Kale, Maraton.
Hepsinde **tek ana konu ya da tek mekân** büyük durur. Zorluk, konunun kendi dokusundan ve çevresinden
gelir (karlı orman, dutlar, tren deposunun rayları). Ayrı ayrı konular yan yana dizilmez. Kategori
adını taşıyan "her şey bir arada" finali yoktur: Doğa'nın 91.'si "Kozanın İpek Haritası", Araçlar'ın
"Lokomotif Deposu".

Bu yüzden yeni kural:

1. Her istem tek ana konu ya da tek mekân anlatır; bir an, bir mevsim, bir yer.
2. 6–7. kademede ayrıntı konunun ve mekânın kendisinden gelir. En çok iki üç tür yardımcı öğe olur.
3. Kolaj, pano, bölünmüş görünüm, zaman yolu, "her türden / her yerden", "hepsi bir arada" yok.
   Tek nesnenin dört mevsime bölünmesi 5. kademe ve altında kalabilir (Dört Mevsim Ağacı).
4. Aynı kategoride başka bir istemi tekrar eden konu seçilmez.

## Karar listesi

- 126 istemin konusu değişir; tam liste aşağıda ve makinece okunur hali
  `2026-12-06-istem-sadelestirme.json` dosyasında (`subjects`: kimlik → yeni konu).
- 6 istemin başlığı konuya uymadığı için değişir (`titles`: kimlik → beş dilde başlık):
  Mevsimlerin Gökyüzü → Sonbahar Gökyüzü, Mevsimler Bahçesi → Bahar Bahçesi, Dört Mevsim Köyü → Hasat
  Köyü, Mevsimler Şehri → Baharda Şehir, Mevsimler Boyu Dostlar → Bahar Yağmurunda Dostlar, Derin Alan →
  Kelebek Bulutsusu.
- Zorluk metni (`COMPOSITION`) 5–7. kademede değişir; tam metin plandaki Görev 1'de.
- `pipeline.py check` artık kalabalık kalıpları hata sayar (plandaki desen listesi).
- Proje dosyalarındaki `faz4/*-istemleri.md` dosyaları yeniden üretilir.
- Görsel üretim sırası, kademe, ızgara ve renk sayıları değişmez.

## Değişen istemler

### Antik Dünya

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| antik-069 | 6 | Han Pazar Kenti | a walled market with stalls, ox-carts, a drum tower and silk sellers | a walled market street with silk stalls and one ox-cart, a drum tower behind |
| antik-070 | 6 | Ganj Kıyısında Sabah | an ancient riverside town with steps, boats, potters and cattle at dawn | riverside stone steps at dawn with a few wooden boats |
| antik-080 | 7 | Çatalhöyük Kenti | a panorama of the mud-brick town with rooftops, ladders, fields and a twin-peaked volcano behind | a wide view of the Çatalhöyük mound town beside a marsh, a twin-peaked volcano far behind |
| antik-082 | 7 | Maya Kenti | temples, palaces, plazas, raised roads and fields of a Maya city at its height | a Maya ball court with sloped stone walls and a stone ring, a temple behind |
| antik-084 | 7 | Antik Çin Kenti | a walled Han capital with gate towers, wide avenues, markets and palaces | a great Han city gate tower over a wide avenue, city walls on both sides |
| antik-085 | 7 | Mohenjo-Daro | a panorama of the brick city with its citadel mound, Great Bath, granary and lower town | the citadel mound of Mohenjo-Daro with its brick granary at sunset |
| antik-086 | 7 | Lidya ve Frigya | a panorama from Phrygian highlands with rock monuments down to the Lydian gold river | the Pactolus river in Lydia with gold-washing fleeces on stones, Phrygian highlands far behind |
| antik-088 | 7 | And Dağlarında Bir Gün | llamas, terraces, weavers, runners and a rope bridge in one mountain panorama | a llama herd on a high Andean pass with snowy peaks behind |
| antik-089 | 7 | Meroe Kenti | Meroë, capital of Kush, with pyramids, iron furnaces and a river port | iron-smelting furnaces of Meroë by the Nile with palm trees |
| antik-090 | 7 | Eski Zanaatlar Sokağı | potters, weavers, bronze smiths, bead makers and papermakers side by side in an imagined street | an ancient potters' street with wheels, drying jars and a kiln |
| antik-091 | 7 | Antik Dünya | a grand panorama linking Göbeklitepe, the Indus, China, the Maya and the Andes, no text | a wide ancient river valley at sunset with a walled town, fields and boats |

### Astronomi

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| astronomi-068 | 6 | Çölde Yıldız Gecesi | many telescopes and people under a dense starry desert sky | two telescopes on a desert dune under a dense starry sky, people seen from behind |
| astronomi-071 | 6 | Bir Yıldızın Yaşamı | a row of a star's stages from nebula to sun to red giant to white dwarf | a huge red giant star with a small rocky planet in its glow |
| astronomi-072 | 6 | Gökada Biçimleri | spiral, barred, elliptical and irregular galaxies side by side | one barred spiral galaxy seen face-on with two small companion galaxies |
| astronomi-079 | 7 | Göğün Takımyıldızları | a full night sky dome with many constellations joined by thin lines | the bright summer triangle stars joined by thin lines over a calm lake |
| astronomi-080 | 7 | Güneş Sistemi Turu | a long panorama from the sun past every planet to icy Pluto | Saturn and its rings seen from the icy surface of one of its moons |
| astronomi-087 | 7 | Derin Alan → **Kelebek Bulutsusu** | thousands of tiny galaxies of every color filling a black field | the Butterfly Nebula: two glowing wings of gas spreading from a tiny bright star |
| astronomi-090 | 7 | Gökbilimin Tarihi | a scene from stone circles and astrolabes to observatory domes and a space telescope, no text | a stone circle on a hill aligned to the rising midsummer sun |
| astronomi-091 | 7 | Astronomi | a grand finale with planets, a galaxy, a nebula, an eclipse and an observatory in one sky | a large telescope dome open at night on a desert mountain, the Milky Way above |

### Bayraklar ve Haritalar

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| harita-089 | 7 | Haritaların Dünyası | a collage of world, island, city, star and sea maps, no text | a big old wall map in a sunlit study with a rolling ladder, no text |
| harita-091 | 7 | Bayraklar ve Haritalar | a grand finale scene with a globe, maps, compass and correct flags | a hot-air balloon over a patchwork of fields, rivers and villages like a living map |

### Bilim Dünyası

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| bilim-066 | 6 | Bilim Merkezi Salonu | an interactive science hall with a pendulum, a giant bubble ring and a light wall, visitors seen from behind | an interactive science hall with a giant bubble ring, visitors seen from behind |
| bilim-077 | 6 | Gelgit | the same rocky bay shown at high tide and at low tide side by side | a rocky bay at low tide with wet sand, tide pools and a stranded rowing boat |
| bilim-079 | 7 | Doğa Bilimleri Müzesi | a grand museum atrium with a hanging whale skeleton, a dinosaur and minerals, visitors seen from behind | a museum atrium with a huge hanging whale skeleton, visitors seen from behind |
| bilim-081 | 7 | Bir Damlada Dünya | a huge magnified circle filled with diatoms, rotifers, algae and other tiny life in detail | a huge magnified circle with a few large diatoms and one rotifer |
| bilim-082 | 7 | Göl Ekosistemi | cross-section of a lake from shore to bottom with plants, fish, insects and birds | a calm lake shore with reeds, a heron and fish visible in the clear shallow water |
| bilim-083 | 7 | Orman Ekosistemi | a forest from treetops to soil with animals, fungi and roots | a forest floor around a big old tree with mushrooms, mossy roots and a fox |
| bilim-084 | 7 | Mineraller Salonu | a museum room with glowing display cases of many colorful minerals and crystals | a museum room with a few glass cases of large colorful crystals |
| bilim-085 | 7 | Bilim Şenliği | an outdoor festival with tents, giant bubbles, water-bottle rockets and a weather balloon, people seen from behind | a big water-bottle rocket launching over a school field, children seen from behind |
| bilim-087 | 7 | Yerin Derinliklerine | a tall cut-away from a mountain top down through rock layers, caves and magma to the glowing core | a mountain cut-away showing rock layers and a cave down to a glowing magma pocket |
| bilim-088 | 7 | Göç Yolları | a wide landscape with birds, whales and butterflies following curved migration paths, no text | a long V of storks flying over a wide valley |
| bilim-089 | 7 | Atmosferin Katmanları | a tall view from the ground through clouds, a plane, a weather balloon and auroras to dark blue sky | a weather balloon rising above the clouds into a dark blue sky |
| bilim-090 | 7 | Doğanın Desenleri | a mosaic of natural spirals and hexagons: sunflower, shell, honeycomb, snow crystal and fern | a sunflower head close up showing its spiral seed pattern, a bee on the edge |
| bilim-091 | 7 | Bilim Dünyası | a grand scene joining a lab, a garden, a museum and a field station in one landscape | a field research tent by a mountain lake with a weather mast and a canoe |

### Dinozorlar ve Tarih Öncesi

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| dinozor-066 | 6 | Yağmur Ormanında Dinozorlar | a dense prehistoric forest with dinosaurs at every level | a dense prehistoric forest with one tall long-necked dinosaur among the trees |
| dinozor-067 | 6 | Kretase Deltası | a wide delta with channels, sandbars, dinosaurs and pterosaurs | a wide river delta with sandbars at low sun, crocodile-like reptiles basking |
| dinozor-069 | 6 | Buzul Çağı Vadisi | a valley with glaciers, mammoths, deer and woolly rhinos | a giant elk with wide antlers standing by a glacier lake |
| dinozor-080 | 7 | Kretase Dünyası | a rich Cretaceous landscape from sea to mountains | an ankylosaur walking through a Cretaceous flower meadow, a volcano far behind |
| dinozor-081 | 7 | Jura Döneminde Bir Gün | a busy Jurassic valley with many kinds of dinosaurs | a brachiosaur reaching into tall conifers in a Jurassic valley |
| dinozor-083 | 7 | Buzul Çağı Panoraması | a vast snowy landscape with mammoths, bison, cave bears and early humans far away | a herd of steppe bison walking through falling snow, glaciers behind |
| dinozor-084 | 7 | Eski Okyanuslar | marine reptiles, ammonites and fish from surface to sea floor | giant ammonites drifting over an ancient sea floor with sea lilies |
| dinozor-085 | 7 | Yaşamın Zaman Yolu | a spiral path from early sea life to dinosaurs to mammoths, no text | a tall cliff of colorful rock layers holding fossils, a dinosaur skeleton near the top |
| dinozor-086 | 7 | Büyük Nehir Vadisi | a huge valley with a river, forests, herds and flying reptiles | a huge valley with a waterfall into a river and a few duck-billed dinosaurs drinking |
| dinozor-091 | 7 | Dinozorlar Dünyası | a grand finale scene with dinosaurs of every kind in one landscape | a calm tyrannosaur resting under a giant tree at sunset, ferns in the foreground |

### Dünya Masalları

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| dunyamasal-088 | 7 | Pançatantra Ormanı | a jungle scene with a lion, a jackal, a crow, a tortoise and monkeys telling stories | a lion and a jackal talking under a big banyan tree, a crow above |
| dunyamasal-091 | 7 | Dünya Masalları | a grand finale scene where characters from many lands meet on a bridge between a snowy forest, a savanna and a bamboo grove | a flying carpet over a sleeping desert town under a full moon |

### Gökyüzü ve Hava Olayları

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| hava-050 | 4 | Bulut Çeşitleri Gökyüzü | cumulus, stratus and cirrus at different heights in one sky | cumulus, stratus and cirrus at different heights in the same sky |
| hava-067 | 6 | Gökyüzü Katmanları | a tall view from fog at the ground to clouds, a plane and deep blue above | a plane flying above a sea of clouds, fog far below |
| hava-072 | 6 | Mevsimlerin Gökyüzü → **Sonbahar Gökyüzü** | one landscape with four skies for spring, summer, autumn and winter | a late-autumn sky with low grey clouds over golden poplars |
| hava-079 | 7 | Gökyüzü Panoraması | a huge sky from sunrise on the left to night on the right | a long golden sunset over rolling hills with streaky clouds |
| hava-084 | 7 | Hava Olayları Dünyası | rain, sun, snow and fog in four parts of one valley | a sun shower: rain falling from one cloud while the sun lights a valley |
| hava-087 | 7 | Gökyüzünün Renkleri | a band of skies from dawn pink to noon blue to dusk orange to night | a dawn sky in flat pink and gold bands over snowy mountains |
| hava-091 | 7 | Gökyüzü ve Hava Olayları | a grand finale scene with clouds, rainbow, snow, sun and aurora in one sky | fair-weather clouds sailing over a sunny valley with a winding river |

### Kuşlar ve Böcekler

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| kus-067 | 6 | Leylek Köyü | storks nesting on every roof and chimney of a village | storks nesting on the roofs and chimneys of a village |
| kus-075 | 6 | Kuşlar ve Böcekler Bahçesi | a garden with birds, butterflies and bees at every flower and branch | a flowering garden with a hoopoe on the lawn and bees on the flowers |
| kus-080 | 7 | Kuşların Şarkısı | many songbirds singing in a blossoming orchard at sunrise | a few songbirds singing in a blossoming orchard at sunrise |
| kus-081 | 7 | Toprak Altı ve Üstü | birds and bees above, ants, beetles and worms below ground in a cut-away | a cut-away anthill under a meadow with ants carrying food |
| kus-082 | 7 | Kuşcennetinin Panoraması | a wide wetland with thousands of birds, reeds and islands | a wide wetland with flocks of birds over reed islands |
| kus-083 | 7 | Böcek Krallığı | a detailed meadow at insect height with dozens of species | a meadow at insect height with a stag beetle, a ladybird and a bee |
| kus-084 | 7 | Kelebekler Bahçesi | a summer garden full of butterflies of every color | a summer garden full of colorful butterflies |
| kus-088 | 7 | Dört Mevsim Kuşları | one tree in four seasons with the birds that visit it | one big blossoming tree in spring with several small birds visiting |
| kus-090 | 7 | Ormanın Katları ve Kanatlılar | a forest cut-away from canopy to floor with birds and insects at each level | a tall old oak with an owl in a hollow and beetles on the bark |
| kus-091 | 7 | Kuşlar ve Böcekler | a grand finale scene of birds and insects in a meadow, forest and lake | a tall reed bed with bearded reedlings and a hovering dragonfly |

### Mandala ve Desenler

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| mandala-091 | 7 | Mandala ve Desenler | a grand finale sheet combining a mandala, a mosaic, stained glass and a kaleidoscope | a large detailed mandala built from stained-glass style segments |

### Meslekler

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| meslek-066 | 6 | Çocuk Hastanesi | a cheerful ward with nurses, doctors, balloons and painted walls, patients small or seen from behind | a cheerful children's ward with a nurse reading to a patient seen from behind |
| meslek-079 | 7 | Meslekler Kasabası | a busy town cut-away with dozens of workers in shops, a clinic, a school and a fire station | a small town main street with a baker, a postman and a street sweeper at work |
| meslek-080 | 7 | Havalimanında Bir Gün | pilots, cabin crew, baggage handlers, mechanics and caterers around a plain plane | a baggage team loading suitcases into a plain plane on the apron |
| meslek-081 | 7 | Çarşı Esnafı | a covered bazaar lane with a coppersmith, a spice seller, a tailor and a shoemaker | a covered bazaar lane with a coppersmith hammering a pot in an open shop |
| meslek-082 | 7 | Büyük Şantiye | a large site with cranes, an excavator, surveyors, welders and builders | a construction site with a tall crane and builders in helmets on scaffolding |
| meslek-083 | 7 | Okulda Bir Gün | a school cut-away: teachers, a cook, a caretaker, a nurse and a librarian at work | a school kitchen with cooks serving lunch, children seen from behind |
| meslek-084 | 7 | Tiyatro Gecesi | a play on stage with actors, a lighting crew above and musicians in the pit, audience from behind | actors on a theatre stage under spotlights, audience seen from behind |
| meslek-085 | 7 | Tarladan Pazara | a panorama from fields and orchards to a truck and a lively market | a farmer driving a tractor with crates of apples out of an orchard |
| meslek-086 | 7 | Gece Vardiyası | a moonlit town cut-away with a nurse, a baker, a guard, a bus driver and a cleaner at work | a night nurse at a desk in a quiet hospital corridor, moonlight through the windows |
| meslek-088 | 7 | Atölyeler Sokağı | a street of open workshops: a blacksmith, a potter, a weaver and a carpenter | a blacksmith at an anvil in an open workshop on an old street |
| meslek-089 | 7 | Şenlik Hazırlığı | decorators, electricians, cooks and musicians setting up a town square fair | workers hanging string lights over a town square |
| meslek-090 | 7 | Hayalimdeki Meslek | a child seen from behind facing a wall of open doors, each showing a different job | a child seen from behind looking up at a big airplane in a hangar |
| meslek-091 | 7 | Meslekler Dünyası | workers from many jobs together on a hill over a town at sunrise | a builder, a doctor and a farmer standing together on a hill over a town at sunrise |

### Mevsimler ve Özel Günler

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| mevsim-054 | 5 | Çocuk Bayramı | a school square with children dancing in folk costumes from many countries | a school square with children dancing in folk costumes |
| mevsim-063 | 5 | Mevsimlerin Döngüsü | one landscape divided into four seasons in a circle | one round tree in a circle divided into spring, summer, autumn and winter |
| mevsim-066 | 6 | Nevruz Şenliği | a square with dancers, bonfires, semeni and painted eggs | children in costumes holding semeni plates in a sunny courtyard |
| mevsim-074 | 6 | Mevsimler Bahçesi → **Bahar Bahçesi** | one garden in four panels from spring to winter | a garden in full spring bloom with a path and a bench |
| mevsim-075 | 6 | Bayram Panayırı | a fair with swings, a carousel, cotton candy and balloons | a holiday fair with a carousel and balloons |
| mevsim-077 | 6 | Dört Mevsim Köyü → **Hasat Köyü** | one village shown in four seasons from left to right | a village in golden autumn with harvest carts |
| mevsim-087 | 7 | Mevsimler Şehri → **Baharda Şehir** | one city skyline changing from spring to winter across the frame | a city skyline in spring with blossoming trees along the river |
| mevsim-091 | 7 | Mevsimler ve Özel Günler | a grand finale scene of four seasons and celebrations in one landscape | a holiday morning on a village square with bunting and a big plane tree, families seen from behind |

### Mimari ve Köprüler

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| mimari-074 | 6 | Köprüler Şehri | a river city with many bridges of different types | a river city with three bridges of different types |
| mimari-078 | 6 | Mimari Zaman Yolu | a road passing a hut, a stone house, a castle, a mansion and a modern house | an old street where a wooden house, a stone house and a modern house stand side by side |
| mimari-080 | 7 | Dünya Evleri | an igloo, a yurt, a stilt house, a cave house and a log cabin in one landscape | a yurt camp on a green steppe with mountains behind |
| mimari-088 | 7 | Liman Kenti Panoraması | a harbor with lighthouse, warehouses, houses and bridges | a harbor with a lighthouse and warehouses along the quay |
| mimari-089 | 7 | Yapıların Dünyası | many building types from around the world in one imagined city | an imagined old city square ringed by buildings with domes, towers and arches |
| mimari-091 | 7 | Mimari ve Köprüler | a grand finale scene of arches, domes, towers and bridges at sunset | a sunset view of a hill town with arches, a dome and a clock tower |

### Müzik ve Enstrümanlar

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| muzik-066 | 6 | Çalgılar Dünyası Müzesi | glass cases of instruments from many countries | glass cases of a few old instruments in a quiet museum hall |
| muzik-070 | 6 | Davullar Şenliği | drummers from many cultures playing together on a square | a ring of drummers playing on a square at dusk |
| muzik-077 | 6 | Müzik Ağacı | a tree whose branches hold instruments of every kind, playful but realistic instruments | a tree whose branches hold a hanging saz, a drum and a violin, playful but realistic instruments |
| muzik-078 | 6 | Dünya Orkestrası | musicians with instruments from many countries on one stage | three musicians playing a saz, a sitar and a guitar together on a small stage |
| muzik-080 | 7 | Türk Müziği Panoraması | mehter, fasıl, folk and Black Sea musicians in one scene | Black Sea musicians with kemençe and tulum on a green hillside |
| muzik-081 | 7 | Sokak Müziği Şenliği | musicians on every corner of an old town square | a few street musicians playing on an old town square |
| muzik-082 | 7 | Çalgılar Atlası | dozens of instruments arranged by family on a big table, no text | a table with one instrument from each family: a violin, a flute, a trumpet and a drum, no text |
| muzik-084 | 7 | Müzik Şehri | a town where every window shows someone playing music | a narrow street where a few windows show people playing music |
| muzik-089 | 7 | Müziğin Yolculuğu | instruments from ancient flutes to pianos along a winding path | an old music room with a harp, a lute and a piano by a tall window |
| muzik-091 | 7 | Müzik ve Enstrümanlar | a grand finale scene of musicians and instruments from everywhere | a luthier's workshop with a saz and an oud being made, tools on the wall |

### Orta Çağ Dünyası

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| ortacag-071 | 6 | Akdeniz Ticaret Limanı | galleys and merchants from many lands trading spices and cloth | galleys and merchants trading spices and cloth in a Mediterranean port |
| ortacag-079 | 7 | Orta Çağ'da İpek Yolu | a long panorama of caravans from Chinese towns through deserts to Seljuk hans | a camel caravan crossing a high mountain pass on the Silk Road with snowy peaks |
| ortacag-080 | 7 | Altın Çağ Bağdat | panorama of a round city with libraries, markets, gardens and the Tigris | a great library hall in Baghdad with scholars reading among tall shelves |
| ortacag-084 | 7 | Selçuklu Başkenti | a grand city of turquoise domes, schools and gardens at sunset | a city of turquoise domes and gardens at sunset |
| ortacag-090 | 7 | Orta Çağ Gökbilim Gecesi | astronomers from many lands on an observatory roof measuring stars | a huge stone meridian arc in a moonlit observatory courtyard |
| ortacag-091 | 7 | Orta Çağ Dünyası | a grand finale with castles, caravans, junks, longships and domes joined by roads and seas | a walled harbor town at sunset with a castle, a domed hall and ships in the bay |

### Oyuncaklar ve Oyunlar

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| oyuncak-089 | 7 | Geleneksel Oyunlar Meydanı | a square full of traditional Turkish children's games at once | children seen from behind spinning tops on a village square |
| oyuncak-090 | 7 | Oyuncak Dünyası | a grand scene of toys of every kind coming together | a playroom with a tall cardboard castle and toy knights on a rug |

### Sevimli Dostlar

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| dostlar-068 | 6 | Büyük Piknik | all the friends together on a meadow with food and games | three friends flying a big kite on a meadow |
| dostlar-069 | 6 | Mevsimler Boyu Dostlar → **Bahar Yağmurunda Dostlar** | four panels of the friends in spring, summer, autumn and winter | the friends jumping in puddles in spring rain |
| dostlar-081 | 7 | Bahçede Bir Gün | a detailed garden with all the friends doing different things | a garden where two friends water flowers and one friend swings |
| dostlar-085 | 7 | Büyük Kutlama | all the friends celebrating with cake, music and confetti | three friends celebrating with a big cake and confetti |
| dostlar-086 | 7 | Dostlar Haritası | a picture map of the friends' village, forest, sea and cloud castle, no text | a picture map of the friends' little village by a river, no text |
| dostlar-087 | 7 | Mevsim Şenliği | the friends celebrating spring, summer, autumn and winter in one scene | the friends raking autumn leaves into a big pile |
| dostlar-088 | 7 | Sevimli Dostlar Albümü | a page of framed portraits of every friend character, no text | the friends posing together for one group photo on a bench |
| dostlar-090 | 7 | Dostlar Bahçe Partisi | a lantern-lit garden party with all the friends dancing | a lantern-lit garden party with four friends dancing |
| dostlar-091 | 7 | Sevimli Dostlar | a grand finale scene with every friend character together | four friends waving from a hilltop under a big tree at sunset |

### Su Altı

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| sualti-081 | 7 | Okyanus Katmanları | cutaway of ocean zones from the sunny surface to the dark deep with typical animals | a sperm whale diving down into deep blue water |
| sualti-085 | 7 | Ege Kıyısı: Üstü ve Altı | split view: white Aegean village and boats above, rocky reef with fish below | a shallow Aegean cove with clear water over sand and a school of fish |
| sualti-086 | 7 | Karadeniz Derinlikleri | Black Sea underwater scene with mussel beds, gobies, dolphins and an old wreck | a Black Sea mussel bed on rocks with gobies and two dolphins above |
| sualti-091 | 7 | Su Altı Dünyası | grand underwater scene combining reef, kelp, wreck, whales and divers, faces not visible | a manta ray gliding along a coral reef wall |

### Türk Mutfağı

| Kimlik | Kd. | Başlık | Eski konu | Yeni konu |
|---|---|---|---|---|
| mutfak-079 | 7 | Yedi Bölgenin Sofrası | a long table with famous dishes from every region of Turkey, no map or text | a long table with a few regional dishes: mantı, kebap, hamsi and baklava, no text |
| mutfak-085 | 7 | Sokak Lezzetleri Şenliği | a lively square with carts of simit, kumpir, corn and chestnuts | a simit cart and a roasted corn cart on a lively square |
| mutfak-089 | 7 | Güneydoğu Çarşısı | a stone bazaar with pistachio, peppers, coppersmiths and kebab grills | a stone bazaar with pistachio sacks and a coppersmith's shop |
| mutfak-091 | 7 | Türk Mutfağı | a grand finale scene of a festive table with dishes from all over Turkey | a big copper pot of pilaf being served at a long village feast table, guests seen from behind |
