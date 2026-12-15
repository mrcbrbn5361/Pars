---
title: Özellikler
description: PARS 1.0.5 temel yetenekleri.
---

PARS 1.0.5'in temel yetenekleri.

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

Genel Python standart kütüphanesi modülleri (Windows'ta 169 modül) ve 34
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

## 34 standart modül

`matematik`, `metin`, `liste`, `dosya`, `zaman`, `ag`, `veritabani` ve daha fazlası.
Ayrıca tüm genel Python standart modülleri dinamik köprüyle erişilebilir.

## AST tabanlı `.ekle()` köprüsü

Türkçe metot adları tür farkındalıklı çalışır: yerleşik listelerde `[1, 2].ekle(3)` → `append`; kullanıcı sınıfında kendi `ekle` metodu varsa o çağrılır (`sınıf Kutu: fonksiyon ekle(...)`) — çakışma olmaz.

## Türkçe hata ipuçları

`SyntaxError`, `NameError`, `TypeError`, `AttributeError`, `FileNotFoundError` ve `ZeroDivisionError` için Türkçe açıklama ve ipucu satırları gösterilir.

