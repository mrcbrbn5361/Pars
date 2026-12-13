# PARS Dili — LLM için Başvuru

PARS, Python 3.10+ üzerinde çalışan **Türkçe sözdizimli** bir programlama dilidir.
Kaynak kod Türkçe anahtar kelimelerle yazılır; PARS bunu Python'a çevirip çalıştırır.
Bu nedenle Python'un tüm kütüphaneleri ve nesne modeli kullanılabilir.

- Paket: `pars-turkce-dil` (PyPI) · Komutlar: `pars`, `parskur`, `parspy`, `parskopru`
- Dosya uzantısı: `.pars` (eski `.prs` ve `.kolay` da çalışır)
- Lisans: MIT

## 1. Kurulum ve çalıştırma

```bash
pip install pars-turkce-dil
pars merhaba.pars
pars -g                # REPL
pars --surum
```

## 2. Sözcüksel kurallar

- Kaynak dosyalar **UTF-8**'dir (BOM otomatik temizlenir).
- Türkçe karakterli yazım birincildir; ASCII alternatifleri uyumluluk içindir.
- Yorumlar `#` ile başlar; string ve yorumların içi asla çevrilmez.
- String önekleri: `r`, `b`, `f`, `rb`, `fr` …; şablon dizesi `ş"..."` → `t"..."` (Python 3.14+).
- Sayılar: ondalık, hex `0xFF`, binary `0b101`, octal `0o17`, alt çizgi `1_000`, karmaşık `2j`.
- Girinti blokları belirler (Python ile aynı).

## 3. Anahtar kelimeler

| PARS | Python | PARS | Python |
|---|---|---|---|
| `eğer` / `eger` | `if` | `fonksiyon` | `def` |
| `yoksa` | `elif` | `döndür` / `dondur` | `return` |
| `değilse` / `degilse` | `else` | `sınıf` / `sinif` | `class` |
| `iken` | `while` | `içe_aktar` / `ice_aktar` | `import` |
| `için` / `icin` | `for` | `den_aktar` | `from` |
| `içinde` / `icinde` | `in` | `olarak` | `as` |
| `dene` | `try` | `hariç` / `haric` | `except` |
| `sonunda` | `finally` | `yükselt` / `yukselt` | `raise` |
| `ile` | `with` | `geç` / `gec` | `pass` |
| `kes` | `break` | `devam` | `continue` |
| `sil` | `del` | `iddia` | `assert` |
| `global` | `global` | `yerel_değil` | `nonlocal` |
| `eşzamansız` | `async` | `bekle` | `await` |
| `ver` | `yield` | `verden` | `yield from` |
| `lambda` | `lambda` | `eşleş` / `esles` | `match` |
| `kalıp` / `kalip` | `case` | `tembel içe_aktar` | `lazy import` |

Mantıksal: `ve` (`and`), `veya` (`or`), `değil` (`not`).
Değerler: `doğru` (`True`), `yanlış` (`False`), `yok` (`None`).

> `tembel` yumuşak anahtar kelimedir: yalnızca `içe_aktar`'dan önce `lazy` olur;
> `tembel = 10` normal değişkendir.

## 4. Örnekler

### Merhaba

```pars
yaz("Merhaba, Dünya!")
```

### Koşul ve döngü

```pars
yaş = 20
eğer yaş >= 18:
    yaz("Yetişkin")
yoksa yaş >= 13:
    yaz("Genç")
değilse:
    yaz("Çocuk")

için i içinde aralık(3):
    yaz(i)
```

### Fonksiyon

```pars
fonksiyon topla(a, b=1):
    döndür a + b

yaz(topla(2, 3))
```

### Sınıf

```pars
sınıf Kisi:
    fonksiyon __init__(öz, ad):
        öz.ad = ad

    fonksiyon selamla(öz):
        döndür f"Merhaba, {öz.ad}!"

yaz(Kisi("PARS").selamla())
```

### Eşleştirme

```pars
eşleş değer:
    kalıp 1:
        yaz("bir")
    kalıp [a, b]:
        yaz(f"iki eleman: {a}, {b}")
    kalıp _:
        yaz("başka")
```

### Hata yönetimi

```pars
dene:
    yaz(1 / 0)
hariç ZeroDivisionError olarak hata:
    yaz(f"Hata: {hata}")
sonunda:
    yaz("bitti")
```

### Üreteç

```pars
fonksiyon sayılar():
    ver 1
    ver 2

fonksiyon kopyala(kaynak):
    verden kaynak
```

### Dosya

```pars
ile açık("veri.txt", "w") olarak f:
    f.write("merhaba")
```

`açık` metin modunda UTF-8 varsayılanı kullanır.

## 5. Yerleşik fonksiyonlar (özet)

