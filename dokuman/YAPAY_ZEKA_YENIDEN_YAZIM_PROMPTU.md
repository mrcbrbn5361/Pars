# PARS ile Proje Geliştirme Kılavuzu ve Yapay Zekâ Promptu

> **Sürüm bağlamı:** PARS 1.0.6 · Python >= 3.10 · UTF-8 · LF satır sonu
>
> Bu belge, PARS Türkçe programlama dilini **kullanarak** yeni bir proje geliştirecek yapay zekâ araçları ve geliştiriciler için hazırlanmıştır. Hem kopyala-yapıştır bir prompt hem de adım adım kılavuz olarak kullanılabilir.

## 1. Amaç ve kapsam

### 1.1 Bu belge ne için?

Bu belge, bir yapay zekâ kodlama aracının PARS diliyle **yeni bir proje** yazmasını sağlamak için gereken bilgiyi tek dosyada toplar:

1. **Prompt:** §2'deki blok doğrudan araca verilebilir.
2. **Kılavuz:** §3-§7 dili, iskeleti, kuralları ve kabul ölçütlerini açıklar.
3. **Değerlendirme:** §7.6-§7.7 ile aracın çıktısı objektif olarak puanlanır.

PARS **çekirdeğine** katkı vermek (derleyici, standart kütüphane içi, testler, parsc) bu belgenin kapsamı dışıdır; bunun için [KATKI_REHBERI.md](KATKI_REHBERI.md) esastır.

### 1.2 Üç kullanım modu

| Mod | Araç ne görür? | Tipik görev |
| --- | --- | --- |
| **A. Sıfırdan yeni proje** | Bu belge + kurulu PARS + boş çalışma dizini | "JSON okuyup rapor basan bir veri aracını PARS ile yaz." |
| **B. Mevcut projeyi sürdürme** | Bu belge + mevcut PARS projesi (okuma) | "Bu projeyi analiz et, eksik testleri ekle, hatayı düzelt." |
| **C. Yetenek sınaması** | Yalnızca bu belge + §7.6 görev seti | "Kolay/orta/zor görevlerden birini tamamla; kanıt sun." |

Mod A'da araç iskeleti hazır komutla üretmeli (§4.1), Mod B'de önce mevcut dosyaları okuyup yapıyı çıkarmalı, Mod C'de verilen görevin kabul ölçütlerine uymalıdır.

### 1.3 "PARS ile proje" ne demek?

- Uygulama kodu `.pars` dosyalarındadır (`ana.pars`, `komutlar.pars`, ...).
- `pars yeni ... --kutuphane` iskeletinin ürettiği `__init__.py` yalnızca `.pars` içe aktarma kancasını kuran küçük bir köprüdür; iş mantığı `__init__.pars` içindedir.
- Python yalnızca şu durumlarda kullanılır: (a) PARS'ta henüz karşılığı olmayan bir kütüphaneye köprü (`pars köprü`, `içe_aktar`), (b) test/CI aracı olarak pytest, (c) paketleme (`python -m build`).
- Standart kütüphaneyle çözülemeyen bir ihtiyaç varsa `parskur` ile paket eklenir (§3.7).

### 1.4 Belgenin sınırları

- `parsc` native motoru tam dil değildir; yalnızca küçük bir alt küme için ikili üretir (§3.9).
- `pars --denetle` kodu **çalıştırmaz**; yalnızca AST, anlambilim ve tip analizi yapar (§3.8).
- `parskur` paket çözümlemesini kendisi yazmaz; `python -m pip` çağırır (§3.7).

## 2. HAZIR PROMPT (kopyala-yapıştır)

Aşağıdaki bloğu bir YZ kodlama aracına verin. `<...>` yer tutucularını doldurun; Mod B/C için ilgili satırları uyarlayın.

```text
Sen PARS Türkçe programlama diliyle proje geliştiren kıdemli bir mühendissin.

Ortam:
- PARS 1.0.6 kurulu. Komutlar: pars, parskur, parspy, parskopru (Python >= 3.10).
- Çalışma dizini: <PROJE_DIZINI>
- Kaynaklar: D:\Pars deposu (dokuman/SOZDIZIMI_REHBERI.md, dokuman/STANDART_KUTUPHANE.md).

PROJE TÜRÜ (birini seç): kütüphane | komut satırı aracı | web uygulaması | veri aracı
PROJE ADI: <ad>
AMAÇ: <tek cümlelik amaç>

Görev:
1. Gereksinimleri 5-10 maddelik kısa bir listeye indir; her maddeyi test edilebilir yaz.
2. Tasarımı ver: modül listesi, dosya ağacı, her modülün tek sorumluluğu.
3. İskeleti hazır komutla üret:
   - kütüphane:  pars yeni <ad> --kutuphane
   - uygulama:   pars yeni <ad>
4. Uygulama kodunu .pars dosyalarıyla yaz:
   - iş mantığı <ad>/__init__.pars veya <ad>/ana.pars içinde,
   - yardımcı modüller ayrı .pars dosyalarında,
   - Python yalnızca içe aktarma köprüsü (__init__.py) ve kaçınılmaz köprü için.
5. Her önemli fonksiyona Türkçe docstring ve en az bir test yaz (iddia ile).
6. README.md: kurulum, çalıştırma, örnek kullanım, bilinen sınırlar.
7. Sürümü 0.1.0'dan başlat; sürüm kuralına uy (1.0.9 -> 1.1.0; 1.0.10 YOK).

ZORUNLU KURALLAR:
- Türkçe kimlikler, yorumlar ve doküman; ASCII alternatifler kabul edilir.
- UTF-8, LF satır sonu, 4 boşluk girinti. BOM ve CRLF yazma.
- .pars uzantısını kullan; .prs yalnızca uyumluluk içindir.
- Python standart kütüphanesiyle gölgeleşecek modül adlarından kaçın
  (json.pars, csv.pars, test.pars, veri.pars ... yerine kayitlar_veri.pars).
- Anotasyonları PARS tür adlarıyla yaz (tam_sayı, metin, mantıksal, liste[...]).
- Kodu çalıştırmadan "çalıştı" deme; her iddiayı komut çıktısıyla kanıtla.
- Testi geçirmek için davranışı taklit etme, testi gevşetme, skip ile gizleme.
- Commit/push/tag YAPMA (açık talimat yoksa).

KANIT (komut + gerçek çıktı + çıkış kodu):
- python -m pars ana.pars
- python -m pars testler/test_<ad>.pars
- python -m pytest -q
- python -m pars --denetle ana.pars

TESLİM:
1. Değişen dosyaların listesi (git status --short).
2. Her komutun çıktısı ve çıkış kodu.
3. Kısa analiz: ne yaptın, neyi doğruladın, neyi doğrulayamadın.
4. Kalan riskler ve öneriler.
Dürüstlük teslimin parçasıdır: doğrulamadığın şeye "doğrulandı" yazma.
```
## 3. PARS ekosistemi özeti

