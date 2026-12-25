# PARS 1.0.1 Sürüm Notları

**Sürüm tarihi:** 2026-12-07

Kurulum: `pip install pars-turkce-dil==1.0.1`

## Eklenen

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

## Düzeltilen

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
