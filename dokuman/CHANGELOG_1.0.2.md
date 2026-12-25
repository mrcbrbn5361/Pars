# PARS 1.0.2 Sürüm Notları

**Sürüm tarihi:** 2026-12-07

Kurulum: `pip install pars-turkce-dil==1.0.2`

## Eklenen

- `pars goster <dosya.pars>` komutu (`-p` uyumlu).
- `parskur` için yerel indeks desteği: `--indeks`, `--ek-indeks`,
  `parskur indeks`, `parskur yayınla`.

## Değişen

- Türkçe-birincil komut yüzeyi: `--giris`, `--surum`, `--yardim`.
- Paketleme metadata'sı tek kaynağa taşındı; SPDX lisans ifadesi.

## Düzeltilen

- Windows'ta metin dosyalarında varsayılan kodlama artık UTF-8.
- flake8 hataları (W504/E741/E302) ve CI uyumsuzlukları.
- Depoda izlenen geçici `.txt` dosyası kaldırıldı; `.flake8` yapılandırması eklendi.
