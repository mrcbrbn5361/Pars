# AST Differential Test Mimarisi (1.0.5)

Bu belge, gölge AST hattının mevcut Python çeviricisiyle davranışsal olarak
karşılaştırılmasını açıklar. Amaç yeni bir çalışma zamanı değil, iki yaklaşımın
nerede uyuştuğunu ve nerede ayrıştığını görünür kılan deterministik bir test
altyapısıdır.

## AST hattı mimarisi

```
PARS kaynağı
  → pars/cekirdek/tokenizer.py        (mevcut tokenizer, değişmez)
  → pars/cekirdek/sozdizimi/parser.py → AST
  → pars/cekirdek/anlambilim/cozumleyici.py → kapsam + sembol + hatalar
```

Aşama A için karar: **kabul** (parse + analiz temiz), **sözdizimi hatası**
(parser reddetti) veya **anlambilim hatası** (çözümleyici reddetti).

## Transpiler hattı mimarisi

```
PARS kaynağı
  → pars/cekirdek/ceviri.py          (token yeniden yazımı)
  → pars/cekirdek/metot_koprusu.py
  → compile()                       (statik aşama)
  → pars/cekirdek/yurutucu.py        (exec; çalışma zamanı aşaması)
```

Aşama B için karar: **kabul** (`compile` başarılı) veya **sözdizimi hatası**.
Aşama C yalnızca gerektiğinde ve güvenli senaryolarda çalıştırılır
(**çalıştı** / **çalışma hatası**).

## Karşılaştırma yöntemi

1. Aynı kaynak kodu üç aşamadan geçirilir (AST hattı, çevirici, yürütücü).
2. Çalışma zamanı yalnızca şu durumlarda koşulur: AST hattı kabul etti ya da
   anlambilim hatası verdi **ve** çevirici derledi **ve** senaryo güvenli
   işaretlendi (`calistir=True`).
3. Sonuçlar tek bir sınıfa indirgenir:

| AST hattı | Transpiler | Sınıf |
| --- | --- | --- |
| sözdizimi hatası | sözdizimi hatası | `MATCH` |
| sözdizimi hatası | kabul | `TRANSPILER_ONLY` |
| anlambilim hatası | sözdizimi hatası | `MATCH` (katman farkı ayrıntıda) |
| anlambilim hatası | kabul, çalıştı | `SEMANTIC_DIFFERENCE` |
| anlambilim hatası | kabul, çalışma hatası | `ERROR_DIFFERENCE` |
| anlambilim hatası | kabul, koşulmadı | `NOT_COMPARABLE` |
| kabul | sözdizimi hatası | `AST_ONLY` |
| kabul | kabul, çalıştı | `MATCH` |
| kabul | kabul, çalışma hatası | `RUNTIME_DIFFERENCE` |
| kabul | kabul, koşulmadı | `NOT_COMPARABLE` |

Her sonuç kaynak kodu, aşama kararları, beklenen ve gerçek sınıf ile
ayrıntıyı taşır. Raporlar (`json_rapor`, `markdown_rapor`) senaryo sırası
korunarak deterministik üretilir.

## Test kategorileri

- `4.1 temel ifadeler` — sabitler, değişken, aritmetik, parantez, karşılaştırma, mantık
- `4.2 kontrol akışı` — `eğer`, `değilse`, `iken`, `için`, `aralık`, `kes`, `devam`, takma adlar
- `4.3 fonksiyonlar` — tanım, parametre, çağrı, `döndür`, iç içe, özyineleme
- `4.4 veri yapıları` — liste, indeks, `.ekle`, iç içe liste, `uzunluk`
- `4.5 türkçe/ascii` — aynı anlamı taşıyan Türkçe/ASCII anahtar sözcükler
- `4.6 hata senaryoları` — tanımsız değişken, hatalı sözdizimi, yinelenen parametre, fonksiyon dışında `döndür`, döngü dışında `kes`/`devam`, fonksiyon adı ezme
- `4.7 kapsam farkları` — AST hattının henüz tanımadığı ama çeviricinin desteklediği özellikler
- `4.8–4.14` — veri yapısı literalleri, modern ifadeler, walrus, `ile`, `ver`, dekoratör, dilim/deyim/parametre/içe aktarma
- `4.15–4.19` — sınıf, `eşleş/kalıp`, async/await, istisna yönetimi, tip parametreleri

