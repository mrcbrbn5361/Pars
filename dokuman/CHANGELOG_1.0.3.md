# PARS 1.0.3 Sürüm Notları

**Sürüm tarihi:** 2026-12-10

Kurulum: `pip install pars-turkce-dil==1.0.3`

## Eklenen

- Python 3.15 `tembel içe_aktar` (lazy import) sözdizimi desteği ve CI 3.15 matrisi.
- Web sitesinde kullanıcı odaklı `/hizli-baslangic/` sayfası ve Diátaxis URL mimarisi (`/ogreticiler/`, `/nasil-yapilir/`, `/basvuru/`, `/aciklamalar/`).
- Paket indeksi için `onaylandi` etiketiyle tetiklenen otomatik manifest PR otomasyonu.
- 460 birim test ve %81 test kapsamı.
- Türkçe metot takma adları köprüsü (`.ekle`, `.böl`, `.kırp`, `.anahtarlar` vb.).
- `pars yeni <ad> --kutuphane`: yayınlanabilir PARS kütüphanesi iskeleti
  (`__init__.pars`, `pyproject.toml`, test, README).
- `parskur ara` artık ayarlı paket indeksinde arıyor (indeks yoksa yüklü
  paketlere geri düşer).
- Türkçe `match/case`: `eşleş` ve `kalıp` anahtar kelimeleri
  (varsayılan dal için `kalıp _`).
- 28 standart modül için duman testleri.
- GitHub Issues ve Discussions kanalları; hata/özellik şablonları.
- `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`.
- Sürüm politikası: [`SURUM_POLITIKASI.md`](SURUM_POLITIKASI.md).

## Değişen

- Sürüm artık tek kaynaktan (`pars/__init__.py`) okunuyor.
- PyPI yayını Trusted Publishing (OIDC) kullanıyor; API token'ı gerekmiyor.
- REPL banner ve hızlı başvuru metinleri Türkçe karakterlerle yazıldı.
- CI'da kapsam eşiği (%55) ve Python 3.14 testleri.

## Düzeltilen

- `.pars` içe aktarma kancası CLI başlangıcında ve `pars` paketi yüklenirken otomatik kurulur; paket içindeki kardeş `.pars` modülleri bulunur.
- `pars yeni --kutuphane` iskeletinde `__init__.py`, `.pars` yükleyicisini devreye sokar.
- Windows `cp1254` konsolunda `UnicodeEncodeError` yerine güvenli UTF-8 çıktı (`errors="replace"`).
- REPL'de `icin`/`eger` gibi ASCII yazımların birincil görünmesi.

## Planlanan

- Kalan 1.0.3 maddeleri: [`SURUM_1.0.3_PLANI.md`](SURUM_1.0.3_PLANI.md)
