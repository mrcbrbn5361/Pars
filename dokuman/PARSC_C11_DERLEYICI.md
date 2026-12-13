# parsc — Saf C11 Derleyici Çekirdeği

`parsc/`, PARS kaynak kodunu C11'e çeviren bağımsız bir derleyici
çekirdeğidir. Python yorumlayıcısına ihtiyaç duymadan çalışır; üretilen C kodu
herhangi bir C11 derleyicisiyle (gcc, clang, zig cc, MSVC `cl`) derlenebilir.

## Katmanlar

| Katman | Dosyalar | Görev |
|---|---|---|
| Lexer | `lexer.c`, `lexer.h` | UTF-8 PARS kaynağını token listesine çevirir; girinti/çıkıntı tokenları üretir. |
| Parser / AST | `parser.c`, `parser.h` | Token listesini soyut sözdizimi ağacına (`Dugum`) dönüştürür. |
| Codegen / C11 | `codegen.c`, `codegen.h` | AST'yi C11 koduna yazar; değer yardımcılarını (`Deger`, `Metin`, `Liste`, `Yaz`) gömer. |
| main / CLI | `main.c`, `parsc.h` | Komut satırını ayrıştırır, C kodunu yazar ve istenirse sistemdeki C derleyicisini çağırır. |

Akış: **kaynak → lexer → tokenlar → parser → AST → codegen → C11 → (isteğe bağlı) ikili**.

## Desteklenen sözdizimi

- Tam sayı ve ondalıklı sayı sabitleri, çift tırnaklı metinler
- Değişken atama: `x = 10`
- Aritmetik: `+`, `-`, `*`, `/`, `%` (parantezler dahil); `%` tam sayı-tam sayı
  işleminde C kalanını verir, en az biri ondalıklıysa Python'daki gibi sonuç
  bölenin işaretini izler
- Karşılaştırma: `==`, `!=`, `<`, `>`, `<=`, `>=`
- Mantıksal: `ve`, `veya`, `değil`
- Yazdırma: `yaz(...)` (birden çok argüman boşlukla ayrılır)
- Koşul: `eğer ...:` / `değilse:`
- Döngü: `iken ...:`, `için x içinde <liste|aralık(n)>:`
- Döngü denetimi: `kır` / `kes`, `devam_et` / `devam`
- Fonksiyon: `fonksiyon ad(parametreler):` ve `döndür ...`
- Liste: `[1, 2, 3]`, indeksleme `liste[0]`, `liste.ekle(deger)`, `uzunluk(liste)`
- Metin: birleştirme (`+`) ve `uzunluk(metin)`
- `aralık(n)`, `aralık(baş, bitiş)` ve `aralık(baş, bitiş, adım)` (bitiş hariç;
  negatif adım desteklenir, adım 0 çalışma zamanı hatasıdır)
- `genel ad[, ad2, ...]`: fonksiyon içinden üst düzey (global) değişkene erişim
  ve atama
- `#` ile yorum satırları; 4 boşluklu girinti

Henüz desteklenmeyen: sınıf/nesne, sözlük/küme, `içe_aktar`, f-dizeleri,
`yoksa`, `dene/hariç`, `girdi` ve çok satırlı blok içeren gelişmiş ifadeler.

## Doğrudan parsc kullanımı

`parsc` C kaynaklarını derleyin:

```bash
gcc -std=c11 -Wall -Wextra -Werror parsc/*.c -o parsc
```

Kullanım:

```bash
./parsc girdi.pars -o cikti.c          # yalnızca C kodu üretir
./parsc girdi.pars -o program         # C derleyicisiyle ikili üretir
```

Çıktı dosyası `.c` ile biterse C kodu yazılır; aksi halde sistemdeki C
derleyicisi (sırasıyla `cc`, `gcc`, `clang`, `zig cc`, `cl`) çağrılarak
çalıştırılabilir dosya üretilir.

## `pars derle --native` ile kullanım

PARS komut satırı, `parsc` derlemesini ve C derleyicisi adımını otomatikleştirir:

```bash
pars derle ornekler/native_c11_ornek.pars --native -o program
```