`yaz`, `girdial` / `oku`, `uzunluk`, `tip`, `aralık`, `sırala`, `tam_sayı`,
`ondalıklı`, `yazıya_çevir`, `liste`, `sözlük`, `küme`, `demet`, `mutlak`,
`yuvarlak`, `toplam`, `maksimum`, `minimum`, `harita`, `filtre`,
`numaralandır`, `sıkıştır`, `tümü`, `herhangi`, `sonraki`, `tersine`,
`açık`, `kimlik`, `dir`, `yardım`, `özellikler`, `nitelik_al`, `nitelik_ata`,
`nitelik_sil`, `nitelik_var_mı`, `türünden_mi`, `çağrılabilir_mi`,
`nesne`, `süper`, `özellik`, `statik_metot`, `sınıf_metot`, `çıkış`,
`değerlendir`, `çalıştır_kod`, `derle`, `modül_al`.

ASCII alternatifleri de geçerlidir (`tam_sayi`, `sirala` …).

## 6. Standart kütüphane (34 modül)

`matematik`, `istatistik`, `metin`, `liste`, `koleksiyonlar`,
`yinelenebilirler`, `fonksiyonel`, `dosya`, `yol`, `zaman`, `takvim`,
`sistem`, `isletim`, `surec`, `iplik`, `gunluk`, `rastgele`, `sifreleme`,
`sikistirma`, `sayi`, `kopya`, `veri`, `veri_siniflari`, `ag`, `veritabani`,
`arguman`, `deneme`, `kopru`, `ikili_arama`, `islemci`, `karmasik`, `kesir`,
`oncelikli_kuyruk`, `ondalik`.

```pars
içe_aktar matematik
içe_aktar koleksiyonlar
yaz(matematik.asal_mi(97))
yaz(koleksiyonlar.en_sik("pars gibi pars"))
```

## 7. Köprü (Python kütüphaneleri)

```pars
içe_aktar köprü
istek = köprü.bagla("requests")
yanit = istek.get("https://ornek.com")
yaz(yanit.status_code)
```

Nitelik adları noktadan sonra çevrilmez: `yanit.status_code` Python'daki adıyla kalır.
`pars köprü <modül>` ile Türkçe karşılıkları listelenir.

## 8. Modül ve paket yazma

Yerel `.pars` dosyaları ve `__init__.pars` içeren klasörler `içe_aktar` ile yüklenir.

```bash
pars yeni benim-kutuphanem --kutuphane
```

Üretilen yapı:

```
benim-kutuphanem/
  benim_kutuphanem/
    __init__.py      # paketleme için boş
    __init__.pars    # PARS kodu
  pyproject.toml
  testler/test_benim_kutuphanem.pars
```

> Python paket/dizin adları **ASCII** olmalıdır (`ç/ğ/ı/ş` kullanılmaz);
> Türkçeleştirme sözdizimi, komut ve doküman düzeyinde yapılır.

## 9. Komut satırı

```bash
pars dosya.pars             # çalıştır
pars -g                     # REPL
pars -cevir dosya.pars      # Python karşılığı
pars -kontrol dosya.pars    # sözdizimi kontrolü
pars derle dosya.pars       # Python dosyasına derle
pars goster dosya.pars      # çalıştır + Python kodunu göster
pars yeni proje             # proje iskeleti
pars yeni paket --kutuphane  # kütüphane iskeleti
pars köprü <modül>          # Python kütüphanesini uyarla
pars çalıştır <komut>       # sistem komutu
```

## 10. Paket yönetimi

```bash
parskur yükle requests
parskur kaldır requests
parskur listele
parskur güncelle
parskur ara pars
parskur indeks
parskur yayınla dist/*.whl
```

PARS Paket İndeksi: `https://mrcbrbn5361.github.io/Pars/simple/`

```bash
pip install --index-url https://mrcbrbn5361.github.io/Pars/simple/ pars-ornek-merhaba
```

## 11. LLM için kurallar

PARS kodu üretirken:

1. **Türkçe birincil anahtar kelimeleri** kullan (`eğer`, `için`, `döndür`); ASCII alternatifleri yalnızca gerekiyorsa.
2. Python kütüphanesi çağrılarını, metot ve nitelik adlarını **çevirme**: `requests.get`, `f.write`, `os.path`.
3. String ve yorumların içeriğini değiştirme; yalnızca f-string süslü parantez içindeki ifadeler çevrilir.
4. Türkçe karakterleri doğru yaz; dosyayı UTF-8 kaydet.
5. Blokları girintiyle belirt; `:` unutma.
6. Paket/dizin adlarında ASCII kullan.
7. Ürettiğin kodu doğrula:

```bash
pars -kontrol dosya.pars
pars dosya.pars
```

8. Karmaşık projelerde önce `pars yeni <ad> --kutuphane` veya `pars yeni <ad>` iskeletini kullan.
