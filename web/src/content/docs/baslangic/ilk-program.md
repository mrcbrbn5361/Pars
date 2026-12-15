---
title: İlk Program
description: İlk PARS programını yaz ve çalıştır.
---

## merhaba.pars

```pars
# merhaba.pars
yaz("Merhaba, Dünya!")

isim = girdial("Adın ne? ")
yaz(f"Hoş geldin, {isim}!")
```

Çalıştırmak için:

```bash
pars merhaba.pars
```

`yaz` ekrana yazdırır, `girdial` kullanıcıdan satır okur, `f"..."` şablon
dizesidir.

## Dosya uzantıları

- `.pars` - önerilen uzantı
- `.prs` - eski uzantı, geriye dönük uyumluluk için çalışır
- `.kolay` - Kolay PARS eğitim dosyaları
- `.py` - Python dosyaları da `pars` ile çalıştırılabilir

## Kodu incelemek

```bash
pars -çevir merhaba.pars    # Python karşılığını göster
pars -kontrol merhaba.pars  # sözdizimi kontrolü
pars --denetle merhaba.pars # tip ve anlambilim denetimi (kodu çalıştırmaz)
pars göster merhaba.pars    # çalıştır + Python kodunu göster
```

## Sonraki adım

- [Etkileşimli Mod (REPL)](/Pars/nasil-yapilir/repl/) - satır satır dene
- [Dile Genel Bakış](/Pars/baslangic/genel-bakis/) - dilin özellikleri
- [Hızlı Başlangıç](/Pars/hizli-baslangic/) - sözdizimi özeti
