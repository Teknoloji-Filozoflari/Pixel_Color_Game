# Dünya Mutfağı: kategori planı ve yayın adımları

Paket: `cat-mutfak` · Kaynak: `packaging/sources/mutfak/` · Durum: **plan, istemler, çeviriler ve mağaza
bağlantısı hazır; görseller bekleniyor.**

## Kapsam ve sınır kuralı

Dünya Mutfağı farklı ülkelerin yemeklerini ve sofra geleneklerini kapsar. Her kademede Türk mutfağından da örnekler bulunur. 091 daima Türk Mutfağı başlıklı köy sofrasıdır (1920×1080).

**TÜRKİYE** ile sınır: şehir ve yer manzaraları orada; burada yemek, sofra ve mutfak. **Meslekler** ile
sınır: fırıncı ve aşçı mesleği orada; burada yemeğin kendisi. TÜRK MOTİFLERİ'ndeki "Baklava" motifiyle
karışmasın diye başlık "Fıstıklı Baklava" oldu.

## İçerik planı (91 = 7 kademe × 13)

| Kademe | Başlıklar |
|---|---|
| 1 Çok Kolay | Margherita Pizza, Onigiri, Taco, Kruvasan, Simit, Samosa, Pretzel, Pastel de Nata, Hamburger, Fıstıklı Baklava, Baozi, Belçika Waffle’ı, Fas Tacini |
| 2 Kolay | Nigiri, Menemen, Gazpacho, Churros, Kimbap, Arepa, Falafel, Künefe, Brigadeiro, Bánh Mì, Cannoli, Dango, Coxinha |
| 3 Kolay-Orta | Bibimbap, Pad Thai, Pierogi, Masala Dosa, Yufka Açmak, Ceviche, Haçapuri, Ramen, Shakshuka, Jollof, Kumpir, Mangolu Yapışkan Pirinç, Pavlova |
| 4 Orta | Paella, Pão de Queijo, Fondue, Karadeniz Sofrası, Phở, Injera, Smørrebrød, Malva Pudingi, Okonomiyaki, Koshari, Erişte Kurutma, Borş Çorbası, Halo-Halo |
| 5 Orta-Zor | Dim Sum, Biryani, İftar Sofrası, Ratatouille, Laksa, Feijoada, Pelmeni, Ajiaco, Khao Soi, Tatlıcı Vitrini, Moussaka, Nasi Goreng, Alfajores |
| 6 Zor | Pastilla, Ramazan Pidesi Sırası, Gỏi Cuốn, Couscous, Tteokbokki, Piernik, Pachamanca, Konak Mutfağı, Poke, Gado-Gado, Kottu Roti, Strudel, Moqueca |
| 7 Uzman | Thali, Suşi, Tamales, Özbek Pilavı, Saray Mutfağı, Hot Pot, Gelato, Meze Sofrası, Asado, Kaiseki, Rijsttafel, Istakozlu Sandviç, Türk Mutfağı |

Alt temalar (etiket sayısı): yöresel 20, tatlı 14, sokak lezzeti 11, ekmek 10, içecek 10, aile 10, kahvaltı 7, bayram 7, ana yemek 6, pazar 6, zeytinyağlı 5, kebap 4, deniz 4, çorba 1.
Planın tamamı İngilizce konu cümlesi ve beş dilde başlıkla `content.json` içindedir.

## Kategoriye özel kurallar (`prompt_block`)

- Marka, ambalaj, tabela, logo ve okunur yazı yok. "İskender" adı tescilli olduğu için kullanılmadı.
- Yemekler gerçek biçim ve renkleriyle, iştah açıcı çizilir; alkol yok.
- İnsanlar küçük, genel ya da arkadan; yakın planda yalnız eller görünür.

## Görseller gelince

Adımlar [Su Altı](SU-ALTI.md#görseller-gelince-yayın-adımları) ile aynıdır; yalnız klasör
`packaging/sources/mutfak/` ve paket `cat-mutfak` olur. Akış `tests/test_sualti.py` ile provalıdır.

## Çeviri notu

Başlıkların İngilizce, Azerbaycanca, İspanyolca ve Rusça karşılıkları bu planda yazıldı. Ana dili bu
diller olan biri gözden geçirmedi. Faz 5'teki çeviri incelemesinde kontrol edilmeli.
