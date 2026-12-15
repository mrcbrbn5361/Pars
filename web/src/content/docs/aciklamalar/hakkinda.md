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

- **1.0.5** (2026) — Gölge AST/tip altyapısı, UTF-8 temeli ve kendi kendini güncelleme sistemi (`pars güncelle`).

- **1.0.4** (2026) — parsc saf C11 derleyici çekirdeği (fonksiyonlar, metin/liste,
  döngüler, `pars derle --native`); test ve kapsam artışı.

- **1.0.3** (2026) — Tam Türkçe sözdizimi ve metot köprüsü (`.ekle`, `.böl`, `.kırp`, `.anahtarlar` vb.), `eşleş`/`kalıp`, `verden`, tembel `içe_aktar`; otomatik `.pars` içe aktarma kancası, `pars yeni --kutuphane` iskeleti, boşluk/Türkçe karakterli dizin taşınabilirliği, Windows konsol UTF-8 koruması ve 495 birim test; `python -m pars` girişi, `parskur --yardım/--sürüm` ve AST tabanlı `.ekle()` köprüsü.

- **1.0.2** (2026) — Türkçe komut yüzeyi, paketleme ve CI düzeltmeleri
- **1.0.1** — ilk kararlı sürüm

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
