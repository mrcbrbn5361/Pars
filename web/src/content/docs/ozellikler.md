---
title: Özellikler
description: PARS dilinin temel yetenekleri ve sürümlere göre eklenen özellikler.
---

## Türkçe yerleşik ve metotlar (1.0.8)

- `bölüm_kalan(17, 5)` bölümü ve kalanı `(3, 2)` olarak döndürür.
- `"ön-metin".ön_eki_kaldır("ön-")` ve `"metin-son".son_eki_kaldır("-son")`
  çağrıları `"metin"` değerini döndürür.
- Bu çağrılar PARS dosyalarında ve etkileşimli konsolda kullanılabilir.

## Türkçe/Unicode çekirdek (1.0.6)

`pars/cekirdek/turkce.py` Türkçe alfabe ve Unicode yardımcılarını sağlar:

- 29 küçük + 29 büyük Türk harfi (`KUCUK_HARFLER`, `BUYUK_HARFLER`,
  `HARFLER` = 58 karakter).
- `kucuk_harf`/`küçük_harf` (`I→ı`, `İ→i`), `buyuk_harf`/`büyük_harf`
  (`i→İ`, `ı→I`), `baslik_harf`/`başlık_harf`.
- `kimlik_dogrula`/`kimlik_doğrula`,
  `python_kimlik_dogrula`/`python_kimlik_doğrula`.
- NFC/NFD yardımcıları: `nfc`, `nfd`, `nfc_olmayanlar`,
  `normalizasyon_cekismeleri`.
- Tokenizer birleşik işaret bloklarını (`U+0300–U+036F` vb.) tanımlayıcı
  devamı olarak kabul eder; çekirdek `kimlik_dogrula` bu biçimleri reddeder.

```pars
yaz(küçük_harf("İSTANBUL"))  # istanbul
yaz(büyük_harf("ışık"))       # IŞIK
```

## `türkçe` / `turkce` standart modülü (1.0.6)

35. standart modül olan `türkçe` (`turkce`) çekirdek yardımcılarını modül
arayüzüyle sunar. `pars.standart.__all__` içinde `turkce`,
`STANDART_MODULLER` içinde `türkçe` adıyla kayıtlıdır; `içe_aktar türkçe`
veya `içe_aktar turkce` ile kullanılabilir:

```pars
içe_aktar türkçe
yaz(türkçe.küçük_harf("İSTANBUL"))  # istanbul
yaz(türkçe.büyük_harf("ışık"))       # IŞIK
```

`lower`/`upper` köprü takma adları sayesinde `türkçe.küçük_harf(...)` ve
`türkçe.büyük_harf(...)` noktalı çağrıları çeviriden sonra da doğru Türkçe
sonucu döndürür. Modülde ayrıca `harfler()`, `kucuk_harfler()`,
`buyuk_harfler()`, `kimlik_dogrula`, `python_kimlik_dogrula`,
`nfc_olmayanlar` ve `normalizasyon_cekismeleri` bulunur.

## Sürüme bağlı sözdizimi (1.0.6)

| PARS sözdizimi | Python karşılığı | Gereken Python sürümü |
| --- | --- | --- |
| `hariç* Hata:` | `except* Hata:` | 3.11+ (PEP 654) |
| `fonksiyon f[T](x: T) -> T:` | `def f[T](x: T) -> T:` | 3.12+ (PEP 695) |
| `ş"Merhaba {isim}"` / `Ş"..."` | `t"Merhaba {isim}"` | 3.14+ (PEP 750) |
| `hariç A, B:` | `except A, B:` | 3.14+ (PEP 758) |
| `tembel içe_aktar matematik` | `lazy import` | 3.15+ (PEP 810) |

Bu biçimler çeviri, AST/analiz ve sürüme duyarlı testlerle desteklenir;
çalışma zamanı davranışı kullanılan Python sürümüne bağlıdır. `tip Sayi = int`
(PEP 695 type) yalnız AST/`pars --denetle` katmanında desteklenir; çalışma
zamanı çevirisi yoktur. `parse_ast` parantezsiz çoklu `hariç` ve
`tembel içe_aktar` biçimlerini henüz ayrıştırmaz; parantezli `hariç (A, B):`
her sürümde geçerlidir.

