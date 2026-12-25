# PARS 1.0.4 Sürüm Notları

**Sürüm tarihi:** 2026-12-13

Kurulum: `pip install pars-turkce-dil==1.0.4`

## Eklenen

- `parsc/`: Saf C11 bağımsız derleyici çekirdeği (lexer → parser/AST → codegen → CLI).
  - Fonksiyonlar (`fonksiyon`/`döndür`), metin ve liste değerleri, liste metotları (`.ekle`) ve `uzunluk`.
  - Döngüler (`iken`, `için ... içinde`, `aralık`), `kır`/`kes` ve `devam_et`/`devam`.
  - Mantıksal işleçler (`ve`, `veya`, `değil`), karşılaştırmalar ve Türkçe hata mesajları.
- `pars derle <dosya.pars> --native [-o çıktı]`: parsc ile C11 üretip yerel C derleyicisiyle
  (Windows'ta WSL `pars-ubuntu` içindeki `gcc`) ikili oluşturur.
- `dokuman/PARSC_C11_DERLEYICI.md`: parsc mimarisi, desteklenen sözdizimi ve native derleme kılavuzu.
- `ornekler/native_c11_ornek.pars`: parsc ile derlenip çalıştırılan örnek program.
- 718+ test, %83+ kapsam.
