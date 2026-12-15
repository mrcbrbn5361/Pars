---
title: Etkileşimli Mod (REPL)
description: PARS'ı satır satır dene.
---

REPL, yazdığın her satırı anında çalıştırır:

```bash
pars -g          # kısa yol
pars --giriş     # uzun yol
```

REPL içinde standart kütüphane hazır yüklüdür. Nokta ile başlayan komutlar:

| Komut | İşlev |
| --- | --- |
| `.yardim` | Komutları listeler |
| `.gecmis` | Önceki satırlar |
| `.degiskenler` | Tanımlı değişkenler |
| `.python` / `.sozdizimi` | Son satırın Python karşılığını gösterir |
| `.cikis` | REPL'den çıkar |

## Örnek

```pars
>>> yaz("merhaba")
merhaba
>>> toplam([1, 2, 3])
6
```

REPL'den çıkmak için `.cikis` veya `Ctrl+D` (Windows'ta `Ctrl+Z` + Enter)
kullanılır.

## Sonraki adım

- [Komutlar](/Pars/komutlar/) - tüm CLI komutları
- [Hızlı Başlangıç](/Pars/hizli-baslangic/) - sözdizimi özeti
