---
title: Operatörler ve Değerler
description: Mantıksal operatörler, sabit değerler ve üçlü koşul.
---

## Mantıksal operatörler

| PARS | Python |
|---|---|
| `ve` | `and` |
| `veya` | `or` |
| `değil` / `degil` | `not` |

## Değerler

| PARS | Python |
|---|---|
| `doğru` / `dogru` | `True` |
| `yanlış` / `yanlis` | `False` |
| `yok` | `None` |

## Üyelik ve kimlik

| PARS | Python | Açıklama |
|---|---|---|
| `içinde` / `içindedir` | `in` | Üyelik testi |
| `dır` / `özdeş` | `is` | Kimlik testi |

## Üçlü koşul

Python'daki `a if koşul else b` yapısının PARS karşılığı:

```pars
durum = "çift" eğer sayı % 2 == 0 değilse "tek"
```

## Karşılaştırma ve aritmetik

`+ - * / // % ** == != < > <= >=` operatörleri Python ile aynıdır.
Bit düzeyi operatörler (`& | ^ ~ << >>`) de doğrudan kullanılır.

## Örnek

```pars
sayılar = [1, 2, 3]
eğer 2 içinde sayılar:
    yaz("listede var")

a = [1, 2]
b = a
yaz(a dır b)   # doğru: aynı nesne
yaz(5 & 3)     # 1
```
