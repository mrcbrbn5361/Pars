# Anlambilim Mimarisi (Semantic Analyzer, 1.0.5)

Bu belge, gölge AST üzerinde çalışan bağımsız anlambilim katmanını açıklar.
Katman kod **yürütmez**, `exec()` çağırmaz ve mevcut çeviriciyi kullanmaz;
yalnızca `pars/cekirdek/sozdizimi` AST'si üzerinde salt analiz yapar.

## Dosya yapısı

| Dosya | Görev |
| --- | --- |
| `pars/cekirdek/anlambilim/semboller.py` | `SembolTuru`, `Sembol`, yerleşik ad kümesi |
| `pars/cekirdek/anlambilim/kapsam.py` | `Kapsam` ağacı, tanımlama ve ad arama |
| `pars/cekirdek/anlambilim/cozumleyici.py` | AST gezici, `Cozumleyici`, `AnalizSonucu`, `analiz_et` |
| `pars/cekirdek/anlambilim/hatalar.py` | `AnlambilimHatasi` (Türkçe, konumlu) |
| `pars/cekirdek/anlambilim/__init__.py` | Genel arayüz |

## Mimari

```
PARS kaynağı
  → sozdizimi/parser.py  → AST (Program)
  → anlambilim/cozumleyici.py
        → kapsam ağacı (Kapsam)
        → sembol tablosu (Sembol)
        → hatalar (AnlambilimHatasi)
  → AnalizSonucu(kok_kapsam, hatalar)
```

## Sembol tablosu

`Sembol` şu bilgileri taşır: `ad`, `tur`, `konum` (AST kaynak konumu),
`kapsam` (tanımlandığı kapsam) ve fonksiyonlar için `parametreler`.

`SembolTuru` değerleri: `değişken`, `fonksiyon`, `parametre`,
`döngü değişkeni`, `yerleşik`, `modül`.

Semboller kapsamların `semboller` sözlüğünde tutulur; tablo düz bir isim
listesi değildir. Yerleşik adlar kapsam ağacına yazılmaz, ayrı bir kümede
tutulur (bkz. "Yerleşik isim politikası").

## Kapsam yönetimi

Mevcut PARS/Python davranışı esas alınır:

- **Modül kapsamı:** Her program için kök kapsam (`<program>`).
- **Fonksiyon kapsamı:** `fonksiyon` tanımı yeni bir alt kapsam açar;
  parametreler yalnızca bu kapsamda görünür.
- **İç içe fonksiyonlar:** Her tanım kendi kapsamını açar; iç fonksiyon
  üst fonksiyonun yerel adlarını okuyabilir (closure).
- **Bloklar yeni kapsam açmaz:** `eğer`, `değilse`, `iken` ve `için`
  gövdeleri aynı kapsamda çalışır (Python davranışı).
- **Döngü değişkeni:** Döngü değişkeni bulunduğu kapsamda tanımlanır ve
  döngüden sonra da görünür (Python davranışı).
- Aynı ad farklı kapsamlarda birbirinden bağımsız sembollerdir (gölgeleme).

`Kapsam` API'si: `tanimla()`, `ara()` (yalnız yerel), `zincir()`,
`zincirde_ara()` (üst kapsamlar), `kok`, `yol()`.

## Ad çözümleme algoritması

Bir `Identifier` görüldüğünde:

1. Bulunulan kapsamdan köke doğru `zincirde_ara(ad)` çalıştırılır.
2. Bulunamazsa yerleşik ad kümesine bakılır (`yerlesik_adlari()`).
3. O da yoksa `AnlambilimHatasi` üretilir: `'ad' adı tanımlanmamış.`

Atama hedefi ile okuma ayrılır: `Assignment` düğümünde önce sağ taraf
çözümlenir, sonra hedef tanımlanır. Böylece `x = 1; x = x + 1` geçerli,
`x = x + 1` (ilk tanım yoksa) hatalıdır.

## Yerleşik isim politikası

`yerlesik_adlari()` şunları birleştirir:

- Python yerleşikleri (çalışma zamanında `__builtins__` tam olarak sunulur),
- `PARS_BUILTINS` (`yaz`, `aralık`, `uzunluk`, `tip`, `liste`, …),
- `PARS_ISTISNALAR` (`Hata`, `TürHatası`, …),
- `yurutucu.STANDART_MODULLER` kayıtlarındaki Türkçe ve ASCII modül adları,
- `__name__`, `__file__`, `PARS_SURUM`.

