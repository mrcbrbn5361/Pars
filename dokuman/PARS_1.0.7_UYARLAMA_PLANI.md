# PARS 1.0.7 — Python Sürümleri ve Türkçe Uyumluluk Planı

Bu belge, PARS 1.0.6'da eklenen sürüme bağlı sözdiziminin ve Türkçe/Unicode
çekirdeğin Python sürümleriyle ilişkisini ve 1.0.7'de eklenen doğrulama
testlerini özetler. 1.0.7'de yeni dil özelliği eklenmemiştir.

## 1. Kapsam ve Kontrol Listesi

- Çalışma zamanı hedefi: **Python 3.10–3.15** (`pyproject.toml` içinde
  `requires-python = ">=3.10"`; CI matrisi bu aralığı kapsar).
- Python 3.0–3.9: **çalışma zamanı desteği yoktur.** Bu sürümler yalnızca
  tarihsel sözdizimi kapsam incelemesi açısından değerlendirilebilir;
  PARS'ın bu sürümlerde çalıştığı doğrulanmamıştır.

### Temel Uyumluluk
- [x] Türkçe harf dönüşümleri (`kucuk_harf`, `buyuk_harf`, 29+29=58 harf)
- [x] Türkçe anahtar kelimelerin sözdizimine çevrilmesi (`eğer`, `hariç`, `döndür` vb.)
- [x] Türkçe değişken ve fonksiyon adlarının çalışma zamanında kullanılması
- [x] Unicode NFC/NFD normalizasyonu ve Türkçe kimlik doğrulama
- [x] Türkçe hata mesajları (ör. `Sıfıra Bölme Hatası` ve `İpucu:` satırı)
- [ ] Python 3.10–3.15 dışındaki çalışma zamanlarında doğrulama (desteklenmiyor)

### Sözdizimi Uyumluluğu
- [x] 1.0.6'da eklenen sürüme bağlı PEP biçimlerinin çeviri katmanı testleri
  (her Python sürümünde koşar)
- [x] Çalışma zamanı testlerinin ilgili PEP sürümüne göre koşullu atlanması
- [ ] Gölge AST ayrıştırıcısında parantezsiz çoklu `hariç` desteği
  (bilinen boşluk; çeviri katmanı destekler)

### Kütüphane Uyumluluğu
- [x] Standart kütüphanenin 35 modülünün bu ortamda bulunması
  (`testler/test_standart_duman.py` kapsamında)
- [ ] Python 3.0–3.9 modül sistemi doğrulaması (çalışma zamanı desteği yok)

## 2. Sürüme Bağlı PEP'ler

### PEP 654 — Exception Groups and `except*` (Python 3.11)
PARS karşılığı `hariç*` sözdizimidir; çeviri katmanı `except*` üretir, AST
düğümünde `yildizli=True` alanı bulunur. Çalışma zamanı Python 3.11+ gerektirir.

```pars
dene:
    yükselt DeğerHatası("patladı")
hariç* DeğerHatası olarak h:
    yaz(h)
```

### PEP 695 — Type Parameter Syntax (Python 3.12)
PARS karşılığı `fonksiyon f[T](x: T) -> T:` biçimidir; çeviri katmanı
`def f[T](x: T) -> T:` üretir. `tip Sayi = int` yalnızca AST ve
`pars --denetle` katmanındadır; çalışma zamanı çevirisi bilinçli olarak yoktur.

```pars
fonksiyon f[T](x: T) -> T:
    döndür x

tip Sayi = int
```

### PEP 750 — Template Strings (Python 3.14)
PARS karşılığı `ş"..."` / `Ş"..."` biçimidir; çeviri katmanı `t"..."` üretir.
Çalışma zamanı Python 3.14+ gerektirir; önceki sürümlerde derlenen `t"..."`
`SyntaxError` verir. `ş` tek başına değişken adı olarak korunur.

```pars
isim = "Dünya"
sablon = ş"Merhaba {isim}"
```

### PEP 758 — `except`/`except*` without parentheses (Python 3.14)
PARS karşılığı `hariç A, B:` biçimidir; çeviri katmanı
`except A, B:` üretir. Parantezli biçim `hariç (A, B):` tüm desteklenen
sürümlerde çalışır; parantezsiz biçimin çalışma zamanı Python 3.14+ gerektirir.
Gölge AST ayrıştırıcısı parantezsiz biçimi henüz kabul etmez.

```pars
dene:
    yükselt DeğerHatası("x")
hariç DeğerHatası, SıfıraBölmeHatası:
    yaz("yakalandı")
```

