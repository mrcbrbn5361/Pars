---
title: Komutlar
description: pars, parskur ve parskopru komutları.
---

## pars

```bash
pars dosya.pars             # çalıştır
pars -g                     # REPL
pars -çevir dosya.pars      # Python karşılığı
pars -kontrol dosya.pars    # sözdizimi kontrolü
pars --denetle dosya.pars   # tip ve anlambilim denetimi (kodu çalıştırmaz)
pars goster dosya.pars      # çalıştır + Python kodu
pars derle dosya.pars       # .py üret
pars derle dosya.pars --native -o program  # C11 ikili üret (parsc)
pars yeni proje            # proje iskeleti
pars yeni paket --kutuphane # kütüphane iskeleti
pars köprü json            # Python kütüphanesini uyarla
pars çalıştır "echo x"      # sistem komutu
pars güncelle              # PARS'ın kendisini güncelle
pars güncelle --kontrol-et  # yalnızca yeni sürümü bildir
```

## Takma adlar

| Kısa yol | Açılımı | İşlev |
| --- | --- | --- |
| `-g` | `--giriş` | Etkileşimli mod (REPL) |
| `-p` | `--goster` | Çalıştırır ve Python kodunu gösterir |
| `-s` | `--sürüm` | Sürüm bilgisi |
| `-h` | `--yardım` | Yardım metni |
| `-çevir` | `çevir` | Python karşılığı |
| `-kontrol` | `kontrol` | Sözdizimi kontrolü |

Eski/İngilizce takma adlar (`--version`, `--help`, `--repl`, `parspy`,
`parspip`) geri uyumluluk için çalışmaya devam eder.

## parskur (pip yerine)

```bash
parskur yükle requests
parskur kaldır requests
parskur listele
parskur güncelle
parskur dışa
parskur ara pars
parskur indeks
parskur yayınla dist/*.whl
```

## parskopru

```bash
parskopru json
parskopru requests durum
parskopru json -o json_kopru.pars
```

## Alternatif giriş

```bash
python -m pars dosya.pars   # modül olarak çalıştır
python -m pars --sürüm
```

## parskur Türkçe bayrakları

```bash
parskur --yardım           # yardım
parskur --sürüm            # sürüm bilgisi
```

## Sonraki adım

- [Paketler](/Pars/paketler/) - paket indeksi ve yayımlama
- [Kurulum](/Pars/nasil-yapilir/kurulum/) - pip ve parskur
