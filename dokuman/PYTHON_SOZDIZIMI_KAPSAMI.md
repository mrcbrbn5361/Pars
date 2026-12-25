# Python 3.0 → 3.15 Sözdizimi Kapsamı

> **Belge durumu:** 1.0.6 kapsam envanteri (güncel sürüm `1.0.6`, sonraki
> hedef `1.0.7`). Amaç, 3.0'dan 3.15'e kadar Python sözdizimsel yapılarının
> PARS karşılıklarını ve gerçek durumlarını tek yerde göstermektir. **Taban
> 3.10, tavan 3.15** olarak sabit kalır; bu belge bir sürüm taahhüdü değil,
> kapsam envanteridir. Kaynak: `pars/cekirdek/` (`ceviri.py`, `esleme.py`,
> `tokenizer.py`, `sozdizimi/`), `testler/test_turkce_dil.py` ve
> `tools/pars_autopilot/veriler/python_surumleri.json`. Ayrıntılı plan:
> [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md).

Durum işaretleri:

- ✅ çeviri/AST desteği var, testli ve çalışma zamanı davranışı doğrulandı
  (sürüme bağlı testler ilgili Python sürümünde çalışır, altında skip eder)
- 🔧 çeviri/AST desteği var; uçtan uca çalışma zamanı testi yok veya yalnızca
  belirli Python sürümünde çalışır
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
| 3.11 | `except*` (istisna grupları, PEP 654) | `hariç*` → `except*` | ✅ (çeviri + AST + sürüme duyarlı test; çalışma zamanı 3.11+; `python_surumleri`: destekleniyor) |
| 3.12 | Tip parametresi `def f[T]()` (PEP 695) | `fonksiyon f[T]()` | ✅ (çeviri + AST + sürüme duyarlı test; çalışma zamanı 3.12+; `python_surumleri`: destekleniyor) |
| 3.12 | `type` takma adı (PEP 695) | `tip X = int` (yalnız AST/`pars --denetle`) | ❓ / kismi (çalışma zamanı çevirisi yok; `python_surumleri`: kismi) |
| 3.12 | f-string tırnak yeniden kullanımı (PEP 701) | aynı | 🔧 |
| 3.13 | Tip parametresi varsayılanı `[T = int]` | aynı (Python 3.13+) | ⏳ |
| 3.14 | Şablon dizesi `t"..."` (PEP 750) | `ş"..."` / `Ş"..."` → `t"..."` | ✅ (çeviri + AST + sürüme duyarlı test; çalışma zamanı 3.14+; 3.12'de skip; `python_surumleri`: destekleniyor) |
| 3.14 | Ertelenmiş açıklamalar (PEP 649/749) | aynı (Python 3.14+) | ⏳ |
| 3.14 | `except A, B:` (parantezsiz, PEP 758) | `hariç A, B:` → `except A, B:` | ✅ (çeviri + sürüme duyarlı test; çalışma zamanı 3.14+; 3.12'de skip; `python_surumleri`: kismi; `parse_ast` parantezsiz çoklu `hariç` biçimini henüz ayrıştırmıyor) |
| 3.14 | `finally` içinde akış denetimi (PEP 765) | aynı (Python 3.14+ uyarısı) | ⏳ |
| 3.15 | Tembel içe aktarma (PEP 810) | `tembel içe_aktar modül` / `den_aktar modül tembel içe_aktar öge` | ✅ (çeviri + sürüme duyarlı test; çalışma zamanı 3.15+; 3.12'de skip; `python_surumleri`: kismi; `parse_ast` bu biçimi henüz ayrıştırmıyor) |
| 3.15 | Kavramalarda açma (PEP 798) | aynı (Python 3.15+) | ⏳ (test yok) |

## Notlar

- ⏳ ile işaretli olanlar 3.10 tabanında doğal olarak yoktur; ilgili Python
  sürümünde çalıştırılınca kullanılabilir. PARS bunları yeniden tanımlamaz.
- 1.0.6'da **`değişken`, `işlev`, `döngü` anahtar kelimeleri yoktur**;
  `yaz` = `print`, `yazdır` = `repr` ayrımı korunur. Ayrıntılı çatışma
  analizi: [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md).
- `türkçe.küçük_harf(...)` / `türkçe.büyük_harf(...)` modül çağrıları
  `pars/standart/turkce.py` içindeki `lower`/`upper` köprü takma adlarıyla
  doğru çalışır (`türkçe.küçük_harf("İSTANBUL")` → `istanbul`); metin
  metotlarında `"I".küçük_harf()` → `i` (Python `lower()` davranışı) korunur.
- **Sürüme duyarlı testler (Python 3.12'de 3 skip):** PEP 750 `ş"..."`,
  PEP 758 `hariç A, B:` ve PEP 810 `tembel içe_aktar` çalışma zamanı
  testleri Python 3.12'de atlanır; ilgili sürümlerde (3.14+/3.15+) çalışır.
  `parse_ast` sınırları: PEP 758 parantezsiz çoklu `hariç` ve PEP 810
  `tembel içe_aktar` ayrıştırılmıyor; `ş"..."` desteklenir, `t"..."` henüz
  ayrıştırılmıyor.
- `python_surumleri.json` 16 sürüm / **91** özellik içerir: 13
  `destekleniyor`, 20 `kismi`, 41 `uyumluluk`, 17 `planlandi`. Katalogdaki
  `planlandi` kayıtları ile kod farkı için
  [`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md) ve
  [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md) bakın.
- CPython 3.0–3.15 API kataloğu 13.384 benzersiz kimlik içerir
  (3.15'te 10.975 mevcut, 2.409 kaldırılmış).
