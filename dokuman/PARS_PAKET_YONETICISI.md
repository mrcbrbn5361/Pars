# PARS Paket Yöneticisi (`parskur`)

> Kaynak: [`pars/cli/paket.py`](../pars/cli/paket.py),
> [`pars/cli/__init__.py`](../pars/cli/__init__.py),
> [`paket-indeksi/`](../paket-indeksi/).
> `parskur`, `pip` yerine kullanılan Türkçe paket yönetim arayüzüdür; arka
> planda `python -m pip` çalıştırır ve kullanıcıya PARS markalı Türkçe çıktı
> verir. Katalog sayıları envanterden alınmıştır: **15 kategori / 75 paket**.

## 1. Alt komutlar

Kaynak [`pars/cli/paket.py`](../pars/cli/paket.py) içindeki `_arguman_ayristirici`
ve `main` üzerinden doğrulanan **10 alt komut**:

| Komut | Takma adlar | Açıklama |
| --- | --- | --- |
| `yükle` | `yukle`, `kur` | Paket(ler)i yükler; `-r/--gereksinim`, `--sessiz`, `--indeks`, `--ek-indeks` |
| `kaldır` | `kaldir`, `sil` | Paket(ler)i kaldırır (`pip uninstall -y`) |
| `güncelle` | `guncelle`, `yenile` | Paketleri yükseltir; argüman yoksa `--all` |
| `yayınla` | `yayinla`, `gonder` | `twine` ile PARS paket deposuna yükler (`--indeks` gerekir) |
| `indeks` | `depo`, `indeks-bilgi` | Etkin indeks ayarlarını gösterir ve erişimi sınar |
| `listele` | `liste` | Yüklü paketleri listeler; `--eski` güncel olmayanları gösterir |
| `göster` | `goster`, `bilgi` | Bir paketin ayrıntılarını gösterir |
| `dışa` | `disa`, `dondur` | `pip freeze` çıktısını ekrana/dosyaya yazar |
| `içe` | `ice` | Gereksinim dosyasından paket yükler |
| `ara` | `search` | Ayarsa indekste, değilse yüklü paketlerde arar |

Genel seçenekler: `--surum` / `--sürüm` / `--version`, `--yardım` / `--yardim`.

```text
parskur yükle requests numpy
parskur yükle -r gereksinimler.txt
parskur kaldır requests
parskur güncelle
parskur listele --eski
parskur göster requests
parskur dışa gereksinimler.txt
parskur içe gereksinimler.txt
parskur ara numpy
parskur indeks
parskur yayınla dist/*.whl --indeks https://ornek/simple/
```

## 2. İndeks ortam değişkenleri

| Değişken | Etkisi |
| --- | --- |
| `PARS_INDEKS_URL` | Birincil paket indeksi (`--index-url`); `http` ise `--trusted-host` eklenir; `yayınla` için depo adresi |
| `PARS_INDEKS_EK_URL` | Ek indeks (`--extra-index-url`) |
| `PARS_DEPO_KULLANICI`, `PARS_DEPO_SIFRE` | `yayınla` için isteğe bağlı `twine` kimlik bilgileri |

Yerel indeks mekanizması için [`paket-indeksi/`](../paket-indeksi/) ve
[`PYTHON_KUTUPHANELERI.md`](PYTHON_KUTUPHANELERI.md) bakın.

## 3. PARS içinden paket kullanımı

```pars
içe_aktar requests
yanit = requests.get("https://api.ornek.com")
yaz(yanit.status_code)

# Harici Python kütüphanelerini Türkçe sözdizimine uyarlama
içe_aktar köprü
istek = köprü.bagla("requests")
yaz(istek.al("https://api.ornek.com").durum_kodu)
```

- `paket_yükle("numpy")` → `parskur yükle numpy`,
  `paket_listele()` → `parskur listele`
  ([`BUILTIN_FONKSIYONLAR.md`](BUILTIN_FONKSIYONLAR.md)).
- `modül_al(ad)` / `içe_aktar <modül>` ile üçüncü taraf paketler yüklenir;
  Türkçe üye adları için dinamik köprü devreye girer
  ([`PARS_STANDART_KUTUPHANE.md`](PARS_STANDART_KUTUPHANE.md)).
- `parspip` / `parspy` uyumluluk takma adları çalışır
  ([`KURULUM.md`](KURULUM.md)).
- Güncel sürüm **1.0.6**'dır (kararlı sürüm hazırlığı 25 Aralık 2026'da
  tamamlandı; `21.1` sürüm geçişi `passed`; `21.2`/`22.1`/`22.2` yayın adımı
  bekliyor); sonraki hedef **1.0.7**'dir. Yayın koşulları için
  [`PARS_SURUM_POLITIKASI.md`](PARS_SURUM_POLITIKASI.md) ve
  [`PARS_OTOPILOT.md`](PARS_OTOPILOT.md) bakın.