## Yerleşikler ve metot eşlemesi (1.0.6)

- `PARS_BUILTINS` 125 ada ulaştı: `küçük_harf`/`kucuk_harf`,
  `büyük_harf`/`buyuk_harf`, `başlık_harf`/`baslik_harf`,
  `kimlik_doğrula`/`kimlik_dogrula`,
  `python_kimlik_doğrula`/`python_kimlik_dogrula` (10 yeni ad).
- `METOT_ESLEME` 25 kayda çıktı: `büyük_harf`→`upper`,
  `küçük_harf`→`lower`, `sil`→`remove`, `güncelle`→`update`.
- `ekle`, `sil`, `güncelle` metot çağrıları çalışma zamanı köprüsüyle
  çözülür; kullanıcı sınıfında aynı adlı metot varsa o çağrılır.

## Otopilot ve CPython API kataloğu (1.0.6)

- `tools/pars_autopilot/`: 9-devri sürüm motoru (`versioning.py`), atomik
  durum/kilit yönetimi (`state.py`), canlı envanter (`inventory.py`),
  CPython kaynak tarayıcısı (`cpython_tarayici.py`) ve CLI (`cli.py`).
- `.autopilot/`: `STATE.json`, `ROADMAP.json` (23 aşama / 54 görev),
  `INVENTORY.json`, `PROGRESS.json`, `FAILURES.json`, `VERSION.json`,
  `LOCK.json`, `PYTHON_KATALOGU.json`.
- CPython 3.0–3.15 kaynak tabanlı API kataloğu: 16 final arşiv, **13.384**
  benzersiz kimlik; 3.15'te **10.975** mevcut ve **2.409** kaldırılmış kayıt;
  37 taranamayan kayıt ve 5 hariç modül.
- `python_surumleri.json`: 16 sürüm / **91** öne çıkan Python özelliği
  (`destekleniyor`, `kismi`, `uyumluluk`, `planlandi` durumlarıyla).

## Python 3.10–3.15 uyumluluk doğrulama testleri (1.0.7)

1.0.7 bir uyumluluk doğrulama ve test sürümüdür; yeni dil özelliği eklemez.
Çalışma zamanı hedefi Python 3.10–3.15'tir (`requires-python >= 3.10`);
Python 3.0–3.9 için çalışma zamanı desteği yoktur.

- `testler/test_python_uyumluluk.py`: Python 3.10–3.15 aralık ve
  `requires-python` denetimi; PEP 654 (`hariç*` → `except*`), PEP 695
  (`fonksiyon f[T]`, `tip Sayi = int` AST), PEP 750 (`ş"..."` → `t"..."`),
  PEP 758 (`hariç A, B:` → `except A, B:`) ve PEP 810 (`tembel içe_aktar` →
  `lazy import`) çeviri/AST testleri ve sürüm koşullu çalışma zamanı
  testleri; Türkçe harf dönüşümleri, 58 harflik alfabe, NFC/NFD, kimlik
  doğrulama, anahtar kelime çevirisi, dosya adı/yorum, hata mesajı ve satır
  sonu testleri.
- `dokuman/PARS_1.0.7_UYARLAMA_PLANI.md`: Python 3.10–3.15 çalışma zamanı
  hedefi, doğru PEP tanımları, sürüm tablosu, test/doğrulama stratejisi ve
  risk planı.

## Kendi kendini güncelleme

```bash
pars güncelle              # PARS'ı PyPI'den güncelle
pars güncelle --kontrol-et # Yalnızca yeni sürüm var mı denetle
```

`PARS_GUNCELLEME_KONTROLU=1` iken `pars --sürüm` yeni sürümü bildirir. Güncelleme
yalnızca HTTPS üzerinden PyPI'a bağlanır; editable kurulumlarda yükseltme atlanır.
`parskur güncelle` ise PARS paketlerini günceller.

