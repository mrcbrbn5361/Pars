# Yerleşik Fonksiyonlar

PARS, Python'un yerleşik fonksiyonlarını Türkçe karşılıklarıyla sunar.
ASCII yazımlar da geçerlidir (örn. `tam_sayi`). `PARS_BUILTINS` toplam
**125** ad içerir (112'si Python yerleşiğine/davranışına eşlenir; ayrıntılı
envanter `.autopilot/INVENTORY.json` → `yerlesik_eslesmesi`).

> **Önemli ayrım — `yaz` ≠ `yazdır`:**
> `yaz(...)` → Python `print(...)` (ekrana yazdırır);
> `yazdır(...)` → Python `repr(...)` (değerin tırnaklı/kaçışlı **gösterimini**
> üretir; ekrana yazdırma yapmaz). Örnek: `yaz("İstanbul")` → `İstanbul`;
> `yazdır("İstanbul")` → `'İstanbul'`. Bu ayrım geriye uyumluluk için
> korunur; `yazdır` `print`'e çevrilmez.

## Giriş / Çıkış

| PARS | Python | Açıklama |
|---|---|---|
| `yaz(...)` | `print(...)` | Ekrana yazdır |
| `girdial(...)` / `oku(...)` | `input()` | Kullanıcıdan giriş al |
| `açık(...)` | `open()` | Dosya aç |

`yaz` Türkçe değer gösterir: `doğru`, `yanlış`, `yok`.
`yaz("a", "b", ayraç="-")` Türkçe parametre kabul eder.

## Tip Dönüşümü

| PARS | Python |
|---|---|
| `tam_sayı(x)` | `int(x)` |
| `ondalıklı(x)` | `float(x)` |
| `yazıya_çevir(x)` | `str(x)` |
| `mantıksal(x)` | `bool(x)` |
| `karmaşık(x)` | `complex(x)` |
| `bayt(x)` | `bytes(x)` |
| `bayt_dizisi(x)` | `bytearray(x)` |

## Veri Yapıları

| PARS | Python |
|---|---|
| `liste()` | `list()` |
| `demet()` | `tuple()` |
| `küme()` | `set()` |
| `sözlük()` | `dict()` |
| `dondurulmuş_küme()` | `frozenset()` |

## İterasyon

| PARS | Python |
|---|---|
| `aralık(n)` | `range(n)` |
| `numaralandır(l)` | `enumerate(l)` |
| `sıkıştır(a, b)` | `zip(a, b)` |
| `harita(f, l)` | `map(f, l)` |
| `filtre(f, l)` | `filter(f, l)` |
| `sırala(l)` | `sorted(l)` |
| `tersine(l)` | `reversed(l)` |
| `tümü(l)` | `all(l)` |
| `herhangi(l)` | `any(l)` |
| `sonraki(it)` | `next(it)` |
| `iter_et(x)` | `iter(x)` |
| `dilimle(...)` | `slice(...)` |

## Matematik

| PARS | Python |
|---|---|
| `mutlak(x)` | `abs(x)` |
| `bölüm_kalan(sayı, bölen)` | `divmod(sayı, bölen)` |
| `yuvarlak(x)` | `round(x)` |
| `toplam(l)` | `sum(l)` |
| `maksimum(l)` | `max(l)` |
| `minimum(l)` | `min(l)` |
| `güç(a, b)` | `pow(a, b)` |

## Metin / Dizi

| PARS | Python |
|---|---|
| `uzunluk(x)` | `len(x)` |
| `karakter(n)` | `chr(n)` |
| `karakter_kodu(c)` | `ord(c)` |
| `onaltılık(n)` | `hex(n)` |
| `sekizlik(n)` | `oct(n)` |
| `ikili(n)` | `bin(n)` |
| `biçimle(...)` | `format(...)` |
| `yazdır(x)` | `repr(x)` |

## Türkçe / Unicode (1.0.6)

Türkçe harf dönüşümleri ve kimlik doğrulama için **10 yeni ad** (5 Türkçe /
ASCII çift) `PARS_BUILTINS` içine bağlanmıştır:

| PARS | ASCII yazım | Açıklama | Hedef |
| --- | --- | --- | --- |
| `küçük_harf(metin)` | `kucuk_harf(metin)` | Türkçe küçük harf: `I→ı`, `İ→i`; diğerleri `str.lower()` | `pars.cekirdek.turkce.kucuk_harf` |
| `büyük_harf(metin)` | `buyuk_harf(metin)` | Türkçe büyük harf: `i→İ`, `ı→I`; diğerleri `str.upper()` | `pars.cekirdek.turkce.buyuk_harf` |
| `başlık_harf(metin)` | `baslik_harf(metin)` | Sözcük başları Türkçe büyük, kalanı Türkçe küçük | `pars.cekirdek.turkce.baslik_harf` |
| `kimlik_doğrula(ad)` | `kimlik_dogrula(ad)` | PARS çekirdek tanımlayıcı standardı (29 Türkçe + ASCII harf + `_`; devamında ASCII rakamlar; anahtar kelime denetimi yapmaz) | `pars.cekirdek.turkce.kimlik_dogrula` |
| `python_kimlik_doğrula(ad)` | `python_kimlik_dogrula(ad)` | Python XID kimlik kuralı (`str.isidentifier()`) | `pars.cekirdek.turkce.python_kimlik_dogrula` |

```pars
yaz(küçük_harf("IŞIK İSTANBUL"))   # ışık istanbul
yaz(büyük_harf("ışık istanbul"))   # IŞIK İSTANBUL
yaz(başlık_harf("istanbul ışık"))  # İstanbul Işık
yaz(kimlik_doğrula("öğrenci_adı")) # doğru
yaz(python_kimlik_doğrula("Δx"))   # doğru
yazdır(küçük_harf("I"))            # 'ı'  (yazdır = repr)
```

> **Metot eşlemesiyle karıştırmayın:** `metin.küçük_harf()` ve
> `metin.büyük_harf()` Python `lower()`/`upper()` davranışına gider
> (`"I".küçük_harf()` → `i`). Türkçe `I/İ` kuralı için yukarıdaki bağımsız
> `küçük_harf(...)` / `büyük_harf(...)` kullanılır.
>
> `nfc`, `nfd`, `nfc_olmayanlar` ve `normalizasyon_cekismeleri` yerleşik
> **değildir**; `içe_aktar türkçe` sonrası `türkçe.nfc_olmayanlar(...)` veya
> `pars.cekirdek.turkce` üzerinden erişilir. `türkçe.küçük_harf(...)` ve
> `türkçe.büyük_harf(...)` noktalı çağrıları, modüldeki `lower`/`upper` köprü
> takma adları sayesinde doğru çalışır (`türkçe.küçük_harf("İSTANBUL")` →
> `istanbul`); ayrıntı: [`TURKCE_API.md`](TURKCE_API.md),
> [`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md).

## İnceleyiciler

| PARS | Python |
|---|---|
| `tip(x)` | `type(x)` |
| `kimlik(x)` | `id(x)` |
| `dir(x)` | `dir(x)` |
| `yardım(x)` | `help(x)` |
| `özellikler(x)` | `vars(x)` |
| `nitelik_al(...)` | `getattr(...)` |
| `nitelik_ata(...)` | `setattr(...)` |
| `nitelik_sil(...)` | `delattr(...)` |
| `nitelik_var_mı(...)` | `hasattr(...)` |
| `türünden_mi(x, t)` | `isinstance(x, t)` |
| `alt_sınıfı_mı(...)` | `issubclass(...)` |
| `çağrılabilir_mi(f)` | `callable(f)` |

> Not: v1.0.1 öncesinde `dir` yanlışlıkla `is` anahtar kelimesine
> çevriliyordu. Artık `dir(x)` beklendiği gibi çalışır.

## Nesne Yönelimli

| PARS | Python |
|---|---|
| `nesne()` | `object()` |
| `süper()` | `super()` |
| `özellik()` | `property()` |
| `statik_metot()` | `staticmethod()` |
| `sınıf_metot()` | `classmethod()` |

`süper()` doğrudan `super()`'a çevrilir; sıfır argümanlı kullanım
(`süper().__init__()`) kalıtımda doğru çalışır.

## Sistem

| PARS | Python |
|---|---|
| `çıkış()` | `exit()` |
| `değerlendir(x)` | `eval(x)` |
| `çalıştır_kod(x)` | `exec(x)` |
| `derle(...)` | `compile(...)` |
| `modül_yükle(...)` | `__import__(...)` |
| `modül_al(ad)` | `importlib.import_module(ad)` |

## Paket Yönetimi

| PARS | Açıklama |
|---|---|
| `paket_yükle("numpy")` | `parskur yükle numpy` |
| `paket_listele()` | `parskur listele` |

Komut satırında paket işlemleri için parskur, Python dosyası çalıştırmak için pars kullanın. (parspip/parspy uyumluluk için çalışır.)
