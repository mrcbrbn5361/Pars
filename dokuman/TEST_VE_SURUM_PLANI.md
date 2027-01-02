# PARS test ve sürüm planı

Bu kayıt 1.0.8 ile başlar. Her yeni sürümde sürüm numarasıyla bir bölüm
eklenir. Bölüm, uygulanan değişiklikleri, gerçekten çalıştırılan doğrulamaları,
atlanan kontrolleri ve sonraki sürümün önceliklerini içerir. Eski kayıtlar ve
benchmark dosyaları sürüm geçmişi olarak saklanır.

## 1.0.8

### Doğrulama

- PARS test matrisi Ubuntu ve Windows üzerinde Python 3.10–3.15 ile geçti.
  Linux'ta Python 3.12 koşusunda 2.145 test geçti, 9 test atlandı.
  Linux Python 3.11 kapsamı %91,73 ile %84 kalite eşiğini geçti.
  [GitHub Actions testleri](https://github.com/mrcbrbn5361/Pars/actions/runs/53301462849)
- C11 derlemesi ve örnek yürütme, çekirdek sürüm kayıtları, flake8, mypy ve
  olumlu/olumsuz `pars --denetle` örnekleri doğrulandı. macOS testi PR
  aşamasına bağlı olduğundan bu `main` koşusunda atlandı.
  [Otopilot kalite kontrolü](https://github.com/mrcbrbn5361/Pars/actions/runs/53301462796)
- Astro derlemesi, 137 sayfanın iç bağlantıları, masaüstü/mobil gezinme ve
  Starlight araması doğrulandı. GitHub Release, wheel, kaynak dağıtımı ve
  PyPI yayını tamamlandı.
  [Pages dağıtımı](https://github.com/mrcbrbn5361/Pars/actions/runs/53301462758)
  [Yayın akışı](https://github.com/mrcbrbn5361/Pars/actions/runs/53301773864)
- Ortak dil benchmark'ı 1.0.8 çekirdeği üzerinde yayımdan sonra ölçüldü.
  PARS dahil 11 Türkçe dil ve CPython referansı doğru sonucu verdi.
  PARS'ın yerel medyan süreç süresi 641,9 ms oldu.
  [Ölçüm verisi](../benchmark/sonuclar/1.0.8/sonuclar.json)

![İlk ortak Türkçe dil benchmark grafiği](../benchmark/sonuclar/1.0.8/benchmark.png)

### Sonraki sürüm

**1.0.9.** İstisna hiyerarşisinden ve eksik Türkçe komut adlarından başlanır.
Bir dil değişikliği önce ayrıştırıcıda, sonra dosya, REPL ve içe aktarma
yollarında aynı örnekle doğrulanır. Eski biçimin çalışması gerileme
testiyle sınanır. Ortak benchmark süresini açıklamak için süreç başlangıcı,
çeviri ve kod yürütme süreleri ayrı ayrı profillenir.
[Mevcut görev listesi](../.autopilot/ROADMAP.json)

**1.1.0.** 9-devriyle gelen bu sürümde standart kütüphane ve Türkçe API
kapsamını dağılımdaki görevlerle ilerletin. POSIX ve Windows dosya/dizin
davranışları, UTF-8, çevrimdışı bağımlılıklar ve yerel ağ testleri öncelikli.

**1.1.1 ve sonrası.** C11 hedefi için Python yürütme yolu ile aynı sonuçları
üreten bir ortak test alt kümesi çıkarın. Hata davranışı ve tamsayı sınırları
doğrulandıktan sonra sınıflar, istisnalar ve eşzamansız yürütmenin yerel hedefe
taşınma maliyetini değerlendirin. Performans serisine metin ve koleksiyon iş
yükleri ekleyin ve yeni iş yüklerini ayrı ölçün.

## Test envanteri

| Alan | Mevcut doğrulama | Sonraki kapsam |
| --- | --- | --- |
| Dil ve çeviri | Belirteçler, AST, Türkçe sözdizimi, hata ve Python ile karşılaştırmalı testler | İngilizce kalan adlar, yeni Türkçe karşılıklar, sürüm koşullu dil yapıları, hata satırları |
| Anlambilim ve tipler | Sembol/kapsam, akış, generic, overload, protokol, ParamSpec ve TypeVarTuple | Negatif tip senaryoları ve sürümler arası tanı tutarlılığı |
| Çalıştırma ve köprü | Dosya, REPL, Python modu, içe aktarma, Türkçe metotlar ve örnekler | Aynı programı tüm giriş yollarında çalıştıran ortak regresyon vakaları |
| Standart kütüphane | Metin, liste, dosya, zaman, matematik, ağ, veritabanı ve dinamik sarmalayıcılar | Platforma özgü hatalar, yerel servislerle entegrasyon ve eksik modül sınırları |
| CLI ve paket yönetimi | Komut ayrıştırma, sürüm/güncelleme, paket listesi, içe/dışa aktarma ve indeks doğrulaması | Temiz kurulumdan komut satırına uçtan uca wheel ve yerel paket indeksi testi |
| C11 | Derleme, örnek program, CLI zinciri ve çekirdek testleri | CPython/C11 diferansiyel vakaları, taşma ve hata tanıları |
| VS Code uzantısı | Sürüm eşleşmesi, dil tanımları ve mevcut VSIX doğrulamaları | Gerçek VSIX üretimi, temiz uzantı kurulumunda renklendirme ve çalışma görevi |
| Astro ve paket kataloğu | Kilitli bağımlılıklar, statik derleme, bağlantı/başlık taraması ve Pages yayını | Playwright ile mobil menü, arama ve paket filtrelerinin otomatik duman testi |
| Otopilot ve dağıtım | 9-devri, durum dosyaları, katalog, lint, mypy, wheel/sdist ve yayımlama | Sürüm başına test kaydı ve benchmark geçmişi, CI ile doğrulanan yayın dosyaları |

## Ortak benchmark

Ölçüme alınan projelerin uygulaması veya yorumlayıcısı Python temellidir.
Her hedef kendi sözdizimiyle sıfırdan 9.999'a kadar sayıların karelerini
toplar ve `333283335000` sonucunu tek bir sayısal çıktı olarak verir.
CPython aynı hesap için referanstır. Her hedef aynı sabit CPython 3.12.14
konteyner imajını kullanır. Projeler [hedef listesinde](../benchmark/hedefler.json)
tam commit ile sabitlenir, ölçüm programları da [programlar dizinindedir](../benchmark/programlar/).

Konteyner kurulumu, indirme ve grafik üretimi ölçüme katılmaz.
Bir ısınma çalıştırmasının ardından yeni süreçlerle yedi ölçüm yapılır.
Medyan, yorumlayıcı başlangıcını, varsa ayrıştırma/çeviriyi ve program
yürütmesini kapsar. Ham süreler JSON dosyasında bulunur. Yalnızca doğru
sonuç veren hedefler grafiğe girer. Türkçe Python zorunlu bir çeviri başlığı
yazdığı için, yalnızca bu sabit biçim doğrulama sırasında ayrıştırılır.
Sonuçlar bu iş yüküne ve ölçümün yapıldığı makineye özgüdür.

GitHub araması proje adları ve açıklamalar üzerinden yapıldı. Kapsam
doğrulanabilir açık kaynaklı adaylarla sınırlıdır ve yeni adaylar geldikçe
genişletilir. Bu işleri henüz çalıştırmayan incelenmiş adaylar:

| Proje | Bu iş yüküne alınma koşulu |
| --- | --- |
| [trpy](https://github.com/ybrs/trpy) | Python 2 sözdizimi kullanan çevirici için ayrı, karşılaştırılabilir bir çalışma zamanı profili gerekir. |
| [Nova](https://github.com/ahmetemirileri-lang/Nova) ve [Core](https://github.com/CasualPlotw/Core) | İncelenen girişler etkileşimli ve ortak döngü programı için belgelenmiş bir komut bulunamadı. |
| [TURKOD](https://github.com/Afurkan199/TURKOD-Turkce-Programlama-Dili) | İncelenen ayrıştırıcıda ortak döngünün çalıştırıldığı doğrulanmadı. |
| [YBD](https://github.com/harrypotteryeah/YBD) ve iki [TÜPDİL](https://github.com/Devin-Isler/TUPDIL) [uyarlaması](https://github.com/tunchatice/turkish-programming-language) | Dosya girişi ve eşdeğer sonlu döngü uyarlaması doğrulanmalı. |
| [turkish_programming_language](https://github.com/Erimsaholut/turkish_programming_language) | Python sözdizimine Türkçe yardımcı işlevler ekleyen kütüphane. Ayrı bir dil yorumlayıcısı veya çeviricisi bulunamadı. |

## Her sürümün gönderim adımları

1. [9-devri](SURUM_POLITIKASI.md) ile sürümü ilerletin. Önceki sürümlerin
   bölüm ve benchmark dosyalarını olduğu gibi bırakın.
2. Bu dosyada `## X.Y.Z` başlığı ile yeni bir kayıt açın. **Doğrulama**
   altında çalıştırılan kontrolleri ve sonuçlarını yazın. **Sonraki sürüm**
   altında en yakın işleri kaydedin.
3. Linux ve Docker üzerinde ortak ölçümü çalıştırın ve çıkan PNG ile JSON'u
   sürüm commit'ine ekleyin. Bir hedefin kaynak indirme hatasını dil
   uyumsuzluğu olarak kaydetmeyin.

   ```bash
   python -m pip install -r benchmark/requirements.txt
   python -m tools.pars_benchmark
   python -m tools.pars_benchmark --dogrula
   ```

   Çıktılar `benchmark/sonuclar/X.Y.Z/` dizinine yazılır. Dağıtıma girecek
   PARS kaynağı veya ölçüm tanımı değişirse grafiği aynı commit için yeniden
   üretin.

4. Sürüm raporu `main` dalına gönderildiğinde [benchmark akışı](../.github/workflows/benchmark.yml)
   test planını ve kaynakla uyumlu depo görselini doğrular, aynı benchmark'ı
   CI makinesinde çalıştırır ve ölçümü ayrı bir artifact olarak kaydeder.
   Linux/Windows test matrisi ve yayın kontrolleri yeşilken sürüm etiketini
   gönderin. [Yayın akışı](../.github/workflows/yayin.yml) benchmark'ı tekrar
   çalıştırır ve depodaki PNG ile JSON'u paketlerle birlikte GitHub Release'e ekler.
