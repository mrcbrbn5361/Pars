# Tip Çıkarımı (1.0.5)

`TipDenetleyici` AST'yi tek geçişte gezer; her ifade için bir tür üretir.
Tür belirlenemezse `BilinmeyenTur` döner ve hata üretilmez.

## İfade çıkarımı

| AST düğümü | Üretilen tür |
| --- | --- |
| `Literal` | bool → mantıksal; int → tam sayı; float → ondalık; str → metin; None → yok |
| `Identifier` | Kapsamdaki türü; yoksa bilinmeyen |
| `BinaryOperation` | Sayısal yükseltme; metin+metin → metin; liste+sözlük birleşimi |
| `Comparison` | mantıksal |
| `BooleanOperation` | İki operandın birleşimi |
| `UnaryOperation` | `-` sayısal; `değil` mantıksal |
| `ConditionalExpression` | İki dalın birleşimi |
| `ListLiteral` | `liste[öğe birleşimi]` |
| `SetLiteral` | `küme[öğe birleşimi]` |
| `TupleLiteral` | `demet[T1, T2, ...]` |
| `DictionaryLiteral` | `sözlük[anahtar birleşimi, değer birleşimi]` |
| `IndexExpression` | Liste → öğe; sözlük → değer (anahtar denetimi); demet → sabit indekste öğe |
| `Slice` | bilinmeyen |
| `AttributeAccess` | Sınıf/nesne tablosundan nitelik; yoksa bilinmeyen |
| `FunctionCall` | Yerleşiklerde bilinen dönüş; kullanıcı fonksiyonunda dönüş türü; sınıfta örnek |
| `Lambda` | `fonksiyon(parametreler) -> gövde türü` |
| `NamedExpression` | Değerin türü; hedef kapsama yazılır |
| `FString`, `TemplateString` | metin |
| `YieldExpression`, `YieldFromExpression`, `AwaitExpression` | bilinmeyen |
| `Starred`, `DoubleStarred` | İç ifadenin türü |

## Atama

- Anotasyonsuz: değişkenin türü atanan değerin türü olur (yeniden atama
  serbesttir; `deger = 10` sonra `deger = "merhaba"` geçerlidir).
- Anotasyonlu: değer anotasyonla uyumlu olmalı; değişken anotasyonlu türünü
  korur (`x: tam_sayı = 1`; sonra `x = "a"` hata verir).
- Çoklu hedef: `x, y = 5, 8` demet uzunluğu eşleşirse öğelere dağıtılır;
  eşleşmezse her hedefe bilinmeyen atanır.

## Dal birleştirme

`eğer/ikinci`, `yoksa`, `iken`, `için`, `dene/hariç` ve `eşleş` için her dal
kendi kopya kapsamında çözümlenir; sonra aynı adın türleri `birlestir` ile
birleştirilir:

```pars
eğer koşul:
    deger = 10
değilse:
    deger = "on"
# deger: tam sayı | metin
```

Döngü gövdesi sıfır veya daha çok kez çalışabildiğinden gövde türleri döngü
öncesi türlerle birleştirilir.

## Akış duyarlı daraltma (Aşama 4)

Koşullar, `eğer`/`iken`/`eşleş` dallarında değişken türlerini daraltır:

- `x dır yok` / `x == yok` → doğru dalda `yok`, yanlış dalda birleşimden `yok` çıkarılır.
- `x dır değil yok` / `x != yok` → tersi.
- `türünden_mi(x, T)` → doğru dalda `x` kesişimi `T`, yanlış dalda `T` birleşimden çıkarılır.
- `değil`, `ve` (doğruysa), `veya` (yanlışsa) mantıksal olarak birleştirilir.
- Dal her yolda `döndür`/`yükselt` ile bitiyorsa, devam eden kod diğer dalın daraltılmış türüyle sürer.
- `eşleş` içinde sınıf kalıbı (`kalıp A():`) konuyu `A` örneğine daraltır.
- Daraltma yalnızca ilgili dalda geçerlidir; dallar sonunda yeniden birleştirilir.

## Gelişmiş anotasyonlar (Aşama 4)

- `Literal[1, "a"]` → `SabitTur`; sabit değerler temel türlere atanabilir, tersi olmaz.
- `Self` / `Kendi` → bulunulan sınıfın örneği (`NesneTur`).
- `Final[T]`, `ClassVar[T]` → iç tür `T` olarak açılır.
- `Protocol`, `TypedDict`, `Required`, `NotRequired` bu dilimde henüz temsil edilmez (belgelenmiş sınırlama).

## Dönüş türü çıkarımı

Anotasyon yoksa fonksiyonun dönüş türü `döndür` değerlerinin birleşiminden
çıkarılır ve imza güncellenir (tek geçişli sabit nokta yaklaşımı; özyinelemeli
fonksiyonlarda tam çözüm yoktur).

## Generic çağrı çıkarımı (Aşama 5)

`f[T](x: T) -> T` çağrısında argüman türünden `T` bağlanır ve dönüş somutlaşır:

```pars
fonksiyon ilk[T](deger: T) -> T:
    döndür deger
x: tam_sayı = ilk(10)   # T = tam sayı
```

Sınıf örneklemesinde `__init__` imzasından tip argümanları çıkarılır:
`Kutu(5)` → `Kutu[tam sayı]`; `k.al()` dönüşü `tam sayı` olur. Bağlanmayan
tip parametresi bilinmeyen tür olur ve hata üretmez.

## Overload seçimi

`@overload` bildirimleri çağrıda sırayla denenir; argüman sayısı ve türleri
uyan ilk imzanın dönüş türü kullanılır.

## Fonksiyonlar

- Parametre türleri anotasyondan gelir; yoksa bilinmeyen.
- Dönüş anotasyonu `->` ifadesinden çözülür.
- `döndür` ifadeleri dönüş anotasyonuyla karşılaştırılır.
- Dönüş anotasyonu `yok`/bilinmeyen değilse ve gövde her yolda dönmüyorsa
  `EKSIK_DONUS` üretilir (basit tamlık sezgisi: son deyim `döndür`, `yükselt`,
  ya da tüm dalları dönen bir `eğer`).
- Çağrılarda parametre sayısı ve anotasyonlu parametre türleri denetlenir.

## Koleksiyonlar ve sınıflar

`liste[T]`, `küme[T]`, `sözlük[K, V]`, `demet[T1, T2]` anotasyonları;
`X | Y` birleşimleri. Sınıf gövdelerindeki atamalar ve metotlar sınıf nitelik
tablosuna yazılır; `nesne.nitelik` ve `nesne.metot(...)` çağrıları buradan
çözülür.

## Kapsam

Modül, fonksiyon, lambda ve sınıf kapsamları ayrı tutulur. Bir değişkenin
türü en içteki kapsamdan dışa doğru aranır.
