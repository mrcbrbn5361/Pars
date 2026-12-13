---
title: Komutlar
description: pars, parskur ve parskopru komutları.
---

## pars

```bash
pars dosya.pars             # çalıştır
pars -g                     # REPL
pars -cevir dosya.pars      # Python karşılığı
pars -kontrol dosya.pars    # sözdizimi kontrolü
pars goster dosya.pars      # çalıştır + Python kodu
pars derle dosya.pars       # .py üret
pars derle dosya.pars --native -o program  # C11 ikili üret (parsc)
pars yeni proje            # proje iskeleti
pars yeni paket --kutuphane # kütüphane iskeleti
pars köprü json            # Python kütüphanesini uyarla
pars çalıştır "echo x"      # sistem komutu
```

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
