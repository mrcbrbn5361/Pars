# Türkçe Dil Standardı (Alfabe, Kimlik ve Unicode)

> Bu belge **1.0.6**'da hayata geçirilen Türkçe alfabe ve Unicode kimlik
> standardını tanımlar (güncel sürüm `1.0.6`; sonraki hedef `1.0.7`).
> Uygulama kaynağı:
> [`pars/cekirdek/turkce.py`](../pars/cekirdek/turkce.py) ve
> [`pars/standart/turkce.py`](../pars/standart/turkce.py).
> API ayrıntıları: [`TURKCE_API.md`](TURKCE_API.md); çok sürümlü uyarlama
> planı: [`PARS_1.0.6_UYARLAMA_PLANI.md`](PARS_1.0.6_UYARLAMA_PLANI.md).

## 1. 29 harfli Türk alfabesi

| Küçük | `abcçdefgğhıijklmnoöprsştuüvyz` (29 harf) |
| --- | --- |
| Büyük | `ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ` (29 harf) |
| Toplam | `HARFLER` = 58 karakter |

`q`, `w`, `x` Türk alfabesinde yer almaz; ASCII harfleri ayrıca tanımlayıcı
kümesine dâhildir (uyumluluk için). Sabitler: `KUCUK_HARFLER`, `BUYUK_HARFLER`,
`HARFLER`; standart modülde `kucuk_harfler()`, `buyuk_harfler()`, `harfler()`
işlevleriyle sunulur.

## 2. Çekirdek tanımlayıcı standardı

`kimlik_dogrula(ad)` aşağıdaki kuralları uygular:

1. Ad boş olamaz ve `str` olmalıdır.
2. **İlk karakter:** ASCII harf (`a-zA-Z`), 29 Türkçe küçük/büyük harf veya `_`.
3. **Devam karakterleri:** ilk karakter kümesi + ASCII rakamlar (`0-9`).
4. Birleşik işaretler, boşluk, tire, nokta, ASCII dışı rakamlar ve diğer
   Unicode kategorileri **reddedilir**.
5. **Anahtar kelime denetimi bu işlevin görev değildir**; sözdizimi katmanı
   anahtar kelimeleri ayrıca değerlendirir.

Örnekler:

| Ad | `kimlik_dogrula` | Sebep |
| --- | --- | --- |
| `ışık`, `İstanbul`, `öğrenci_adı`, `_geçici2` | `doğru` | Çekirdek kümeye uygun |
| `ȧ` (`a` + U+0307), `1ad`, `ad-soyad`, `ad.soyad` | `yanlış` | Birleşik işaret / rakamla başlama / ayraç |

## 3. Tokenizer ve birleşik işaret (NFD) davranışı

[`pars/cekirdek/tokenizer.py`](../pars/cekirdek/tokenizer.py) kayıpsız
tokenizasyon sırasında tanımlayıcı **devamında** birleşik işaret bloklarını
kabul eder: `U+0300–U+036F`, `U+1AB0–U+1AFF`, `U+1DC0–U+1DFF`,
`U+20D0–U+20FF`, `U+FE20–U+FE2F`. Böylece NFD biçiminde yazılmış bir ad tek
`ISIM` token'ı olarak okunur ve çeviri sırasında parçalanmaz.

