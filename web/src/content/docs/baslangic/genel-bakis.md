---
title: Genel Bakış
description: PARS nedir, hangi özellikleri sunar?
---

PARS, Python altyapısını kullanan, tamamen Türkçe sözdizimli bir programlama
dilidir. Türkçe anahtar kelimeler ve hata mesajları sunarken arka planda
Python'un ekosistemini kullanır: mevcut Python kütüphaneleri PARS içinden
kullanılabilir.

## Özellikler

- Tamamen Türkçe sözdizimi (`eğer`, `fonksiyon`, `döndür`, `için` …)
- Python 3.10+ uyumluluğu ve tüm Python kütüphaneleri
- Türkçe hata mesajları ve ipuçları
- Etkileşimli REPL
- 35 modüllü Türkçe standart kütüphane
- `parskur` (pip yerine) ve `parspy` (python yerine)
- 33 örnek program

## Kısa bir örnek

```pars
fonksiyon selamla(isim):
    döndür f"Merhaba, {isim}!"

için kisi içinde ["Dünya", "PARS"]:
    yaz(selamla(kisi))
```

## Neden Türkçe?

Programlama öğrenirken yabancı dil yükü azalır: değişken, koşul ve döngü
kavramları kendi dilinde okunur. PARS bunu yaparken Python'un gücünü korur.

## Çalıştırma yolları

- `pars dosya.pars` - dosyayı çalıştır
- `pars -g` - etkileşimli mod (REPL)
- `pars -çevir dosya.pars` - Python karşılığını göster
- `pars --denetle dosya.pars` - tip denetimi (kodu çalıştırmaz)

## Nereye bakmalı?

- [İlk Program](/Pars/baslangic/ilk-program/) - ilk dosyanı çalıştır
- [Hızlı Başlangıç](/Pars/hizli-baslangic/) - sözdizimi özeti
- [Standart Kütüphane](/Pars/basvuru/standart-kutuphane/) - 35 Türkçe modül
