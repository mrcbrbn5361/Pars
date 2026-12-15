---
title: Hızlı Başlangıç ve Sözdizimi Özeti
description: 3 dakikada PARS kurulumu ve temel sözdizimi.
---

Yeni başlayanlar için: kur, çalıştır, temel sözdizimini tek bakışta gör.

## 1. Kurulum

```bash
pip install pars-turkce-dil
pars --sürüm
```

## 2. İlk program

```pars
yaz("Merhaba, Dünya!")
```

```bash
pars merhaba.pars
```

## 3. Temel sözdizimi

### Değişkenler ve tipler

```pars
isim = "PARS"
yas = 3
aktif = doğru
liste = [1, 2, 3]
sozluk = {"ad": isim, "yas": yas}
```

### Koşullar

```pars
eğer yas >= 18:
    yaz("Yetişkin")
yoksa yas >= 13:
    yaz("Genç")
değilse:
    yaz("Çocuk")
```

### Döngüler

```pars
için i içinde aralık(3):
    yaz(i)

sayac = 0
iken sayac < 3:
    sayac += 1
```

### Fonksiyonlar

```pars
fonksiyon topla(a, b=1):
    döndür a + b

yaz(topla(2, 3))
```

### Sınıflar

```pars
sınıf Kisi:
    fonksiyon __init__(öz, ad):
        öz.ad = ad

    fonksiyon selamla(öz):
        döndür f"Merhaba, {öz.ad}!"
```

### Eşleştirme (`match/case`)

```pars
eşleş değer:
    kalıp 1:
        yaz("bir")
    kalıp [a, b]:
        yaz(f"iki eleman: {a}, {b}")
    kalıp _:
        yaz("başka")
```

### Üreteçler

```pars
fonksiyon sayılar():
    ver 1
    ver 2

fonksiyon kopyala(kaynak):
    verden kaynak
```

### Şablon dizesi (Python 3.14+)

```pars
isim = "PARS"
yaz(ş"Merhaba {isim}")
```

### Tembel içe aktarma (Python 3.15+)

```pars
tembel içe_aktar matematik
den_aktar matematik tembel içe_aktar faktoriyel
```

### Python köprüsü

```pars
içe_aktar köprü
istek = köprü.bagla("requests")
yanit = istek.get("https://ornek.com")
yaz(yanit.status_code)
```

## 4. Komut satırı

```bash
pars dosya.pars          # çalıştır
pars -g                  # etkileşimli mod
pars -çevir dosya.pars   # Python karşılığı
pars -kontrol dosya.pars # sözdizimi kontrolü
parskur yükle requests   # paket yükle
```

## 5. Kütüphane yaz

```bash
pars yeni benim-kutuphanem --kutuphane
```

ASCII alternatifler (`eger`, `icin`, `degilse` …) da geçerlidir; birincil yazım
Türkçe karakterli olandır.

## 6. Sonraki adımlar

- [Dile Genel Bakış](/Pars/baslangic/genel-bakis/) - dilin yapısı ve tasarımı
- [İlk Program](/Pars/baslangic/ilk-program/) - dosya uzantıları ve çalıştırma
- [Kurulum](/Pars/nasil-yapilir/kurulum/) - pip ve parskur seçenekleri
- [Etkileşimli Mod (REPL)](/Pars/nasil-yapilir/repl/) - satır satır deneme
- [Komutlar](/Pars/komutlar/) - tüm CLI komutları