Politika: dinamik Python köprüsüyle gelen dış adlar, ancak bir `içe_aktar`
deyimiyle tanımlandıktan sonra çözümlenmelidir. Bu dilimde AST'de içe
aktarma düğümü yoktur; bu nedenle içe aktarılmış dış adlar kapsam dışıdır ve
tanımsız ad hatası verebilir. Nitelik çözümlemesi (`modül.nitelik`)
çalışma zamanına bırakılır; yalnızca hedef ifade çözümlenir.

34 standart modülün kayıt sistemi değiştirilmez; Python köprüsü native PARS
desteği sayılmaz.

## Hata modeli

`AnlambilimHatasi` Türkçe mesaj ve isteğe bağlı `Konum` taşır:

```
satır 3, sütun 5: 'bilinmeyen' adı tanımlanmamış.
```

Ele alınan durumlar: tanımsız ad, aynı kapsamda çakışan tanım (ör. iki kez
fonksiyon), yinelenen parametre, döngü dışında `kes`/`devam`, fonksiyon
dışında `döndür`. Sözdizimi hataları bu katmanda değil, parser'da raporlanır.

Analiz durmaz: hatalar toplanır ve `AnalizSonucu.hatalar` listesinde döner.

## Genel API

```python
from pars.cekirdek.sozdizimi import parse_ast
from pars.cekirdek.anlambilim import analiz_et

sonuc = analiz_et(parse_ast('x = 1\nyaz(x)\n'))
assert sonuc.basarili
print(sonuc.hata_mesajlari())
for kapsam in sonuc.kapsamlar():
    print(kapsam.yol(), list(kapsam.semboller))
```

## Testler

- `testler/test_anlambilim_semboller.py` — sembol modeli ve yerleşik adlar.
- `testler/test_anlambilim_kapsam.py` — kapsam ağacı, bloklar, döngüler, closure, izolasyon.
- `testler/test_anlambilim_cozumleyici.py` — ad çözümleme, hata senaryoları, konum, yan etkisizlik.

## Bilinen eksiklikler

- Tip denetimi yoktur (sonraki dilim).
- AST'de `genel`/`yerel_değil` ve `içe_aktar` düğümleri yoktur.
- `yinelenen tanım` politikası Python'dan daha katıdır: fonksiyon adının
  değişkenle yeniden tanımlanması hata sayılır.
- Hata kurtarma yoktur; hatalar toplansa da yanlış AST üretilmez.
- Kapsam ağacı runtime için kullanılmıyor; gölge altyapıdır.

## Aşama 2 kuralları (özet)

- **Sınıf kapsamı:** `sınıf` yeni bir `sınıf` kapsamı açar; Python davranışı gereği içindeki fonksiyonlar bu kapsamı görmez (ad çözümlemede atlanır). Temel sınıflar, dekoratörler ve anahtar sözcüklü temel argümanları dış kapsamda çözümlenir.
- **Kalıplar:** yakalama adları (`x`, `*kalan`, `**kalan`, `A(...) olarak y`) bulunduğu kapsama yazılır; aynı kalıpta yinelenen bağlama ve alternatiflerde ad tutarsızlığı hata verir; koruma ifadesi bağlamalardan sonra çözümlenir.
- **Eşzamansız:** `bekle`, `eşzamansız için/ile` yalnızca eşzamansız fonksiyon bağlamında; `lambda` ve iç içe normal fonksiyonlar bağlamı sıfırlar; `ver` + async → sembol hem `uretec` hem `eszamansiz` işaretlenir.
- **İstisnalar:** `hariç`/`hariç*` karıştırılamaz, çıplak `hariç*` tür ister, çıplak `yükselt` yalnızca `hariç` bloğunda; `olarak` değişkeni kapsama yazılır (Python sildiği için bu bir çalışma zamanı farkıdır).
- **Tip parametreleri:** `T` ayrı `tip` kapsamında tanımlanır; sınır ve varsayılanlar çözümlenir; `tip X = ...` bildirimi `tip` türünde sembol oluşturur.
- **`genel`/`yerel_değil`:** `genel` atamaları kök kapsama, `yerel_değil` en yakın bağlayıcı fonksiyon kapsamına yönlendirir; `yerel_değil` için bağlayıcı yoksa hata verilir.

## Sonraki adımlar

Kademeli tip denetimi (annotasyon varsa denetle, `bilinmeyen` tipi ile uyumlu) ve AST hattının çalışma zamanına bağlanması.
