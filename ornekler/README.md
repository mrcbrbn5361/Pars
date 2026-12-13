# PARS Örnekleri

`ornekler/` dizini PARS dilini öğrenmek için 33 `.pars` programı, `ornekler/cocuklar/`
altında ise çocuklar için 10 `.kolay` programı içerir. Dosyalar kolaydan zora doğru
numaralandırılmıştır; her örnek kendi içinde çalışan bağımsız bir programdır.

## Nasıl çalıştırılır?

`pars` komutunun kurulu olması gerekir (`pip install pars-turkce-dil`; depo içinden
geliştirirken `pip install -e .`). Komutları depo kök dizininden çalıştırın.

Windows (PowerShell):

```powershell
pars ornekler\21_koleksiyonlar.pars
```

Linux/macOS:

```bash
pars ornekler/21_koleksiyonlar.pars
```

Tüm örnekleri testlerle doğrulamak için (`testler/test_ornekler.py` her `.pars`
dosyasını çalıştırır; girdi bekleyenlere sahte girdi verir):

```bash
pytest testler/test_ornekler.py
# alternatif
python -m pytest testler/test_ornekler.py
```

Ağ erişimi ve Flask sunucusu isteyen örnekler varsayılan olarak atlanır; etkinleştirmek
için ortam değişkenini verin:

Windows (PowerShell):

```powershell
$env:PARS_ORNEK_AG = "1"; pars ornekler\19_api_istekleri.pars
$env:PARS_ORNEK_FLASK = "1"; pars ornekler\17_flask_web_uygulamasi.pars
```

Linux/macOS:

```bash
PARS_ORNEK_AG=1 pars ornekler/19_api_istekleri.pars
PARS_ORNEK_FLASK=1 pars ornekler/17_flask_web_uygulamasi.pars
```

`16_numpy_ve_pandas.pars` için ek paketler gerekir: `parskur yükle numpy pandas`.

Girdi bekleyen `.pars` örnekleri: `01_merhaba_dunya.pars` ve menü tabanlı
`20_tam_proje_ornegi.pars` (0 girerek çıkılır).

## Temeller

| Dosya | Açıklama |
|---|---|
| `01_merhaba_dunya.pars` | Konsola selam yazar; ad ve yaş isteyip yaşa göre yetişkin/genç/çocuk mesajı verir. |
| `02_degiskenler_ve_tipler.pars` | Tam sayı, ondalık, metin, mantıksal, `yok`, liste, sözlük, demet ve küme tiplerini `tip()` ile tanıtır; tip dönüşümleri ve çoklu atama gösterir. |
| `03_kosul_ifadeleri.pars` | `eğer`/`yoksa`/`değilse` zincirleri, iç içe koşullar, `ve`/`veya`/`değil`, üçlü koşul ve `iddia` gösterir. |
| `04_donguler.pars` | `için` ve `iken`, `numaralandır`, sözlük `.items()`, adımlı `aralık`, `kes`/`devam`, iç içe döngü ve liste kavrayışı. |
| `05_fonksiyonlar_ve_lambda.pars` | Tip ipuçlu fonksiyonlar, özyineleme (faktöriyel/fibonacci), `*args`/`**kwargs`, lambda, `filtre`/`harita` ve zamanlayıcı dekoratörü. |

## Nesne Yönelimli Programlama ve Hata Yönetimi

| Dosya | Açıklama |
|---|---|
| `06_siniflar_ve_oop.pars` | Sınıf ve nesne, `öz`, kurucu, sınıf değişkeni, `@sınıf_metot`/`@statik_metot`, özel metotlar (`__repr__`, `__eq__`) ve alt sınıflar. |
| `07_miras_ve_cok_bicimllik.pars` | `abc` ile soyut taban sınıf; daire, dikdörtgen ve üçgen alt sınıflarında çok biçimli alan/çevre hesabı. |
| `08_istisna_yonetimi.pars` | `dene`/`hariç`/`sonunda`, çoklu istisna, `yükselt`, kendi istisna sınıfı ve hata yakalama. |

## Dosya, Modüller ve Veri Yapıları

| Dosya | Açıklama |
|---|---|
| `09_dosya_isleme.pars` | Metin ve ikili dosya yazma/okuma/ekleme, satır satır okuma, `pathlib` ile dizin tarama; geçici dosyaları temizler. |
| `10_modüller_ve_paketler.pars` | `os`, `sys`, `datetime`, `math`, `random` ve `json` standart modüllerinin kullanımı. |
| `11_liste_sozluk_kume.pars` | Liste, sözlük, küme ve demet metotları; dilimleme, kavrayışlar, sıralama, küme işlemleri ve demet açma. |
| `12_uretecler_ve_iteratorler.pars` | `ver` ile üreteçler: Fibonacci, sonsuz sayaç, `sonraki`, zincirleme, filtreleme ve `ver from` ile düzleştirme. |

## İleri Dil Özellikleri

| Dosya | Açıklama |
|---|---|
| `13_dekoratorler.pars` | Basit, parametreli, önbellek ve zincirlenmiş dekoratörler; sınıf dekoratörü. |
| `14_context_manager.pars` | `ile` bloğu, `__enter__`/`__exit__`, `contextlib` ile `@contextmanager`, çoklu bağlam ve hata bastırma. |
| `15_async_await.pars` | `asyncio` ile eşzamansız fonksiyonlar: seri/paralel çalıştırma, async iterasyon, async bağlam yöneticisi, görev iptali ve zaman aşımı. |

## Kütüphaneler ve Gerçek Uygulamalar

