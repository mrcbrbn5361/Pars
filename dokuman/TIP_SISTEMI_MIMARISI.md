# Tip Sistemi Mimarisi (1.0.5)

PARS için **kademeli tip denetimi** (gradual typing): açık anotasyon olan
yerlerde denetim yapılır, olmayan yerlerde tür çıkarılır ve gereksiz hata
üretilmez. Tip analizi mevcut gölge AST üzerinde çalışır; çalışma zamanına
bağlanmaz.

## Modüller

| Dosya | Görev |
| --- | --- |
| `pars/cekirdek/tipler/turler.py` | Tür modeli ve `birlik`/`istege_bagli` |
| `pars/cekirdek/tipler/uyumluluk.py` | `uyumlu_mu`, `birlestir` |
| `pars/cekirdek/tipler/denetleyici.py` | AST gezici, çıkarım, `tip_analiz_et` |
| `pars/cekirdek/tipler/hatalar.py` | `TipHatasi`, `TipHatasiKategorisi` |
| `pars/cekirdek/tipler/rapor.py` | `TipAnalizSonucu` |
| `pars/cekirdek/tipler/__init__.py` | Genel API |

## Tür modeli

Tüm türler değişmez (frozen) dataclass'lardır; eşitlik yapısaldır.

| Tür | Anlamı |
| --- | --- |
| `BilinmeyenTur` | Henüz belirlenemeyen tür; denetimde hata üretmez |
| `HerhangiTur` | Bilinçli olarak her türü kabul eden değer (Any) |
| `YokTur` | None |
| `TamSayiTur`, `OndalikTur`, `MetinTur`, `MantiksalTur` | Temel türler |
| `ListeTur(oge)` | list[T] |
| `KumeTur(oge)` | set[T] |
| `SozlukTur(anahtar, deger)` | dict[K, V] |
| `DemetTur(ogeler)` | tuple[T1, T2, ...] |
| `FonksiyonTur(parametreler, donus)` | Fonksiyon imzası |
| `SinifTur(ad)` | Sınıfın kendisi (constructor) |
| `NesneTur(ad)` | Sınıf örneği |
| `BirlikTur(alternatifler)` | T1 \| T2 (normalleştirilmiş) |
| `GenelTur(ad)` | Tip parametresi (T) |
| `SabitTur(degerler)` | Literal[...] : yalnızca belirli sabit değerler |

## Any ve Unknown ayrımı

- `BilinmeyenTur`: bilgi henüz yok. `uyumlu_mu` her iki yönde de `True`
  döndürür; birleştirmede nötr elemandır (`birlestir(Unknown, T) == T`).
- `HerhangiTur`: geliştirici bilinçli olarak her türü kabul ediyor. Yine iki
  yönde uyumludur, ancak birleştirmede `Any` diğer alternatifleri yutar
  (`birlik(Any, T) == Any`).

Bu ayrım korunmazsa denetim yanlış pozitif veya yanlış negatif üretir.

## Uyumluluk kuralları (`uyumlu_mu(hedef, kaynak)`)

1. Hedef veya kaynak `Bilinmeyen`/`Herhangi` ise uyumlu.
2. Eşit türler uyumlu.
3. `hedef` birlik ise herhangi bir alternatifi yeterli; `kaynak` birlik ise
   tüm alternatifleri hedefe uymalı.
4. `ondalık` hedefi `tam sayı` kaynağını kabul eder; `tam sayı` hedefi
   `mantıksal` kaynağını kabul eder (Python sayı hiyerarşisi).
5. Koleksiyonlar öğe türleriyle yapısal karşılaştırılır; demetlerde uzunluk
   eşit olmalı.
6. `NesneTur` aynı adı taşımalı (basit nominal model).

## Birleştirme (`birlestir`)

İki yürütme yolundan gelen türleri birleştirir: eşitse aynı tür, biri
`Bilinmeyen` ise diğeri, `Yok` varsa `Optional` (birlik), aksi halde
normalleştirilmiş birlik.