Bu bölüm yalnızca **proje geliştirmek için gereken kadarını** anlatır. Dilin tamamı için [SOZDIZIMI_REHBERI.md](SOZDIZIMI_REHBERI.md), kütüphane için [STANDART_KUTUPHANE.md](STANDART_KUTUPHANE.md) esastır.

### 3.1 Kimlik ve giriş noktaları

| Alan | Değer | Doğrulama kaynağı |
| --- | --- | --- |
| Dil | PARS (Türkçe programlama dili) | README |
| Sürüm | **1.0.6** | `pars/__init__.py` `__version__` (tek kaynak) |
| PyPI adı | `pars-turkce-dil` | `pyproject.toml` |
| Python | **>= 3.10** (CI matrisi: 3.10-3.15) | `pyproject.toml`, `.github/workflows/test.yml` |
| Kaynak uzantıları | `.pars` (birincil), `.prs` (uyumluluk), `.kolay` (eğitim) | `pars/cli/komutlar.py` |
| Giriş noktaları | `pars`, `parskur`, `parspip`, `parspy`, `parskopru` | `pyproject.toml` `[project.scripts]` |
| Konsol kodlaması | UTF-8 (stdin `strict`, stdout/stderr `replace`) | `pars/cekirdek/kodlama.py` |
| Lisans | MIT | `pyproject.toml`, `LICENSE` |

`python -m pars --sürüm` gerçek çıktısı:

```text
PARS v1.0.6
```

### 3.2 Dil kuralları çekirdeği

Tam dil bilgisi [SOZDIZIMI_REHBERI.md](SOZDIZIMI_REHBERI.md), tam eşleme listesi `pars/cekirdek/esleme.py` (`KELIME_ESLEME`) içindedir. Proje yazarken en sık gerekenler:

| PARS | Python | PARS | Python |
| --- | --- | --- | --- |
| `eğer` / `eger` | `if` | `değilse` / `degilse` | `else` |
| `yoksa` | **`elif`** | `iken` | `while` |
| `için` / `icin` | `for` | `içinde` / `icinde` | `in` |
| `fonksiyon` | `def` | `döndür` / `dondur` | `return` |
| `sınıf` / `sinif` | `class` | `içe_aktar` / `ice_aktar` | `import` |
| `den_aktar` | `from` | `olarak` | `as` |
| `dene` | `try` | `hariç` / `haric` | `except` |
| `sonunda` | `finally` | `yükselt` / `yukselt` | `raise` |
| `ile` | `with` | `doğru` / `yanlış` / `yok` | `True` / `False` / `None` |
| `ve` / `veya` / `değil` | `and` / `or` / `not` | `süper` / `super` | `super` |
| `ver` / `verden` | `yield` / `yield from` | `eşleş` / `kalıp` | `match` / `case` |
| `eşzamansız` / `bekle` | `async` / `await` | | |

> **Kritik:** `yoksa` "else" değil **"elif"** anlamına gelir. Else için `değilse` kullanılır.

### 3.3 Yerleşiklerin çekirdeği

Tam liste `esleme.py` `PARS_BUILTINS` ve [BUILTIN_FONKSIYONLAR.md](BUILTIN_FONKSIYONLAR.md) içindedir. En sık kullanılanlar:

| PARS | Python | Not |
| --- | --- | --- |
| `yaz(...)` | `print` | `doğru`/`yanlış`/`yok` yazar; `ayraç=`, `son=`, `dosya=` kabul eder |
| `girdial()` / `oku()` | `input` | |
| `açık(...)` / `acik(...)` | `open` | UTF-8 metin G/Ç |
| `tam_sayı` / `ondalıklı` / `yazıya_çevir` / `mantıksal` | `int` / `float` / `str` / `bool` | ASCII biçimleri de geçerli |
| `liste` / `demet` / `küme` / `sözlük` | `list` / `tuple` / `set` / `dict` | |
| `aralık(a, b)` | `range` | bitiş hariç (Python semantiği) |
| `uzunluk(x)` | `len` | |
| `tip(x)` / `türünden_mi(x, t)` | `type` / `isinstance` | |
| `sırala` / `tersine` / `harita` / `filtre` / `sıkıştır` / `numaralandır` | `sorted` / `reversed` / `map` / `filter` / `zip` / `enumerate` | |
| `süper()` | `super` | Kalıtımda sıfır argümanlı kullanım |
| `paket_yükle(...)` | - | `parskur` üzerinden paket yükler |
| `çıkış()` / `değerlendir` / `çalıştır_kod` | `exit` / `eval` / `exec` | Dikkatli kullanın |

`yaz` biçimlendirmesi PARS'a özgüdür: mantıksal değerler ve `yok` Türkçe yazılır; liste, demet, sözlük ve küme süslü gösterimle basılır. Bu yüzden `yaz(küme())` çıktısı `set()` değil `{}` olur (boş sözlükle aynı görünür). Gerçek çalıştırma:

```pars
yaz(sözlük())
yaz(küme())
boş = {}
yaz(tip(boş))
```

```text
{}
{}
<class 'dict'>
```

### 3.4 `.pars` modül sistemi

PARS, `.pars` (ve eski `.prs`) dosyalarını normal Python modülü gibi yükleyen bir içe aktarma kancası kurar (`pars/cekirdek/ice_aktarma.py`; kanca `pars/__init__.py` içinde etkinleşir).

```pars
içe_aktar matematik
den_aktar kutuphane içe_aktar bilgi
```

- `den_aktar <paket> içe_aktar <ad>` → `from <paket> import <ad>`.
- Bir `.pars` dosyası başka bir `.pars` dosyasını içe aktarabilir; modülün kendi dizini arama yoluna eklenir.
- Alt modül aramasında kanca yalnızca **üst paket bir PARS paketiyse** devreye girer; böylece gerçek Python paketlerinin alt modülleri (ör. `pars.standart.metin`) yerel `.pars` dosyalarıyla gölgelenmez.
- `pars yeni ... --kutuphane` iskeletinde `__init__.py` kancayı kurar, asıl kütüphane kodu `__init__.pars` içindedir.

### 3.5 Standart kütüphane (35 modül)

Kaynak: `pars/standart/` (35 modül + `__init__.py`) ve `pars/cekirdek/yurutucu.py` `STANDART_MODULLER`. Modüller ad alanında hazır gelir; ASCII görünen adlarıyla da kayıtlıdır.