| Dosya | Açıklama |
|---|---|
| `16_numpy_ve_pandas.pars` | NumPy dizileri, matris ve istatistik; Pandas `DataFrame` ile gruplama, filtreleme ve CSV. Modüller yoksa `parskur yükle numpy pandas` önerir. |
| `17_flask_web_uygulamasi.pars` | Flask ile ana sayfa ve JSON API uç noktaları; sunucu yalnızca `PARS_ORNEK_FLASK=1` iken başlar. |
| `18_sqlite_veritabani.pars` | Bellek içi SQLite'ta tablo oluşturma, ekleme, sorgulama, istatistik, güncelleme ve silme. |
| `19_api_istekleri.pars` | `urllib` ile GET/POST, JSON ayrıştırma, URL kodlama ve özel başlıklar; yalnızca `PARS_ORNEK_AG=1` iken çalışır. |
| `20_tam_proje_ornegi.pars` | SQLite destekli kütüphane yönetim sistemi: kitap, üye ve ödünç sınıflarıyla uçtan uca uygulama. |

## Standart Kütüphane Turu

| Dosya | Açıklama |
|---|---|
| `21_koleksiyonlar.pars` | `koleksiyonlar` modülü: `Sayac`, `CiftUclu`, `AdliDemet`, `ZincirSozluk`, `VarsayilanSozluk`. |
| `22_yinelenebilirler.pars` | `yinelenebilirler` modülü: kombinasyon/permütasyon, zincirleme, birikimli işlemler, gruplama, tekrar ve filtre. |
| `23_fonksiyonel.pars` | `fonksiyonel` modülü: `kismi`, `azalt`, `onbellek`, `boru` ve `karsilastirici`. |
| `24_isletim_surec.pars` | `isletim`, `surec` ve `yol` modülleri: sistem bilgisi, geçici dosya, ortam değişkeni, alt süreç ve dizin listeleme. |
| `25_iplik_havuz.pars` | `iplik` modülü: `Iplik`, `Kilit`, `Kuyruk`, `Havuz`, `Olay` ve `paralel_calistir`. |
| `26_gunluk_sifreleme.pars` | `gunluk` ve `sifreleme`: seviyeli günlük, MD5/SHA aileleri, HMAC, Base64, rastgele metin/sayı ve UUID. |
| `27_sikistirma_arsiv.pars` | `sikistirma`: gzip/zlib sıkıştırma; ZIP ve TAR arşivi oluşturma, listeleme ve açma; geçici dizini temizler. |
| `28_sayi_istatistik.pars` | `sayi` ile kesin Decimal/Fraction hesabı; `istatistik` ile ortalama, medyan, mod, sapma, çeyrekler, korelasyon ve doğrusal regresyon. |
| `29_takvim_zaman.pars` | `takvim` ve `zaman`: Türkçe tarih, artık yıl, ay takvimi, tarih aritmetiği ve iş günü hesabı. |
| `30_arguman_test.pars` | `arguman` ile komut satırı ayrıştırma, `veri_siniflari` ile veri sınıfları ve `deneme` ile birim testleri. |

## Ek Demolar

| Dosya | Açıklama |
|---|---|
| `demo_ozet.pars` | PARS'ın dört seviyesini (doğal Türkçe, Kolay PARS, Standart PARS, Python) karşılaştıran kısa tanıtım çıktısı. |
| `ezan.pars` | Namaz vakitlerini aladhan.com API'sinden çeken (çevrimdışıyken İstanbul yedek tablosunu kullanan) ezan saati/sayaç uygulaması; şehir argümanı ve `--bekle` modu destekler. |
| `native_c11_ornek.pars` | parsc (saf C11 çekirdeği) ile derlenen örnek: değişkenler, metin, liste, döngü, fonksiyon ve mantıksal işleçler. `pars derle ornekler/native_c11_ornek.pars --native -o program` ile ya da doğrudan parsc ile derlenir. |

## Çocuklar için `.kolay` dosyaları

`.kolay` dosyaları basitleştirilmiş PARS yazımıdır. `pars` komutu bu dosyaları önce
PARS koduna çevirir (`pars.cekirdek.kolay.kolay_cevir`) sonra çalıştırır; dönüştürücü
`testler/test_kolay_ve_repl.py` ile test edilir.

Windows (PowerShell):

```powershell
pars ornekler\cocuklar\01_merhaba.kolay
```

Linux/macOS:

```bash
pars ornekler/cocuklar/01_merhaba.kolay
```

| Dosya | Açıklama |
|---|---|
| `01_merhaba.kolay` | Ekrana üç selam satırı yazar; en basit `.kolay` program. |
| `02_sayilar.kolay` | `5 kez tekrarla` ile 1'den 5'e sayar. |
| `03_isim.kolay` | Kullanıcıdan isim ister (`oku`) ve selamlar. |
| `04_yas.kolay` | Yaş sorar; 18'den büyük, küçük veya eşit olmasına göre mesaj verir. |
| `05_carpim.kolay` | İç içe `5 kez tekrarla` ile 5x5 çarpım tablosu yazar. |
| `06_renkler.kolay` | `listele` ile renk listesi oluşturur; her rengi ve toplam sayıyı yazar. |
| `07_fonksiyon.kolay` | `... yap` sözdizimiyle iki ve üç katlama fonksiyonları tanımlar; çağırır ve tablo yazar. |
| `08_tahmin.kolay` | 1-10 arası sayı tahmin oyunu: `oku` ile tahmini alır, doğru/yanlış mesajı verir. |
| `09_hayvanlar.kolay` | Hayvan listesi ve sözlüğü üzerinden her hayvanın sesini yazar. |
| `10_matematik.kolay` | 10 sayının karesini ve karelerin toplamını hesaplayan matematik oyunu. |

Girdi bekleyen çocuk örnekleri: `03_isim.kolay`, `04_yas.kolay` ve `08_tahmin.kolay`.