## Sınıf hiyerarşisi ve MRO

`SinifHiyerarsisi` sınıf temellerini tutar ve Python C3 algoritmasıyla MRO
hesaplar. `uyumlu_mu(hedef, kaynak, hiyerarsi)` verildiğinde `NesneTur`
karşılaştırması nominal eşitlik yerine alt sınıf ilişkisiyle yapılır
(`Alt` → `Üst` atanabilir). Döngüsel kalıtım veya tutarsız MRO `ValueError`
ile bildirilir; denetleyici bunu Türkçe tip hatasına dönüştürür.

## Fonksiyon imzası

`FonksiyonTur` artık `adlar` (parametre adları), `zorunlu` (en az konumsal
argüman), `yildizli`/`cift_yildizli` (`*args`/`**kwargs`) taşır. Çağrı
denetimi arite, anahtar sözcük adları ve türleri karşılaştırır; `*`/`**` açma
içeren çağrılarda ayrıntılı denetim atlanır.

## Aşama 5: generic örnekleme ve yapısal tipler

- `NesneTur(ad, argumanlar)`: generic sınıf örnekleri tip argümanlarını taşır;
  nitelik/metot çözümlemesinde sınıf tip parametreleri bu argümanlarla yer değiştirir.
- `cikarim.py`: çağrı argümanlarından `GenelTur` bağlarını toplar
  (`birlesik_esle`), çelişen bağları birlik ile birleştirir ve imza/dönüş türünü
  somutlaştırır. Bağlanmayan parametre `BilinmeyenTur` olur; çözüm tek geçişlidir
  (sonlanma garantili, genel amaçlı kısıt çözücü değildir).
- `yapisal_uyumlu`: hedef sınıf `Protocol` ise kaynak sınıfın MRO'sundaki üyeler
  karşılaştırılır (metotlarda parametre sayısı ve karşılıklı uyum, dönüşte
  kovaryans). Eksik/uyumsuz üyeler hata mesajına yazılır.
- `YaziliSozlukTur`: TypedDict örnekleri; alan tablosu (`alan → (tür, zorunlu)`)
  denetleyicide tutulur. `{"a": 1}` literalleri anahtar zorunluluğu ve değer
  türleriyle denetlenir; `x["anahtar"]` alan türünü verir.
- Overload: `@overload` bildirimleri tek ad altında imza listesi olarak saklanır;
  çağrıda arite/uyumlulukla eşleşen ilk imza seçilir, uygun yoksa
  `InvalidArgument`, birden fazlaysa uyarı üretilir.
- `InvalidGenericArgument`: generic sınıf anotasyonunda tip argümanı sayısı
  uyuşmazsa üretilir.

## TypeVar modeli (Aşama 7.1)

- `GenelTur(ad, sinir, kisitlar, varsayilan)` tip değişkeninin üst sınırını,
  alternatif kısıt listesini ve varsayılan türünü taşır.
- Tip parametresi tanımı (`[T]`, `[T: Sınır]`, `[T: (A, B)]`, `[T = Varsayılan]`)
  AST'den bu modele aktarılır; sınır/kısıt ifadeleri önceki parametreleri
  görebilecek şekilde kapsam içinde çözülür.
- Çağrıda çıkarılan her bağ için sınır ve kısıt denetlenir; ihlal
  `InvalidGenericArgument` olarak raporlanır (Türkçe, kaynak konumlu).
- Bağlanmayan parametrelerde varsayılan tür uygulanır; yoksa `BilinmeyenTur`
  kullanılır ve gereksiz hata üretilmez.
- Generic temel sınıf ifadeleri (`sınıf Alt[T](Temel[T])`) geçici bir tip
  kapsamında çözülür; sınıf gövdesi kendi kapsamında `T` tanımıyla ayrı tutulur
  (kapsam izolasyonu).

