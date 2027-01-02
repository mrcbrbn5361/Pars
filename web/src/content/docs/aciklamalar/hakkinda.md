---
title: Hakkında
description: PARS projesi, lisans ve iletişim.
---

## PARS nedir?

PARS, Türkçe sözdizimli bir programlama dilidir. Python altyapısını kullanır:
Türkçe anahtar kelimeler Python koduna çevrilir ve çalıştırılır. Böylece dil,
Python ekosisteminin tamamına erişir.

1.0.4 ile birlikte saf C11 ile yazılmış bağımsız bir derleyici çekirdeği
(`parsc/`) de bulunur: PARS kodu C11'e çevrilip yerel bir ikiliye
derlenebilir (`pars derle dosya.pars --native`).

## Sürümler

- **1.0.8** — `bölüm_kalan`, `ön_eki_kaldır` ve `son_eki_kaldır` eklendi.
  Etkileşimli konsol Türkçe metot köprüsünü kullanır. Linux’ta Python 3.10–3.15
  çalışma zamanları doğrulandı.

- **1.0.7** (2026-12-25) — Python 3.10–3.15 uyumluluk doğrulama test seti
  (`testler/test_python_uyumluluk.py`, PEP 654/695/750/758/810 çeviri/AST ve
  sürüm koşullu çalışma zamanı testleri ile Türkçe harf/Unicode testleri) ve
  `dokuman/PARS_1.0.7_UYARLAMA_PLANI.md`; yeni dil özelliği eklemeyen
  doğrulama ve test sürümü (Python 3.0–3.9 çalışma zamanı desteklenmez).

- **1.0.6** (2026-12-25) — Türkçe/Unicode çekirdek (29+29 harf, NFC/NFD),
  35. standart modül `türkçe`/`turkce`, tokenizer'da birleşik işaret desteği,
  125 yerleşik ve 25 metot eşlemesi; sürüme bağlı sözdizimi (`hariç*`,
  `fonksiyon f[T]`, `ş"..."`, `tembel içe_aktar`, `hariç A, B:`), otopilot
  altyapısı ve CPython 3.0–3.15 API kataloğu.

- **1.0.5** (2026) — Gölge AST/tip altyapısı, UTF-8 temeli ve kendi kendini güncelleme sistemi (`pars güncelle`).

- **1.0.4** (2026) — parsc saf C11 derleyici çekirdeği (fonksiyonlar, metin/liste,
  döngüler, `pars derle --native`); test ve kapsam artışı.

- **1.0.3** (2026) — Tam Türkçe sözdizimi ve metot köprüsü (`.ekle`, `.böl`, `.kırp`, `.anahtarlar` vb.), `eşleş`/`kalıp`, `verden`, tembel `içe_aktar`; otomatik `.pars` içe aktarma kancası, `pars yeni --kutuphane` iskeleti, boşluk/Türkçe karakterli dizin taşınabilirliği, Windows konsol UTF-8 koruması ve 460 birim test; `python -m pars` girişi, `parskur --yardım/--sürüm` ve AST tabanlı `.ekle()` köprüsü.

- **1.0.2** (2026-12-07) — Türkçe komut yüzeyi, paketleme ve CI düzeltmeleri
- **1.0.1** (2026-12-07) — `parskur`, `parspip`, `parspy`, `parskopru` komutları, standart kütüphane 10 → 28 modül ve köprü sistemi
- **1.0.0** (2026-12-07) — Türkçe programlama dilinin ilk sürümü: Türkçe sözdizimi, hata mesajları, REPL, ilk 10 standart modül, VS Code eklentisi ve dokümantasyon

Sürüm notları: [`CHANGELOG.md`](https://github.com/mrcbrbn5361/Pars/blob/main/CHANGELOG.md)

## Geliştirici

Miraç Birben ([mrcbrbn5361](https://github.com/mrcbrbn5361)) tarafından
geliştirilmektedir. Proje daha önce [Omerfaruk-aydn/Pars](https://github.com/Omerfaruk-aydn/Pars)
altında başlatılmıştı; bakımı şu anda bu depoda sürüyor.

## Lisans

MIT Lisansı — özgürce kullan, değiştir ve dağıt.

## İletişim

- GitHub: [mrcbrbn5361/Pars](https://github.com/mrcbrbn5361/Pars/issues)
- E-posta: `miracbirben@gmail.com`