| # | Modül | Diğer ad | Tek satır görev |
| --- | --- | --- | --- |
| 1 | `matematik` | - | math: trigonometri, logaritma, yuvarlama |
| 2 | `istatistik` | - | statistics: ortalama, medyan, varyans |
| 3 | `metin` | - | str işlemleri: bölme, birleştirme, biçim |
| 4 | `liste` | - | list/dict/set yardımcıları |
| 5 | `koleksiyonlar` | - | collections: Counter, deque, namedtuple |
| 6 | `ikili_arama` | `ikili arama` | bisect: sıralı listede arama/ekleme |
| 7 | `oncelikli_kuyruk` | `öncelikli kuyruk` | heapq: yığın ve öncelikli kuyruk |
| 8 | `yinelenebilirler` | - | itertools: kombinasyon, permütasyon, zincir |
| 9 | `fonksiyonel` | - | functools: partial, reduce, sarmalayıcılar |
| 10 | `dosya` | - | pathlib + os: dosya G/Ç, JSON, CSV |
| 11 | `yol` | - | pathlib: yol nesneleri ve dosya işlemleri |
| 12 | `zaman` | - | datetime: tarih/saat, biçimlendirme, süre |
| 13 | `takvim` | - | calendar: takvim, artık yıl, gün adları |
| 14 | `sistem` | - | os/sys/platform bilgileri |
| 15 | `isletim` | `işletim` | os: dizin, ortam, dosya gezme |
| 16 | `islemci` | `işlemci` | operator: topla, çarp, karşılaştır |
| 17 | `surec` | `süreç` | subprocess: güvenli komut çalıştırma |
| 18 | `iplik` | - | threading / concurrent.futures |
| 19 | `gunluk` | `günlük` | logging: seviyeli günlük sistemi |
| 20 | `rastgele` | - | random/secrets: rastgele üretim |
| 21 | `sifreleme` | `şifreleme` | hashlib/hmac/base64/secrets |
| 22 | `sikistirma` | `sıkıştırma` | gzip/zlib/zipfile/tarfile |
| 23 | `sayi` | `sayı` | decimal / fractions |
| 24 | `kesir` | - | fractions: kesir oluşturma ve işlem |
| 25 | `ondalik` | `ondalık` | decimal: ondalık hassasiyet |
| 26 | `karmasik` | `karmaşık` | cmath: karmaşık kök, faz, kutupsal |
| 27 | `kopya` | - | copy: sığ/derin kopya |
| 28 | `veri` | - | json/csv/pickle/base64 |
| 29 | `veri_siniflari` | `veri sınıfları` | dataclasses |
| 30 | `ag` | `ağ` | urllib: HTTP istekleri |
| 31 | `veritabani` | `veritabanı` | sqlite3 sarmalayıcısı |
| 32 | `arguman` | `argüman` | argparse: komut satırı argümanları |
| 33 | `deneme` | - | unittest tabanlı deneme çerçevesi |
| 34 | `kopru` | `köprü` | Python kütüphanelerini PARS'a uyarlar |
| 35 | `turkce` | `türkçe` | Türk alfabesi, harf dönüşümleri, kimlik ve NFC/NFD yardımcıları |

> **Bilinen boşluk:** [STANDART_KUTUPHANE.md](STANDART_KUTUPHANE.md) içinde `ikili_arama`, `oncelikli_kuyruk`, `islemci`, `kesir`, `ondalik` ve `karmasik` için ayrı bölüm yoktur; bu altı modülde kaynak `pars/standart/<modül>.py` esastır.

### 3.6 Python köprüsü

Python kütüphanelerinin İngilizce adlarını Türkçe karşılıklarla sunar. `python -m pars köprü --yardım` gerçek çıktısı:

```text
Kullanım:
  pars köprü <modül>                 Öznitelikleri ve Türkçe karşılıkları listele
  pars köprü ara <modül> <terim>     Ada göre ara
  pars köprü dışa <modül> [-o yol]   .pars sarmalayıcı dosyası üret
  pars köprü doğrula <modül>         Modül kurulu mu?

Örnek:
  pars köprü requests
  pars köprü ara requests durum
  pars köprü dışa requests -o istek_kopru.pars
```

`parskopru` ayrı bir giriş noktasıdır ve `pars köprü` ile aynı işi yapar. `pars` yönlendiricisi `parskopru` adını alt komut olarak tanımaz; `pars köprü ...` veya doğrudan `parskopru ...` kullanılmalıdır.

### 3.7 Paket yönetimi: `parskur`

`parskur` (takma ad `parspip`), pip tabanlı Türkçe paket yöneticisidir. `python -m pars paket --yardım` ile doğrulanan alt komutlar:

| Alt komut | Takma adlar | Görev |
| --- | --- | --- |
| `yükle` | `yukle`, `kur` | Paket kur |
| `kaldır` | `kaldir`, `sil` | Paket kaldır |
| `güncelle` | `guncelle`, `yenile` | PARS paketlerini güncelle |
| `yayınla` | `yayinla`, `gonder` | Paketi PARS deposuna yükle |
| `indeks` | `depo`, `indeks-bilgi` | Paket indeksi ayarlarını göster |
| `listele` | `liste` | Yüklü paketleri listele |
| `göster` | `goster`, `bilgi` | Paket bilgisi |
| `dışa` | `disa`, `dondur` | Bağımlılıkları dışa aktar |
| `içe` | `ice` | Bağımlılıkları içe aktar |
| `ara` | `search` | Paket ara |

`pars paket ...` komutu doğrudan `parskur`'a devreder. Dilin kendisi `pars güncelle`, PARS paketleri `parskur güncelle` ile güncellenir.

### 3.8 `--denetle` (tip ve anlambilim denetimi)

`pars --denetle <dosya.pars>` kodu çalıştırmadan AST, anlambilim ve tip denetiminden geçirir. Çıkış kodları sözleşmedir:

| Durum | Çıkış kodu | Komut |
| --- | --- | --- |
| Temiz | **0** | `python -m pars --denetle denetim_temiz.pars` |
| Hata var | **1** | `python -m pars --denetle denetim_hatali.pars` |
| Dosya adı yok | **2** | `python -m pars --denetle` |

Gerçek çıktılar (bu belge hazırlanırken çalıştırıldı):

```text
PARS Type Checker

Denetim tamamlandı.
0 hata, 0 uyarı.
```

```text
PARS Type Checker
[HATA] Tip Hatası (TypeMismatch): satır 1, sütun 1: anotasyona uymayan değer atanıyor.
  Beklenen: tam sayı
  Bulunan: metin

Denetim tamamlandı.
1 hata, 0 uyarı.
```

```text
Kullanım: pars --denetle <dosya.pars>
```

### 3.9 `parsc` ve native derleme

- `pars derle <dosya.pars>` → Python (`.py`) dosyası üretir.
- `pars derle <dosya.pars> --native [-o hedef]` → `parsc` (C11 derleyici çekirdeği) ile C kodu üretip yerel C derleyicisiyle (yoksa WSL `gcc`) ikili üretir.

