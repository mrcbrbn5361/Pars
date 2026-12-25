# PARS Standart Kütüphane Kataloğu

> Modül sayısı ve adları doğrudan
> [`.autopilot/INVENTORY.json`](../.autopilot/INVENTORY.json) →
> `standart_kutuphane` ve [`pars/standart/__init__.py`](../pars/standart/__init__.py)
> üzerinden okunmuştur: **35 Türkçe standart modül**, `pars.standart.__all__`
> dışa aktarımında **35 ad**, dinamik köprü **açık**
> (`pars.cekirdek.dinamik_kopru`). 35. modül 1.0.6 ile eklenmiştir; önceki
> sürümlerde modül sayısı 34 idi. Ayrıntılı üye listeleri için
> [`STANDART_KUTUPHANE.md`](STANDART_KUTUPHANE.md) bakın.

## 1. 35 modül (alfabetik)

| # | Modül | # | Modül | # | Modül |
| --- | --- | --- | --- | --- | --- |
| 1 | `ag` | 2 | `arguman` | 3 | `deneme` |
| 4 | `dosya` | 5 | `fonksiyonel` | 6 | `gunluk` |
| 7 | `ikili_arama` | 8 | `iplik` | 9 | `islemci` |
| 10 | `isletim` | 11 | `istatistik` | 12 | `karmasik` |
| 13 | `kesir` | 14 | `koleksiyonlar` | 15 | `kopru` |
| 16 | `kopya` | 17 | `liste` | 18 | `matematik` |
| 19 | `metin` | 20 | `oncelikli_kuyruk` | 21 | `ondalik` |
| 22 | `rastgele` | 23 | `sayi` | 24 | `sifreleme` |
| 25 | `sikistirma` | 26 | `sistem` | 27 | `surec` |
| 28 | `takvim` | 29 | **`türkçe`** (`turkce`) | 30 | `veri` |
| 31 | `veri_siniflari` | 32 | `veritabani` | 33 | `yinelenebilirler` |
| 34 | `yol` | 35 | `zaman` | | |

> 1.0.6 ile eklenen **35. modül `türkçe`** (dosya: `pars.standart.turkce`)
> 29 harfli Türk alfabesi, Türkçe harf dönüşümleri ve Unicode kimlik
> yardımcılarını sunar. API referansı: [`TURKCE_API.md`](TURKCE_API.md),
> kurallar: [`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md).

`pars.standart.__all__` içindeki dışa aktarım adı `turkce` (ASCII),
`tanimli_adlar` içinde `türkçe` yer alır; `pars/cekirdek/yurutucu.py`
`STANDART_MODULLER` kaydı `('türkçe', 'turkce', 'pars.standart.turkce')`
biçimindedir. PARS kaynağında her iki yazım kabul edilir:

```pars
içe_aktar türkçe
yaz(türkçe.harfler())                # abcçdefgğhıijklmnoöprsştuüvyzABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ
yaz(türkçe.başlık("istanbul ışık"))  # İstanbul Işık
yaz(türkçe.küçük_harf("İSTANBUL"))   # istanbul
yaz(türkçe.büyük_harf("ışık"))       # IŞIK
yaz(türkçe.lower("İ"))               # i  (köprü takma adı)
yaz(türkçe.upper("i"))               # İ  (köprü takma adı)
yaz(türkçe.kucuk_harf("IŞIK"))       # ışık (ASCII üye adı)

# ASCII içe aktarma ve içe aktarılan adla kullanım
içe_aktar turkce olarak t2
yaz(t2.buyuk_harf("ışık"))           # IŞIK

den_aktar türkçe içe_aktar büyük_harf
yaz(büyük_harf("ışık"))               # IŞIK
```

> **Köprü takma adları:** `METOT_ESLEME` noktalı `küçük_harf`/`büyük_harf`
> çağrılarını `lower`/`upper`'a çevirir; bu nedenle modülde
> `lower = kucuk_harf` ve `upper = buyuk_harf` takma adları tanımlıdır
> (`pars/standart/turkce.py`, `__all__` içinde). Noktalı Türkçe çağrılar
> `türkçe.küçük_harf("İSTANBUL")` → `istanbul` ve
> `türkçe.büyük_harf("ışık")` → `IŞIK` doğru sonuç verir. Metin
> metotlarında `"I".küçük_harf()` → `i` (Python `lower()` davranışı)
> korunur. Ayrıntılar: [`TURKCE_API.md`](TURKCE_API.md).

## 2. Yükleme ve çalışma zamanı kaydı

[`pars/cekirdek/yurutucu.py`](../pars/cekirdek/yurutucu.py) içindeki
`STANDART_MODULLER` Türkçe adları Python modül yollarına bağlar. PARS'ta
`içe_aktar <modül>` ile veya ad alanında hazır olarak kullanılabilirler.
Üye işlevlerin ayrıntılı listesi ve örnekleri için
[`STANDART_KUTUPHANE.md`](STANDART_KUTUPHANE.md) kaynağına bakın.

## 3. Dinamik Python standart kütüphane köprüsü

`pars.cekirdek.dinamik_kopru`, elle yazılmış 35 modülün dışındaki genel
Python standart modüllerine Türkçe vekil sunar; envanterde **50 Türkçe /
İngilizce üye adı eşlemesi** kayıtlıdır (`oku`↔`read`, `yaz`↔`write`,
`simdi`↔`now` vb.). Bu köprü sayesinde PARS'a özel sarmalayıcı yazılmamış
modüller de Türkçe adlarla erişilebilir; kapsam oranı bir **eşleme envanteri**
olup tam Python stdlib kapsamı iddiası değildir
([`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md)).

```pars
içe_aktar pathlib
yaz(pathlib.Path(".").mutlak_yol())
```

> Dinamik köprü, Türkçe yerleşik ad çakışmalarını gidermek için çalışma
> zamanı çözümleme kullanır; çekirdek kimlik standardı
> [`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md) içinde tanımlıdır.

## 4. Harici paketlerle ilişki

Standart kütüphane PARS ile birlikte gelir; PyPI/Harici paketler için
`parskur` ve `içe_aktar`/`modül_al` kullanılır. Bkz.
[`PARS_PAKET_YONETICISI.md`](PARS_PAKET_YONETICISI.md) ve
[`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md) (15 kategori / 75 paketlik
başlangıç kataloğu). Yol haritasındaki 14. aşama standart kütüphane
derinliğini, 15. aşama harici paket uyumunu kapsar
([`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md)). 1.0.6 yayın prosedürü ve
koşullu yayın yetkisi: [`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md).