- `--native` (`--yerel` takma adı) yerine `pars derle dosya.pars` kullanılırsa
  yalnızca Python (`.py`) çıktısı üretilir.
- Windows'ta yerel bir C derleyicisi yoksa WSL dağıtımı (`pars-ubuntu`) içindeki
  `gcc` kullanılır. Bu durumda üretilen ikili Linux (ELF) olur ve
  `wsl -d pars-ubuntu -e ./program` ile çalıştırılır.
- Windows'ta yerel `gcc`/`clang`/`cl` varsa ikili doğrudan Windows üzerinde çalışır.
- Windows'ta yerel derleyici arayışı şu sırayla yapılır: `PATH` (`cc`, `gcc`,
  `clang`, `cl`, `zig`) → MinGW-w64 yaygın konumları (`C:\msys64\mingw64\bin`,
  `C:\msys64\ucrt64\bin`, `C:\mingw64\bin` vb.) → MSVC (`vswhere` ile bulunan
  `vcvars64.bat` ortamı). MSVC 14.51 ile doğrulanmıştır.
- MSVC ile derlerken parsc ayrıştırıcısı varsayılan 1 MB yığını aştığı için
  bağlayıcıya `/STACK:33554432` (32 MB) verilir.

### parsc ikili önbelleği

`pars derle --native` her seferinde parsc'yi yeniden derlemez; derlenen ikili
kullanıcı geçici dizininde (`%TEMP%\pars-parsc-onbellek`) saklanır:

- Önbellek anahtarı = parsc `.c/.h` kaynaklarının SHA-256 özetinin ilk 16
  karakteri + araç zinciri etiketi (ör. `gcc-win32`, `cl-win32`,
  `wsl-pars-ubuntu`). Böylece yerel derleyici ve WSL ikilileri karışmaz.
- Girdi kullanılmadan önce `parsc -h` ile çalıştırılabilirliği doğrulanır; yeni
  ikili atomik olarak (geçici dosya + `os.replace`) yazılır.
- Kaynaklar değişmediği sürece sonraki derlemeler önbellekten anında yapılır.
- Birim testlerinde (`pytest`) önbellek kapalıdır.

## Örnek

`ornekler/native_c11_ornek.pars` dosyasından bir bölüm:

```pars
fonksiyon faktoriyel(n):
    eğer n <= 1:
        döndür 1
    döndür n * faktoriyel(n - 1)

yaz("5! =", faktoriyel(5))
```

C'ye çevirme ve çalıştırma (WSL gcc ile):

```bash
gcc -std=c11 -Wall -Wextra -Werror parsc/*.c -o /tmp/parsc
/tmp/parsc ornekler/native_c11_ornek.pars -o /tmp/native_ornek.c
gcc -std=c11 /tmp/native_ornek.c -o /tmp/native_ornek
/tmp/native_ornek
```

Örnek çıktı:

```
Merhaba, PARS!
Karenin değeri: 36
Listenin toplamı: 10
Listenin uzunluğu: 4
İlk eleman: 1
0..3 kareler toplamı: 14
5! = 120
Toplam 5'ten büyük.
Tek sayı: 1
Tek sayı: 3
Tek sayı: 5
Tek sayı: 7
```

## Hata raporlama

Derleme hataları satır numarası ve düz Türkçe karakterli mesajla `stderr`'e
yazılır; süreç sıfırdan farklı çıkış koduyla sonlanır. Örnek:

```
parsc: derleme hatası: satır 4: tanımsız fonksiyon: 'yok'
```

Çalışma zamanı hataları da Türkçedir ve `parsc hatası:` önekiyle bildirilir:
`parsc hatası: sıfıra bölme`, `parsc hatası: aralık adımı 0 olamaz`,
`parsc hatası: liste indeksi sınır dışında (5)`.

Testler: `testler/test_parsc_cekirdek.py` parsc'yi derleyip uçtan uca
(lexer → C → ikili → çıktı) doğrular; `testler/test_cli_native.py` ise
`pars derle --native` köprüsünü sınar.