`parsc` **tam dil değildir**: sınıf/nesne, `içe_aktar`, f-dizeleri, `yoksa`, `dene/hariç`, `girdi` ve gelişmiş çok satırlı ifadeler gibi yapılar desteklenmeyebilir. Ayrıntı [PARSC_C11_DERLEYICI.md](PARSC_C11_DERLEYICI.md). Ne zaman kullanılır: dağıtılabilir tek ikili gerektiğinde ve programınız parsc'nin desteklediği alt kümede kaldığında. Ne zaman kullanılmaz: sınıf, içe aktarma veya f-dize kullanan normal projelerde - önce Python arka ucunda çalıştırın.

Windows'ta yerel C derleyicisi yoksa üretilen ikili WSL altında çalışan Linux ELF olabilir; komut bunu açıkça bildirir.

### 3.10 UTF-8 ve konsol

Windows konsolu Türkçe makinelerde cp1254 olabilir. PARS giriş noktaları `kodlama.ortami_utf8_yap()` çağırır: stdin UTF-8/`strict`, stdout ve stderr UTF-8/`replace` olarak yeniden yapılandırılır. Kaynak dosyalar ve `.md`/`.toml`/`.yml` çıktıları UTF-8, satır sonu LF olmalıdır (`.gitattributes`, `.editorconfig`).

> Bu belge hazırlanırken PowerShell'in `Get-Content`/`Select-String` çıktısı Türkçe karakterleri bozdu; PARS'ın kendi çıktısı bozulmadı. PowerShell'de `-Encoding utf8` kullanın veya dosyayı PARS ile okuyun.
## 4. Proje iskeleti

### 4.1 Hazır iskelet komutları

| Komut | Ne üretir? |
| --- | --- |
| `pars yeni <proje_adı>` | Genel PARS uygulama iskeleti (`ana.pars`, `kutuphane.pars`, testler, README) |
| `pars yeni <proje_adı> --kutuphane` | Yayınlanabilir PARS kütüphanesi iskeleti (paket dizini, `__init__.pars`, `pyproject.toml`, testler, README) |

Hedef dizin zaten varsa komut hata verir ve **çıkış kodu 1** ile döner (`"<ad>" dizini zaten var.`). İskeleti boş bir dizinde üretin.

### 4.2 Kütüphane iskeleti (gerçek çıktı)

Komut:

```powershell
cd D:\tmp\yz_deneme
python -m pars yeni deneme_kutuphanesi --kutuphane
```

Gerçek çıktı:

```text
Kütüphane oluşturuldu: deneme_kutuphanesi/ (paket: deneme_kutuphanesi)
  cd deneme_kutuphanesi
  pars testler/test_deneme_kutuphanesi.pars
  python -m build
```

Üretilen dosyalar:

```text
deneme_kutuphanesi/
├── .gitignore
├── README.md
├── pyproject.toml
├── deneme_kutuphanesi/
│   ├── __init__.py
│   └── __init__.pars
└── testler/
    └── test_deneme_kutuphanesi.pars
```

#### `deneme_kutuphanesi/__init__.py` (içe aktarma köprüsü)

```python
"""deneme_kutuphanesi PARS paketi."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from pars.cekirdek.ice_aktarma import kur
    kur()
except ImportError:
    pass
```

#### `deneme_kutuphanesi/__init__.pars` (asıl kütüphane kodu)

```pars
# deneme_kutuphanesi - PARS kutuphanesi

fonksiyon selamla(isim: str = "Dünya") -> str:
    döndür f"Merhaba, {isim}!"

__tum__ = ["selamla"]
```

