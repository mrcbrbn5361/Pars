---
title: Kurulum
description: PARS'ı pip veya parskur ile kur.
---

## Gereksinimler

- Python 3.10 veya üzeri
- Windows, Linux veya macOS

## pip ile kurulum

```bash
pip install pars-turkce-dil
```

Sanal ortam kullanmak istersen:

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # Linux/macOS
pip install pars-turkce-dil
```

## parskur ile kurulum

`parskur`, pip'in Türkçe arayüzüdür:

```bash
parskur yükle pars-turkce-dil
```

Yerel PARS Paket İndeksi'nden kurmak için:

```bash
parskur yükle pars-turkce-dil --indeks http://localhost:8080/simple/
```

## Kurulumu doğrula

```bash
pars --sürüm
```

Sürüm numarası görünüyorsa hazırsın. `pars -h` tüm komutları listeler.

## Güncelleme

```bash
pars güncelle             # PARS'ın kendisini güncelle
pars güncelle --kontrol-et # yalnızca yeni sürüm var mı bildir
```

## Sonraki adım

[İlk Program](/Pars/baslangic/ilk-program/) sayfasına geç.