Toplam 266 senaryo. Dağılım: `MATCH` 225, `AST_ONLY` 1, `TRANSPILER_ONLY` 0,
`RUNTIME_DIFFERENCE` 10, `SEMANTIC_DIFFERENCE` 4, `ERROR_DIFFERENCE` 25,
`NOT_COMPARABLE` 1.

## Sonuç sınıfları

`MATCH`, `AST_ONLY`, `TRANSPILER_ONLY`, `SEMANTIC_DIFFERENCE`,
`RUNTIME_DIFFERENCE`, `ERROR_DIFFERENCE`, `NOT_COMPARABLE` (tanımlar yukarıda).

## Bilinen farklılıklar

- **RUNTIME_DIFFERENCE (`kır`, `devam_et`):** parsc ve AST hattı bu takma
  adları tanıyor; mevcut çevirici yalnızca `kes`/`devam` eşliyor. Çevirici
  derliyor ama program çalışma zamanında `NameError` alıyor. Bu, PARS dilinin
  iki arka ucu arasındaki gerçek bir tutarsızlıktır.
- **RUNTIME_DIFFERENCE (`hariç ... olarak h` sonrası `h`):** Python 3,
  işleyici bitince değişkeni siler; AST/anlambilim onu kapsamda bırakır.
- **RUNTIME_DIFFERENCE (değer sayısı uyuşmazlığı):** `x, y = 5` AST'de geçerli
  bir çözümlemedir; hata Python çalışma zamanında oluşur.
- **SEMANTIC_DIFFERENCE (fonksiyon adının değişkenle ezilmesi):** AST hattı
  bunu hata sayar (daha katı); mevcut çevirici kabul edip çalıştırır.
- **SEMANTIC_DIFFERENCE (lambda gövdesinde tanımsız ad):** statik çözümleyici
  hemen yakalar; Python lambda çağrılmadıkça hata vermez.
- **ERROR_DIFFERENCE (tanımsız değişken):** AST hattı statik olarak reddeder;
  mevcut sistem çalışma zamanında `NameError` verir.
- **AST_ONLY (`tip X = ...`):** AST tip takma adını tanır; mevcut çevirici
  `tip` anahtar sözcüğünü eşlemediği için Python sözdizimi hatası verir.
- **NOT_COMPARABLE (`girdial`):** çalışma zamanı standart girdi beklediği
  için koşulmadı.

## Henüz karşılaştırılamayan özellikler

AST hattı bu dilimde şunları tanımıyor (`TRANSPILER_ONLY`):
f-dizeleri, `yoksa`, sınıf, `eşleş/kalıp`, dekoratör, `ile`, `ver` (üreteç),
async/await, sözlük/küme/demet literalleri, `lambda`, walrus (`:=`) çoklu atama.
Ayrıca AST hattı çalışma zamanına bağlanmadığı için "AST hattının ürettiği
sonuç" diye bir çıktı yoktur; çalışma zamanı yalnızca çevirici tarafında
gözlemlenir.

## Testler

- `testler/test_ast_diferansiyel.py` — her senaryo için bir parametreli test
  (55) + rapor determinizmi, sayı toplamı, geçerli sınıflar ve JSON/Markdown
  dosya çıktısı doğrulamaları.
- Mevcut `testler/test_diferansiyel.py` (Python backend ↔ parsc) korunur ve
  bu altyapıdan bağımsızdır.

## Sonraki geliştirme aşaması

AST hattına kademeli tip denetimi ve daha fazla sözdizimi (f-dizesi, `yoksa`,
sözlük/küme, `ile`, dekoratör) eklemek; her yeni özellikte bu differential
altyapıdaki `TRANSPILER_ONLY` sayısını azaltmak.
