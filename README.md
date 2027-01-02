<div align="center">

# PARS

**Türkçe Programlama Dili**

*"Pars gibi hızlı. Türkçe gibi güzel."*

[![PyPI](https://img.shields.io/pypi/v/pars-turkce-dil.svg)](https://pypi.org/project/pars-turkce-dil/)
[![Python](https://img.shields.io/pypi/pyversions/pars-turkce-dil.svg)](https://pypi.org/project/pars-turkce-dil/)
[![Lisans](https://img.shields.io/badge/lisans-MIT-blue.svg)](LICENSE)

</div>

## PARS nedir?

PARS, Python altyapısını kullanan, tamamen Türkçe sözdizimli bir
programlama dilidir. Python'un tüm gücünü Türkçe ile yazabilirsiniz.

## Proje kökeni

Bu proje, [Omerfaruk-aydn/Pars](https://github.com/Omerfaruk-aydn/Pars)
deposundaki orijinal çalışmadan devralınmış ve geliştirilmeye devam
edilmektedir. Orijinal proje sahibi: **Omerfaruk Aydın** (Omerfaruk-aydn).

Sürüm **1.0.1** ile birlikte çekirdek hatalar giderildi, standart
kütüphane 10 modülden 28 modüle çıkarıldı (1.0.4 itibarıyla 34 modül) ve `pip`/`python` yerine
kendi komutları (`parskur`, `parskopru` vb.) eklendi. PARS kaynak
uzantısı artık **`.pars`** (eski `.prs` uyumlu). Python kütüphanelerini
Türkçe sözdizimine uyarlayan bir **köprü** sistemi de eklendi.

**1.0.5 güncellemeleri (1.0.4’ten sonra):**
- **Kendi kendini güncelleme:** `pars güncelle` PARS'ı PyPI (`pars-turkce-dil`) üzerinden günceller; yalnızca HTTPS kullanılır, editable kurulumda otomatik yükseltme atlanır. `pars güncelle --kontrol-et` yalnızca yeni sürüm var mı denetler.
- **Sürüm bildirimi:** `PARS_GUNCELLEME_KONTROLU=1` iken `pars --sürüm` yeni sürüm varsa bildirir.
- **UTF-8 konsol garantisi:** stdin/stdout/stderr tüm giriş noktalarında UTF-8'dir; `aç()` metin modunda varsayılan olarak UTF-8 kullanır. `parsc` metin uzunluğunu kod noktası sayar ve geçersiz UTF-8'i reddeder.
- **Test:** 1788 test geçiyor.

**1.0.4 güncellemeleri (1.0.3’ten sonra):**
- **parsc C11 çekirdeği:** Saf C11 ile yazılmış bağımsız derleyici çekirdeği (`parsc/`): fonksiyonlar, metin/liste, döngüler ve mantıksal işleçler.
- **Native derleme:** `pars derle dosya.pars --native -o program` parsc ile C11 üretip yerel ikili oluşturur (Windows'ta WSL `gcc`).
- **Tip denetimi:** `pars --denetle dosya.pars` AST, anlambilim ve tip denetimini çalıştırır (kodu çalıştırmaz); ParamSpec, TypeVarTuple ve generic overload desteklenir.
- **Test/kapsam:** 718+ test ve %83+ kapsam.

**1.0.3 güncellemeleri (1.0.1’den sonra):**
- **Türkçe komut yüzeyi (birincil):** CLI yardım metni ve dokümanlar Türkçe komutlara göre güncellendi (`--giris`, `--surum`, `--yardim` vb.).
- **Yeni/iyileştirilen komutlar:** `pars goster <dosya.pars>` eklendi (`-p` ile uyumlu). `parskur` birincil paket yöneticisi olarak öne çıkarıldı.
- **Geri uyumluluk:** Eski/İngilizce takma adlar çalışmaya devam eder (`parspip`, `parspy`, `--version`, `--help`, `--repl`, `-p` vb.).
- **Kalite/CI:** Gerçek flake8 hataları giderildi; `.flake8` eklendi; CI lint ayarı uyumlu hale getirildi.
- **Paketleme:** Sürüm ve metadata tutarlılığı düzeltildi (1.0.3), depo hijyeni iyileştirildi.
- **Test:** 460 test geçiyor (%81 kapsam).

## Kurulum

```bash
pip install pars-turkce-dil
```

## İlk Program

```pars
# merhaba.pars
yaz("Merhaba, Dünya!")

isim = girdial("Adın ne? ")
yaz(f"Hoş geldin, {isim}!")
```

```bash
pars merhaba.pars
```

## Komutlar

PARS araçları Türkçe komut adlarıyla kullanılır:

| PARS komutu | Açıklama |
|---|---|
| `pars dosya.pars` | PARS dosyasını çalıştırır |
| `pars --giris` | Etkileşimli PARS konsolu |
| `parskur yükle <paket>` | Paket yükler |
| `parskur kaldır <paket>` | Paket kaldırır |
| `parskur listele` | Yüklü paketleri listeler |
| `parskur dışa` | Bağımlılıkları dışa aktarır |
| `pars köprü <modül>` | Python kütüphanesini PARS'a uyarlar |
| `parskopru <modül>` | Köprü komutu (ayrı giriş) |
| `pars derle <dosya.pars>` | Python dosyasına derler |
| `pars --surum` | Sürüm bilgisini gösterir |
| `pars güncelle [--kontrol-et]` | PARS'ı günceller; `--kontrol-et` yalnızca denetler |

> Geri uyumluluk: `parspip` (`parskur` takma adı), `parspy` (Python çalıştırma),
> `--version/--help/--repl` gibi İngilizce bayraklar çalışmaya devam eder.

Ek PARS komutları:

```bash
pars -cevir dosya.pars     # Python karşılığını göster
pars -kontrol dosya.pars   # Sözdizimi kontrolü
pars goster dosya.pars     # Çalıştır + üretilen Python'u göster
pars derle dosya.pars      # .py dosyasına derle
pars derle dosya.pars --native -o program  # C11 ikili üret (parsc)
pars güncelle             # PARS'ı PyPI'den güncelle
pars güncelle --kontrol-et # Yalnızca yeni sürüm var mı denetle
pars yeni projem          # Yeni proje iskeleti
pars çalıştır <komut>     # Sistem komutu (kabuk yok)
pars köprü requests       # Python kütüphanesini PARS'a uyarla
pars köprü dışa requests -o istek_kopru.pars
```

## Köprü: Python kütüphanelerini Türkçe kullanma

```pars
içe_aktar köprü

istek = köprü.bagla("requests")
yanit = istek.al("https://api.ornek.com")
yaz(yanit.durum_kodu)          # status_code
yaz(yanit.icerik)              # content
```

## Sözdizimi Karşılaştırması

| PARS | Python |
|---|---|
| `eğer x > 0:` | `if x > 0:` |
| `değilse:` | `else:` |
| `yoksa x == 0:` | `elif x == 0:` |
| `için i içinde aralık(10):` | `for i in range(10):` |
| `iken x < 5:` | `while x < 5:` |
| `fonksiyon topla(a, b):` | `def topla(a, b):` |
| `döndür sonuç` | `return sonuç` |
| `sınıf Araba:` | `class Araba:` |
| `süper().__init__()` | `super().__init__()` |
| `içe_aktar numpy olarak np` | `import numpy as np` |
| `dene: / hariç Hata:` | `try: / except Exception:` |
| `doğru / yanlış / yok` | `True / False / None` |
| `ve / veya / değil` | `and / or / not` |
| `"çift" eğer x % 2 == 0 değilse "tek"` | `"çift" if x % 2 == 0 else "tek"` |

> **Not:** `sınıf`, `fonksiyon`, `sil`, `döndür` gibi kelimeler ayrılmış
> sözcüklerdir; değişken/parametre adı olarak kullanılamaz.
> Noktadan sonra gelen adlar (`dosya.sil`) çevrilmez.

## Python Kütüphaneleri

PARS, tüm Python kütüphanelerini destekler:

```pars
içe_aktar numpy olarak np
içe_aktar pandas olarak pd
den_aktar flask içe_aktar Flask

a = np.array([1, 2, 3])
yaz(np.mean(a))
```

Kurulum: `parskur yükle numpy pandas flask`

## Standart Kütüphane (34 modül)

| Modül | Açıklama |
|---|---|
| `matematik` | Matematik, trigonometri, logaritma, asallık |
| `istatistik` | Ortalama, medyan, varyans, korelasyon, regresyon |
| `metin` | Metin işlemleri, regex, slug, HTML, benzerlik |
| `liste` | Liste/sözlük/küme yardımcıları, pencereler |
| `ikili_arama` | bisect: sıralı listede arama ve ekleme |
| `koleksiyonlar` | Counter, deque, namedtuple, ChainMap |
| `oncelikli_kuyruk` | heapq: yığın/öncelikli kuyruk |
| `yinelenebilirler` | itertools: kombinasyon, permütasyon, zincir |
| `fonksiyonel` | partial, reduce, lru_cache, pipe |
| `islemci` | operator: topla, çıkar, çarp, böl, karşılaştırma |
| `dosya` | Dosya G/Ç, JSON, CSV |
| `yol` | pathlib: yol nesneleri ve dosya işlemleri |
| `zaman` | Tarih/saat, biçimlendirme, süre ölçümü |
| `takvim` | Takvim, artık yıl, ay takvimi, gün adları |
| `sistem` | OS/sys/platform bilgileri |
| `isletim` / `işletim` | os: dizin, ortam, dosya gezinme |
| `surec` / `süreç` | subprocess: güvenli komut çalıştırma |
| `iplik` | threading, kuyruk, thread/process havuzu |
| `gunluk` / `günlük` | logging: seviyeli günlük sistemi |
| `rastgele` | random/secrets: rastgele üretim |
| `sifreleme` / `şifreleme` | hashlib, hmac, base64, UUID |
| `sikistirma` / `sıkıştırma` | gzip, zlib, zip, tar arşivleri |
| `sayi` / `sayı` | Decimal, Fraction, kesin hesaplama |
| `karmasik` | cmath: karmaşık kök, faz açısı, kutupsal |
| `kesir` | fractions: kesir oluşturma ve işlemler |
| `ondalik` | decimal: ondalık hassasiyet ayarı |
| `kopya` | Sığ/derin kopya |
| `veri` | JSON/CSV/pickle/base64 |
| `veri_siniflari` / `veri_sınıfları` | dataclasses |
| `ag` / `ağ` | HTTP GET/POST/PUT/DELETE |
| `veritabani` / `veritabanı` | SQLite |
| `arguman` / `argüman` | argparse |
| `deneme` | unittest |
| `kopru` / `köprü` | Python kütüphanelerini PARS'a uyarlar |

```pars
içe_aktar matematik
içe_aktar koleksiyonlar

yaz(matematik.asal_mi(97))              # doğru
yaz(koleksiyonlar.en_sik("pars gibi pars"))  # pars
```

## Örnekler (33 program)

```bash
pars ornekler/01_merhaba_dunya.pars
pars ornekler/15_async_await.pars
pars ornekler/21_koleksiyonlar.pars
pars ornekler/25_iplik_havuz.pars
pars ornekler/30_arguman_test.pars
```

Ek olarak `ornekler/cocuklar/` altında 10 adet `.kolay` örneği vardır.

## Benchmark

1.0.8 ölçümünde PARS dahil 11 Türkçe dil ve CPython, 0–9.999 arasındaki
sayıların karelerini topladı. Grafik, süreç başlangıcı dahil medyan süreyi gösterir.

![PARS 1.0.8 ortak Türkçe dil benchmark grafiği](https://raw.githubusercontent.com/mrcbrbn5361/Pars/main/benchmark/sonuclar/1.0.8/benchmark.png)

[Ölçüm yöntemi ve sonuçlar](https://mrcbrbn5361.github.io/Pars/benchmark/)

## Geliştirme

Sürüm doğrulama adımları, test kapsamı, sonraki sürüm öncelikleri ve ortak
Türkçe dil benchmark'ı [Test ve Sürüm Planı](dokuman/TEST_VE_SURUM_PLANI.md) içinde tutulur.

```bash
git clone https://github.com/mrcbrbn5361/Pars.git
cd pars
pip install -e ".[dev]"
pytest testler/
flake8 pars/ --max-line-length=100 --ignore=E501,W503
```

## Katkı

Katkı rehberi için [KATKI_REHBERI.md](dokuman/KATKI_REHBERI.md) dosyasına bakın.

## Altyapı Desteği / Sponsorluk

PARS’ı bireysel olarak geliştiriyorum. Bir sonraki hedef; kullanıcıların kendi
PARS kütüphanelerini yayımlayıp kurabileceği **PARS Paket İndeksi** (PyPI-benzeri)
altyapısını kurmak.

Bu altyapı için sponsorluk (VPS/sunucu, gerekirse alan adı) desteği arıyorum.
Destek veren kurum/kuruluşlar burada teşekkürle listelenecektir.

- Çalışan MVP (demo): [`paket-indeksi/`](paket-indeksi/) — PyPI-uyumlu yerel indeks (pypiserver), örnek paket derleme/yükleme/kurma akışı test edildi
- İletişim: GitHub Issues veya repo sahibi üzerinden
- Proje: https://github.com/mrcbrbn5361/Pars
- PyPI: https://pypi.org/project/pars-turkce-dil/

## Lisans

MIT — Özgürce kullanın, değiştirin, dağıtın.

---

<div align="center">

**"Pars gibi hızlı. Türkçe gibi güzel."**

</div>
