# PARS 1.0.7 Sürüm Notları

**Sürüm tarihi:** 2026-12-25

Kurulum: `pip install pars-turkce-dil==1.0.7`

> **Sürüm türü:** Uyumluluk doğrulama ve test sürümü. 1.0.7'de yeni dil
> özelliği eklenmedi; 1.0.6'da gelen Türkçe/Unicode çekirdek ve sürüme bağlı
> sözdizimi korunur, Python 3.10–3.15 çalışma zamanı test setiyle doğrulanır
> (Python 3.0–3.9 için çalışma zamanı desteği yoktur).

## Eklenen

- `testler/test_python_uyumluluk.py`: Python 3.10–3.15 uyumluluk test seti.
  Sürüm aralığı ve `requires-python` denetimi; PEP 654 (`hariç*` → `except*`,
  çalışma zamanı 3.11+), PEP 695 (`fonksiyon f[T]`, `tip Sayi = int` AST ve
  çalışma zamanı 3.12+), PEP 750 (`ş"..."` → `t"..."`, çalışma zamanı 3.14+,
  öncesi derleme `SyntaxError`), PEP 758 (`hariç A, B:` → `except A, B:`;
  parantezli biçim her sürümde, parantezsiz çalışma zamanı 3.14+) ve PEP 810
  (`tembel içe_aktar` → `lazy import`, çalışma zamanı 3.15+) çeviri/AST ve
  sürüm koşullu çalışma zamanı testleri. Türkçe harf dönüşümleri, 58 harflik
  alfabe, NFC/NFD normalizasyonu, kimlik doğrulama, anahtar kelime çevirisi,
  Türkçe dosya adı/yorum denetimi, Türkçe hata mesajı ve satır sonu
  determinizmi testleri.
- `dokuman/PARS_1.0.7_UYARLAMA_PLANI.md`: Python 3.10–3.15 çalışma zamanı
  hedefi, doğru PEP 654/695/750/758/810 tanımları, sürüm tablosu, test ve
  doğrulama stratejisi, uygulama aşamaları ve risk planı.
- Sürüm notları: `dokuman/CHANGELOG_1.0.7.md`.

## Değişen

- `pars/__init__.py` içindeki `__version__` **1.0.7**'ye yükseltildi.
- `vscode-uzantisi/package.json` sürümü **1.0.7**'ye eşitlendi;
  `.autopilot/VERSION.json`, `STATE.json` ve `ROADMAP.json` sürüm alanları
  mevcut **1.0.7**, hedef/sonraki **1.0.8** (9-devri) olarak güncellendi.
- `CHANGELOG.md` içine `[1.0.7]` girişi eklendi; sürüm notları
  `dokuman/CHANGELOG_1.0.0.md`–`CHANGELOG_1.0.7.md` olarak ayrı dosyalarda
  düzenlendi.
- Web sitesi sürüm etiketleri **1.0.7**'ye, standart kütüphane sayısı **35
  modül**e güncellendi; sürüm geçmişine 1.0.0, 1.0.6 ve 1.0.7 eklendi.

## Bilinen sınırlar

- 1.0.7'de yeni dil özelliği veya çalışma zamanı değişikliği yoktur.
- PEP 654/695/750/758/810 desteği 1.0.6'da eklenen çeviri/AST katmanıyla
  sınırlıdır; `hariç*`, `fonksiyon f[T]`, `ş"..."`, `hariç A, B:` ve
  `tembel içe_aktar` çalışma zamanı davranışı kullanılan Python sürümüne
  bağlıdır; `tip Sayi = int` yalnız AST/`pars --denetle` katmanındadır.
- Uyumluluk testleri PARS çeviricisinin her PEP biçimini tüm Python
  sürümlerinde çalıştırdığını garanti etmez; CI matrisi sistem Python
  3.10–3.15 üzerinde koşar, Python 3.0–3.9 ortamları ayrıca doğrulanmalıdır.

Tam giriş: [CHANGELOG.md — [1.0.7]](../CHANGELOG.md).
Sürüm politikası: [PARS_SURUM_POLITIKASI.md](PARS_SURUM_POLITIKASI.md).