## Varyans (Aşama 7.2)

- `Varyans` modeli: `değişmez` (varsayılan), `kovaryant`, `kontravaryant`.
- Tip parametresi yazımı: `[+T]` kovaryant, `[-T]` kontravaryant, `[T]` değişmez.
- Sınıf varyansları `SinifHiyerarsisi.varyanslar` üzerinde tutulur; `NesneTur`
  argüman karşılaştırmasında sınıfın varyansına göre yön uygulanır:
  kovaryantta `Arg1 → Arg2`, kontravaryantta tersi, değişmezde iki yön.
- Fonksiyon parametreleri Protocol imza karşılaştırmasında kontravaryant,
  dönüşler kovaryanttır.

## Generic Protocol (Aşama 7.2)

Yapısal uyumluluk artık tür nesneleriyle çalışır: hedef Protocol'ün tip
argümanları üye türlerine yerleştirilir (`Uretici[tam_sayı].al() -> tam_sayı`).
Eksik/uyumsuz üyeler Türkçe hata mesajına eklenir; Unknown türü yanlış pozitif
üretmez.

## TypedDict (Aşama 7.2)

- `total=False` sınıf anahtar sözcüğü varsayılan zorunluluğu tersine çevirir;
  `Required`/`NotRequired` alan bazında geçersiz kılar; kalıtımda alanların
  kendi zorunlulukları korunur.
- `ReadOnly[T]` alanları salt okunurdur; atama `InvalidAssignment` üretir.
- Generic TypedDict (`sınıf K[T](TypedDict): deger: T`) örnek argümanları
  alan türlerine yerleştirilir (`K[tam_sayı]`).

### Bilinen sınırlamalar
- Generic TypedDict kalıtımında temel sınıfın tip argümanları alanlara
  aktarılmaz; alt sınıfın kendi parametreleri kullanılır.
- `ReadOnly` alan uyumluluğu tam varyans kuralıyla değil, yapısal ad
  düzeyinde değerlendirilir.
- ParamSpec ve TypeVarTuple temsil edilmez.

## ParamSpec, TypeVarTuple ve gelişmiş overload (Aşama 7.3)

- `ParamSpecTur` ve `TypeVarTupleTur`, `GenelTur`'ün ayrı alt sınıflarıdır;
  normal TypeVar ile eşitlenmez (`ParamSpecTur('T') != GenelTur('T')`).
- `P = ParamSpec("P")`, `Ts = TypeVarTuple("Ts")`, `T = TypeVar("T")`
  atamaları tip ortamında ilgili model nesnelerini tanımlar; `P.args` /
  `P.kwargs` nitelik erişimi tanınır.
- `Callable[P, R]` → `CagrilabilirTur(parametreler, donus)`. Bir
  `CagrilabilirTur` ile `FonksiyonTur` eşleştirilirken ParamSpec, argüman
  demetine; TypeVar, dönüş türüne bağlanır ve çağrı dönüşü somutlaşır
  (ör. dekoratör örneği `çağrılabilir(demet[tam sayı, metin]) -> mantıksal`).
- `tuple[*Ts]` / `Unpack[Ts]` anotasyonları `DemetTur` içinde TypeVarTuple
  işareti olarak taşınır; demet eşlemesinde kalan öğeler `Ts`'ye bağlanır ve
  yerine koymada tekrar yayılır.
- Aşırı yükleme adayları bağımsız değerlendirilir (her aday için ayrı tip
  değişkeni durumu), eşleşme puanına göre en iyisi seçilir; eşitlikte
  belirsizlik uyarısı üretilir. ParamSpec ve TypeVarTuple içeren adaylar
  desteklenir.

### Sınırlamalar
- `*degerler: *Ts` variadic parametresi çalışır: boş, tek ve çok elemanlı
  demetlerde TypeVarTuple yayılımı kanıtlanmıştır (Aşama 8).
