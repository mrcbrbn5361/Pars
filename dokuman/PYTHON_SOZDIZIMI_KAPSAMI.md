# Python 3.0 → 3.15 Sözdizimi Kapsamı

> **Belge durumu:** 1.0.6 çalışma ağacı için kapsam envanteri (sürüm hâlâ
> `1.0.5`; 1.0.6 yayımlanmadı). Amaç, 3.0'dan 3.15'e kadar Python
> sözdizimsel yapılarının PARS karşılıklarını ve gerçek durumlarını tek
> yerde göstermektir. **Taban 3.10, tavan 3.15** olarak sabit kalır; bu belge
> bir sürüm taahhüdü değil, kapsam envanteridir. Kaynak: `pars/cekirdek/`
> (`ceviri.py`, `esleme.py`, `tokenizer.py`, `sozdizimi/`) ve `testler/`.
> Ayrıntılı plan: [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md).

Durum işaretleri:

- ✅ çeviri/AST desteği var ve testli (çeviri veya AST testi mevcut)
- 🔧 çeviri/AST desteği var; uçtan uca çalışma zamanı testi yok veya
  yalnızca belirli Python sürümünde çalışır
- ⏳ çalıştığın Python sürümüne bağlı (PARS ek sözdizimi gerektirmez;
  özellik CPython çalışma zamanından gelir)
- ❓ araştırılacak / eksik / yalnız kısmi

| Python | Sözdizimi yeniliği | PARS karşılığı | Durum |
| --- | --- | --- | --- |
| 3.0 | `print`, `exec` fonksiyon | `yaz()`, `çalıştır_kod()` | ✅ |
| 3.0 | `nonlocal` | `yerel_değil` / `yerel_degil` | ✅ |
| 3.0 | Sözlük kavrayışı, `{1, 2}` küme | aynı | ✅ |
| 3.0 | `a, *b = ...` genişletilmiş açma | aynı | ✅ |
| 3.0 | Yalnızca anahtar sözcük argümanları | aynı | ✅ |
| 3.0 | PEP 3131 Unicode tanımlayıcılar | 29 Türkçe harf + ASCII + `_` çekirdek kümesi (`kimlik_dogrula`); NFD birleşik işaretler tokenizer'da kabul, kimlikte reddedilir | ✅ (1.0.6 Türkçe çekirdek; sınırlı küme) |
| 3.3 | `yield from` | `verden ifade` | ✅ (`test_ceviri.py`) |
| 3.5 | `async` / `await` | `eşzamansız` / `bekle` | ✅ |
| 3.5 | `@` matris çarpımı | aynı | ✅ |
| 3.5 | Tip ipuçları (`->`, `: int`) | aynı | ✅ (statik denetim: `pars --denetle`) |
| 3.6 | f-string | `f"..."` | ✅ (PEP 701 biçimleri 🔧) |
| 3.6 | Değişken açıklaması `x: int` | aynı | ✅ |
| 3.6 | Sayıda `_` ayıracı | aynı | ✅ |
| 3.6 | Eşzamansız üreteç ve kavramalar | `eşzamansız` ile | 🔧 (`python_surumleri`: kismi) |
| 3.7 | Ertelenmiş açıklamalar (PEP 563) | `from __future__ import annotations` | ⏳ (çalışma zamanına bağlı) |
| 3.8 | Walrus `:=` | `:=` | ✅ (AST/anlambilim testleri) |
| 3.8 | Yalnızca konumsal parametre `/` | `/` | 🔧 |
| 3.8 | f-string `=` kendini belgeleyen ifade | `f"{x=}"` | 🔧 |
| 3.9 | Esnek dekoratör sözdizimi | aynı | ✅ |
| 3.9 | Sözlük birleştirme `\|` / `\|=` | `\|` / `\|=` | ✅ / 🔧 (kismi) |
| 3.10 | `match` / `case` | `eşleş` / `kalıp` | ✅ (çok sayıda test) |
| 3.10 | Parantezli `with` | `ile (...)` | ✅ |
| 3.10 | `X \| Y` tip birleşimi | aynı | 🔧 (kismi) |
| 3.10 | `TypeAlias` / `TypeGuard` | AST `TypeAlias` var; çalışma zamanı `tip` eşlemesi yok | ❓ / 🔧 |
| 3.11 | `except*` (istisna grupları) | `hariç*` → `except*` | 🔧 (çeviri + AST testi var; uçtan uca test yok; `python_surumleri`: planlandi) |
| 3.12 | Tip parametresi `def f[T]()` | `fonksiyon f[T]()` | 🔧 (çeviri `def f[T]` üretir; Python 3.12+; uçtan uca test yok) |
| 3.12 | `type` takma adı | `tip X = int` (yalnız AST/`pars --denetle`) | ❓ (çalışma zamanı çevirisi yok) |
| 3.12 | f-string tırnak yeniden kullanımı (PEP 701) | aynı | 🔧 |
| 3.13 | Tip parametresi varsayılanı `[T = int]` | aynı (Python 3.13+) | ⏳ |
| 3.14 | Şablon dizesi `t"..."` (PEP 750) | `ş"..."` / `Ş"..."` → `t"..."` | 🔧 (çeviri + AST/tip testleri var; Python 3.14+; uçtan uca test yok; katalog: planlandi) |
| 3.14 | Ertelenmiş açıklamalar (PEP 649/749) | aynı (Python 3.14+) | ⏳ |
| 3.14 | `except A, B:` (parantezsiz, PEP 758) | `hariç A, B:` → `except A, B:` | 🔧 (çeviri var; test yok; Python 3.14+) |
| 3.14 | `finally` içinde akış denetimi (PEP 765) | aynı (Python 3.14+ uyarısı) | ⏳ |
| 3.15 | Tembel içe aktarma (PEP 810) | `tembel içe_aktar modül` / `den_aktar modül tembel içe_aktar öge` | ✅ (çeviri; `test_ceviri.py`; yürütme 3.15+) |
| 3.15 | Kavramalarda açma (PEP 798) | aynı (Python 3.15+) | ⏳ (test yok) |

## Notlar

- ⏳ ile işaretli olanlar 3.10 tabanında doğal olarak yoktur; ilgili Python
  sürümünde çalıştırılınca kullanılabilir. PARS bunları yeniden tanımlamaz.
- 1.0.6'da **`değişken`, `işlev`, `döngü` anahtar kelimeleri yoktur**;
  `yaz` = `print`, `yazdır` = `repr` ayrımı korunur. Ayrıntılı çatışma
  analizi: [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md).
- `türkçe.küçük_harf(...)` / `türkçe.büyük_harf(...)` modül çağrıları
  çevirici tarafından `lower`/`upper`'a çevrilir (bilinen sınır; 1.0.6
  hedefi). ASCII `türkçe.kucuk_harf(...)` veya bağımsız
  `küçük_harf(...)` / `büyük_harf(...)` kullanılmalıdır.
- Çeviri/AST katmanında destek bulunup uçtan uca test edilmemiş biçimler
  "destekleniyor" olarak değil 🔧/kismi olarak işaretlenmiştir. Katalogdaki
  `planlandi` kayıtları ile kod farkı için
  [`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md) ve
  [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md) bakın.
- 90 öne çıkan özellikten 21'i `planlandi`, 18'i `kismi` durumundadır;
  CPython 3.0–3.15 API kataloğu 13.384 benzersiz kimlik içerir.