Bu **tokenizer kolaylığı**, çekirdek kimlik standardını değiştirmez:
`kimlik_dogrula("i\u0307")` → `yanlış`. Yani birleşik işaretli NFD yazım
tokenizer devamında kabul edilse bile çekirdek kimlik doğrulamasında reddedilir;
kaynak kodda NFC yazımı esastır. Normalizasyon çakışmalarını otomatik
dönüştürmek yerine tespit etme politikası
[bölüm 5](#5-nfcnfd-ve-normalizasyon-çekişme-politikası) içinde açıklanmıştır.

## 4. Python XID uyumluluk katmanı

`python_kimlik_dogrula(ad)` doğrudan `str.isidentifier()` sonucunu döndürür.
Python kimlik kuralları NFKC normalizasyonu ve çok daha geniş Unicode
kategorilerini kapsar; PARS çekirdek kümesi bilinçli olarak **daha dar ve
deterministik** tutulur.

- PARS çekirdek kimliği → her zaman geçerli bir Python kimliğidir (29 Türkçe
  harf + ASCII harf + `_` XID kümesindedir).
- Her geçerli Python XID kimliği → PARS çekirdek standardına uygun **değildir**
  (ör. Unicode harfleri, birleşik işaretler, ASCII dışı rakamlar).
- Python modüllerine ve köprü nesnelerine erişilirken çekirdek küme dışındaki
  Unicode adlar için Python XID katmanı ve dinamik köprü devreye girer;
  Türkçe PARS kaynak kodu için çekirdek standart geçerlidir.

## 5. NFC/NFD ve normalizasyon çakışma politikası

| İşlev | Davranış |
| --- | --- |
| `nfc(metin)` | `unicodedata.normalize('NFC', metin)` |
| `nfd(metin)` | `unicodedata.normalize('NFD', metin)` |
| `nfc_olmayanlar(adlar)` | NFC biçiminde **olmayan** özgün yazımları tekil olarak, girdi sırasıyla döndürür |
| `normalizasyon_cekismeleri(adlar)` | Aynı NFC biçimine düşen **farklı** özgün yazımları `{nfc_bicim: sıralı_yazımlar}` olarak gruplar; yalnızca çakışan grupları döndürür |

**Politika:** Kullanıcı adını otomatik olarak NFC'ye çevirmez veya
değiştirmez; **tespit eder ve raporlar**. Aynı adın NFC ve NFD yazımları
birlikte kullanıldığında sessizce tek bir kimlik gibi davranmak yerine
çakışma raporlanır. Bu, kaynak dosyaları ve sembol tablolarında beklenmeyen
ad birleşmelerini önler.

```pars
içe_aktar türkçe

# "s\u0327" = s + birleşik çengel (NFD); NFC karşılığı "ş"
yaz(türkçe.nfc_olmayanlar(["s\u0327", "ş"]))          # [ş]
yaz(türkçe.normalizasyon_cekismeleri(["s\u0327", "ş"]))  # {ş: [ş, ş]}
```

> Not: `"i\u0307"` (i + birleşik nokta) ve `"ı\u0307"` kendi başına NFC
> zaten değiştirmediği için örnek olarak uygun değildir;
> `nfc_olmayanlar(["ışık", "i\u0307"])` boş liste döndürür. NFD örneği
> olarak `s\u0327` / `c\u0327` / `g\u0306` kullanılabilir.
>
> `nfc`, `nfd`, `nfc_olmayanlar` ve `normalizasyon_cekismeleri` PARS
> yerleşikleri değildir; `türkçe` standart modülü veya
> `pars.cekirdek.turkce` üzerinden erişilir. Yerleşik olanlar yalnızca
> `küçük_harf`/`kucuk_harf`, `büyük_harf`/`buyuk_harf`,
> `başlık_harf`/`baslik_harf`, `kimlik_doğrula`/`kimlik_dogrula` ve
> `python_kimlik_doğrula`/`python_kimlik_dogrula` adlarıdır.
>
> **Köprü takma adları:** `türkçe.küçük_harf(...)` ve `türkçe.büyük_harf(...)`
> noktalı çağrıları çevirici tarafından `lower`/`upper`'a çevrilir; modülde
> `lower = kucuk_harf` ve `upper = buyuk_harf` takma adları tanımlıdır.
> Bu nedenle çağrılar doğru çalışır: `türkçe.küçük_harf("İSTANBUL")` →
> `istanbul`, `türkçe.büyük_harf("ışık")` → `IŞIK`, `türkçe.lower("İ")` → `i`,
> `türkçe.upper("i")` → `İ`. Bağımsız `küçük_harf(...)`/`büyük_harf(...)`
> yerleşikleri de aynı çekirdek işlevleri çağırır.

## 6. Türkçe büyük / küçük / başlık harfi kuralları

| Dönüşüm | Kural | Python `str.lower()` / `str.upper()` ile fark |
| --- | --- | --- |
| `küçük_harf` / `kucuk_harf` | `I → ı`, `İ → i`; diğerleri `str.lower()` | Python `I → i` yapar; Türkçe `I → ı` gerekir |
| `büyük_harf` / `buyuk_harf` | `i → İ`, `ı → I`; diğerleri `str.upper()` | Python `i → I` yapar; Türkçe `i → İ` gerekir |
| `başlık_harf` / `baslik_harf` | Alfabetik olmayan her karakter sözcük sınırı; sözcük başı `büyük_harf`, kalanı `küçük_harf` | Türkçe `I/İ` duyarlılığı korunur |

Uygulama `translate()` + `lower()`/`upper()` kullanır; `İ` küçültüldüğünde
birleşik nokta (`U+0307`) **oluşmaz**, tek kod noktası `i` üretilir.

```pars
yaz(küçük_harf("IŞIK İSTANBUL"))  # ışık istanbul
yaz(büyük_harf("ışık istanbul"))  # IŞIK İSTANBUL
yaz(başlık_harf("istanbul ışık")) # İstanbul Işık

metin = "İstanbul"
yaz(metin.lower())                # i̇stanbul (Python yerel kuralı: birleşik nokta)
yaz(küçük_harf(metin))            # istanbul (Türkçe kuralı)
```

> **Uyarı:** `metin.küçük_harf()` metin metodu
> [`METOT_ESLEME`](TURKCE_API.md) tarafından Python `lower()`'a çevrilir
> (`"I".küçük_harf()` → `i`); Türkçe `I/İ` duyarlılığı için bağımsız
> `küçük_harf(...)` / `büyük_harf(...)` yerleşiklerini veya
> `türkçe.küçük_harf(...)` / `türkçe.büyük_harf(...)` modül çağrılarını
> kullanın (modülde `lower`/`upper` köprü takma adları vardır).

## 7. Anahtar kelime standardı

### 7.1 Mevcut anahtar kelimeler

`.autopilot/INVENTORY.json` → `turkce_eslemeler`: **62 kayıt**, **41 ASCII
kayıt**, **39 benzersiz Python anahtar kelimesi** (39'u `KELIME_ESLEME`
içinde; `yield from` birleşik eşleme olarak ayrı değerlendirilir).

Başlıca Türkçe anahtar kelimeler:

`eğer` (`eger`), `yoksa`, `değilse`, `iken`, `için`, `içinde`/`içindedir`,
`fonksiyon`, `döndür` (`dondur`), `sınıf`, `ver`/`verden`, `içe_aktar`,
`den_aktar`, `olarak`, `dene`, `hariç`, `sonunda`, `yükselt`, `ile`, `geç`,
`kes`, `devam`, `sil`, `iddia`, `global`, `yerel_değil`, `eşzamansız`,
`bekle`, `ve`, `veya`, `değil`, `doğru`, `yanlış`, `yok`, `süper`, `eşleş`,
`kalıp`, `özdeş`/`dır`, `lambda`.

Noktadan sonra gelen adlar anahtar kelime olarak çevrilmez (`dosya.sil`
güvenlidir); ASCII yazımlar da kabul edilir. Ayrıntılar:
[`PARS_SOZDIZIMI.md`](PARS_SOZDIZIMI.md),
[`SOZDIZIMI_REHBERI.md`](SOZDIZIMI_REHBERI.md).

### 7.2 Planlanan `değişken` / `işlev` / `döngü` çatışkısı

> **Planlandı — HENÜZ YOK.** `değişken`, `işlev` ve `döngü` anahtar
> kelimeleri 1.0.6 itibarıyla **bulunmaz** ve 1.0.6 kapsamına alınmamıştır.
> Mevcut sözdizimi `isim = ...`,
> `fonksiyon ...:`, `için ... içinde ...:` biçimindedir.

Bu üç kelimenin ileride anahtar kelime yapılması, mevcut PARS kodunda
`değişken`, `işlev` veya `döngü` adlı değişken/parametre/sınıf üyesi
bulunma olasılığı nedeniyle **geriye uyumluluk analizi gerektirir**:

1. Envanter taraması: örnekler, testler ve kullanıcı kodunda bu adların
   tanımlayıcı olarak geçtiği yerlerin belirlenmesi.
2. Bağlam ayrımı: noktadan sonraki niteliklerde (`nesne.değişken`) ve
   çağrı(argüman) konumlarında çevrimdışı bırakma kuralının korunması
   (`sil` anahtar kelimesi / `liste.sil(x)` metot eşlemesi emsalidir).
3. Geçiş stratejisi: önce uyarı/isteğe bağlı etkinleştirme, ardından kırıcı
   değişiklik olarak MAJOR sürüm kararı
   ([`SURUM_POLITIKASI.md`](SURUM_POLITIKASI.md)).
4. Karar verilmeden bu kelimelerin "destekleniyor" olarak belgelenmemesi.
