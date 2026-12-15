# Tip Hataları (1.0.5)

Tip hataları `TipHatasi` nesneleridir: kategori, Türkçe mesaj, kaynak konumu ve
mümkünse beklenen/bulunan türler. Denetim ilk hatada durmaz; bağımsız hatalar
toplanır.

## Kategoriler

| Kategori | Durum | Ne zaman üretilir |
| --- | --- | --- |
| `TypeMismatch` (`UYUMSUZLUK`) | Üretiliyor | Anotasyonlu atamada tür uyuşmazlığı |
| `InvalidOperation` (`GECERSIZ_ISLEM`) | Üretiliyor | Sayısal olmayan türlerle aritmetik; async bağlamı dışında `bekle` |
| `InvalidAssignment` (`GECERSIZ_ATAMA`) | Üretiliyor | Bilinen demet uzunluğu ile hedef sayısı uyuşmazlığı |
| `InvalidReturn` (`GECERSIZ_DONUS`) | Üretiliyor | `döndür` değeri dönüş anotasyonuna uymuyor |
| `InvalidArgument` (`GECERSIZ_ARGUMAN`) | Üretiliyor | Çağrıda parametre sayısı/türü; varsayılan değer uyuşmazlığı |
| `InvalidIndex` (`GECERSIZ_INDEKS`) | Üretiliyor | İndekslenemeyen tür; liste/sözlük indeks türü |
| `InvalidAttribute` (`GECERSIZ_NITELIK`) | Üretiliyor | Bilinen sınıfta (MRO dahil) tanımsız nitelik; dinamik `__getattr__` ve dunder adlar serbest |
| `InvalidGenericArgument` (`GECERSIZ_GENEL_ARGUMAN`) | Üretiliyor | Generic sınıf anotasyonunda tip argümanı sayısı uyuşmuyor |
| `MissingReturn` (`EKSIK_DONUS`) | Üretiliyor | Dönüş anotasyonu var ama gövde her yolda dönmüyor |
| `IncompatibleBranches` (`UYUMSUZ_DALLAR`) | Ayrılmış | Kademeli model dalları birlik olarak birleştirir; anotasyonlu uyumsuzluk zaten `TypeMismatch` üretir |

## Mesaj biçimi

```
Tip Hatası (Kategori): satır N, sütun M: açıklama
  Beklenen: <tür>
  Bulunan: <tür>
```

Örnek:

```pars
x: tam_sayı = "a"
```

```
Tip Hatası (TypeMismatch): satır 1, sütun 1: 'x' değişkenine metin türünde değer atanıyor.
  Beklenen: tam sayı
  Bulunan: metin
```

## Örnekler

| Kategori | PARS kodu |
| --- | --- |
| TypeMismatch | `x: tam_sayı = "a"` |
| InvalidOperation | `x = "a" - 1` |
| InvalidAssignment | `x, y = (1, 2, 3)` |
| InvalidReturn | `fonksiyon f() -> tam_sayı:\n    döndür "x"` |
| InvalidArgument | `fonksiyon f(a: tam_sayı) -> tam_sayı:\n    döndür a\nf("x")` |
| InvalidIndex | `d = {"a": 1}\nx = d[5]` |
| MissingReturn | `fonksiyon f() -> tam_sayı:\n    yaz(1)` |
| InvalidOperation (async) | `bekle 1` (fonksiyon dışında) |

## Kademeli ilke

- `BilinmeyenTur` taşıyan ifadeler hiçbir kategori altında hata üretmez.
- Aynı hata aynı düğüm için bir kez raporlanır (her hata tek bir çağrıda
  eklenir; gezici aynı düğümü yeniden denetlemez).
- Hata sonrası denetim devam eder; `TipAnalizSonucu.hatalar` tüm bağımsız
  hataları içerir.

## Bilinen sınırlamalar

- Hata mesajlarındaki tür adları PARS yazımıyladır (ör. `tam sayı`).
- Nitelikler ve generic argümanlar için ayrılmış kategoriler henüz
  üretilmiyor; bu durumlar bilinmeyen türle geçiştirilip belgelenmiştir.
