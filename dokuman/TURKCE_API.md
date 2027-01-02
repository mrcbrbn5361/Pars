# Türkçe API Referansı

> **1.0.6**'da eklenen Türkçe alfabe, harf dönüşümü ve Unicode kimlik
> API'si ile 1.0.8'e kadar eklenen Türkçe metotların referansı.
> Kaynaklar:
> [`pars/cekirdek/turkce.py`](../pars/cekirdek/turkce.py),
> [`pars/standart/turkce.py`](../pars/standart/turkce.py),
> [`pars/cekirdek/esleme.py`](../pars/cekirdek/esleme.py).
> Dil kuralları: [`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md);
> çok sürümlü plan: [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md).

## 1. `pars.cekirdek.turkce`

### Sabitler

| Ad | Değer | Açıklama |
| --- | --- | --- |
| `KUCUK_HARFLER` | `'abcçdefgğhıijklmnoöprsştuüvyz'` | 29 küçük Türk harfi |
| `BUYUK_HARFLER` | `'ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ'` | 29 büyük Türk harfi |
| `HARFLER` | `KUCUK_HARFLER + BUYUK_HARFLER` | 58 karakter |

### İşlevler

| İşlev | İmza | Açıklama |
| --- | --- | --- |
| `kucuk_harf` / `küçük_harf` | `(metin: str) -> str` | Türkçe küçük harf: `I→ı`, `İ→i`; diğerleri `str.lower()` |
| `buyuk_harf` / `büyük_harf` | `(metin: str) -> str` | Türkçe büyük harf: `i→İ`, `ı→I`; diğerleri `str.upper()` |
| `baslik_harf` / `başlık_harf` | `(metin: str) -> str` | Sözcük başlarını Türkçe büyük, kalanını Türkçe küçük yapar; alfabetik olmayan karakter sözcük sınırıdır |
| `kimlik_dogrula` | `(ad: str) -> bool` | PARS çekirdek tanımlayıcı standardını doğrular; anahtar kelime denetimi yapmaz |
| `python_kimlik_dogrula` | `(ad: str) -> bool` | `ad.isidentifier()` sonucunu döndürür (Python XID katmanı) |
| `nfc` | `(metin: str) -> str` | Unicode NFC normalizasyonu |
| `nfd` | `(metin: str) -> str` | Unicode NFD normalizasyonu |
| `nfc_olmayanlar` | `(adlar: Iterable[str]) -> List[str]` | NFC olmayan özgün yazımları tekil, girdi sırasıyla döndürür |
| `normalizasyon_cekismeleri` | `(adlar: Iterable[str]) -> Dict[str, List[str]]` | Aynı NFC biçimine düşen farklı yazımları sıralı gruplar hâlinde döndürür; adları değiştirmez |

Python tarafından kullanım:

```python
from pars.cekirdek import turkce

turkce.kucuk_harf('IŞIK İSTANBUL')        # 'ışık istanbul'
turkce.baslik_harf('istanbul ışık')       # 'İstanbul Işık'
turkce.kimlik_dogrula('öğrenci_adı')      # True
turkce.kimlik_dogrula('i\u0307')          # False (birleşik işaret)
turkce.nfc_olmayanlar(['s\u0327', 'ş'])    # ['ş']  (s + birleşik çengel)
turkce.normalizasyon_cekismeleri(['s\u0327', 'ş'])  # {'ş': ['ş', 'ş']}
```

> `"i\u0307"` ve `"ı\u0307"` zaten NFC biçimindedir; bu nedenle NFD örneği
> olarak `s\u0327` / `c\u0327` / `g\u0306` kullanılmalıdır.

## 2. `pars.standart.turkce` (35. standart modül)

`pars.cekirdek.turkce` yardımcılarını standart kütüphane arayüzüyle sunar;
`baslik` adıyla da erişilir. `__all__` dışa aktarım listesi şunları içerir:
`kucuk_harf`, `küçük_harf`, `buyuk_harf`, `büyük_harf`, `baslik`, `başlık`,
`lower`, `upper`, `harfler`, `kucuk_harfler`, `buyuk_harfler`,
`kimlik_dogrula`, `python_kimlik_dogrula`, `nfc_olmayanlar`,
`normalizasyon_cekismeleri`.

| Standart modül işlevi | Çekirdek karşılığı |
| --- | --- |
| `kucuk_harf` / `küçük_harf` | `pars.cekirdek.turkce.kucuk_harf` |
| `buyuk_harf` / `büyük_harf` | `pars.cekirdek.turkce.buyuk_harf` |
| `baslik` / `başlık` | `pars.cekirdek.turkce.baslik_harf` |
| `lower` | `pars.cekirdek.turkce.kucuk_harf` (köprü takma adı) |
| `upper` | `pars.cekirdek.turkce.buyuk_harf` (köprü takma adı) |
| `harfler()` | `HARFLER` (58 karakter) |
| `kucuk_harfler()` | `KUCUK_HARFLER` (29 harf) |
| `buyuk_harfler()` | `BUYUK_HARFLER` (29 harf) |
| `kimlik_dogrula`, `python_kimlik_dogrula`, `nfc_olmayanlar`, `normalizasyon_cekismeleri` | aynı adlı çekirdek işlevleri |

> `nfc` ve `nfd` yalnızca `pars.cekirdek.turkce` içindedir; standart modülün
> ve `PARS_BUILTINS` listesinin dışında kalır.

PARS'tan kullanım (`içe_aktar türkçe` ve `içe_aktar turkce` biçimleri için
[bkz. `PARS_STANDART_KUTUPHANE.md`](PARS_STANDART_KUTUPHANE.md)):

```pars
içe_aktar türkçe

yaz(türkçe.harfler())
yaz(türkçe.başlık("istanbul ışık"))       # İstanbul Işık
yaz(türkçe.küçük_harf("İSTANBUL"))        # istanbul
yaz(türkçe.büyük_harf("ışık"))            # IŞIK
yaz(türkçe.lower("İ"))                    # i
yaz(türkçe.upper("i"))                    # İ
yaz(türkçe.kucuk_harf("IŞIK"))            # ışık (ASCII üye adı)
yaz(türkçe.nfc_olmayanlar(["s\u0327", "ş"]))  # [ş]
```

> **Köprü takma adları (1.0.6 çözümü):** `METOT_ESLEME` noktalı
> `küçük_harf`/`büyük_harf` çağrılarını `lower`/`upper`'a çevirir; bu nedenle
> `pars/standart/turkce.py` içine `lower = kucuk_harf` ve
> `upper = buyuk_harf` takma adları eklendi (`__all__` içinde). Böylece
> `türkçe.küçük_harf(...)` → `türkçe.lower(...)` ve
> `türkçe.büyük_harf(...)` → `türkçe.upper(...)` çevrilse de doğru Türkçe
> sonucu döner. Metin metotlarında `"I".küçük_harf()` → `i` (Python
> `lower()` davranışı) korunur.

## 3. PARS yerleşik adları (`PARS_BUILTINS`)

Aşağıdaki **10 ad** (Türkçe ve ASCII yazım çiftleri) `PARS_BUILTINS` içine
bağlandı; toplam PARS yerleşiği sayısı **125**'tir:

| PARS yerleşiği | ASCII yazım | Hedef |
| --- | --- | --- |
| `küçük_harf(metin)` | `kucuk_harf(metin)` | `pars.cekirdek.turkce.kucuk_harf` |
| `büyük_harf(metin)` | `buyuk_harf(metin)` | `pars.cekirdek.turkce.buyuk_harf` |
| `başlık_harf(metin)` | `baslik_harf(metin)` | `pars.cekirdek.turkce.baslik_harf` |
| `kimlik_doğrula(ad)` | `kimlik_dogrula(ad)` | `pars.cekirdek.turkce.kimlik_dogrula` |
| `python_kimlik_doğrula(ad)` | `python_kimlik_dogrula(ad)` | `pars.cekirdek.turkce.python_kimlik_dogrula` |

Çalışan örnek:

```pars
sehir = "İstanbul"
yaz(küçük_harf(sehir))          # istanbul
yaz(büyük_harf("ışık"))         # IŞIK
yaz(başlık_harf("istanbul ışık")) # İstanbul Işık

eğer kimlik_doğrula("öğrenci_1"):
    yaz("Geçerli PARS kimliği")
değilse:
    yaz("Geçersiz kimlik")

yaz(python_kimlik_doğrula("Δx"))  # doğru (Python XID katmanı)
yazdır(küçük_harf("I"))           # 'ı'  (yazdır = repr, yaz = print)
```

> **Önemli ayrım:** `yaz(...)` → `print(...)`, `yazdır(...)` → `repr(...)`.
> `yazdır` ekrana "yazdırma" yapmaz; değerin gösterimini üretir.
> [`BUILTIN_FONKSIYONLAR.md`](BUILTIN_FONKSIYONLAR.md).

## 4. Metot eşlemeleri (`METOT_ESLEME`)

1.0.8 ile **27 kayıt**:

| Türkçe metot | Python metodu | Durum |
| --- | --- | --- |
| `ön_eki_kaldır` | `removeprefix` | 1.0.8 |
| `son_eki_kaldır` | `removesuffix` | 1.0.8 |
| `büyük_harf` | `upper` | **Yeni** |
| `küçük_harf` | `lower` | **Yeni** |
| `sil` | `remove` | **Yeni** (çalışma zamanı köprüsüyle) |
| `güncelle` | `update` | **Yeni** (çalışma zamanı köprüsüyle) |
| `ekle` | `append` | Mevcut |
| `uzat` | `extend` | Mevcut |
| `araya_ekle` | `insert` | Mevcut |
| `çıkar` | `pop` | Mevcut |
| `temizle` | `clear` | Mevcut |
| `sırala` | `sort` | Mevcut |
| `ters_çevir` | `reverse` | Mevcut |
| `böl` | `split` | Mevcut |
| `birleştir` | `join` | Mevcut |
| `kırp` | `strip` | Mevcut |
| `değiştir` | `replace` | Mevcut |
| `büyüt` | `upper` | Mevcut |
| `küçült` | `lower` | Mevcut |
| `başlıyor_mu` | `startswith` | Mevcut |
| `bitiyor_mu` | `endswith` | Mevcut |
| `anahtarlar` | `keys` | Mevcut |
| `değerler` | `values` | Mevcut |
| `öğeler` | `items` | Mevcut |
| `al` | `get` | Mevcut |
| `satır_oku` | `readline` | Mevcut |
| `satırları_oku` | `readlines` | Mevcut |

Metot eşlemesi yalnızca **noktadan sonra ve `(` ile çağrılınca** uygulanır;
`pars/cekirdek/metot_koprusu.py` önce nesnede Türkçe adı arar, yoksa Python
karşılığına gider.

```pars
harfler = ["a", "b"]
harfler.ekle("c")
harfler.sil("b")
yaz(harfler)                     # ['a', 'c']

sozluk = {"ad": "Ayşe"}
sozluk.güncelle({"yaş": 20})
yaz(sozluk.anahtarlar())
```

### Türkçe `I/İ` duyarlılığı uyarısı

> **`m.küçük_harf()` metot eşlemesi Python `lower()`'a gider.** Python'da
> `"I".lower() == "i"` ve `"İ".lower() == "i̇"` (birleşik noktalı) olur;
> Türkçe kuralda ise `I → ı` ve `İ → i` gerekir. Türkçe `I/İ`
> duyarlılığı için **bağımsız yerleşik** `küçük_harf(...)` /
> `büyük_harf(...)` (veya `pars.cekirdek.turkce`) kullanılmalıdır.
> Aynı uyarı `m.büyük_harf()` → `upper()` için de geçerlidir (`i → I`
> yerine Türkçe `i → İ`). Modül üyesi `türkçe.küçük_harf(...)` ve
> `türkçe.büyük_harf(...)` çağrıları ise `lower`/`upper` köprü takma adları
> sayesinde doğru Türkçe sonucu döner (`türkçe.küçük_harf("İSTANBUL")` →
> `istanbul`); ayrıntı için bölüm 2'ye bakın.

```pars
m = "IŞIK"
yaz(m.küçük_harf())     # "işik"  (Python lower(): I → i)
yaz(küçük_harf(m))      # "ışık"  (Türkçe çekirdek: I → ı)
```

## 5. İlgili belgeler

- [`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md) — 29 harf, kimlik, NFC/NFD
- [`PARS_SOZDIZIMI.md`](PARS_SOZDIZIMI.md) — mevcut ve planlanan sözdizimi
- [`PARS_STANDART_KUTUPHANE.md`](PARS_STANDART_KUTUPHANE.md) — 35 modül
- [`BUILTIN_FONKSIYONLAR.md`](BUILTIN_FONKSIYONLAR.md) — tüm yerleşikler
- [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md) — Python 3.0–3.15 uyarlama planı
- [`PARS_MEVCUT_DURUM.md`](PARS_MEVCUT_DURUM.md) — güncel durum ve riskler
- [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md) — otopilot ve yayın prosedürü
