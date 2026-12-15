# AST Mimarisi ve Gölge Parser (1.0.5)

Bu belge, Python tarafındaki **gölge AST parser** altyapısını açıklar. Amaç,
mevcut token tabanlı çeviriciyi (`pars/cekirdek/ceviri.py`) bozmadan, ileride
semantic analyzer, tip denetçisi ve IR katmanlarına temel olacak yapısal bir
ara temsil üretmektir.

## Kapsam ve değişmeyenler

- Mevcut çevirici, tokenizer, yürütücü, metot köprüsü ve CLI **değişmez**.
- Gölge parser hiçbir kod yürütmez; yalnızca AST üretir.
- `parsc/` C11 motoru bu belgenin kapsamı dışıdır (kendi AST'si vardır).
- Semantic analyzer, type checker ve IR bu dilimin dışındadır.

## Dosya yapısı

| Dosya | Görev |
| --- | --- |
| `pars/cekirdek/sozdizimi/ast_dugumleri.py` | `Konum` ve tüm AST düğümleri (dataclass) |
| `pars/cekirdek/sozdizimi/token.py` | Mevcut tokenizer üzerine konumlu token katmanı |
| `pars/cekirdek/sozdizimi/parser.py` | Özyinelemeli iniş parser'ı ve `parse_ast()` |
| `pars/cekirdek/sozdizimi/hatalar.py` | `ParserHatasi` (Türkçe mesaj + satır/sütun) |
| `pars/cekirdek/sozdizimi/__init__.py` | Genel arayüz |

## Katmanlar

```
PARS kaynağı
   → pars/cekirdek/tokenizer.py        (mevcut, DEĞİŞMEZ)
   → sozdizimi/token.py               (konum + GIRINTI/GERI_GIRINTI sentezi)
   → sozdizimi/parser.py              (özyinelemeli iniş)
   → sozdizimi/ast_dugumleri.py       (PARS AST)
```

### Token katmanı

Mevcut tokenizer kayıpsızdır (`''.join(metin) == kaynak`). Bu özellik
kullanılarak her tokenın kaynak aralığı yeniden kurulur ve 1 tabanlı
satır/sütun bilgisi hesaplanır. Ardından:

- Bitişik işleçler birleştirilir (`=` `=` → `==`, `<` `=` → `<=`, `:` `=` → `:=`).
- Köşeli/parantezli/kıvrımlı parantez içindeki satır sonları bastırılır.
- Satır başlarında girinti yığınına göre `GIRINTI` / `GERI_GIRINTI` üretilir
  (sekme = 4 boşluk; tutarsız girinti Türkçe hata verir).
- Yorumlar token olarak korunur; parser bunları yok sayar.

### AST düğümleri

Kanonik adlar 1.0.5 AST şartnamesinden alınmıştır. Her düğüm `konum` alanında
`Konum(satir, sutun, bitis_satiri, bitis_sutun)` taşır.

| Düğüm | Alanlar |
| --- | --- |
| `Program` | `deyimler` |
| `Block` | `deyimler` |
| `ExpressionStatement` | `ifade` |
| `Assignment` | `hedef`, `deger` |
| `AnnotatedAssignment` | `hedef`, `anotasyon`, `deger` |
| `Identifier` | `ad` |
| `Literal` | `deger` |
| `BinaryOperation` | `sol`, `operator`, `sag` |
| `UnaryOperation` | `operator`, `operand` |
| `Comparison` | `sol`, `operator`, `sag` |
| `BooleanOperation` | `sol`, `operator`, `sag` |
| `If` | `kosul`, `govde`, `degilse_govde` |
| `While` | `kosul`, `govde` |
| `For` | `degisken`, `yinelenebilir`, `govde`, `eszamansiz` |
| `Break`, `Continue` | - |
| `Return` | `deger` |
| `Pass`, `Break`, `Continue` | - |
| `Assert` | `kosul`, `mesaj` |
| `Delete` | `hedefler` |
| `Global`, `Nonlocal` | `adlar` |
| `Import` | `adlar` |
| `ImportFrom` | `modul`, `adlar` |
| `Parameter` | `ad`, `tur`, `varsayilan`, `aciklama` |
| `Decorator` | `ifade` |
| `KeywordArgument` | `ad`, `deger` |
| `FunctionDefinition` | `ad`, `parametreler`, `govde`, `dekoratorler`, `donus_turu`, `eszamansiz`, `tip_parametreleri` |
| `FunctionCall` | `fonksiyon`, `argumanlar` |
| `ListLiteral` | `ogeler` |
| `DictionaryLiteral` | `anahtarlar`, `degerler` |
| `SetLiteral` | `ogeler` |
| `TupleLiteral` | `ogeler` |
| `ConditionalExpression` | `kosul`, `eger_dogruysa`, `degilse` |
| `Lambda` | `parametreler`, `govde` |
| `ChainedAssignment` | `hedefler`, `deger` |
| `FString` | `parcalar` |
| `FStringIfadesi` | `ifade`, `donusum`, `bicim` |
| `TemplateString` | `parcalar` |
| `Starred` | `deger` |
| `DoubleStarred` | `deger` |
| `NamedExpression` | `hedef`, `deger` |
| `YieldExpression` | `deger` |
| `YieldFromExpression` | `ifade` |
| `WithItem` | `ifade`, `hedef` |
| `WithStatement` | `ogeler`, `govde`, `eszamansiz` |
| `AwaitExpression` | `deger` |
| `ClassDefinition` | `ad`, `temeller`, `govde`, `dekoratorler`, `anahtar_argumanlar`, `tip_parametreleri` |
| `MatchStatement` | `konu`, `durumlar` |
| `MatchCase` | `kalip`, `govde`, `koruma` |
| `WildcardPattern` | - |
| `CapturePattern` | `ad` |
| `LiteralPattern` | `deger` |
| `ValuePattern` | `ifade` |
| `SequencePattern` | `ogeler` |
| `MappingPattern` | `anahtarlar`, `degerler`, `kalan` |
| `ClassPattern` | `sinif`, `pozisyonel`, `anahtar_kelimeler` |
| `OrPattern` | `alternatifler` |
| `AsPattern` | `kalip`, `ad` |
| `StarPattern` | `ad` |
| `TryStatement` | `govde`, `isleyiciler`, `degilse_govde`, `sonunda_govde` |
| `ExceptHandler` | `govde`, `istisna`, `ad`, `yildizli` |
| `RaiseStatement` | `istisna` |
| `TipParametresi` | `ad`, `sinir`, `varsayilan`, `tur` |
| `TypeAlias` | `ad`, `deger`, `tip_parametreleri` |
| `IndexExpression` | `hedef`, `indeks` |
| `Slice` | `alt`, `ust`, `adim` |
| `AttributeAccess` | `hedef`, `nitelik` |

## Desteklenen sözdizimi (ilk dilim)

Atama, sayı/metin sabitleri, aritmetik, karşılaştırma, `ve`/`veya`/`değil`,
liste sabiti, sözlük sabiti (`{}`, `{"a": 1}`), küme sabiti (`{1, 2}`),
demet sabiti (`()`, `(1,)`, `(1, 2)`), indeksleme, fonksiyon/metot çağrısı,
`yaz(...)`, `eğer`/`değilse`/`yoksa` (elif), `iken`, `için ... içinde ...`,
`aralık(...)` (sıradan çağrı), `kır`/`kes`, `devam_et`/`devam`, `fonksiyon`
tanımı, `döndür`, koşullu ifade (`A eğer C değilse B`), `lambda`, zincirleme
atama (`a = b = 1`), çoklu/çözümlemeli atama (`x, y = 1, 2`) ve f-dizeleri
(`f"Merhaba {isim}"`) ve walrus operatörü (`(x := ifade)`) ve `ile` bağlam
yöneticisi (`ile ifade olarak hedef:`) ve üreteç ifadeleri (`ver`,
`ver içinden`, `verden`) ve dekoratörler (`@ifade`) ve anahtar sözcüklü çağrı
argümanları (`ad=deger`). Ek olarak: dilimleme (`a[1:2]`, `a[::2]`, çok boyutlu
`a[1:2, 0]`), `geç`, `iddia`, `sil`, `genel`, `yerel_değil`, içe aktarma
(`içe_aktar os [olarak x]`, `den_aktar os içe_aktar path [olarak p]`), zengin
parametre biçimleri (`b=1`, `*args`, `**kwargs`, `a, /, b`, `a, *, b`,
`a: tip`, `-> dönüş_tipi`) ve f-dizesi hata ayıklama biçimi (`{x=}`),
şablon dizesi (`ş"..."`, `TemplateString`) ve `*`/`**` açma (`f(*a, **k)`,
`[1, *a]`, `(1, *a)`, `{1, *a}`, `{**a, "b": 1}`).

Aşama 2 ile eklenenler: `sınıf` tanımları (kalıtım, çoklu kalıtım, sınıf
dekoratörleri, anahtar sözcüklü temeller, iç içe sınıf), `eşleş/kalıp`
(yapısal kalıp eşleştirme), `eşzamansız fonksiyon`, `bekle`,
`eşzamansız için`, `eşzamansız ile`, `dene/hariç/hariç*/sonunda/değilse`,
`yükselt`, genel tip parametreleri (`fonksiyon f[T](...)`, `sınıf C[T]`,
`tip X[T] = ...`).

F-dizesi AST'de `FString` olarak temsil edilir: düz metin parçaları `Literal`,
gömülü ifadeler `FStringIfadesi(ifade, donusum, bicim)` olur. Gömülü ifadenin
kendi konumları f-dizesi parçasına göredir (yerel); bu bir sınırlamadır.

Henüz desteklenmeyen: birleşik atama (`+=`). Ayrıca kalıp eşleştirmede
negatif sayı kalıpları gibi bazı köşe durumlar ele alınmamıştır.

## Dekoratörler

- `Decorator(konum, ifade)` düğümü `@ifade` satırını temsil eder; ifade normal
  bir AST ifadesidir (ad, nitelik, çağrı, aritmetik …).
- `FunctionDefinition.dekoratorler` listesi kaynak sırasını korur (üstteki
  önce). Bu dilimde dekoratör yalnızca fonksiyon tanımına uygulanabilir;
  sınıf desteği geldiğinde aynı liste ClassDefinition'a eklenebilir.
- Anlambilim dekoratör ifadelerini fonksiyonun **dış** kapsamında çözümler;
  gövde kendi kapsamında analiz edilir. Dekoratörün çalışma zamanında
  uygulanması (fonksiyonun dekoratör sonucuyla değiştirilmesi) bu dilimde
  yapılmaz; Python arka ucu bunu Python runtime'ında yürütür.

## Üreteç ifadeleri (`ver`)

- `ver [ifade]`: `YieldExpression`; `ver içinden ifade` ve `verden ifade`:
  `YieldFromExpression`.
- Python grameri izlenir: `ver` yalnızca deyim konumunda, atama sağ
  tarafında ve parantez içinde serbesttir; çağrı argümanı, liste/sözlük/küme
  öğesi, indeks ve lambda gövdesinde parantez gerekir.
- Anlambilim: `ver` yalnızca fonksiyon (ve lambda) gövdesinde kullanılabilir;
  içeriğindeki değişkenler normal ad çözümlemesinden geçer; `ver` görülen
  fonksiyon sembolü `Sembol.uretec = True` olarak işaretlenir. Her fonksiyon
  kendi bağlamını taşır: iç fonksiyondaki `ver`, dış fonksiyonu üreteç yapmaz.
- **Sınır:** Bu yalnızca AST/anlambilim sınıflandırmasıdır. Üreteç nesnesi
  çalışma zamanı davranışı bu dilimde uygulanmaz; Python arka ucu bunu zaten
  Python runtime'ında yürütür, `parsc` ise üreteç desteklemez.

Walrus (`:=`) python'daki gibi bağlama duyarlıdır: parantez içinde, `eğer`/`iken`
koşulunda, fonksiyon argümanlarında, liste/sözlük/küme öğelerinde, indekste,
lambda gövdesinde ve f-dizesi ifadelerinde serbesttir; üst düzey ifade deyiminde
ve normal atamanın sağ tarafında parantez gerektirir. Bunlar geldikçe
`esleme.py` ile uyumlu tutulmalıdır.

## Dilbilgisi (özet EBNF)

```ebnf
program     ::= { deyim }
deyim       ::= eger | iken | icin | fonksiyon | kir | devam | dondur
              | ile_deyimi | ice_aktar | den_aktar | gec | iddia | sil
              | genel | yerel_degil | atama | ifade_deyimi
eger        ::= "eğer" ifade ":" blok [ "değilse" ":" blok ] [ "yoksa" ifade ":" blok ]
iken        ::= "iken" ifade ":" blok
icin        ::= "için" ISIM "içinde" ifade ":" blok
fonksiyon   ::= { dekorator } "fonksiyon" ISIM "(" [ parametre { "," parametre } ] ")"
                [ "->" ifade ] ":" blok
parametre   ::= ISIM [ ":" ifade ] [ "=" ifade ]
              | "*" [ ISIM ] | "**" ISIM | "/"
dekorator   ::= "@" ifade YENI_SATIR
dondur      ::= "döndür" [ ifade ]
gec         ::= "geç"
iddia       ::= "iddia" ifade [ "," ifade ]
sil         ::= "sil" ifade { "," ifade }
genel       ::= ( "genel" | "global" ) ISIM { "," ISIM }
yerel_degil ::= "yerel_değil" ISIM { "," ISIM }
ice_aktar   ::= "içe_aktar" modul [ "olarak" ISIM ] { "," modul [ "olarak" ISIM ] }
den_aktar   ::= "den_aktar" modul "içe_aktar" ( "*" | ad { "," ad } )
ad          ::= ISIM [ "olarak" ISIM ]
modul       ::= ISIM { "." ISIM }
blok        ::= YENI_SATIR GIRINTI { deyim } GERI_GIRINTI
ile_deyimi ::= "ile" ile_ogesi { "," ile_ogesi } ":" blok
ile_ogesi   ::= ifade [ "olarak" hedef ]
uretec      ::= "ver" [ ifade ] | "ver" "içinden" ifade | "verden" ifade
atama       ::= ifade "=" ifade
ifade       ::= [ "lambda" [ ISIM { "," ISIM } ] ":" ] mantiksal [ ":=" ifade ] [ "eğer" mantiksal "değilse" ifade ]
mantiksal   ::= degil { ("ve" | "veya") degil }
degil       ::= [ "değil" ] karsilastirma
karsilastirma ::= toplama { ("==" | "!=" | "<" | ">" | "<=" | ">=" | "içindedir") toplama }
toplama     ::= carpma { ("+" | "-") carpma }
carpma      ::= tekli { ("*" | "/" | "%") tekli }
tekli       ::= [ "-" | "+" ] son_ek
son_ek      ::= temel { "(" [ arguman { "," arguman } ] ")" | "[" indeks "]" | "." ISIM }
arguman     ::= ifade | ISIM "=" ifade | "*" ifade | "**" ifade
indeks      ::= dilim_ogesi { "," dilim_ogesi }
dilim_ogesi ::= ifade | [ ifade ] ":" [ ifade ] [ ":" [ ifade ] ]
temel       ::= SAYI | METIN | ISIM | "doğru" | "yanlış" | "yok"
              | liste | parantez | kivrikli
liste       ::= "[" [ oge { "," oge } [ "," ] ] "]"
oge         ::= ifade | "*" ifade
parantez    ::= "(" ")"                                   (boş demet)
              | "(" ifade ")"                            (parantezli ifade)
              | "(" ifade "," [ ifade { "," ifade } [ "," ] ] ")"   (demet)
kivrikli    ::= "{" "}"                                   (boş sözlük)
              | "{" sozluk_oge { "," sozluk_oge } [ "," ] "}"   (sözlük)
              | "{" ifade { "," ifade } [ "," ] "}"       (küme)
sozluk_oge  ::= ifade ":" ifade | "**" ifade
```

## Operatör önceliği (yüksekten düşüğe)

1. Çağrı / indeks / nitelik (`.`, `[]`, `()`)
2. Tekli `-`, `+`
3. `*`, `/`, `%`
4. `+`, `-`
5. Karşılaştırma (`==`, `!=`, `<`, `>`, `<=`, `>=`, `içindedir`)
6. `değil`
7. `ve`
8. `veya`
9. `:=` (walrus; yalnızca izinli bağlamlarda ve sol taraf değişken olmalı)
10. Koşullu ifade (`A eğer C değilse B`, sağ ilişkili)
11. `lambda` (en düşük; gövdesi sağa uzanır)

## Hata yönetimi

Hatalar `ParserHatasi` ile bildirilir ve şu biçimdedir:

```
satır 3, sütun 5: ':' bekleniyordu, 'yaz' bulundu
```

Ele alınan durumlar: beklenmeyen token, eksik ifade, eksik iki nokta, eksik
parantez, hatalı girinti, geçersiz atama, eksik parametre, hatalı kontrol
akışı ve beklenmeyen dosya sonu. Parser ilk hatada durur (fail-fast); yanlış
AST üretmek yerine programı açıkça reddeder. Hata kurtarma sonraki dilimdedir.

## Kullanım

```python
from pars.cekirdek.sozdizimi import parse_ast, ParserHatasi

agac = parse_ast('x = 1\nyaz(x + 2)\n')
print(agac.deyimler[0].konum)

try:
    parse_ast('eğer x:\n')
except ParserHatasi as hata:
    print(hata)  # satır 2, sütun 1: girinti bekleniyordu, dosya sonu bulundu
```

`parse_ast()` yalnızca AST döndürür; kodu yürütmez, dosya yazmaz.

## Testler

- `testler/test_ast_dugumleri.py` — düğüm alanları, konum, eşitlik, varsayılan listelerin bağımsızlığı.
- `testler/test_sozdizimi_parser.py` — token konumları, girinti sentezi, operatör önceliği, tüm deyim türleri, hata senaryoları, yan etkisizlik ve mevcut çeviricinin etkilenmediğinin doğrulanması.

## Aşama 2 notları (Python 3.11–3.13)

### Sınıf
- `sınıf A(Temel, ...)` blok gövdesi normal deyimlerdir; metotlar `fonksiyon` ile tanımlanır.
- Anlambilim sınıf kapsamı açar; Python davranışı gereği metotlar sınıf kapsamındaki adları görmez.

### Eşleş / kalıp
- Kalıplar: `_`, ad yakalama, sabit, noktalı değer, dizi, sözlük (`**kalan` dahil), sınıf (`A(x, y=z)`), `|`, `olarak`, `*kalan`, koruma (`eğer`).
- Yakalama adları bulunduğu kapsama yazılır (Python davranışı); bloklar kapsam açmaz.
- Alternatif kalıplar aynı adları bağlamalıdır; aynı kalıpta yinelenen bağlama hatadır.

### Eşzamansız
- `bekle` yalnızca `eşzamansız fonksiyon` gövdesinde; `lambda` ve iç içe normal fonksiyonlar bağlamı sıfırlar.
- `eşzamansız için/ile` yalnızca eşzamansız fonksiyon içinde kullanılabilir.
- `ver` + `eşzamansız` → sembol hem `uretec` hem `eszamansiz` işaretlenir (async generator sınıflandırması). Çalışma zamanı davranışı bu dilimde uygulanmaz.

### İstisnalar
- `dene:` gövdesi; `hariç [tür] [olarak ad]:`, `hariç* tür:`, `değilse:`, `sonunda:`.
- `hariç` ve `hariç*` aynı `dene` içinde karıştırılamaz; `hariç*` tür ister.
- Çıplak `yükselt` yalnızca `hariç` bloğunda kullanılabilir.
- Python 3, işleyici bitince `olarak` değişkenini siler; çözümleyici onu kapsamda bırakır (diferansiyel testte `RUNTIME_DIFFERENCE` olarak belgelenir).

### Tip parametreleri
- `fonksiyon f[T](...)`, `sınıf C[T]:`, `tip X[T] = ...`.
- Parametreler ayrı bir `tip` kapsamında tanımlanır; açıklamalar ve gövde bu kapsamı görür, dışarısı görmez.
- `tip` ifadesi yalnızca `tip AD [ ... ] =` biçiminde takma ad olarak yorumlanır; `tip(1)` yerleşik tip dönüşümü olarak kalır.

### F-dizesi uyumluluğu (3.12–3.13)
- Desteklenen: `{ifade}`, `{{`/`}}`, `!r/!s/!a`, biçim belirteci, iç içe f-dize, `{x=}`, üçlü tırnakla çok satırlı ifade, ifade içinde yorum.
- Sınırlı: biçim belirtecinin içindeki `{...}` ifadeleri çözümlenmez (ham metin olarak korunur).
- Desteklenmeyen: aynı tırnak türünün ifade içinde yeniden kullanılması (mevcut tokenizer sınırı); `{x=}` dışındaki bazı 3.12 yenilikleri.

## Sıradaki dilim

Kademeli tip denetçisi ve AST hattının çalışma zamanına bağlanması.
