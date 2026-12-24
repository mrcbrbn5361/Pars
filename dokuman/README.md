# PARS — Türkçe Programlama Dili

*"Pars gibi hızlı. Türkçe gibi güzel."*

PARS, Python altyapısını kullanan, tamamen Türkçe sözdizimli bir programlama dilidir.

> Proje kökeni: Bu çalışma [Omerfaruk-aydn/Pars](https://github.com/Omerfaruk-aydn/Pars)
> deposundaki orijinal projeden devralınmış ve geliştirilmeye devam etmektedir.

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

## Sözdizimi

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
| `içe_aktar numpy olarak np` | `import numpy as np` |
| `dene: / hariç Hata:` | `try: / except Exception:` |
| `doğru / yanlış / yok` | `True / False / None` |
| `ve / veya / değil` | `and / or / not` |

## CLI Komutları

```bash
pars dosya.pars          # Çalıştır
pars --giris             # Etkileşimli mod
pars -cevir dosya.pars   # Python karşılığını göster
pars goster dosya.pars   # Çalıştır + Python kodunu göster
pars -kontrol dosya.pars # Sözdizimi kontrolü
pars --surum             # Sürüm bilgisi
parskur yükle <paket>    # Paket yükle
pars yeni <proje_adı>    # Yeni proje oluştur
pars derle dosya.pars --native -o program  # C11 ikili üret
```

Native derleme ayrıntıları: [`PARSC_C11_DERLEYICI.md`](PARSC_C11_DERLEYICI.md)

## Python Kütüphaneleri

PARS, tüm Python kütüphanelerini destekler:

```pars
içe_aktar numpy olarak np
içe_aktar pandas olarak pd
den_aktar flask içe_aktar Flask

a = np.array([1, 2, 3])
yaz(np.mean(a))
```

## Standart Kütüphane

| Modül | Açıklama |
|---|---|
| `matematik` | math kütüphanesi Türkçe sarmalayıcısı |
| `metin` | str işlemleri Türkçe sarmalayıcısı |
| `liste` | list/dict/set yardımcıları |
| `dosya` | pathlib + os Türkçe sarmalayıcısı |
| `zaman` | datetime Türkçe sarmalayıcısı |
| `sistem` | os/sys/platform Türkçe sarmalayıcısı |
| `rastgele` | random/secrets Türkçe sarmalayıcısı |
| `veri` | json/csv/pickle Türkçe sarmalayıcısı |
| `ag` | urllib Türkçe sarmalayıcısı |
| `veritabani` | sqlite3 Türkçe sarmalayıcısı |

## Örnekler

```bash
pars ornekler/01_merhaba_dunya.pars
pars ornekler/06_siniflar_ve_oop.pars
pars ornekler/15_async_await.pars
pars ornekler/20_tam_proje_ornegi.pars
```

## 1.0.6 Belge Seti

- [PARS_MEVCUT_DURUM.md](PARS_MEVCUT_DURUM.md) — güncel durum, kapsam ve riskler
- [PARS_1.0.6_UYARLAMA_PLANI.md](PARS_1.0.6_UYARLAMA_PLANI.md) — Python 3.0–3.15 kademeli uyarlama planı
- [PARS_YOL_HARITASI.md](PARS_YOL_HARITASI.md) — 23 aşama / 54 görev
- [PARS_OTOPILOT.md](PARS_OTOPILOT.md) — otopilot, durum dosyaları ve komutlar
- [PYTHON_UYUMLULUK.md](PYTHON_UYUMLULUK.md) — CPython kataloğu, 73 doğrulaması ve yöntem sınırları
- [TURKCE_DIL_STANDARDI.md](TURKCE_DIL_STANDARDI.md) — 29 harf, kimlik ve NFC/NFD politikası
- [TURKCE_API.md](TURKCE_API.md) — Türkçe harf/kimlik API referansı
- [PARS_STANDART_KUTUPHANE.md](PARS_STANDART_KUTUPHANE.md) — 35 standart modül kataloğu
- [PARS_SURUM_POLITIKASI.md](PARS_SURUM_POLITIKASI.md) — 9-devri ve yayın prosedürü
- [PYTHON_SOZDIZIMI_KAPSAMI.md](PYTHON_SOZDIZIMI_KAPSAMI.md) — Python sözdizimi kapsam envanteri
- [DEGISIKLIK_GUNLUGU.md](DEGISIKLIK_GUNLUGU.md) — 1.0.6 geliştirme özeti (tek kaynak: [../CHANGELOG.md](../CHANGELOG.md))

## Geliştirme

```bash
git clone https://github.com/pars-lang/pars.git
cd pars
pip install -e ".[dev]"
pytest testler/
```

## Lisans

MIT — Özgürce kullanın, değiştirin, dağıtın.
