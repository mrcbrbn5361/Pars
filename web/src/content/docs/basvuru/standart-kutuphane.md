---
title: Standart Kütüphane
description: PARS'ın 35 Türkçe standart modülü ve dinamik köprü.
---

PARS, Türkçe adlarla 35 standart modül sunar:

`matematik`, `istatistik`, `metin`, `liste`, `koleksiyonlar`,
`yinelenebilirler`, `fonksiyonel`, `dosya`, `yol`, `zaman`, `takvim`,
`sistem`, `isletim`, `surec`, `iplik`, `gunluk`, `rastgele`, `sifreleme`,
`sikistirma`, `sayi`, `kopya`, `veri`, `veri_siniflari`, `ag`, `veritabani`,
`arguman`, `deneme`, `kopru`, `ikili_arama`, `islemci`, `karmasik`, `kesir`,
`oncelikli_kuyruk`, `ondalik`, `türkçe` (`turkce`).

`türkçe` (`turkce`) modülü Türkçe/Unicode yardımcılarını sunar:
`küçük_harf`/`kucuk_harf`, `büyük_harf`/`buyuk_harf`,
`başlık_harf`/`baslik_harf`, `kimlik_doğrula`/`kimlik_dogrula`,
`python_kimlik_doğrula`/`python_kimlik_dogrula`, `nfc_olmayanlar`,
`normalizasyon_cekismeleri`, `harfler()`, `kucuk_harfler()` ve
`buyuk_harfler()`; `lower`/`upper` köprü takma adları da bulunur.

## Örnek

```pars
içe_aktar matematik
içe_aktar koleksiyonlar
içe_aktar türkçe

yaz(matematik.asal_mi(97))
yaz(koleksiyonlar.en_sik("pars gibi pars"))
yaz(türkçe.küçük_harf("İSTANBUL"))
```

## Otomatik dinamik çeviri köprüsü

Türkçe standart modüllerin yanında tüm genel Python standart modülleri
(Windows'ta 169 modül) de dinamik köprüden yüklenir. Modül adı Türkçe
olmasa bile fonksiyon ve metotların Türkçe karşılıklarını dener;
orijinal İngilizce adlar korunur:

```pars
içe_aktar json
yaz(json.dumps({'ad': 'PARS'}))
```

## Ayrıntılı liste

Her modülün fonksiyonları için depodaki
[`dokuman/STANDART_KUTUPHANE.md`](https://github.com/mrcbrbn5361/Pars/blob/main/dokuman/STANDART_KUTUPHANE.md)
dosyasına bak.