### PEP 810 — Explicit lazy imports (Python 3.15)
PARS karşılığı `tembel içe_aktar` biçimidir; çeviri katmanı
`lazy import ...` üretir. Çalışma zamanı Python 3.15+ gerektirir; `tembel`
sözcüğü değişken olarak kullanıldığında korunur.

```pars
tembel içe_aktar matematik
```

## 3. Test ve Doğrulama Stratejisi

### Otomatik Testler
- [x] `testler/test_python_uyumluluk.py`: sürüm aralığı, yukarıdaki beş PEP'in
  çeviri/AST testleri ve sürüm koşullu çalışma zamanı testleri; Türkçe harf,
  alfabe, Unicode, kimlik, anahtar kelime, dosya adı/yorum ve hata mesajı
  testleri; satır sonu determinizmi
- [x] `testler/test_turkce_dil.py`: Türkçe çekirdek, sürüme bağlı sözdizimi
  (H4–H8) ve PEP 758 testleri
- [x] Çevirisi/çalışma zamanı çelişen durumlarda `pytest.skip` ile sürüm
  koşullu atlama (ör. Python 3.12'de 3.14+ ve 3.15+ çalışma zamanı testleri)
- [ ] Python 3.10–3.15 matrisinin tamamında koşu kaydı (CI matrisi koşar;
  yerel doğrulama bu makinede Python 3.12 ile yapılmıştır)

### Manuel Testler
- [ ] Diğer Python sürümlerinde (3.10, 3.11, 3.13, 3.14, 3.15) elle doğrulama
- [x] Türkçe hata mesajlarının yönlendirilmiş akışta (stderr) görüntülenmesi

## 4. Sürüm Tablosu

| Python Sürümü | Durum | Açıklama |
|---------------|-------|----------|
| 3.0–3.9 | — | Çalışma zamanı desteği yok; yalnızca tarihsel sözdizimi incelemesi |
| 3.10 | Desteklenen | Asgari sürüm (`requires-python >= 3.10`) |
| 3.11 | Desteklenen | PEP 654 (`hariç*`) çalışma zamanı |
| 3.12 | Desteklenen | PEP 695 tip parametreli fonksiyon çalışma zamanı |
| 3.13 | Desteklenen | Ek sürüme bağlı PEP yok |
| 3.14 | Desteklenen | PEP 750 (`ş"..."`), PEP 758 (parantezsiz `hariç A, B:`) |
| 3.15 | Desteklenen | PEP 810 (`tembel içe_aktar`) |

Not: Bu makinede yerel doğrulama Python 3.12 ile yapılmıştır; 3.14 ve 3.15
çalışma zamanı testleri ilgili yorumlayıcıda koşar, önceki sürümlerde atlanır.

## 5. Desteklenmeyen Sürümler

- Python < 3.10: çalışma zamanı desteklenmez (asgari sürüm 3.10).
- Python > 3.15: doğrulanmamıştır; yeni PEP'ler için ayrı inceleme gerekir.

## 6. Uygulama Planı

### Aşama 1: Türkçe çekirdek ve sözdizimi (1.0.6)
- [x] Türkçe harf/Unicode çekirdeği ve kimlik doğrulama
- [x] Sürüme bağlı PEP çeviri/AST katmanı
- [x] Türkçe hata mesajları ve ipuçları

### Aşama 2: Doğrulama testleri (1.0.7)
- [x] `testler/test_python_uyumluluk.py` test setinin yeniden yazımı
- [x] Türkçe harf/Unicode/çalışma zamanı testleri
- [x] Sürüm koşullu PEP çalışma zamanı testleri
- [ ] Gölge AST ayrıştırıcısında parantezsiz çoklu `hariç` desteği

## 7. Riskler

### Türkçe karakter ve normalizasyon
**Önlem:** NFC/NFD dönüşümleri ve 58 harflik alfabe testleri; dosyalar UTF-8
okunur/yazılır.

### Sürüme bağlı PEP çalışma zamanı
**Önlem:** Testler ilgili Python sürümünde koşar, önceki sürümlerde atlanır;
çeviri katmanı tüm sürümlerde doğrulanır.

### Gölge AST ayrıştırıcısı
**Önlem:** Parantezsiz çoklu `hariç` için bilinen boşluk testle belgelenmiştir
(`test_pep758_parser_hariç_virgullu_henuz_ayristirilamaz`); ileride
ayrıştırıcıya eklenecektir.

## 8. Sonuç

1.0.7 bir uyumluluk doğrulama ve test sürümüdür; Python 3.10–3.15 çalışma
zamanı hedeflenir, Python 3.0–3.9 için çalışma zamanı desteği iddia edilmez.