## UTF-8 konsol garantisi

stdin/stdout/stderr tüm giriş noktalarında UTF-8'dir; `aç()` metin modunda
varsayılan olarak UTF-8 kullanır.

## Türkçe sözdizimi ve metot köprüsü

Tüm anahtar kelimeler Türkçedir. Liste/metin/sözlük metotları Türkçe de çağrılabilir:

```pars
liste = [2, 1]
liste.sırala()
metin = "a,b".böl(",")
sozluk = {"a": 1}
yaz(sozluk.anahtarlar())
```

## Eşleştirme (`eşleş` / `kalıp`)

```pars
eşleş değer:
    kalıp 1:
        yaz("bir")
    kalıp _:
        yaz("başka")
```

## Üreteçler ve `verden`

```pars
fonksiyon sayılar():
    ver 1
    ver 2

fonksiyon kopyala(kaynak):
    verden kaynak
```

## Tembel içe aktarma (Python 3.15+)

```pars
tembel içe aktar matematik
```

## parsc C11 çekirdeği

`parsc/`, PARS kodunu saf C11'e çeviren bağımsız bir derleyici çekirdeğidir
(lexer → parser/AST → codegen/C11). Fonksiyonlar, metin/liste, döngüler ve
mantıksal işleçler desteklenir:

```bash
pars derle program.pars --native -o program
```

Windows'ta yerel derleyici arayışı `PATH` → MinGW-w64 → MSVC sırasıyla yapılır;
hiçbiri yoksa WSL (`pars-ubuntu`) içindeki `gcc` kullanılır. parsc ikilisi
kullanıcı geçici dizininde önbelleklenir. `aralık(baş, bitiş, adım)` (tam sayı
parametrelerle), `genel` bildirimi ve Python semantikli `%` (negatiflerde de:
`-7 % 2` → `1`) parsc'de desteklenir. Büyük tablolar heap'te tutulur; aşırı iç içe
ifade, blok ve listeler çökme yerine Türkçe hata verir (parser 256, codegen 4096,
liste yazdırma 256 düzey). Ayrıntılar için `dokuman/PARSC_C11_DERLEYICI.md`
dosyasına bakın.

## Otomatik dinamik çeviri köprüsü

Genel Python standart kütüphanesi modülleri (Windows'ta 169 modül) ve 35
Türkçe standart modül, dinamik köprü üzerinden erişilebilir. Türkçe adlar
desteklenir; orijinal İngilizce adlar geriye dönük uyumluluk için korunur:

```pars
içe_aktar json
veri = json.loads('{"ad": "PARS"}')
yaz(veri["ad"])
```

## Python kütüphane köprüsü

```pars
içe_aktar köprü
istek = köprü.bagla("requests")
```

## Otomatik `.pars` import kancası

`modul.pars` ve `__init__.pars` içeren paketler doğrudan içe aktarılır:

```pars
içe_aktar benim_paketim
den_aktar benim_paketim içe_aktar fonksiyonum
```

## 35 standart modül

`matematik`, `metin`, `liste`, `dosya`, `zaman`, `ag`, `veritabani`, `türkçe`
(`turkce`) ve daha fazlası. Ayrıca tüm genel Python standart modülleri dinamik
köprüyle erişilebilir.

## AST tabanlı `.ekle()` köprüsü

Türkçe metot adları tür farkındalıklı çalışır: yerleşik listelerde `[1, 2].ekle(3)` → `append`; kullanıcı sınıfında kendi `ekle` metodu varsa o çağrılır (`sınıf Kutu: fonksiyon ekle(...)`) — çakışma olmaz.

## Türkçe hata ipuçları

`SyntaxError`, `NameError`, `TypeError`, `AttributeError`, `FileNotFoundError` ve `ZeroDivisionError` için Türkçe açıklama ve ipucu satırları gösterilir.

