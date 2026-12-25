# PARS Sözdizimi Kaynağı

> Mevcut sözdizimi [`pars/cekirdek/esleme.py`](../pars/cekirdek/esleme.py)
> içindeki `KELIME_ESLEME`, `PARS_BUILTINS`, `METOT_ESLEME` ve
> [`pars/cekirdek/ceviri.py`](../pars/cekirdek/ceviri.py) üzerinden doğrulanmıştır.
> Sayılar [`.autopilot/INVENTORY.json`](../.autopilot/INVENTORY.json) kaynaklıdır.
> Uygulamalı örnekler: [`SOZDIZIMI_REHBERI.md`](SOZDIZIMI_REHBERI.md),
> [`ORNEKLER.md`](ORNEKLER.md).

## 1. Temel kurallar

- Kaynak uzantısı **`.pars`** (eski `.prs` uyumludur), kodlama **UTF-8**.
- Bloklar girintiyle ayrılır (Python kuralı); satır numaraları korunur.
- Yorum `# ...` biçimindedir.
- Tanımlayıcılar Türkçe/ASCII harflerle veya `_` ile başlar; çekirdek standart
  [29 Türkçe harfini](TURKCE_DIL_STANDARDI.md) kapsar.
- `yaz(...)` → `print(...)`, `yazdır(...)` → `repr(...)`.
  **`yazdır` ekrana yazdırma yapmaz; değerin gösterimini üretir.**

> **Henüz yok — Planlandı:** `değişken`, `işlev`, `döngü` anahtar kelimeleri
> PARS'ta **bulunmaz**. Atama `isim = ...`, fonksiyon `fonksiyon ...:`,
> döngü `için ... içinde ...:` / `iken ...:` ile yazılır. Bu kelimelerin
> eklenmesi geriye uyumluluk analizi gerektirir; bkz.
> [`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md#72-planlanan-değişken--işlev--döngü-çatışkısı).

## 2. Anahtar kelimeler

Envanter: **62 anahtar kelime eşlemesi** (41 ASCII kayıt, 39 benzersiz Python
anahtar kelimesi, 21 Türkçe karakterli kayıt). Başlıca karşılıklar:

| PARS | Python | PARS | Python |
| --- | --- | --- | --- |
| `eğer` / `eger` | `if` | `yoksa` | `elif` |
| `değilse` / `degilse` | `else` | `iken` | `while` |
| `için` / `icin` | `for` | `içinde` / `içindedir` | `in` |
| `fonksiyon` | `def` | `döndür` / `dondur` | `return` |
| `sınıf` | `class` | `süper` | `super` |
| `içe_aktar` | `import` | `den_aktar` | `from ... import` |
| `olarak` | `as` | `ile` | `with` |
| `dene` | `try` | `hariç` | `except` |
| `sonunda` | `finally` | `yükselt` | `raise` |
| `geç` | `pass` | `kes` | `break` |
| `devam` | `continue` | `sil` | `del` |
| `ve` / `veya` / `değil` | `and` / `or` / `not` | `doğru` / `yanlış` / `yok` | `True` / `False` / `None` |
| `eşzamansız` | `async` | `bekle` | `await` |
| `ver` / `verden` | `yield` / `yield from` | `eşleş` / `kalıp` | `match` / `case` |
| `global` / `yerel_değil` | `global` / `nonlocal` | `iddia` | `assert` |
| `lambda` | `lambda` | `ş"..."` / `Ş"..."` | şablon dizesi (Python 3.14+ `t"..."`) |

Noktadan sonra gelen adlar anahtar kelime olarak çevrilmez (`dosya.sil`
güvenlidir); `sil` ayrıca `fonksiyon`/`def` sonrası ad olarak korunur.
ASCII yazımlar da geçerlidir. Ayrıntı:
[`TURKCE_DIL_STANDARDI.md`](TURKCE_DIL_STANDARDI.md).

**Bağlamsal ve sürüme bağlı biçimler (1.0.6'da çeviri + AST/analiz + sürüme duyarlı test):**

- `tembel içe_aktar modül` / `den_aktar modül tembel içe_aktar öge` →
  `lazy import` (Python 3.15+; `tembel` yalnız `içe_aktar` önünde yumuşak
  anahtar kelimedir, `tembel = 10` değişkeni korunur). `test_turkce_dil.py`
  çeviri/çalışma zamanı testleri; `parse_ast` bu biçimi henüz ayrıştırmaz.
- `hariç* Hata:` → `except*` (Python 3.11+; PEP 654); `hariç A, B:` →
  `except A, B:` (Python 3.14+; PEP 758; parantezli biçim tüm sürümlerde
  geçerlidir). `parse_ast` parantezsiz çoklu `hariç` biçimini henüz
  ayrıştırmaz.
- `ş"Merhaba {isim}"` / `Ş"..."` → `t"..."` (Python 3.14+ şablon dizesi;
  PEP 750); AST `ş"..."` önekini destekler, Python `t"..."` biçimini henüz
  ayrıştırmaz; çalışma zamanı 3.14+ koşulludur.
- `verden ifade` → `yield from ifade`.
- `fonksiyon f[T](x: T) -> T:` → `def f[T](x: T) -> T:` (Python 3.12+ tür
  parametreleri; PEP 695; çeviri + AST + sürüme duyarlı test).
  `tip X = ...` tür takma adı yalnızca AST/`pars --denetle` katmanında
  desteklenir (kısmi); çalışma zamanı çeviricisinde `tip` → `type` eşlemesi
  bilinçli olarak yoktur.

Bu biçimlerin ayrıntıları, sürüm koşulları ve kabul kriterleri:
[`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md) ve
[`PYTHON_SOZDIZIMI_KAPSAMI.md`](PYTHON_SOZDIZIMI_KAPSAMI.md).