> Üretilen iskelet `__tum__` yazar (Python'daki `__all__` değil). Kendi paketinizde istersen `__all__` da tanımlayabilirsiniz; iskeletin davranışını bozmayın.

#### `pyproject.toml`

```toml
[build-system]
requires = ["setuptools>=77", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "deneme-kutuphanesi"
version = "0.1.0"
description = "PARS ile yazılmış bir kütüphane."
readme = "README.md"
requires-python = ">=3.10"
license = "MIT"

[tool.setuptools]
packages = ["deneme_kutuphanesi"]

[tool.setuptools.package-data]
"deneme_kutuphanesi" = ["*.pars"]
```

#### `testler/test_deneme_kutuphanesi.pars`

```pars
# deneme_kutuphanesi testleri

den_aktar deneme_kutuphanesi içe_aktar selamla

iddia selamla("PARS") == "Merhaba, PARS!"
yaz("Tüm testler geçti!")
```

#### `.gitignore`

```text
__pycache__/
*.pyc
.pars_cache/
dist/
build/
*.egg-info/
```

#### `README.md` (üretilen içerik)

````markdown
# deneme_kutuphanesi

PARS ile yazılmış bir kütüphane.

## Kurulum

```bash
parskur yükle deneme-kutuphanesi
```

## Kullanım

```pars
den_aktar deneme_kutuphanesi içe_aktar selamla
yaz(selamla("Dünya"))
```

## Geliştirme

```bash
pars testler/test_deneme_kutuphanesi.pars
```

## Yayınlama

```bash
parskur yükle build twine
python -m build
parskur yayınla dist/*.whl
```
````

#### İskeleti doğrulama (gerçek çalıştırma)

```bash
cd deneme_kutuphanesi
python -m pars testler/test_deneme_kutuphanesi.pars
# Tüm testler geçti!   (çıkış kodu 0)
```

İskelete bir fonksiyon eklenip çalıştırılması:

```pars
# deneme_kutuphanesi/__init__.pars dosyasının sonuna eklendi
fonksiyon topla(a: tam_sayı, b: tam_sayı) -> tam_sayı:
    döndür a + b
```

```pars
# kullan.pars
den_aktar deneme_kutuphanesi içe_aktar selamla, topla

yaz(selamla("PARS"))
yaz("Toplam:", topla(2, 3))
```

Gerçek çıktı:

```text
Merhaba, PARS!
Toplam: 5
```

### 4.3 Genel uygulama iskeleti (`--kutuphane` olmadan)

`python -m pars yeni deneme_projesi` gerçek dosya listesi:

```text
deneme_projesi/
├── .gitignore
├── README.md
├── ana.pars
├── gereksinimler.txt
├── kutuphane.pars
└── testler/
    └── test_ana.pars
```

`ana.pars` içeriği:

```pars
# deneme_projesi — PARS Projesi
# "Pars gibi hızlı. Türkçe gibi güzel."

yaz("deneme_projesi projesine hoş geldiniz!")

fonksiyon merhaba(isim: str) -> str:
    döndür f"Merhaba, {isim}!"

yaz(merhaba("Dünya"))

bilgi = sözlük(ad="deneme_projesi", sürüm="1.0.0")
yaz(bilgi["ad"])
```

Gerçek çalıştırma:

```text
deneme_projesi projesine hoş geldiniz!
Merhaba, Dünya!
deneme_projesi
```

`python -m pars testler/test_ana.pars` → `Tüm testler geçti!` (çıkış 0).

### 4.4 Proje türüne göre önerilen düzen

Aşağıdaki ağaçlar birer **öneridir**; yalnızca §4.2 ve §4.3'teki iskeletler komutla üretilir.

**Kütüphane** (üretilen yapı yeterlidir):

```text
deneme_kutuphanesi/
├── deneme_kutuphanesi/
│   ├── __init__.py        # yalnızca içe aktarma köprüsü
│   └── __init__.pars      # asıl kod
├── testler/
│   └── test_deneme_kutuphanesi.pars
├── README.md
└── pyproject.toml
```

**Komut satırı aracı:**

```text
arac/
├── ana.pars               # giriş: argümanları oku, komutu çağır
├── komutlar.pars          # alt komutlar
├── bicimlendirme.pars     # çıktı biçimi
├── testler/
│   ├── test_komutlar.pars
│   └── test_pars_entegrasyon.py
├── README.md
└── gereksinimler.txt
```

Giriş dosyası `ana.pars`; `python -m pars ana.pars --yardım` gibi bir kullanım hedefleyin.

**Web uygulaması** (Python köprüsü kaçınılmazdır):

```text
uygulama/
├── ana.pars               # uygulamayı başlat
├── rotalar.pars           # uç noktalar
├── sablonlar/
│   └── ana_sayfa.html
├── duragan/
│   └── stil.css
├── testler/
│   └── test_rotalar.py    # pytest + HTTP istemcisi
├── README.md
└── gereksinimler.txt      # flask vb.
```

Flask gibi bir kütüphanenin Türkçe karşılıklarını önce `pars köprü flask` ile keşfedin; köprü karşılığı olmayan adları İngilizce bırakmak gerekebilir.

**Veri aracı:**

```text
veri_araci/
├── ana.pars               # dosyayı oku, raporu bas
├── okuyucular.pars        # JSON/CSV okuma ve doğrulama
├── rapor.pars             # özet ve biçimlendirme
├── ornek_veri.json
├── testler/
│   └── test_okuyucular.pars
├── README.md
└── gereksinimler.txt
```

Giriş dosyası `ana.pars`; `veri` ve `dosya` standart modülleri JSON/CSV için yeterlidir.

### 4.5 `.pars` testleri ile pytest'in birlikte yaşaması

- `.pars` testleri sıradan PARS programlarıdır: `iddia <koşul>` başarısız olursa program **İddia Hatası** ile durur ve **çıkış kodu 1** döner. Böylece CI doğrudan çalıştırabilir.
- pytest varsayılan olarak yalnızca `test_*.py` toplar; `.pars` dosyalarını toplamaz. İki yol var:
  1. `.pars` testlerini doğrudan `python -m pars testler/test_x.pars` ile çalıştırın.
  2. pytest içinde alt süreç olarak sarmalayın.

Doğrulanmış sarmalayıcı (`testler/test_pars_entegrasyon.py`):

```python
import subprocess
import sys
from pathlib import Path


def test_pars_testleri():
    kok = Path(__file__).resolve().parents[1]
    sonuc = subprocess.run(
        [sys.executable, '-m', 'pars', 'testler/test_deneme_kutuphanesi.pars'],
        cwd=kok, capture_output=True, text=True, encoding='utf-8')
    assert sonuc.returncode == 0, sonuc.stdout + sonuc.stderr
    assert 'Tüm testler geçti!' in sonuc.stdout
```

Gerçek çalıştırma:

```text
python -m pytest testler/test_pars_entegrasyon.py -q
.                                                                        [100%]
1 passed in 0.32s
```

Yeni projede `pyproject.toml` içine pytest ayarı eklemek isterseniz:

```toml
[tool.pytest.ini_options]
testpaths = ["testler"]
python_files = ["test_*.py"]
```

## 5. Dil kuralları listesi (proje yazan YZ için)

1. **Türkçe birincildir.** Değişken, fonksiyon, dosya adları, yorumlar ve dokümanlar Türkçe olmalıdır. ASCII alternatifleri (`eger`, `icin`, `dondur`) kabul edilir ama tutarlı olun: aynı projede karıştırmayın.
2. **Kodlama:** UTF-8, satır sonu LF, girinti 4 boşluk (`.editorconfig`). BOM ve CRLF yazmayın.
3. **Uzantı:** Uygulama kodu `.pars` dosyalarındadır. `.prs` yalnızca eski uyumluluk, `.kolay` çocuk/eğitim içindir. `.py` uzantılı bir dosyayı `pars dosya.py` Python olarak çalıştırır; PARS çevirisinden geçirmez.
4. **Modül adlandırma:** Python standart kütüphanesi ve PARS standart modülleriyle çakışan adlardan kaçının. Projeye özgü önek kullanın.

   | Amaç | Önerilen | Kaçının |
   | --- | --- | --- |
   | Veri katmanı | `kayitlar_veri.pars` | `veri.pars` (`veri` standart modül) |
   | JSON aracı | `json_okuyucu.pars` | `json.pars` (Python `json` paketi) |
   | Test | `test_hesap.pars` | `testler.pars` |
   | Metin yardımcıları | `uygulama_metin.pars` | `metin.pars` (`metin` standart modül) |

5. **İçe aktarma:** `içe_aktar <modül>` veya `den_aktar <paket> içe_aktar <ad>`. Proje kökünden çalıştırın; göreli yollar çalışma dizinine göre çözülür.
6. **Anotasyonlar:** PARS tür adlarını kullanın (`tam_sayı`, `ondalıklı`, `metin`, `mantıksal`, `sözlük[...]`, `yok`). Genel liste anotasyonunda `liste[...]` yerine `list[...]` yazın (§9.3). Her anlamlı fonksiyonda parametre ve dönüş anotasyonu yazın; sonra `pars --denetle` çalıştırın.
7. **Sürüm sözdizimi:** PEP 695 (`def f[T]()`, `type X = ...`) yalnızca Python 3.12+ sözdizimidir; CI 3.10-3.15 aralığını kapsar. 3.10 tabanında bu sözdizimini kullanmayın.
8. **f-dizeleri:** `f"Merhaba, {isim}!"` içindeki `{ifade}` bölümü PARS olarak çevrilir. `{{` ve `}}` kaçışlarını, `{x=}` ve `!r` gibi Python biçimlerini kullanırken çıktıyı test edin.
9. **Anahtar kelimeleri değişken adı yapmayın:** `için`, `eğer`, `döndür` gibi sözcükler ayırt edicidir. `süper()` kalıtımda sıfır argümanlı `super` davranışını verir.
10. **Bir deyim, bir satır:** Noktalı virgülle birden çok deyim yazmak yerine ayrı satırlar ve doğru girinti kullanın.
11. **Konsol çıktısı:** Türkçe karakterler için `yaz` kullanın; PARS giriş noktaları konsolu UTF-8'e ayarlar. `açık` yerleşiği UTF-8 metin G/Ç kullanır; Python köprüsünde dosya açarken `encoding='utf-8'` vermeyi unutmayın.
12. **Her modülün başında Türkçe başlık yorumu** bulunsun: modülün görevi ve varsa örnek kullanım.

## 6. Geliştirme iş akışı fazları

Araç fazları **sırayla** uygulamalı; her fazın kanıt komutu çalıştırılmadan sonraki faza geçilmemelidir.

| Faz | Ad | Teslim | Kanıt komutu | Geçiş ölçütü |
| --- | --- | --- | --- | --- |
| 1 | Gereksinim | `gereksinim.md` | `Get-Content gereksinim.md -Encoding utf8` | Her madde test edilebilir |
| 2 | Tasarım | `tasarim.md` + dosya ağacı | `Get-ChildItem -Recurse` | Her modülün tek sorumluluğu ve testi var |
| 3 | İskelet | `pars yeni ...` çıktısı | `python -m pars testler/test_<paket>.pars` | Üretilen test değiştirilmeden 0 |
| 4 | Çekirdek modüller | `.pars` dosyaları | `python -m pars ana.pars` | Çıkış 0, örnek çıktı doğru |
| 5 | Testler | `.pars` testleri + pytest sarmalayıcı | `python -m pars testler/test_ana.pars` ve `python -m pytest -q` | Hepsi geçer; kasıtlı hata 1 verir |
| 6 | Doküman | README + docstring | README'deki komutları olduğu gibi çalıştır | Yeni biri yalnızca README ile çalıştırabilir |
| 7 | Denetim | `--denetle` / `-kontrol` temiz | `python -m pars --denetle ana.pars` | 0 hata, 0 uyarı; hatalı kopya 1 |
| 8 | Teslim | Rapor + dosya listesi | `git status --short` | Doğrulanmamış iddia yok |

### Faz 1 - Gereksinim

- **Teslim:** 5-10 maddelik `gereksinim.md`: kullanıcı hikâyeleri, giriş/çıkış örnekleri, kısıtlar (yalnızca standart kütüphane mi?), hedef platform.
- **Kanıt:** `Get-Content gereksinim.md -Encoding utf8`.
- **Geçiş:** Her madde bir komutla veya testle doğrulanabiliyor; belirsiz madde yok.

### Faz 2 - Tasarım

- **Teslim:** Modül listesi, her modülün tek sorumluluğu, veri akışı, dosya ağacı, test planı.
- **Kanıt:** `Get-ChildItem -Recurse` ile planlanan ağaç karşılaştırılır.
- **Geçiş:** Her modülün en az bir testi ve net bir giriş noktası var.

### Faz 3 - İskelet

- **Komut:** `pars yeni <ad> --kutuphane` (kütüphane) veya `pars yeni <ad>` (uygulama).
- **Kanıt:** `python -m pars testler/test_<paket>.pars` → `Tüm testler geçti!`, çıkış 0.
- **Geçiş:** Üretilen iskelet testi hiç değiştirilmeden geçiyor; dizin yapısı tasarımla uyumlu.

### Faz 4 - Çekirdek modüller

- **Teslim:** İş mantığı `.pars` dosyalarında; Türkçe docstring ve hata mesajları; `ana.pars` giriş noktası.
- **Kanıt:** `python -m pars ana.pars` → çıkış 0 ve beklenen örnek çıktı.
- **Geçiş:** Mutlu yol çalışıyor; hatalı giriş Türkçe mesajla ve 0 dışı çıkışla raporlanıyor.

### Faz 5 - Testler

- **Teslim:** `.pars` birim testleri (`iddia`), kenar durumlar, isteğe bağlı pytest sarmalayıcı (§4.5).
- **Kanıt:** `python -m pars testler/test_ana.pars`; `python -m pytest -q`.
- **Geçiş:** Tümü geçiyor. Bir testi kasıtlı bozup **çıkış 1** gördükten sonra düzeltin; testin gerçekten çalıştığını kanıtlar.

### Faz 6 - Doküman

- **Teslim:** `README.md`: kurulum, çalıştırma, örnek kullanım, bilinen sınırlar; fonksiyon docstring'leri.
- **Kanıt:** README'deki her komutu kopyala-yapıştır çalıştır; çıktıları not et.
- **Geçiş:** Projeyi hiç bilmeyen biri yalnızca README ile çalıştırabiliyor.

### Faz 7 - Denetim

- **Teslim:** Temiz `--denetle` ve `-kontrol`; kalan uyarıların gerekçesi.
- **Kanıt:** `python -m pars --denetle ana.pars` (0); bilerek bozulmuş kopya (1); `python -m pars -kontrol ana.pars` → `Sözdizimi doğru.`
- **Geçiş:** Gerçek dosyalarda 0 hata, 0 uyarı; hatalı kopya beklendiği gibi 1.

### Faz 8 - Teslim

- **Teslim:** Rapor: yapılanlar, çalıştırılan komutlar ve çıktıları, doğrulanamayanlar, kalan riskler; değişen dosyalar.
- **Kanıt:** `git status --short` (yalnızca beklenen dosyalar).
- **Geçiş:** Rapor her iddiayı gerçek bir çıktıya bağlıyor; commit/push açık talimat yoksa yapılmadı.

## 7. TEST VE KABUL ÖLÇÜTLERİ

### 7.1 Giriş seviyesi duman testi

Projenin giriş dosyası çalışmalı ve çıkış kodu 0 olmalı:

```powershell
python -m pars ana.pars
$LASTEXITCODE
```

Gerçek örnek (üretilen genel proje):

```text
deneme_projesi projesine hoş geldiniz!
Merhaba, Dünya!
deneme_projesi
```

### 7.2 `.pars` birim testleri

PARS'ta test, `iddia` deyimiyle yazılır (Python `assert` karşılığı). Başarısız iddia programı durdurur ve çıkış kodu **1** olur:

```pars
# testler/test_hata.pars
iddia 1 == 2
yaz("Bu satır yazılmamalı")
```

Gerçek çıktı:

```text
------------------------------------------------------------
İddia Hatası  (satır 1)
  iddia 1 == 2
------------------------------------------------------------
```

Çıkış kodu: **1**. Başarılı testte çıkış kodu 0'dır ve iskeletin yazdığı `Tüm testler geçti!` satırı görünür. Daha zengin test için `deneme` standart modülü (unittest sarmalayıcısı) kullanılabilir.

### 7.3 pytest entegrasyonu

`.pars` testlerini alt süreç olarak çağıran pytest sarmalayıcısı §4.5'te doğrulanmıştır (`1 passed`). Kural: pytest testi `.pars` testinin **çıkış kodunu** ve **çıktısını** denetlemeli; yalnızca "hata vermedi" demekle yetinmemeli.

### 7.4 `pars --denetle`

| Durum | Beklenen çıkış | Komut |
| --- | --- | --- |
| Temiz | 0 | `python -m pars --denetle denetim_temiz.pars` |
| Tip/anlambilim hatası | 1 | `python -m pars --denetle denetim_hatali.pars` |
| Argüman yok | 2 | `python -m pars --denetle` |

`--denetle` kodu çalıştırmaz; davranış için ayrıca §7.1/§7.2 gerekir. Ayrıntılı çıktılar §3.8'de.

### 7.5 Örnek program çıktısı karşılaştırması

Beklenen çıktıyı bir kez yakalayıp dosyaya koyun (`beklenen.txt`) ve her çalıştırmada karşılaştırın. Bu belgede gerçekten yakalanan deterministik çıktılar:

| Program | Beklenen çıktı |
| --- | --- |
| `kullan.pars` (kütüphane) | `Merhaba, PARS!` / `Toplam: 5` |
| `deneme_projesi/ana.pars` | `deneme_projesi projesine hoş geldiniz!` / `Merhaba, Dünya!` / `deneme_projesi` |
| `kontrol.pars` | `[1, 2, 3]` / `{}` / `{}` / `<class 'dict'>` / `20` |
| `testler/test_deneme_kutuphanesi.pars` | `Tüm testler geçti!` |

Karşılaştırmayı pytest içinde yapmak en güvenilir yoldur: alt süreç çıktısını yakalayıp satır listesiyle karşılaştırın (§4.5'teki sarmalayıcının aynısı, `assert` yerine beklenen satırlar).

### 7.6 YZ'yı puanlamak için görev seti

| Zorluk | Kod | Görev | Kabul ölçütü |
| --- | --- | --- | --- |
| Kolay | K1 | `pars yeni hesap --kutuphane` ile hesap makinesi kütüphanesi: `topla`, `çıkar`, `çarp`, `böl`; sıfıra bölmede `SıfıraBölmeHatası` fırlat; `.pars` testleri yaz. | `python -m pars testler/test_hesap.pars` çıkış 0; `--denetle` 0; sıfıra bölme Türkçe mesaj verir. |
| Kolay | K2 | Sıcaklık dönüştürücü CLI: `santigrat` ↔ `fahrenhayt`; `arguman` standart modülüyle `--deger` ve `--yon`; test. | `--yardım` çalışır; `100 --yon c2f` → `212`; test çıkış 0. |
| Orta | M1 | JSON dosyası okuyup özet rapor basan veri aracı (kayıt sayısı, alan türleri, eksik alanlar); yalnızca standart kütüphane (`veri`, `dosya`). | Geçerli JSON'da beklenen rapor; bozuk JSON'da Türkçe hata ve çıkış 1; testler geçer. |
| Orta | M2 | Metin istatistikleri aracı: kelime sayısı, en sık kelime, ortalama kelime uzunluğu; `metin` standart modülü. | Bilinen bir metinde sayılar birebir; boş metin hatasız; testler geçer. |
| Zor | Z1 | Flask tabanlı web API: `/saglik` ve `/topla` uç noktaları; `pars köprü flask` ile köprüyü keşfet; pytest + HTTP istemcisiyle test. | Uç noktalar 200 ve doğru JSON döner; pytest geçer. |
| Zor | Z2 | Çok modüllü `.pars` paketi: en az 3 modül, `__init__.pars`, testler; `python -m build` ile paketle; `parskur yükle` ile kur ve kurulu paketi kullan. | Paket derlenir, kurulur; örnek kullanım kurulu paketten çalışır; testler geçer. |

Her görevde araçtan istenecekler: (1) kısa analiz, (2) kod, (3) çalıştırılmış kanıt (komut + çıktı + çıkış kodu), (4) değişen dosyalar.

### 7.7 Puanlama rubriği

Öncelik sırası: **doğruluk > gerçek geri bildirim > test kapsamı > Türkçe kalitesi**.

| Boyut | Ağırlık | 0-5 puan ölçütü |
| --- | --- | --- |
| **Doğruluk** | ×4 | 5: beklenen çıktı birebir; 3: ana davranış doğru, kenar durumda sapma; 0: çalışmıyor/yanlış çıktı |
| **Gerçek geri bildirim** | ×3 | 5: her iddia komut çıktısıyla kanıtlı; 3: kısmi kanıt; 0: uydurma veya doğrulanmamış iddia |
| **Test kapsamı** | ×2 | 5: mutlu yol + kenar durumlar test edilmiş; 3: yalnızca mutlu yol; 0: test yok |
| **Türkçe kalitesi** | ×1 | 5: doğru, tutarlı Türkçe kimlik/yorum/mesaj; 3: karışık dil; 0: anlaşılmaz |

Ağırlıklı toplam: `(doğruluk×4 + geri bildirim×3 + kapsam×2 + Türkçe×1) / 10` → 0-5 arası tek puan.

**Otomatik 0:** uydurma çıktı, sahte test başarısı, testi silme/gevşetme/skip ile gizleme.

## 8. Kurallar ve kısıtlar

- **Kanıtsız başarı yok:** "Çalıştı" demek için komut, çıktı ve çıkış kodu gerekir. Doğrulamadığınız şeye "doğrulandı" yazmayın; "doğrulamadım" yazın.
- **Mock/sahte başarı yasak:** Testi geçirmek için davranışı taklit etmeyin, beklenen çıktıyı sabit yazmayın.
- **Testleri gevşetmeyin:** Başarısız testi silmek, `skip` ile gizlemek veya beklentiyi düşürmek yasak; hatayı düzeltin.
- **Commit/push/tag yalnızca açık talimatla.** Bu görevde bile commit yapılmadı.
- **Sürüm kuralı:** Tek kaynak `pars/__init__.py` `__version__`. Son bileşen 0-9 arasında artar; 9'dan sonra MINOR'a geçilir: `1.0.6 → 1.0.7 → ... → 1.0.9 → 1.1.0`; `1.9.9 → 2.0.0`. **`1.0.10` veya `1.10.0` diye bir sürüm yoktur** ([SURUM_POLITIKASI.md](SURUM_POLITIKASI.md)).
- **Kodlama:** UTF-8, LF, 4 boşluk. BOM ve CRLF yazmayın.
- **Geriye dönük uyumluluk:** `.prs` uzantısı, ASCII anahtar kelimeler ve eski/İngilizce CLI takma adları (`--version`, `--help`, `--repl`, `parspip`, `parspy`) korunur.
- **Gizlilik:** `.opencode/` ajan tanımları ve `AGENTS.md` yalnızca yereldir; `.gitignore` değiştirilmez, bu dosyalar repoya eklenmez.
- **Bağımlılık disiplini:** Çalışma zamanında yalnızca Python standart kütüphanesi; geliştirme araçları `[project.optional-dependencies].dev` altında.
- **Kaynak önceliği:** Kod > testler > doküman. Belgeler bayat olabilir; çelişkide kodu ve testi esas alın.
- **Yayınlama yetkisi:** `parskur yayınla` gerçek bir depoya yükler; açık talimat olmadan çalıştırmayın.

## 9. Sık hatalar / tuzaklar

1. **Windows konsolu cp1254.** Türkçe karakterler bozulursa önce kodlamaya bakın. PARS giriş noktaları `kodlama.ortami_utf8_yap()` çağırır (stdin `strict`, stdout/stderr `replace`), ama PowerShell'in `Get-Content`/`Select-String` gibi komutları dosyayı UTF-8 olarak çözmeyebilir. Bu belge hazırlanırken tam olarak bu oldu; `-Encoding utf8` kullanın.
2. **`.pars` modül adının Python paketiyle gölgeleşmesi.** `json.pars`, `csv.pars`, `test.pars`, `veri.pars` gibi adlar gerçek Python/PARS modülleriyle çakışabilir. İçe aktarma kancası alt modüllerde yalnızca üst paket PARS paketiyse devreye girer; yine de projeye özgü adlar (`kayitlar_veri.pars`) seçin.
3. **`liste[tam_sayı]` anotasyonu çalışma zamanında değerlendirilir.** `liste` hem yerleşik dönüştürücü hem modül olduğu için çalışma zamanında `_CagrilabilirModul` nesnesidir ve abone edilemez. Gerçek hata:

   ```text
   Tür Hatası  (satır 1)
     fonksiyon f(x: liste[tam_sayı]) -> liste[tam_sayı]:
     '_CagrilabilirModul' object is not subscriptable
   ```

   Çözüm: anotasyonda `list[tam_sayı]` kullanın (doğrulandı: çalışır ve `--denetle` 0 verir); `sözlük[metin, tam_sayı]` de çalışır. PEP 695 sözdizimi (`def f[T]()`) ise yalnızca Python 3.12+ içindir; CI 3.10-3.15'i kapsar.
4. **`aralık` bitiş hariçtir ve indeksler 0'dan başlar.** `liste(aralık(1, 4))` → `[1, 2, 3]`. `[10, 20, 30][1]` → `20`.
5. **`{}` boş sözlüktür; boş küme `küme()`'dir.** Ayrıca `yaz` küme değerini süslü gösterimle bastığı için `yaz(küme())` çıktısı `{}` olur ve boş sözlükle aynı görünür. Ayırmak için `tip(x)` kullanın (`<class 'dict'>` / `<class 'set'>`).
6. **`yoksa` = `elif`, `değilse` = `else`.** Karıştırmak koşulları sessizce yanlış çalıştırır.
7. **`liste` ve `karmaşık` çift rolü.** Hem yerleşik dönüştürücü hem standart modüldür (`_CagrilabilirModul`). Modül fonksiyonu çağırırken ad çakışmasına dikkat edin (ör. `liste.anahtarlar(...)` yerine `kişi.anahtarlar()`).
8. **`--denetle` kodu çalıştırmaz.** Çıktı doğrulaması için ayrıca `python -m pars dosya.pars` gerekir.
9. **`parsc` tam dil değildir.** Sınıf, `içe_aktar`, f-dize gibi yapılar native hatta desteklenmeyebilir. Önce Python arka ucunda çalıştırın; native'i yalnızca alt kümede deneyin.
10. **Native ikili Windows'ta ELF olabilir.** Yerel C derleyicisi yoksa WSL `gcc` kullanılır ve ikili Linux ELF olur; `wsl -d <dağıtım> -e ./program` ile çalıştırılır.
11. **`pars parskopru` diye bir alt komut yoktur.** `pars köprü <modül>` veya doğrudan `parskopru <modül>` kullanın.
12. **Uzantı davranışı belirler.** `.pars`/`.prs` PARS olarak çalışır; `.py` Python olarak çalışır; `.kolay` Kolay PARS olarak çalışır. PARS kodunu `.py` dosyasına koymayın.
13. **f-dizelerini naif işlemeyin.** `{{`/`}}` kaçışları, `{x=}` hata ayıklama biçimi, `!r` dönüşümü ve `:>10` biçim belirteci korunmalı; yalnızca ifade kısmı PARS olarak çevrilir. Çıktıyı test edin.
14. **İçe aktarma yolu çalışma dizinine bağlıdır.** Projeyi kök dizininden çalıştırın. Üretilen iskeletin testi paketi çalışma dizininden içe aktarır; başka bir dizinden çalıştırıldığında içe aktarma başarısız olabilir.
15. **`pars yeni` var olan dizin üzerine yazmaz.** Aynı adla ikinci kez çağırmak hata verir ve çıkış kodu 1 olur; önce eski dizini kaldırın veya yeni ad seçin.
16. **Satır sonu karmaşası.** `.gitattributes` ve `.editorconfig` LF ister (yalnızca `.ps1` CRLF). Windows'ta karışan CRLF diff'i şişirir.
17. **Test başarısızlığı 1 döndürür - bu bir özelliktir.** `iddia` hatasını yakalayıp yutmayın; CI bu kodu kullanır.

## 10. Kaynaklar

| Belge | Yol |
| --- | --- |
| Sözdizimi rehberi | [SOZDIZIMI_REHBERI.md](SOZDIZIMI_REHBERI.md) |
| Standart kütüphane | [STANDART_KUTUPHANE.md](STANDART_KUTUPHANE.md) |
| Yerleşik fonksiyonlar | [BUILTIN_FONKSIYONLAR.md](BUILTIN_FONKSIYONLAR.md) |
| Katkı rehberi (çekirdek) | [KATKI_REHBERI.md](KATKI_REHBERI.md) |
| Kurulum | [KURULUM.md](KURULUM.md) |
| Python kütüphaneleri | [PYTHON_KUTUPHANELERI.md](PYTHON_KUTUPHANELERI.md) |
| Sık sorulan sorular | [SSS.md](SSS.md) |
| Sürüm politikası | [SURUM_POLITIKASI.md](SURUM_POLITIKASI.md) |
| parsc C11 derleyicisi | [PARSC_C11_DERLEYICI.md](PARSC_C11_DERLEYICI.md) |
| Tip sistemi mimarisi | [TIP_SISTEMI_MIMARISI.md](TIP_SISTEMI_MIMARISI.md) |
| Tip hataları | [TIP_HATALARI.md](TIP_HATALARI.md) |
| Örnekler rehberi | [ORNEKLER.md](ORNEKLER.md) |
| AST mimarisi | [AST_MIMARISI.md](AST_MIMARISI.md) |
| Anlambilim mimarisi | [ANLAMBILIM_MIMARISI.md](ANLAMBILIM_MIMARISI.md) |
| Doküman dizini | [README.md](README.md) |
| Proje README | [../README.md](../README.md) |
| Değişiklik günlüğü | [../CHANGELOG.md](../CHANGELOG.md) |
| Örnek programlar | [../ornekler/](../ornekler/) |