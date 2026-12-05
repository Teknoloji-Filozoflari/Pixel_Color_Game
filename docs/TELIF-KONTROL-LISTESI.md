# Telif ve içerik kontrol listesi

Her yeni görsel ve her yeni kategori yayımlanmadan önce bu liste doldurulur. Liste hukuki onay
değildir; amacı bilinen riskleri yayından önce yakalamaktır. Kaynak ve köken bilgisi
[TELIF-VE-YAYIN-NOTU.md](../TELIF-VE-YAYIN-NOTU.md) içinde tutulur.

## A. Üretimden önce (istem)

- [ ] İstem `tools/content/pipeline.py prompts` ile ana şablondan üretildi; yasak listesi silinmedi.
- [ ] `subject` gerçek bir kişiyi, ünlüyü, markayı, ürünü, kulübü, takımı veya ligi adıyla anmıyor.
- [ ] Film, dizi, çizgi film, kitap, oyun veya maskot karakteri istenmiyor (kamu malı masal ve mitoloji
      figürleri serbest, ama belirli bir filmin veya çizerin yorumuna benzetilmez).
- [ ] "… tarzında" ile yaşayan veya telif koruması süren bir sanatçının üslubu istenmiyor.
- [ ] Belirli bir tablonun, fotoğrafın, afişin veya illüstrasyonun kopyası istenmiyor.
- [ ] Gerçek yapılar (Harikalar gibi) genel görünümleriyle çiziliyor; korumalı bir aydınlatma
      gösterisi, reklam panosu veya tabela yazısı yok.

## B. Üretimden sonra (her PNG)

- [ ] Görselde harf, rakam, imza, filigran, logo, bayrak üzerinde amblem veya tabela yazısı yok
      (küçültmeden önce tam boyutta bakıldı).
- [ ] Tanınabilir gerçek bir yüz yok; insan figürleri genel ve kimliksiz.
- [ ] Bilinen bir karaktere, maskota veya ticari ürüne (araç markası ızgarası, ayakkabı logosu, forma
      deseni gibi) benzemiyor.
- [ ] Var olan bir eserin kompozisyonunu birebir tekrar etmiyor (tersine görsel aramayla kontrol
      edilebilir; yapılmadıysa "yapılmadı" diye not et).
- [ ] Şiddet, korku ve çıplaklık içermiyor; çocuklar için uygun.
- [ ] `content.json` → `note.tool` (araç adı), `note.date` ve elle düzeltme yapıldıysa `note.edited: true`
      yazıldı. İstem dosyası saklandı ve `prompt_sha256` eklendi.

## C. Meta veri

- [ ] Beş dilde başlık var (`pipeline.py check` geçiyor).
- [ ] Başlık marka veya kişi adı içermiyor (gerçek yapı ve yer adları serbest).
- [ ] Bilgi kartı varsa her iddianın https kaynağı ve kontrol tarihi var; kaynaksız iddia yok.

## D. Yayından önce (kategori)

- [ ] `pipeline.py build` raporunda elenen yok veya elenenler çıkarıldı.
- [ ] `tools/validate_category.py "<Kategori>"` hatasız.
- [ ] TELIF-VE-YAYIN-NOTU.md köken tablosuna kategori, görsel sayısı ve üretim yolu (YZ aracı,
      programatik, elle çizim) eklendi; ASSETS_LICENSE.md toplamı güncellendi.
- [ ] Mağaza açıklaması yapay zekâ kullanımını gizlemiyor.

## E. Mağaza beyanları (Faz 7'de güncel belgeden yeniden kontrol edilecek)

- **Flathub** (kontrol: 5 Aralık 2026, kaynak: [flathub-infra/documentation, 02-requirements.md
  "Generative AI policy"](https://github.com/flathub-infra/documentation/blob/main/docs/02-for-app-authors/02-requirements.md#generative-ai-policy)):
  - Uygulamada veya paketinde yer alan YZ ile üretilmiş kod, belge, paketleme ve "diğer materyal"
    beyan edilmelidir. Beyan, etkilenen kısımları ve yaklaşık kapsamı göstermelidir.
  - **Flathub manifesti YZ ile üretilmiş veya YZ destekli içerik içeremez**; beyan bu yasağı kaldırmaz.
  - YZ araçları veya ajanları Flathub gönderim PR'ını açamaz ya da otomatikleştiremez. Commit mesajı,
    açıklama ve yanıtları da yazamaz.
  - Beyanın nerede yapılacağı (PR, metainfo alanı vb.) belgede yazmıyor: **doğrulanamadı**.
  - Belgede görseller ayrıca anılmıyor; görseller "diğer materyal" kapsamında beyan edilmeli.
- **Snap Store:** YZ içerik beyanına dair resmî bir kural bulunamadı (snapcraft.io ve forum
  araması, 5 Aralık 2026): **doğrulanamadı**. Faz 7'de yeniden aranacak.
