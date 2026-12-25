# PARS 1.0.0 Sürüm Notları

**Sürüm tarihi:** 2026-12-07

Kurulum: `pip install pars-turkce-dil==1.0.0`

## Eklenen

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