## 3. Değişkenler, koşullar ve döngüler

```pars
isim = "Ayşe"
yaş = 25
şehir = "İstanbul"

eğer yaş >= 18:
    yaz("Yetişkin")
yoksa yaş >= 13:
    yaz("Genç")
değilse:
    yaz("Çocuk")

durum = "çift" eğer yaş % 2 == 0 değilse "tek"

için i içinde aralık(5):
    yaz(i)

iken yaş > 0:
    yaş -= 1

kareler = [x ** 2 için x içinde aralık(1, 6)]
çiftler = [x için x içinde aralık(20) eğer x % 2 == 0]
```

## 4. Fonksiyonlar ve sınıflar

```pars
fonksiyon selamla(isim: str) -> str:
    döndür f"Merhaba, {isim}!"

fonksiyon topla(a: int, b: int = 0, *args, **kwargs) -> int:
    döndür a + b

sınıf Araba:
    fonksiyon __init__(öz, marka: str):
        öz.marka = marka

sınıf ElektrikliAraba(Araba):
    fonksiyon __init__(öz, marka: str, batarya: int):
        süper().__init__(marka)
        öz.batarya = batarya
```

`öz` Python'daki `self` yerine kullanılan sıradan bir parametre adıdır.

## 5. İstisnalar, modüller ve eşzamansızlık

```pars
dene:
    sonuç = 10 / 0
hariç SıfıraBölmeHatası:
    yaz("Sıfıra bölme!")
sonunda:
    yaz("İşlem tamamlandı")

içe_aktar matematik
içe_aktar numpy olarak np
den_aktar flask içe_aktar Flask

ile açık("dosya.txt", "w") olarak f:
    f.yaz("Merhaba PARS!")

eşzamansız fonksiyon veri_getir():
    bekle asyncio.sleep(0.1)
    döndür "tamam"
```

İstisna adları `PARS_ISTISNALAR` ile 32 benzersiz Python istisna sınıfına
eşlenir (66 Türkçe kayıt). Standart modüller için
[`PARS_STANDART_KUTUPHANE.md`](PARS_STANDART_KUTUPHANE.md), paket kurulumu için
[`PARS_PAKET_YONETICISI.md`](PARS_PAKET_YONETICISI.md) bakın.

## 6. Metot eşlemesi

25 `METOT_ESLEME` kaydı yalnızca **noktadan sonra ve `(` ile çağrılınca**
uygulanır; çalışma zamanı köprüsü önce nesnenin kendi Türkçe metodunu arar
([`TURKCE_API.md`](TURKCE_API.md)):

```pars
harfler = ["a", "b"]
harfler.ekle("c")       # append
harfler.sil("b")        # remove (çalışma zamanı köprüsüyle)
sözlük = {"ad": "Ayşe"}
sözlük.güncelle({"yaş": 20})  # update
```

> **Uyarı:** `m.küçük_harf()` → Python `lower()` ve `m.büyük_harf()` →
> Python `upper()` davranır (`"I".küçük_harf()` → `i`); Türkçe `I/İ` kurallı
> dönüşüm için bağımsız `küçük_harf(m)` / `büyük_harf(m)` yerleşiklerini
> kullanın. `türkçe.küçük_harf(...)` / `türkçe.büyük_harf(...)` modül
> çağrıları ise modüldeki `lower`/`upper` köprü takma adları sayesinde doğru
> Türkçe sonucu döner (`türkçe.küçük_harf("İSTANBUL")` → `istanbul`).

## 7. Yerleşikler ve statik denetim

- 125 PARS yerleşiği; 112'si Python yerleşiğine/davranışına eşlenir
  (bkz. [`BUILTIN_FONKSIYONLAR.md`](BUILTIN_FONKSIYONLAR.md)).
- `pars --denetle <dosya.pars>` AST + anlambilim + kademeli tip denetimi yapar;
  kodu çalıştırmaz. Gölge AST mimarisi için
  [`AST_MIMARISI.md`](AST_MIMARISI.md),
  [`ANLAMBILIM_MIMARISI.md`](ANLAMBILIM_MIMARISI.md),
  [`TIP_SISTEMI_MIMARISI.md`](TIP_SISTEMI_MIMARISI.md) bakın.

## 8. Sınırlar

- `değişken`, `işlev`, `döngü` anahtar kelimeleri **Planlandı, henüz yok**.
- Yerel C11 derleyicisi `parsc`, bu sözdizimin yalnızca sınırlı bir alt
  kümesini destekler; bkz. [`PARSC_C11_DERLEYICI.md`](PARSC_C11_DERLEYICI.md).
- 91 öne çıkan özellikten 17'si `planlandi`, 20'si `kismi` durumundadır;
  CPython 3.0–3.15 kataloğu 13.384 benzersiz kimlik içerir. Bkz.
  [`PYTHON_UYUMLULUK.md`](PYTHON_UYUMLULUK.md),
  [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md),
  [`PYTHON_SOZDIZIMI_KAPSAMI.md`](PYTHON_SOZDIZIMI_KAPSAMI.md) ve
  [`PARS_YOL_HARITASI.md`](PARS_YOL_HARITASI.md).
- Otopilot komutları ve durum dosyaları:
  [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md); yayın prosedürü:
  [`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md).
