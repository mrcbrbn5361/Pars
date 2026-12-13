# Değişiklik Günlüğü

Bu dosya [Keep a Changelog](https://keepachangelog.com/tr/1.1.0/) biçimini ve
[Semantic Versioning](https://semver.org/lang/tr/) ilkelerini izler.
Sürüm politikası: [`dokuman/SURUM_POLITIKASI.md`](dokuman/SURUM_POLITIKASI.md)

## [1.0.4] - 2026-12-13

### Eklenen
- `parsc/`: Saf C11 bağımsız derleyici çekirdeği (lexer → parser/AST → codegen → CLI).
  - Fonksiyonlar (`fonksiyon`/`döndür`), metin ve liste değerleri, liste metotları (`.ekle`) ve `uzunluk`.
  - Döngüler (`iken`, `için ... içinde`, `aralık`), `kır`/`kes` ve `devam_et`/`devam`.
  - Mantıksal işleçler (`ve`, `veya`, `değil`), karşılaştırmalar ve Türkçe hata mesajları.
- `pars derle <dosya.pars> --native [-o çıktı]`: parsc ile C11 üretip yerel C derleyicisiyle
  (Windows'ta WSL `pars-ubuntu` içindeki `gcc`) ikili oluşturur.
- `dokuman/PARSC_C11_DERLEYICI.md`: parsc mimarisi, desteklenen sözdizimi ve native derleme kılavuzu.
- `ornekler/native_c11_ornek.pars`: parsc ile derlenip çalıştırılan örnek program.
- 718+ test, %83+ kapsam.

## [1.0.3] - 2026-12-10

### Düzeltilen
- `.pars` içe aktarma kancası CLI başlangıcında ve `pars` paketi yüklenirken otomatik kurulur; paket içindeki kardeş `.pars` modülleri bulunur.
- `pars yeni --kutuphane` iskeletinde `__init__.py`, `.pars` yükleyicisini devreye sokar.
- Windows `cp1254` konsolunda `UnicodeEncodeError` yerine güvenli UTF-8 çıktı (`errors="replace"`).


### Eklenen
- Python 3.15 `tembel içe_aktar` (lazy import) sözdizimi desteği ve CI 3.15 matrisi.
- Web sitesinde kullanıcı odaklı `/hizli-baslangic/` sayfası ve Diátaxis URL mimarisi (`/ogreticiler/`, `/nasil-yapilir/`, `/basvuru/`, `/aciklamalar/`).
- Paket indeksi için `onaylandi` etiketiyle tetiklenen otomatik manifest PR otomasyonu.
- 460 birim test ve %81 test kapsamı.
- Türkçe metot takma adları köprüsü (`.ekle`, `.böl`, `.kırp`, `.anahtarlar` vb.).

### Eklenen
- `pars yeni <ad> --kutuphane`: yayınlanabilir PARS kütüphanesi iskeleti
  (`__init__.pars`, `pyproject.toml`, test, README).
- `parskur ara` artık ayarlı paket indeksinde arıyor (indeks yoksa yüklü
  paketlere geri düşer).
- Türkçe `match/case`: `eşleş` ve `kalıp` anahtar kelimeleri
  (varsayılan dal için `kalıp _`).
- 28 standart modül için duman testleri.
- GitHub Issues ve Discussions kanalları; hata/özellik şablonları.
- `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`.
- Sürüm politikası: [`dokuman/SURUM_POLITIKASI.md`](dokuman/SURUM_POLITIKASI.md).

### Değişen
- Sürüm artık tek kaynaktan (`pars/__init__.py`) okunuyor.
- PyPI yayını Trusted Publishing (OIDC) kullanıyor; API token'ı gerekmiyor.
- REPL banner ve hızlı başvuru metinleri Türkçe karakterlerle yazıldı.
- CI'da kapsam eşiği (%55) ve Python 3.14 testleri.

### Düzeltilen
- REPL'de `icin`/`eger` gibi ASCII yazımların birincil görünmesi.

### Planlanan
- Kalan 1.0.3 maddeleri: [`dokuman/SURUM_1.0.3_PLANI.md`](dokuman/SURUM_1.0.3_PLANI.md)

## [1.0.2] - 2026-12-07

### Eklenen
- `pars goster <dosya.pars>` komutu (`-p` uyumlu).
- `parskur` için yerel indeks desteği: `--indeks`, `--ek-indeks`,
  `parskur indeks`, `parskur yayınla`.

### Değişen
- Türkçe-birincil komut yüzeyi: `--giris`, `--surum`, `--yardim`.
- Paketleme metadata'sı tek kaynağa taşındı; SPDX lisans ifadesi.

### Düzeltilen
- Windows'ta metin dosyalarında varsayılan kodlama artık UTF-8.
- flake8 hataları (W504/E741/E302) ve CI uyumsuzlukları.
- Depoda izlenen geçici `.txt` dosyası kaldırıldı; `.flake8` yapılandırması eklendi.

## [1.0.1] - 2026-12-07

### Eklenen
- `parskur`, `parspip`, `parspy`, `parskopru` komutları.
- `pars derle`, `pars köprü`, `.kolay` dosya desteği.
- `.pars` uzantısı (`.prs` uyumlu) ve `.pars` modül yükleme.
- Standart kütüphane 10 → 28 modül.
- `pars <dosya.kolay>`: Kolay PARS dosyalarını doğrudan çalıştırma.
- `pars köprü` (`<modül>`, `ara`, `dışa`, `doğrula`) ve ayrı giriş noktası `parskopru`:
  Python kütüphanelerini PARS sözdizimine uyarlar.
- Yerel `.pars`/`.prs` dosyaları `içe_aktar` ve `den_aktar` ile modül olarak
  yüklenebilir; paketler için `__init__.pars` desteklenir.
- Standart kütüphane yeni modülleri: `istatistik`, `koleksiyonlar`,
  `yinelenebilirler`, `fonksiyonel`, `yol`, `takvim`, `isletim`, `surec`, `iplik`,
  `gunluk`, `sifreleme`, `sikistirma`, `sayi`, `kopya`, `veri_siniflari`,
  `arguman`, `deneme`, `kopru`; `matematik`, `metin`, `liste` ve `zaman` genişletildi.
- Köprü sistemi: bir Python kütüphanesini sarmalar; öznitelikler hem özgün hem
  Türkçe adla erişilebilir (`yanit.status_code` / `yanit.durum_kodu`), anahtar
  sözcük argümanları çevrilir, Türkçe karakter normalizasyonu yapılır
  (`kullanıcı_adı` → `username`) ve çeviri sözlüğü `sozluk_ekle` ile genişletilebilir.
- `ornekler/` dizinine 21–30 arası 10 yeni örnek eklendi (o dönemde toplam 31 `.pars`).

### Düzeltilen
- Niteliklerin yanlış çevrilmesi (`dosya.sil`), `süper()`, `dir()` çakışması.
- f-string içindeki Türkçe ifadeler, sayı ve string token'ları.
- Noktadan sonraki nitelikler artık çevrilmiyor; `süper()` doğru şekilde
  `super()`'a çevriliyor (kalıtım hatası giderildi); `dir()` yerleşiği `is`
  anahtar kelimesiyle çakışmıyor; `...` sonrası anahtar kelimeler nitelik sanılmıyor.
- Sayı tokenları: hex, binary, octal, üs, alt çizgi ve karmaşık sayılar.
- String önekleri: `r`, `b`, `rb`, `br`, `f`, `fr` ve üçlü tırnaklar.
- Türkçe üçlü koşul: `A eğer koşul değilse B`.
- Dekoratör adları (`@sınıf_metot`, `@statik_metot`) çevriliyor.
- `girdial` artık dinamik `input()` çağırıyor (test/mock uyumlu).
- REPL standart kütüphaneyi hazır yükler; `.gecmis` ve `.sozdizimi` eklendi.
- `zaman.sleep`, `zaman.time`, `zaman.perf_counter` uyumluluk takma adları.
- `yaz(..., ayraç="-")` Türkçe parametre desteği.
- UTF-8 BOM içeren kaynak dosyalar otomatik olarak normalize edilir.
- Bozuk 10 örnek düzeltildi; `test_ornekler` artık başarısız örnekleri gizlemiyor;
  uzantı ve köprü sistemi için yeni testlerle toplam 332 test geçiyor.

## [1.0.0] - 2026-12-07

### Eklenen
- İlk sürüm: Türkçe sözdizimi, Türkçe hata mesajları, REPL ve örnekler.

### Dil Özellikleri
- Türkçe anahtar kelimeler (`eğer`, `değilse`, `yoksa`, `iken`, `için` vb.).
- Türkçe yerleşik fonksiyonlar (`yaz`, `girdial`, `uzunluk`, `tip` vb.).
- Türkçe veri yapıları (liste, sözlük, küme, demet).
- Türkçe mantıksal operatörler (`ve`, `veya`, `değil`).
- Türkçe değerler (`doğru`, `yanlış`, `yok`).
- `öz` parametresi (`self` yerine).
- Async/await desteği (`eşzamansız`/`bekle`).

### Motor
- Regex tabanlı tokenizer.
- Türkçe → Python çevirici (transpiler).
- Satır numarası koruması.
- String/yorum koruması.
- f-string desteği.

### Standart Kütüphane
- İlk 10 modül: `matematik`, `metin`, `liste`, `dosya`, `zaman`, `sistem`,
  `rastgele`, `veri`, `ag`, `veritabani`.

### CLI
- Dosya çalıştırma, etkileşimli mod (REPL), Python karşılığını gösterme,
  sözdizimi kontrolü, paket yönetimi ve proje iskeleti oluşturma.

### Hata Yönetimi
- Tüm Python istisna tipleri için Türkçe karşılıklar.
- Hatalı satır gösterimi, akıllı ipucu sistemi ve ANSI renkli terminal çıktısı.

### Testler
- Tokenizer, çevirici, yürütücü entegrasyonu, hata yönetimi ve standart
  kütüphane birim testleri; tüm örnek dosyaları çalıştırma testi.

### VS Code Eklentisi
- Sözdizimi renklendirme, otomatik parantez tamamlama ve girinti desteği.

### Dokümantasyon
- README.md (TR + EN), Sözdizimi Rehberi, Yerleşik Fonksiyonlar referansı ve
  MkDocs dokümantasyon sitesi.

### CI/CD
- GitHub Actions test iş akışı, PyPI otomatik yayını ve GitHub Pages dokümantasyonu.