- `**kwargs: P.kwargs` çıkarımı sınırlıdır.
- `Generic[*Ts]` sınıf başlığındaki ayrım kısmi: `[*Ts]` varargs tip parametresi
  olarak modellenir; TypeVarTuple kimliği yalnızca atama tanımlarından gelir.
- Dekoratör uygulamasının fonksiyon adını yeniden bağlama etkisi modellenmez.

## Variadic parametreler (Aşama 8)

- `FonksiyonTur` `yildiz_tur`/`cift_yildiz_tur` alanlarıyla `*args`/`**kwargs`
  anotasyonlarını taşır.
- `*degerler: *Ts` parametresi `TypeVarTupleTur` olarak modellenir; kalan
  argümanlar `demet[...]` olarak `Ts`'ye bağlanır ve dönüş türünde yayılır:
  `paketle(1, "a", doğru)` → `demet[tam sayı, metin, mantıksal]`. Boş ve tek
  elemanlı demetler desteklenir.
- `[ *Ts ]` tip parametresi `TypeVarTupleTur`, `[ **P ]` `ParamSpecTur` üretir.
- `Unpack[Ts]` ile `*Ts` eşdeğer çözümlenir.

## Differential tip analizi ve CI (Aşama 8)

- `testler/diferansiyel_altyapisi.py` içinde `TIP_SENARYOLARI` ve
  `tip_degerlendir()`: PARS tip denetimi ile Python çalışma zamanı referansı
  karşılaştırılır; sınıflar `TYPE_MATCH`, `TYPE_DIFFERENCE`,
  `TYPE_ERROR_DIFFERENCE`, `TYPE_NOT_COMPARABLE`'dır. Bu aşama mevcut
  AST/runtime differential sınıflandırmasından bağımsızdır ve onu değiştirmez.
- CI (`.github/workflows/test.yml`) `pars --denetle` ile temiz örnekte başarı,
  hatalı örnekte başarısızlık bekler; örnekler `testler/denetim_*.pars`.

## Kamu API'si

```python
from pars.cekirdek.tipler import tip_analiz_et

sonuc = tip_analiz_et('x: tam_sayı = 1\n')
print(sonuc.basarili)        # True
print(sonuc.hatalar)         # []
print(sonuc.son_tipler)      # {'x': TamSayiTur()}
print(sonuc.istatistikler)   # {'deyim': 1, 'ifade': 1, ...}
```

`TipAnalizSonucu`: `basarili`, `hatalar`, `uyarilar`, `cikarilan`,
`son_tipler`, `istatistikler`.

## CLI denetim modu (Aşama 6)

`pars --denetle dosya.pars` kaynağı sırasıyla ayrıştırır, anlambilim ve tip
denetiminden geçirir; **kodu çalıştırmaz** ve dosya sistemi üzerinde yan etki
oluşturmaz. Hatalar ve uyarılar kaynak konumlarıyla toplu basılır; çıkış kodu
temizde 0, hatada 1'dir. Varsayılan çalıştırma davranışı değişmez.

## TypedDict kalıtımı

TypedDict sınıfları temellerinden alan devralır (MRO sırasıyla); eksik zorunlu
alan denetimi kalıtımla gelen alanları da kapsar.

## Bilinen kısıtlamalar

- Tip analizi çalışma zamanına bağlı değildir (değerler yürütülmez).
- Kısıt/çıkarım (constraint solving) yoktur; türler tek geçişte ileri yönlü
  çıkarılır.
- Generic örnekleme vardır (Aşama 5): çağrı argümanlarından TypeVar bağları
  çıkarılır ve `NesneTur` tip argümanları yerine konur. Sınırlamalar: genel
  amaçlı kısıt çözücü yoktur (tek geçişli çıkarım) ve sınıf tip argümanlarının
  metotlara aktarımı kısmidir.
- `genel`/`yerel_değil` tip ortamında özel olarak modellenmez.
- Metot çağrılarında `self` parametresi imzadan düşülür.
