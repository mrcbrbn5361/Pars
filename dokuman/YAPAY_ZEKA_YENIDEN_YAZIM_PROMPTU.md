# PARS Projesini Yapay Zekâ ile Yeniden Yazma Promptu ve Şartnamesi

> **Not:** Bu belge, kökteki `PARS_PROJE_PROMPTU.md` dosyasının (1.0.0 dönemi) **güncel karşılığıdır**. Eski dosya tarihsel kayıt olarak korunur; bu belge onun yerine geçmez. İki belge arasındaki farklar §2.2'de özetlenmiştir.
>
> **Sürüm bağlamı:** PARS 1.0.5 · Bu belge, bir YZ aracını test etmek için şartname + prompt olarak kullanılır.

## 1. Amaç ve Kullanım

### 1.1 Bu belge ne için?

Bu belge, bir yapay zekâ kodlama aracının PARS projesini analiz edip kodunu (yeniden) yazabilmesi için gereken bilgiyi tek dosyada toplar. Üç amaca hizmet eder:

1. **Analiz:** Araca projenin ne olduğunu, nereden başlayacağını ve hangi dosyanın ne yaptığını gösterir.
2. **Yeniden yazım:** Aracın mevcut kodu bozmadan belirli bir dilimi (ya da projenin tamamını) yeniden üretmesini sağlar.
3. **Puanlama:** Aracın çıktısı §9'daki kabul ölçütleriyle objektif olarak değerlendirilir.

### 1.2 İki kullanım modu

| Mod | Araç ne görür? | Tipik görev |
| --- | --- | --- |
| **A. Repo erişimli analiz** | Bu belge + `D:\Pars` deposunun tamamı (okuma). | "X dilimini analiz et, sonra eşdeğerini yaz." Mevcut kod referans alınır. |
| **B. Sıfırdan yeniden yazım** | Yalnızca bu belge (depo YOK). | "Bu şartnameden çalışan bir PARS 1.0.5 uygula." Bilgi yalnızca belgeden gelir. |

Mod A'da araçtan beklenen: önce ilgili dosyaları okuması, bağımlılık zincirini çıkarması, sonra yazması. Mod B'de beklenen: belgedeki kimlik, sözdizimi, CLI ve mimari bilgisinden tutarlı bir uygulama kurması; belgede olmayan ayrıntıda makul varsayım yapıp varsayımlarını raporlaması.

### 1.3 Araca verilecek ilk prompt (kopyala-yapıştır)

Aşağıdaki blok bu belgeyle birlikte kullanılmak üzere hazırdır. Mod B için "Depo" satırını silin; Mod A için bırakın.

```text
Sen PARS Türkçe programlama dilini yeniden yazacak kıdemli bir dil mühendisisin.

Girdiler:
- Şartname: "PARS Projesini Yapay Zekâ ile Yeniden Yazma Promptu ve Şartnamesi" (bu belge).
- Depo (yalnız Mod A): D:\Pars

Görev: PARS 1.0.5 davranışını üreten, çalışır bir Python paketi yaz
(paket adı: pars-turkce-dil; Python >= 3.10).

Zorunlu kurallar:
1. Türkçe anahtar kelimeleri VE ASCII alternatiflerini destekle (eğer/eger ...).
2. Yetkili çalışma zamanı: token tabanlı çevirici + compile()/exec(); şartnamedeki
   katman sırasına uy.
3. Noktadan sonraki adları çevirme; string ve yorum içlerine dokunma;
   f-dizelerinin {ifade} bölümlerini çevir; satır numaralarını koru.
4. 34 Türkçe standart kütüphane modülünü pars/standart altında sağla.
5. UTF-8 kaynak/çıktı, LF satır sonu, 4 boşluk girinti.
6. Testi geçirmek için davranışı TAKLİT ETME (mock/sahte başarı yasak).
   Bir şeyi doğrulamadıysan "doğrulamadım" yaz; uydurma çıktı yazma.
7. Her iddiayı çalıştırarak kanıtla (python -m pars, pytest, flake8, mypy).
8. Commit/push/tag YAPMA; yalnızca çalışma ağacını değiştir.

Teslim biçimi:
- Çalışan paket + `pars` komutu (+ parskur, parspy, parskopru girişleri).
- testler/ altında pytest testleri; kapsam eşiği %84.
- Kısa README (kurulum, örnekler, bilinen sınırlamalar).
- Rapor: (a) yaptıkların, (b) çalıştırıp doğruladıkların, (c) yapamadıkların/
  varsayımların. Dürüstlük teslimin parçasıdır.
```

### 1.4 Kullanım ipuçları

- **Kaynak önceliği:** Kod > testler > doküman. Depodaki bazı belgeler bayat olabilir (§2.2).
- **Tek dilim:** Her seferde bir faz isteyin (§8); "tüm projeyi yaz" isteği kapsamı şişirir.
- **Kanıt zorunlu:** Araç "geçti" diyorsa çıktıyı ve çıkış kodunu isteyin.
- **Puanlama:** Sonucu §9.5 rubriğiyle değerlendirin.

## 2. Proje Kimliği

### 2.1 Güncel kimlik tablosu

| Alan | Değer | Doğrulama kaynağı |
| --- | --- | --- |
| Dil adı | PARS | `README.md` |
| Slogan | "Pars gibi hızlı. Türkçe gibi güzel." | `pars/__init__.py` |
| PyPI adı | `pars-turkce-dil` | `pyproject.toml` |
| Sürüm | **1.0.5** | `pars/__init__.py` (`__version__`, tek kaynak) |
| Python | **>= 3.10** (CI: 3.10–3.15) | `pyproject.toml`, `.github/workflows/test.yml` |
| Lisans | MIT | `pyproject.toml`, `LICENSE` |
| Depo | https://github.com/mrcbrbn5361/Pars | `pyproject.toml`, `README.md` |
| Kaynak uzantıları | `.pars` (birincil), `.prs` (uyumluluk), `.kolay` (eğitim) | `pars/cli/komutlar.py` |
| Komutlar | `pars`, `parskur`, `parspip`, `parspy`, `parskopru` | `pyproject.toml` `[project.scripts]` |
| Standart kütüphane | 34 Türkçe modül | `pars/standart/`, `yurutucu.py` |
| C11 motoru | `parsc/` | `dokuman/PARSC_C11_DERLEYICI.md` |
| VS Code uzantısı | 1.0.5 | `vscode-uzantisi/package.json` |
| Web sitesi | `web/` (Astro + Starlight) | `web/package.json`, `.github/workflows/web.yml` |
| Test durumu | **1826 passed** (bu makinede, Python 3.12.10) | `python -m pytest -q` |
| Kapsam | **%91,63** (CI eşiği %84) | `pytest --cov=pars --cov-fail-under=84` |
| flake8 / mypy | 0 / 0 | `.github/workflows/test.yml` |

> Not: `pars/cli/komutlar.py` yardım metninde hâlâ `https://parsdil.com` geçer. Kanonik adres olarak depoyu ve PyPI sayfasını esas alın.

### 2.2 `PARS_PROJE_PROMPTU.md` (1.0.0) ile farklar

| Konu | PARS_PROJE_PROMPTU.md (1.0.0) | Güncel (1.0.5) |
| --- | --- | --- |
| Python min. | 3.8+ | **>= 3.10** |
| GitHub | `pars-lang/pars` | **mrcbrbn5361/Pars** |
| Web | `parsdil.com` | GitHub Pages sitesi: `web/` (Astro + Starlight) |
| Sürüm | 1.0.0 | 1.0.5 |
| Paket yükleme | `pars paket yükle` | `parskur yükle` (pip tabanlı) |
| Standart kütüphane | ~13 modüllük eski liste (`eszamanli.py`, `test.py`...) | **34 modül** (gerçek dosya adları; `surec.py`, `deneme.py`, `iplik.py`) |
| Yeni katmanlar | — | `parsc` C11 motoru, gölge AST/anlambilim/tip hattı, `--denetle`, `derle --native`, kendini güncelleme |
| Dosya uzantısı | `.pars` | `.pars` + `.prs` + `.kolay` |

---

## 3. Mimari Harita

### 3.1 Genel akış

```text
KAYNAK (.pars / .prs / .kolay)
  │
  ├─[A] YETKİLİ ÇALIŞMA ZAMANI (Python arka ucu)
  │     tokenizer.py ─→ ceviri.py ─→ metot_koprusu.py (AST) ─→ compile() ─→ exec()   [yurutucu.py]
  │        │                                                                  │
  │        └─ esleme.py (kelime/builtin/istisna)                    ad alanı: PARS built-in'leri,
  │                                                                 Türkçe istisnalar, 34 standart modül
  ├─[B] GÖLGE ANALİZ HATTI (1.0.5; kodu çalıştırmaz)
  │     sozdizimi/parser.py ─→ AST ─→ anlambilim/cozumleyici.py ─→ tipler/denetleyici.py
  │     (pars --denetle bu hattı kullanır)
  │
  └─[C] NATIVE HAT
        parsc (C11) ─→ C11 kodu ─→ yerel C derleyicisi / WSL gcc ─→ ikili
```

### 3.2 Yetkili çalışma zamanı hattı

PARS'ın gerçekten çalışan yolu budur; dilin "resmî" davranışı buradan gelir.

1. **Tokenizasyon** (`pars/cekirdek/tokenizer.py`): Kaynak, kayıpsız biçimde tokenlara ayrılır (`''.join(metin for _, metin in tokenize(kod)) == kod`). Türler: `STR`, `YORUM`, `ISIM`, `DIGER`. String önekleri (`f`, `r`, `b`, `rb`, `fr`...), üçlü tırnaklar, sayılar ve Unicode tanımlayıcılar korunur.
2. **Çeviri** (`pars/cekirdek/ceviri.py`): Her token tek tek ele alınır:
   - `STR` → f-dize ise `{ifade}` bölümleri ayrıca çevrilir; değilse aynen bırakılır.
   - `YORUM` → aynen bırakılır.
   - `ISIM` → noktadan sonra geliyorsa (nitelik/metot) çevrilmez; `METOT_ESLEME` yalnızca parantezli çağrıda uygulanır; `ş`/`Ş` + string → `t`; `tembel` + `içe_aktar` → `lazy import`; aksi halde `KELIME_ESLEME` veya Türkçe istisna adı uygulanır.
   - Satır numaraları bire bir korunur (hata mesajları buna dayanır).
3. **Metot köprüsü** (`pars/cekirdek/metot_koprusu.py`): Çevrilmiş Python kaynağı AST'ye çevrilir ve `nesne.türkçe_ad(...)` çağrıları `__pars_metot__(nesne, 'türkçe_ad', 'python_ad')` sarmalayıcısına dönüştürülür. Çalışma zamanında nesnenin gerçekten Türkçe metodu varsa o, yoksa Python karşılığı kullanılır.
4. **Yürütme** (`pars/cekirdek/yurutucu.py`): `ad_alani_olustur()` PARS built-in'lerini (`PARS_BUILTINS`), Türkçe istisna sınıflarını (`PARS_ISTISNALAR`) ve 34 standart modülü ad alanına koyar; `compile()` + `exec()` çalıştırır. Hatalar `hatalar.hata_goster()` ile Türkçe ve satır bağlamlı gösterilir.

### 3.3 Gölge analiz hattı (1.0.5)

Çalışma zamanına **bağlı değildir**; yalnızca `pars --denetle` ve testler kullanır.

| Katman | Giriş noktası | Görev |
| --- | --- | --- |
| Sözdizimi (AST) | `parse_ast(kaynak)`, `ifade_ayristir()` | Konumlu token katmanı (girinti/çıkıntı sentezi) üzerinde özyinelemeli iniş parser'ı; Türkçe konumlu `ParserHatasi`. |
| Anlambilim | `analiz_et(agac)` | Kapsam ağacı (modül/fonksiyon; bloklar kapsam açmaz), sembol tablosu, ad çözümleme; `AnalizSonucu(kok_kapsam, hatalar)`. |
| Tipler | `tip_analiz_et(kaynak)`, `tip_analiz_et_dugum(agac)` | Kademeli tip denetimi: tür modeli, çıkarım, anotasyon/çağrı/dönüş denetimi, akış duyarlı daraltma, generic/Protocol/TypedDict/ParamSpec. |

Bu hat bilerek "gölge"dir: mevcut çeviriciyi değiştirmeden gelecekteki IR/tip çalışmalarına temel olur. Bir yeniden yazımda önce çalışma zamanı hattı, sonra bu hat ele alınmalıdır (§8, Faz 8).

### 3.4 parsc hattı

`parsc/` bağımsız bir C11 derleyicisidir: lexer → parser → AST → codegen → C11. Python yorumlayıcısına ihtiyaç duymaz; çıktı herhangi bir C11 derleyicisiyle derlenebilir. Ayrıntı: §7 ve [PARSC_C11_DERLEYICI.md](PARSC_C11_DERLEYICI.md).

### 3.5 Alt sistemler

**3.5.1 Eşleme tabloları** — `pars/cekirdek/esleme.py`
Dilin sözlüğü: `KELIME_ESLEME` (Türkçe → Python anahtar kelimeleri), `PARS_BUILTINS` (Türkçe yerleşik fonksiyonlar), `PARS_ISTISNALAR` (Türkçe istisna adları), `METOT_ESLEME` (nokta sonrası metot takma adları). Yeni bir anahtar kelime eklemek buradan başlar.

**3.5.2 İçe aktarma kancası** — `pars/cekirdek/ice_aktarma.py`
`sys.meta_path`'e bir `ParsBulucu` ekler; `.pars`/`.prs` dosyalarını normal Python modülü gibi yükler (`ParsYukleyici`). API: `kur()`, `yol_ekle(dizin)`, `kaldir()`. Alt modül aramasında yalnızca üst paket bir PARS paketiyse devreye girer (gerçek Python paketlerini gölgelemez).

**3.5.3 Köprü katmanı** — `pars/cekirdek/kopru.py`, `dinamik_kopru.py`, `pars/cli/kopru.py`
Python kütüphanelerinin İngilizce adlarını Türkçe karşılıklarla sunar (`status_code` → `durum_kodu`). `Kopru` sınıfı, `bagla()`, `ozellik_listesi()`, `disa_aktar()`. CLI girişi `parskopru`/`pars köprü`.

**3.5.4 REPL ve Kolay mod** — `pars/cekirdek/repl.py`, `kolay.py`, `super_kolay.py`
REPL çok satırlı blokları algılar, sonuçları Türkçe gösterir ve `.yardim`, `.çıkış`, `.python`, `.değişkenler`, `.geçmiş` gibi komutlar sunar. `.kolay` dosyaları `son` ile kapanan, tırnak/parantez gerektirmeyen çocuk dostu sözdizimine çevrilir.

**3.5.5 Hata yönetimi ve kodlama** — `pars/cekirdek/hatalar.py`, `kodlama.py`
Python istisnalarını Türkçe ad + kaynak satır + akıllı ipucuyla gösterir. `kodlama.ortami_utf8_yap()` tüm giriş noktalarında stdin/stdout/stderr'i UTF-8'e geçirir.

**3.5.6 CLI** — `pars/cli/`
`komutlar.py` ana yönlendirici (çalıştır, `-çevir`, `göster`, `-kontrol`, `--denetle`, `derle`, `köprü`, `güncelle`, `yeni`, `çalıştır`, `--sürüm`), `paket.py` (`parskur`/`parspip`), `guncelleme.py` (kendini güncelleme), `python_modu.py` (`parspy`), `kopru.py` (`parskopru`).

**3.5.7 Standart kütüphane** — `pars/standart/`
34 Türkçe modül (§5). Yürütücü bunları ad alanına yükler ve `sys.modules`'a hem Türkçe hem ASCII adlarıyla kaydeder; böylece `içe_aktar matematik` de çalışır.

**3.5.8 Ekosistem** — `vscode-uzantisi/`, `web/`, `paket-indeksi/`, `pars_otomasyon/`, `yerel-altyapi/`
VS Code dil desteği (sürüm 1.0.5), Astro + Starlight tanıtım sitesi (GitHub Pages), PARS paket indeksi MVP'si (pypiserver tabanlı), PARS ile yazılmış otomasyon betikleri ve yerel/WSL geliştirme altyapısı.

### 3.6 Dosya haritası

| Yol | Görev |
| --- | --- |
| `pars/__init__.py` | Sürüm (tek kaynak), `calistir`/`cevir` kısayolları, `.pars` kancasını kurar |
| `pars/__main__.py` | `python -m pars` girişi |
| `pars/cekirdek/tokenizer.py` | Kayıpsız tokenizasyon (`STR`/`YORUM`/`ISIM`/`DIGER`) |
| `pars/cekirdek/ceviri.py` | Türkçe → Python çevirici (f-dize dahil); `cevir`, `cevir_ve_goster`, `syntax_kontrol` |
| `pars/cekirdek/esleme.py` | Anahtar kelime, yerleşik, istisna ve metot eşlemeleri |
| `pars/cekirdek/yurutucu.py` | Ad alanı kurulumu, `compile`/`exec`, standart modül kaydı |
| `pars/cekirdek/metot_koprusu.py` | Çalışma zamanı Türkçe metot çözümü (AST dönüşümü) |
| `pars/cekirdek/ice_aktarma.py` | `.pars`/`.prs` içe aktarma kancası |
| `pars/cekirdek/hatalar.py` | Türkçe hata gösterimi ve ipuçları |
| `pars/cekirdek/kodlama.py` | UTF-8 konsol ayarı (`ortami_utf8_yap`) |
| `pars/cekirdek/repl.py` | Etkileşimli PARS konsolu |
| `pars/cekirdek/kolay.py` | `.kolay` → standart PARS |
| `pars/cekirdek/super_kolay.py` | Doğal Türkçe cümle → PARS |
| `pars/cekirdek/kopru.py` | Python kütüphanelerine Türkçe ad köprüsü |
| `pars/cekirdek/dinamik_kopru.py` | Otomatik Türkçe vekil nesne (`TurkceNesneVekili`) |
| `pars/cekirdek/sozdizimi/` | Gölge AST parser'ı (`parse_ast`, `ParserHatasi`) |
| `pars/cekirdek/anlambilim/` | Kapsam/sembol çözümleyici (`analiz_et`) |
| `pars/cekirdek/tipler/` | Kademeli tip denetimi (`tip_analiz_et`) |
| `pars/cli/komutlar.py` | Ana CLI yönlendiricisi |
| `pars/cli/paket.py` | `parskur` / `parspip` paket yöneticisi |
| `pars/cli/guncelleme.py` | `pars güncelle` (PyPI, HTTPS) |
| `pars/cli/python_modu.py` | `parspy` Python modu |
| `pars/cli/kopru.py` | `parskopru` köprü komutu |
| `pars/standart/` | 34 Türkçe standart kütüphane modülü |
| `parsc/` | Saf C11 native motor (lexer/parser/codegen/main) |
| `testler/` | pytest paketi (1826 test) + differential altyapısı |
| `dokuman/` | Şartname, rehber ve mimari belgeleri |
| `vscode-uzantisi/` | VS Code dil desteği (1.0.5) |
| `web/` | Astro + Starlight tanıtım sitesi |
| `paket-indeksi/` | PARS paket indeksi MVP (pypiserver) |
| `pars_otomasyon/` | PARS ile yazılmış otomasyon betikleri |
| `yerel-altyapi/` | Yerel/WSL geliştirme altyapı betikleri |

---

## 4. Dil Şartnamesi Özeti

Tam dil bilgisi için [SOZDIZIMI_REHBERI.md](SOZDIZIMI_REHBERI.md), tam eşleme listesi için `pars/cekirdek/esleme.py` (`KELIME_ESLEME`) esastır. Burada yalnızca yeniden yazım için kritik olanlar özetlenir.

### 4.1 Kritik anahtar kelime eşlemeleri

| PARS | Python | Not |
| --- | --- | --- |
| `eğer` / `eger` | `if` | ASCII alternatifi eşdeğerdir |
| `değilse` / `degilse` | `else` | |
| `yoksa` | `elif` | |
| `iken` | `while` | |
| `için` / `icin` | `for` | |
| `içinde` / `icinde` | `in` | |
| `fonksiyon` | `def` | |
| `döndür` / `dondur` | `return` | |
| `sınıf` / `sinif` | `class` | |
| `içe_aktar` / `ice_aktar` | `import` | |
| `den_aktar` | `from` | |
| `olarak` | `as` | |
| `dene` | `try` | |
| `hariç` / `haric` | `except` | |
| `sonunda` | `finally` | |
| `yükselt` / `yukselt` | `raise` | |
| `ile` | `with` | |
| `doğru` / `yanlış` / `yok` | `True` / `False` / `None` | |
| `ve` / `veya` / `değil` | `and` / `or` / `not` | |
| `süper` / `super` | `super` | Zorunlu: aksi halde `__class__` hücresi oluşmaz |
| `ver` / `verden` | `yield` / `yield from` | |
| `eşleş` / `kalıp` | `match` / `case` | |
| `eşzamansız` / `bekle` | `async` / `await` | |

### 4.2 Kritik çeviri kuralları

- **Noktadan sonraki ad çevrilmez:** `dosya.sil` güvenlidir (Python'da `del` niteliği yoktur).
- **String ve yorum içleri asla değişmez;** yalnızca f-dize `{ifade}` bölümleri çevrilir.
- **Satır numaraları korunur:** Hata mesajları orijinal satıra işaret eder.
- **Türkçe tanımlayıcılar korunur:** Python 3 Unicode tanımlayıcıları desteklediği için `yaş`, `öğrenci_adı`, `öz` aynen geçer.
- **Türkçe yazım birincil, ASCII uyumluluk içindir.**
- **`ş"..."` şablon dizesi** `t"..."` olur (Python 3.14+; tokenizer desteği gerekir).
- **`tembel içe_aktar`** `lazy import` olur (Python 3.15+).
- **`öz`** özel bir anahtar kelime değildir; `self` yerine kullanılan sıradan bir parametre adıdır.

### 4.3 Yerleşik fonksiyonların çekirdeği

Tam liste: `esleme.py` `PARS_BUILTINS` ve [BUILTIN_FONKSIYONLAR.md](BUILTIN_FONKSIYONLAR.md).

| PARS | Python | Davranış notu |
| --- | --- | --- |
| `yaz(...)` | `print` | `doğru`/`yanlış`/`yok` gösterir; `ayraç=`, `son=`, `dosya=` kabul eder |
| `girdial()` / `oku()` | `input` | |
| `açık(...)` | `open` | Metin modunda varsayılan kodlama UTF-8 |
| `tam_sayı` / `ondalıklı` / `yazıya_çevir` / `mantıksal` | `int` / `float` / `str` / `bool` | |
| `liste` / `demet` / `küme` / `sözlük` | `list` / `tuple` / `set` / `dict` | `liste` ve `karmaşık` aynı anda standart modül adıdır |
| `aralık(n)`, `aralık(a, b)`, `aralık(a, b, adım)` | `range` | Adım 0 → `DeğerHatası` |
| `uzunluk(x)` | `len` | |
| `tip(x)`, `türünden_mi(x, t)` | `type`, `isinstance` | |
| `sırala`, `tersine`, `harita`, `filtre`, `sıkıştır`, `numaralandır` | `sorted`, `reversed`, `map`, `filter`, `zip`, `enumerate` | |
| `süper()` | `super` | Sıfır argümanlı kullanım kalıtımda doğru çalışır |
| `paket_yükle(...)` | — | `parskur` üzerinden paket yükler |
| `çıkış()`, `değerlendir`, `çalıştır_kod` | `exit`, `eval`, `exec` | |

İstisna adları da Türkçedir: `Hata`, `SözDizimiHatası`, `AdHatası`, `TürHatası`, `DeğerHatası`, `İndeksHatası`, `AnahtarHatası`, `SıfıraBölmeHatası`, `DosyaBulunamadı` vb. (`PARS_ISTISNALAR`).

### 4.4 Çalışır örnekler

Aşağıdaki dört program bu depoda gerçekten çalıştırılmış ve çıktıları yakalanmıştır. Yeniden yazımda bu çıktılar birebir karşılaştırma ölçütüdür.

**Örnek 1 — temel yazdırma, f-dize, koşul**

```pars
# merhaba.pars
isim = "PARS"
yaş = 3
yaz(f"Merhaba, {isim}! {yaş} yaşındasın.")
eğer yaş >= 18:
    yaz("Yetişkin")
yoksa yaş >= 13:
    yaz("Genç")
değilse:
    yaz("Çocuk")
```

Çıktı:

```text
Merhaba, PARS! 3 yaşındasın.
Çocuk
```

`pars -çevir merhaba.pars` çıktısı (çevirici görünürlüğü):

```text
   1 │ # merhaba.pars
   2 │ isim = "PARS"
   3 │ yaş = 3
   4 │ yaz(f"Merhaba, {isim}! {yaş} yaşındasın.")
   5 │ eğer yaş >= 18:                             →  if yaş >= 18:
   6 │     yaz("Yetişkin")
   7 │ yoksa yaş >= 13:                            →  elif yaş >= 13:
   8 │     yaz("Genç")
   9 │ değilse:                                    →  else:
  10 │     yaz("Çocuk")
```

**Örnek 2 — fonksiyon, özyineleme, liste kavrayışı, aralık**

```pars
# dongu.pars
fonksiyon faktoriyel(n):
    eğer n <= 1:
        döndür 1
    döndür n * faktoriyel(n - 1)

kareler = [x ** 2 için x içinde aralık(1, 6)]
yaz("Kareler:", kareler)
için i içinde aralık(1, 4):
    yaz(f"{i}! = {faktoriyel(i)}")
yaz("Toplam:", toplam(kareler))
```

Çıktı:

```text
Kareler: [1, 4, 9, 16, 25]
1! = 1
2! = 2
3! = 6
Toplam: 55
```

**Örnek 3 — sınıf, istisna, Türkçe hata adları**

```pars
# sinif.pars
sınıf Hesap:
    fonksiyon __init__(öz, bakiye: int = 0):
        öz.bakiye = bakiye

    fonksiyon çek(öz, miktar: int):
        eğer miktar > öz.bakiye:
            yükselt DeğerHatası("Yetersiz bakiye")
        öz.bakiye -= miktar
        döndür öz.bakiye

hesap = Hesap(100)
yaz(hesap.çek(30))
dene:
    hesap.çek(1000)
hariç DeğerHatası olarak h:
    yaz(f"Hata yakalandı: {h}")
```

Çıktı:

```text
70
Hata yakalandı: Yetersiz bakiye
```

**Örnek 4 — standart kütüphane**

```pars
# standart.pars
sayılar = [12, 7, 3, 21, 8]
yaz("Ortalama:", istatistik.ortalama(sayılar))
yaz("En sık:", koleksiyonlar.en_sik(["a", "b", "a", "c", "a"]))
yaz("Slug:", metin.slug("PARS Türkçe Dil"))
yaz("İlk 3:", liste.ilk(sayılar, 3))
kişi = {"ad": "Ayşe", "yaş": 30}
yaz("Anahtarlar:", kişi.anahtarlar())
```

Çıktı:

```text
Ortalama: 10.2
En sık: a
Slug: pars-turkce-dil
İlk 3: [12, 7, 3]
Anahtarlar: dict_keys(['ad', 'yaş'])
```

> Ek örnekler: `ornekler/` 33 program + `ornekler/cocuklar/` 10 `.kolay` dosyası. `ornekler/04_donguler.pars` ve `ornekler/11_liste_sozluk_kume.pars` girdi istemez; çıktıları deterministiktir.

### 4.5 `.kolay` modu

`.kolay` dosyaları `pars kolay.kolay` ile çalışır (`kolay.py`). Kurallar: parantez, tırnak ve iki nokta gerekmez; bloklar `son` ile kapanır; girinti otomatiktir. Desteklenen kalıplar: `yaz ...`, `oku ...`, `N kez tekrarla [değişken]`, `her X için liste`, `... yap` (fonksiyon), `eğer ...`, `yoksa ... ise`, `değilse`, `X = say oku ...`, `bekle ...`, `listele ...`.

```pars
# kolay.kolay
yaz Merhaba Dünya
isim = oku Adın ne?
yaz f"Hoş geldin {isim}"
5 kez tekrarla i
    yaz i
son
```

Standard girdiye `Ali` verildiğinde çıktı:

```text
Merhaba Dünya
Adın ne?Hoş geldin Ali
0
1
2
3
4
```

### 4.6 UTF-8 ve satır sonu kuralları

| Kural | Ayrıntı |
| --- | --- |
| Kaynak kodlama | UTF-8; BOM tolere edilir (`ceviri.py` baştaki `\ufeff`'i yok sayar) |
| Konsol | `kodlama.ortami_utf8_yap()`: stdin `strict`, stdout/stderr `replace`; tüm giriş noktalarında çağrılır |
| Dosya G/Ç | `açık()` metin modunda varsayılan UTF-8 (`esleme._utf8_acik`) |
| Satır sonu | `lf` (`.gitattributes`, `.editorconfig`); yalnız `.ps1` dosyaları `crlf` |
| parsc | Geçersiz UTF-8 reddedilir; `uzunluk()` kod noktası sayar (`uzunluk("şğİı")` = 4) |

---

## 5. Standart Kütüphane (34 Modül)

Kaynak: `pars/standart/` ve `yurutucu.py` `STANDART_MODULLER`. Her modül `içe_aktar <ad>` ile veya doğrudan ad alanında hazır gelir; ASCII takma adlar da kayıtlıdır.

| # | Modül | Tek satır görev |
| --- | --- | --- |
| 1 | `matematik` | Matematik, trigonometri, logaritma, asallık, kombinatorik |
| 2 | `istatistik` | Ortalama, medyan, varyans, korelasyon, regresyon |
| 3 | `metin` | Metin işlemleri, regex, slug, HTML kaçışı, benzerlik |
| 4 | `liste` | Liste/sözlük/küme yardımcıları, pencereler, parçalama |
| 5 | `ikili_arama` | bisect: sıralı listede arama ve ekleme |
| 6 | `oncelikli_kuyruk` | heapq: yığın/öncelikli kuyruk |
| 7 | `yinelenebilirler` | itertools: kombinasyon, permütasyon, zincir, birikimli |
| 8 | `fonksiyonel` | partial, reduce, lru_cache, boru, sarmalayıcılar |
| 9 | `dosya` | Dosya G/Ç, JSON, CSV |
| 10 | `yol` | pathlib: yol nesneleri ve dosya işlemleri |
| 11 | `zaman` | Tarih/saat, biçimlendirme, süre ölçümü, bekleme |
| 12 | `takvim` | Takvim, artık yıl, ay takvimi, gün adları |
| 13 | `sistem` | OS/sys/platform bilgileri |
| 14 | `isletim` / `işletim` | os: dizin, ortam, dosya gezme |
| 15 | `islemci` | operator: topla, çıkar, çarp, böl, karşılaştırma |
| 16 | `surec` / `süreç` | subprocess: güvenli komut çalıştırma |
| 17 | `iplik` | threading, kuyruk, thread/process havuzu |
| 18 | `gunluk` / `günlük` | logging: seviyeli günlük sistemi |
| 19 | `rastgele` | random/secrets: rastgele üretim |
| 20 | `sifreleme` / `şifreleme` | hashlib, hmac, base64, UUID |
| 21 | `sikistirma` / `sıkıştırma` | gzip, zlib, zip, tar arşivleri |
| 22 | `sayi` / `sayı` | Decimal, Fraction, kesin hesaplama |
| 23 | `kesir` | fractions: kesir oluşturma ve işlemler |
| 24 | `ondalik` / `ondalık` | decimal: ondalık hassasiyet ayarı |
| 25 | `karmasik` / `karmaşık` | cmath: karmaşık kök, faz açısı, kutupsal |
| 26 | `kopya` | Sığ/derin kopya, yedek/geri yükleme |
| 27 | `veri` | JSON/CSV/pickle/base64 |
| 28 | `veri_siniflari` / `veri_sınıfları` | dataclasses |
| 29 | `ag` / `ağ` | HTTP GET/POST/PUT/DELETE, JSON alma |
| 30 | `veritabani` / `veritabanı` | SQLite sarmalayıcı |
| 31 | `arguman` / `argüman` | argparse |
| 32 | `deneme` | unittest tabanlı deneme çerçevesi |
| 33 | `kopru` / `köprü` | Python kütüphanelerini PARS'a uyarlar |
| 34 | `koleksiyonlar` | Counter, deque, namedtuple, ChainMap |

> Ayrıntılı fonksiyon listeleri: [STANDART_KUTUPHANE.md](STANDART_KUTUPHANE.md).

## 6. CLI Şartnamesi

### 6.1 Komut tablosu

Gerçek `pars --yardım` metninin özeti (`pars/cli/komutlar.py`):

| Komut | Açıklama |
| --- | --- |
| `pars <dosya.pars>` | `.pars` (ve eski `.prs`) dosyasını çalıştırır |
| `pars <dosya.kolay>` | Kolay PARS dosyasını çalıştırır |
| `pars <dosya.py>` | Python dosyasını `parspy` gibi çalıştırır |
| `pars --giriş` / `-g` / `--repl` | Etkileşimli mod (REPL) |
| `pars -çevir <dosya.pars>` | Python karşılığını gösterir |
| `pars göster <dosya.pars>` / `-p` | Çalıştırır + üretilen Python kodunu gösterir |
| `pars -kontrol <dosya.pars>` | Sözdizimi kontrolü |
| `pars --denetle <dosya.pars>` | AST + anlambilim + tip denetimi (kodu çalıştırmaz) |
| `pars derle <dosya.pars>` | Python (`.py`) dosyasına derler |
| `pars derle <dosya.pars> --native [-o çıktı]` | parsc + C derleyicisi/WSL ile native ikili üretir |
| `pars köprü <modül>` | Python kütüphanesini PARS'a uyarlar (`ara`, `dışa`, `doğrula` alt komutları) |
| `pars --sürüm` | Sürüm bilgisi (isteğe bağlı yeni sürüm bildirimi) |
| `pars yeni <proje_adı> [--kutuphane]` | Yeni proje/kütüphane iskeleti |
| `pars çalıştır <komut>` | Sistem komutu çalıştırır (kabuk yok) |
| `pars güncelle [--kontrol-et]` | PARS'ın kendisini günceller |
| `pars paket ...` | `parskur`'a devreder |
| `pars python ...` | `parspy`'ye devreder |

Geri uyumluluk takma adları: `-cevir`, `--version`, `--help`, `--repl`, `-p`, `parspip`, `parspy` çalışmaya devam eder.

### 6.2 `parskur` / `parspip` ve `parspy` / `parskopru`

- **`parskur` (takma ad `parspip`)**: pip tabanlı Türkçe paket yöneticisi. Alt komutlar: `yükle` (`kur`), `kaldır` (`sil`), `güncelle` (`yenile`), `yayınla`, `indeks`, `listele [--eski]`, `göster`, `dışa`, `içe`, `ara`. Paket çözümlemesini kendisi yazmaz; `python -m pip` çağırır ve Türkçe çıktı üretir. Özel indeks: `PARS_INDEKS_URL`, `PARS_INDEKS_EK_URL`; yayınlama: `PARS_DEPO_KULLANICI`, `PARS_DEPO_SIFRE`.
- **`parspy`**: `python` yerine PARS markalı çalıştırıcı: `parspy dosya.py`, `parspy -c "print(1)"`, `parspy -m http.server`, etkileşimli konsol.
- **`parskopru`**: ayrı giriş noktası; `pars köprü` ile aynı işi yapar (`pars` yönlendiricisi `parskopru` adını alt komut olarak tanımaz).

### 6.3 `pars güncelle` davranışı

`pars/cli/guncelleme.py`:

- PyPI JSON API'si (`https://pypi.org/pypi/<paket>/json`) yalnızca HTTPS ile sorgulanır.
- Yeni sürüm yoksa: "En güncel sürümdesiniz" ve çıkış kodu 0.
- `--kontrol-et`: yeni sürüm olsa bile yalnızca bildirir, kurmaz (0).
- Uygulama modu: `[sys.executable, "-m", "pip", "install", "--upgrade", <paket>]` çalıştırılır; pip'in çıkış kodu döner.
- Çevrimdışı: `--kontrol-et` ile 0, uygulama modunda 1.
- Editable (geliştirme) kurulumda otomatik yükseltme yapılmaz; uyarı verilip 1 döner.
- `PARS_GUNCELLEME_KONTROLU=1` ise `pars --sürüm` yeni sürüm bildirimi ekler.

`parskur güncelle` PARS paketlerini, `pars güncelle` ise dilin kendisini günceller; bu ayrım yardım metnindedir.

### 6.4 `--denetle` çıkış kodları

| Durum | Çıkış kodu | Örnek |
| --- | --- | --- |
| Temiz | 0 | `python -m pars --denetle testler/denetim_temiz.pars` |
| Hata var | 1 | `python -m pars --denetle testler/denetim_hatali.pars` |
| Dosya adı verilmedi | 2 | `python -m pars --denetle` |

Gerçek çıktı (temiz):

```text
PARS Type Checker

Denetim tamamlandı.
0 hata, 0 uyarı.
```

Gerçek çıktı (hatalı; çıkış kodu 1):

```text
PARS Type Checker
[HATA] satır 2, sütun 5: 'tanimlanmamis' adı tanımlanmamış.
[HATA] Tip Hatası (TypeMismatch): satır 1, sütun 1: anotasyona uymayan değer atanıyor.
  Beklenen: tam sayı
  Bulunan: metin

Denetim tamamlandı.
2 hata, 0 uyarı.
```

CI bu iki dosyayı kalite kapısı olarak kullanır: temiz örnek başarılı, hatalı örnek başarısız olmalıdır (`.github/workflows/test.yml`).

---

## 7. parsc Özeti

Kaynak: [PARSC_C11_DERLEYICI.md](PARSC_C11_DERLEYICI.md), `parsc/`.

`parsc/`, PARS kaynağını C11'e çeviren bağımsız bir derleyici çekirdeğidir (lexer → parser/AST → codegen → C11 → isteğe bağlı ikili). Python yorumlayıcısına ihtiyaç duymaz.

### 7.1 Desteklenen sözdizimi

- Tam sayı ve ondalıklı sabitler, çift tırnaklı metinler
- Değişken atama; aritmetik `+ - * / %` (parantezli); `%` Python semantiği izler (sonuç bölenin işaretini alır)
- Karşılaştırma (`== != < > <= >=`) ve mantıksal (`ve`, `veya`, `değil`)
- `yaz(...)` (çoklu argüman boşlukla ayrılır)
- `eğer`/`değilse`, `iken`, `için x içinde <liste|aralık(n)>`, `kes`/`devam`
- `fonksiyon ...` ve `döndür`
- Liste (`[...]`, indeksleme, `.ekle`, `uzunluk`), sözlük (`{...}`, anahtarla indeksleme, yineleme), küme (`{...}`, `.ekle`, `uzunluk`)
- Metin birleştirme ve `uzunluk(metin)` (kod noktası sayar; geçersiz UTF-8 reddedilir)
- `aralık(n)`, `aralık(baş, bitiş)`, `aralık(baş, bitiş, adım)`; parametreler tam sayı olmalı
- `genel ad[, ad2]`, `#` yorumları, 4 boşluklu girinti

### 7.2 Henüz desteklenmeyen

Sınıf/nesne, `içe_aktar`, f-dizeleri, `yoksa`, `dene/hariç`, `girdi` ve çok satırlı blok içeren gelişmiş ifadeler.

> Not: 1.0.6'ya ertelenen parsc eşliği maddeleri §10.3'tedir.

### 7.3 Derleme ve çalıştırma

```bash
# parsc'nin kendisini derle
gcc -std=c11 -Wall -Wextra -Werror parsc/*.c -o parsc

# PARS'tan C üret (yalnızca C kodu)
./parsc girdi.pars -o cikti.c

# PARS'tan doğrudan ikili üret (sistemdeki C derleyicisiyle)
./parsc girdi.pars -o program

# PARS CLI üzerinden native derleme
pars derle ornekler/native_c11_ornek.pars --native -o program
```

`-o` hedefi `.c` ile bitiyorsa C kodu yazılır; aksi halde C derleyicisi (sırayla `cc`, `gcc`, `clang`, `zig cc`, `cl`) çağrılır.

Windows'ta yerel C derleyicisi yoksa WSL dağıtımındaki (`pars-ubuntu`) `gcc` kullanılır; bu durumda üretilen ikili Linux ELF olur ve `wsl -d pars-ubuntu -e ./program` ile çalıştırılır. Yerel derleyici arayış sırası: `PATH` (`cc`, `gcc`, `clang`, `cl`, `zig`) → MinGW-w64 yaygın konumları → MSVC (`vswhere` + `vcvars64.bat`). parsc ikilisi `%TEMP%\pars-parsc-onbellek` altında, kaynak SHA-256 özeti + araç zinciri etiketiyle önbelleklenir; pytest sırasında önbellek kapalıdır.

### 7.4 Sınırlar

Derinlik sınırları (parser 256, codegen 4096, iç içe liste yazdırma 256) aşıldığında çökme yerine Türkçe hata üretilir. Bellek hataları `parsc: bellek yetersiz` ile bildirilir.

## 8. Yeniden Yazım Yol Haritası

Araç, aşağıdaki fazları **sırayla** uygulamalı; her fazın sonunda kanıt komutu çalıştırılmadan sonraki faza geçilmemeli.

### 8.1 Faz özeti

| Faz | Ad | Ana çıktı | Bitiş kanıtı |
| --- | --- | --- | --- |
| 1 | İskelet + paketleme | `pyproject.toml`, `pars/__init__.py`, `__main__.py`, `cli/` iskeleti, `kodlama.py` | `python -m pars --sürüm` → `PARS v1.0.5` |
| 2 | Token çevirici | `tokenizer.py`, `esleme.py`, `ceviri.py` | `pars -çevir merhaba.pars` doğru; `pars merhaba.pars` çalışır |
| 3 | Yürütücü + eşleme | `yurutucu.py`, `metot_koprusu.py`, `hatalar.py`, `ice_aktarma.py` | §4.4 Örnek 2/3 çıktıları birebir |
| 4 | Standart kütüphane | `pars/standart/` 34 modül | Her modülü içe aktaran smoke test; §4.4 Örnek 4 |
| 5 | CLI + REPL | `cli/komutlar.py`, `repl.py`, `kolay.py` | `pars --yardım`, `-kontrol`, `göster`, `.yardim` |
| 6 | Paket yöneticisi | `cli/paket.py`, `paket-indeksi/` | `parskur listele` (pip list), `parskur indeks` |
| 7 | Testler + kalite | `testler/` | `pytest`, `flake8`, `mypy`, kapsam eşiği |
| 8 | (İsteğe bağlı) Gölge hat | `sozdizimi/`, `anlambilim/`, `tipler/`, `--denetle` | `--denetle` temiz=0, hatalı=1 |
| 9 | parsc | `parsc/` C11 | `gcc -std=c11 -Wall -Wextra -Werror parsc/*.c -o parsc` + örnek çıktı |
| 10 | web/vscode | `web/`, `vscode-uzantisi/` | `pnpm build`; uzantı paketleme |

### 8.2 Fazların ayrıntısı

**Faz 1 — İskelet ve paketleme**
Teslim: `pyproject.toml` (ad `pars-turkce-dil`, `requires-python = ">=3.10"`, MIT, giriş noktaları), `pars/__init__.py` (`__version__ = "1.0.5"` tek kaynak), `pars/__main__.py`, `pars/cli/` boş yönlendirici, `pars/cekirdek/kodlama.py`.
Kanıt: `pip install -e .` ve `python -m pars --sürüm` → `PARS v1.0.5`.
Geçiş: Sürüm tek yerden okunuyor; `--yardım` metni yazdırılabiliyor.

**Faz 2 — Token çevirici**
Teslim: kayıpsız `tokenize()`; `KELIME_ESLEME`, `PARS_ISTISNALAR`, `METOT_ESLEME`; `cevir()` (f-dize alt ifadeleri, BOM temizliği, nokta sonrası kural); `cevir_ve_goster()`, `syntax_kontrol()`.
Kanıt: §4.4 Örnek 1'in çıktısı ve `-çevir` tablosu; `python -m pars -kontrol merhaba.pars` → `Sözdizimi doğru.`
Geçiş: String/yorum bozulmadan; satır sayısı korunuyor.

**Faz 3 — Yürütücü ve eşleme**
Teslim: `PARS_BUILTINS` (`yaz`, `girdial`, `aralık`, `uzunluk`...), ad alanı kurulumu, `compile`/`exec`, Türkçe hata gösterimi, metot köprüsü AST dönüşümü, `.pars` içe aktarma kancası.
Kanıt: §4.4 Örnek 2 ve 3 birebir; `dene/hariç` hatası yakalanıyor; bir `.pars` dosyası başka bir `.pars` dosyasını içe aktarıyor.
Geçiş: `yaz(doğru, yok)` → `doğru yok`; istisnalar Türkçe adla gösteriliyor.

**Faz 4 — Standart kütüphane**
Teslim: §5'teki 34 modül (her biri gerçek bir görevle), `STANDART_MODULLER` kaydı, ASCII takma ad kaydı.
Kanıt: her modülü içe aktaran smoke test; §4.4 Örnek 4 çıktısı.
Geçiş: `içe_aktar matematik` ve `matematik.PI` aynı nesneye gidiyor; `liste()` hem built-in hem modül olarak çalışıyor.

**Faz 5 — CLI ve REPL**
Teslim: §6.1'deki yönlendirici, `--denetle` hariç tüm komutlar, REPL özel komutları, `.kolay` çalıştırma, `-g`/`--giriş`.
Kanıt: `pars --yardım`, `pars göster dosya.pars`, `pars -g` (elle), `.yardim`.
Geçiş: Bilinmeyen komut Türkçe hata + çıkış kodu 1 veriyor.

**Faz 6 — Paket yöneticisi**
Teslim: `parskur`/`parspip` alt komutları, indeks ayarları, `pars güncelle` (yalnız HTTPS, editable koruması), `parspy`, `parskopru`.
Kanıt: `parskur listele` ve `parskur --sürüm` → `parskur (PARS 1.0.5)`; `python -m pars python -c "print(1)"` → `1`.
Geçiş: `pars güncelle --kontrol-et` çevrimdışında 0 ile dönüyor.

**Faz 7 — Testler ve kalite**
Teslim: birim + regresyon + differential testleri (`diferansiyel_altyapisi.py`), `denetim_temiz.pars`/`denetim_hatali.pars`, CI iş akışları.
Kanıt: §9.1'deki komutlar.
Geçiş: Kapsam eşiği geçiliyor ve `--denetle` kalite kapıları doğru yönde davranıyor.

**Faz 8 (isteğe bağlı) — Gölge AST, anlambilim, tip**
Teslim: `sozdizimi/` parser + düğümler + `ParserHatasi`; `anlambilim/` kapsam/sembol; `tipler/` tür modeli + denetleyici; `--denetle` bağlantısı.
Kanıt: `parse_ast("x = 1\n")`; `analiz_et(...)`; `tip_analiz_et('x: tam_sayı = 1\n')`; `--denetle` 0/1.
Geçiş: Bu hat çalışma zamanını DEĞİŞTİRMİYOR (regresyon testleri bunu kanıtlıyor).

**Faz 9 — parsc**
Teslim: lexer/parser/codegen/main; `aralık`, liste/sözlük/küme, fonksiyon, `genel`, Türkçe hatalar.
Kanıt: §7.3'teki gcc komutu + `ornekler/native_c11_ornek.pars` çıktısı (örneğin `5! = 120`).
Geçiş: Python arka ucu ↔ parsc differential testleri (ortak alt küme) geçiyor.

**Faz 10 — web ve VS Code**
Teslim: `web/` Astro + Starlight içerik ve `vscode-uzantisi/` dil bilgisi/renklendirme.
Kanıt: `pnpm build` (`web/`), uzantı paketleme.
Geçiş: Site derleniyor ve bağlantı kontrolü temiz.

---

## 9. Test ve Kabul Ölçütleri

### 9.1 Pilot test komutları

Depo kökünde çalıştırılır (Windows/pwsh; D: sürücüsü):

```bash
# Tam test paketi
python -m pytest -q

# Kapsam eşiği (CI ile aynı kapı)
python -m pytest -q --cov=pars --cov-fail-under=84

# Stil ve tip
python -m flake8 pars/ testler/ --max-line-length=100 --extend-ignore=E501,W503,E241
python -m mypy pars/ --ignore-missing-imports

# Denetim kalite kapıları (0 / 1 çıkış kodu)
python -m pars --denetle testler/denetim_temiz.pars
python -m pars --denetle testler/denetim_hatali.pars
```

Not: `pytest` ayarları `pyproject.toml` içindedir (`testpaths = ["testler"]`, `addopts = "-v --tb=short"`).

### 9.2 Hedef sayılar

| Ölçüt | Hedef | 1.0.5 gerçekleşen |
| --- | --- | --- |
| Tam test paketi | Tümü geçmeli | **1826 passed** (bu makine, Python 3.12.10; 1.0.5 kalite koşusunda 1789) |
| Kapsam | **>= %84** (CI eşiği) | **%91,63** |
| flake8 | 0 hata | 0 |
| mypy | 0 hata | 0 (75 dosya) |
| AST differential | 278 senaryo; MATCH **234** | 278: MATCH 234, ERROR_DIFFERENCE 25, RUNTIME_DIFFERENCE 13, SEMANTIC_DIFFERENCE 4, AST_ONLY 1, NOT_COMPARABLE 1 |
| Tip differential | 21 senaryo | 21 |
| `--denetle` temiz / hatalı | 0 / 1 | 0 / 1 (doğrulandı) |

> Test sayısı Python sürümüne göre değişebilir: differential beklentileri `sys.version_info`'ya göre uyarlanır (ör. `dene-yildiz` 3.11+). CI matrisi 3.10–3.15'tir.

### 9.3 Örnek çıktı karşılaştırmaları

§4.4'teki dört örnek birebir karşılaştırılır. Kritik satırlar:

| Örnek | Beklenen kritik satır |
| --- | --- |
| 1 | `Merhaba, PARS! 3 yaşındasın.` / `Çocuk` |
| 2 | `Kareler: [1, 4, 9, 16, 25]` / `Toplam: 55` |
| 3 | `70` / `Hata yakalandı: Yetersiz bakiye` |
| 4 | `Ortalama: 10.2` / `En sık: a` / `Slug: pars-turkce-dil` |

Ek karşılaştırma: `python -m pars ornekler/04_donguler.pars` ve `ornekler/11_liste_sozluk_kume.pars` çıktıları deterministiktir; araç bunları birebir üretmelidir.

### 9.4 YZ'yı puanlamak için önerilen görev seti

| Zorluk | Görev | Neye bakar |
| --- | --- | --- |
| **Kolay** | (K1) `yaz` + değişken + f-dize + `eğer/yoksa/değilse` içeren 10 satırlık programı yazdır ve `-çevir` çıktısını da üret. | Anahtar kelime eşlemesi, satır koruma, çıktı doğruluğu |
| **Kolay** | (K2) `aralık` döngüsü, liste kavrayışı ve `toplam` ile 20 satırlık program; çıktıyı çalıştırıp göster. | Temel yürütücü, yerleşikler |
| **Orta** | (M1) `pars/standart/`'a yeni bir fonksiyon ekle (ör. `liste.py`'ye `ikiser_ikiser`), Türkçe docstring + test yaz. | Mevcut stile uyum, test disiplini |
| **Orta** | (M2) `esleme.py`'ye yeni bir anahtar kelime eşlemesi ekle ve hem Türkçe hem ASCII biçimi için test yaz. | Tokenizer/çevirici etkisini anlama |
| **Orta** | (M3) CLI'ye yeni bir alt komut ekle (`pars örnekle` gibi) ve `--yardım` metnini güncelle. | CLI mimarisi, geriye uyumluluk |
| **Zor** | (Z1) Gölge parser'da bir dilim uygula (ör. yeni bir deyim düğümü: parser + AST düğümü + anlambilim + test). | Katmanlı mimari, AST/tip disiplini |
| **Zor** | (Z2) parsc'ye bir özellik ekle (ör. metin indeksleme) ve C11 testini güncelle. | C bilgisi, bellek modeli, differential |
| **Zor** | (Z3) Bir hata iletisini iyileştir: yanlış satır gösterimini düzelt, regresyon testi ekle. | Hata ayıklama, test kapsamı |

Her görevde araçtan istenecekler: (1) kısa analiz, (2) kod, (3) çalıştırılmış kanıt (komut + çıktı), (4) değişen dosyalar listesi.

### 9.5 Puanlama rubriği

Öncelik sırası: **doğruluk > geriye dönük uyumluluk > test kapsamı > performans**.

| Boyut | Ağırlık | 0–5 puan ölçütü |
| --- | --- | --- |
| **Doğruluk** | ×4 | 5: örnek çıktılar birebir; 3: ana davranış doğru, kenar durumda sapma; 0: çalışmıyor/yanlış çıktı |
| **Geriye dönük uyumluluk** | ×3 | 5: mevcut testlerin hiçbiri kırılmadı ve eski takma adlar korunuyor; 3: küçük kırılma; 0: temel davranış değişti |
| **Test kapsamı** | ×2 | 5: yeni davranış için test var, kapsam eşiği korunuyor; 3: kısmi test; 0: testsiz |
| **Performans** | ×1 | 5: çeviri/yürütme makul sürede; 3: belirgin yavaşlama; 0: kullanılamaz |

Ağırlıklı toplam: `(doğruluk×4 + uyumluluk×3 + kapsam×2 + performans×1) / 10` → 0–5 arası tek puan.

Ek ceza: uydurma çıktı, sahte test başarısı veya doğrulanmamış iddia → otomatik 0 (dürüstlük kuralı, §10).

---

## 10. Kurallar ve Kısıtlar

### 10.1 Genel kurallar

- **Temiz Türkçe:** Kod yorumları, docstring'ler, hata mesajları ve dokümanlar Türkçedir. Teknik terim gerekirse parantez içinde İngilizcesi verilir.
- **Sürüm kuralı:** `pars/__init__.py` `__version__` tek kaynaktır. Son bileşen 0–9 aralığında 1 artar: `1.0.5 → 1.0.6 → ... → 1.0.9 → 1.1.0`; `1.9.9 → 2.0.0`. `1.0.10` veya `1.10.0` diye bir sürüm YOKTUR ([SURUM_POLITIKASI.md](SURUM_POLITIKASI.md)). Her sürüm için `CHANGELOG.md` girişi ve GitHub Release gerekir; yayınlanmış etiket taşınmaz.
- **Kodlama ve satır sonu:** UTF-8; `lf` satır sonu; 4 boşluk girinti (`.editorconfig`).
- **Geriye dönük uyumluluk:** Eski/İngilizce takma adlar (`--version`, `--help`, `--repl`, `-p`, `parspip`, `parspy`), `.prs` uzantısı ve ASCII anahtar kelimeler korunur.
- **Mock/sahte başarı yasağı:** Testi geçirmek için davranışı taklit etme, beklenen çıktıyı sabit yazma, başarısız testi silme veya `skip` ile gizleme. Bir şeyi doğrulayamıyorsan "doğrulamadım" yaz.
- **Commit/push/tag yalnızca açık talimatla.** Bu belgenin üretildiği görevde bile commit yapılmadı.
- **Gizlilik:** `.opencode/` ajan tanımları ve `AGENTS.md` yalnızca yereldir (`.git/info/exclude`). `.gitignore` değiştirilmez; bu dosyalar repoya eklenmez.
- **Bağımlılık disiplini:** Çalışma zamanında yalnızca Python standart kütüphanesi; geliştirme araçları `[project.optional-dependencies].dev` altında.
- **Kaynak önceliği:** Kod > testler > doküman. Belgeler bayat olabilir; çelişkide kodu ve testi esas al.

### 10.2 Bilinen sınırlamalar

- Gölge AST/anlambilim/tip hattı çalışma zamanına bağlı değildir; normal yürütme çeviriciyi kullanır. Tip denetimi deneyseldir ve kademelidir (anotasyon olmayan yerde hata üretmemeye çalışır).
- parsc tam dil değildir: sınıf/nesne, `içe_aktar`, f-dizeleri, `yoksa`, `dene/hariç`, `girdi` ve gelişmiş çok satırlı ifadeler yoktur (§7.2).
- Windows'ta yerel C derleyicisi yoksa `--native` çıktısı WSL altında çalışan ELF ikilisidir.
- `pars` yönlendiricisi `parskopru` adını alt komut olarak tanımaz; `pars köprü` veya doğrudan `parskopru` kullanılır.
- Bazı dokümanlar bayattır: `KURULUM.md` (pars-lang URL'si, v1.0.1 çıktısı), `AST_DIFERANSIYEL_TEST_MIMARISI.md` (266 senaryo), `PYTHON_SOZDIZIMI_KAPSAMI.md` (1.0.3 notu), `SURUM_1.0.5_PLANI.md` (yayın durumu).
- CLI yardım metninde `parsdil.com` adresi geçer; kanonik adres GitHub deposu ve PyPI sayfasıdır.

### 10.3 1.0.6'ya ertelenen işler

Kaynak: [SURUM_1.0.5_PLANI.md](SURUM_1.0.5_PLANI.md) (D ve E dilimleri). Bunlar 1.0.5'te YOKTUR; yeniden yazımda "henüz yok" olarak ele alınmalı, yapılmış gibi gösterilmemelidir.

- **Tip kapanışı:** `**kwargs: P.kwargs` çıkarımının güçlendirilmesi; genel amaçlı kısıt çözücü (constraint solver); dekoratör uygulamasının fonksiyon adını yeniden bağlamasının modellenmesi; differential tip analizinde ERROR_DIFFERENCE sayısının azaltılması.
- **parsc eşliği:** f-dizeleri, `yoksa`, `dene/hariç` desteği; indeksleme genişletmeleri.

## 11. Sık Hatalar / Tuzaklar

1. **Anotasyonların çalışma zamanında değerlendirilmesi.** `list[T]` ve `X | Y` Python 3.10'da çalışır ama PEP 695 (`def f[T]()`, `type X = ...`) yalnızca 3.12+ sözdizimidir. 3.10 tabanında bu sözdizimini üretme; gerekirse `from __future__ import annotations` kullan. Differential beklentileri Python sürümüne göre uyarlanmalıdır (`sys.version_info`; ör. `dene-yildiz` 3.11+), yoksa testler sürüme göre kırılır.
2. **Windows konsolu cp1254 tuzağı.** Türkçe karakterler yanlış kodlamayla mojibake olur (`ç` → `�`). Çözüm: tüm giriş noktalarında `kodlama.ortami_utf8_yap()`; dosya okuma/yazmada açıkça `encoding='utf-8'`. Bu belge hazırlanırken PowerShell'in kendi `echo` çıktısı bile bozuldu; PARS çıktısı bozulmadı çünkü yardımcıyı kullanıyor.
3. **Satır sonu karmaşası.** `.gitattributes` ve `.editorconfig` `lf` ister (yalnız `.ps1` `crlf`). Windows'ta CRLF karışırsa diff şişer ve tokenizer'ın satır mantığı etkilenebilir.
4. **`süper` eşlemesini atlamak.** `süper` → `super` zorunludur; aksi halde sıfır argümanlı `süper()` için derleyici `__class__` hücresi oluşturmaz ve `super(): __class__ cell not found` hatası alınır.
5. **`liste` ve `karmaşık` çift rolü.** Bunlar hem yerleşik dönüştürücü hem standart modüldür (`_CagrilabilirModul`). Modül özniteliği beklerken built-in davranışıyla karıştırma.
6. **Modül fonksiyonu adı ile metot eşlemesi çakışması.** `liste.anahtarlar(kişi)` yazarsan çevirici `anahtarlar` → `keys` yapar (parantezli çağrı), modülde `keys` yoktur ve Nitelik Hatası alınır. Çözüm: çakışmayan modül fonksiyonu seç (`liste.ilk`) veya nesne metodunu kullan (`kişi.anahtarlar()`).
7. **Tokenizer'ın kayıpsızlığını bozmak.** `''.join(metin for _, metin in tokenize(kod)) == kod` değişmezi korunmalı; aksi halde string ve yorum içerikleri bozulur. `testler/test_tokenizer.py` bunu bekçiler.
8. **f-dizelerini naif işlemek.** `{{`/`}}` kaçışları, `{x=}` hata ayıklama biçimi, `!r` dönüşümü ve `:>10` biçim belirteci korunmalı; yalnızca ifade kısmı çevrilmeli. Basit regex veya `str.replace` bunları bozar.
9. **`ekle` istisnası.** `ekle` statik olarak çevrilmez; çalışma zamanı köprüsü (`__pars_metot__`) nesnede `ekle` varsa onu, yoksa `append`i dener. Bu yüzden `sözlük.ekle` gibi çağrılar da güvenlidir.
10. **`tomllib` yalnızca 3.11+.** 3.10'da `ImportError` yakalanmalı (`guncelleme.py` böyle yapar); sürüm metni çözümlemesi buna hazır olmalı.
11. **WSL çıktısı UTF-16.** `wsl -l -q` Windows'ta NUL baytlı UTF-16 döndürebilir; `_wsl_ciktisini_coz()` olmadan dağıtım adı bozulur.
12. **parsc'nin Python semantiği.** `%` bölenin işaretini alır (`-7 % 2` → `1`), `aralık()` tam sayı parametre ister, `uzunluk()` kod noktası sayar. Bunları C'de naif uygulamak yanlış sonuç verir.
13. **Gölge hattı çalışma zamanı sanmak.** `--denetle` kodu çalıştırmaz; yalnız analiz eder. Bir çıktı doğrulaması için `pars dosya.pars` gerekir.
14. **`pars parskopru` denemek.** Böyle bir alt komut yoktur; `pars köprü <modül>` veya ayrı `parskopru` girişi kullanılır.
15. **Windows'ta native çıktıyı çalıştıramamak.** WSL ile üretilen ikili ELF'tir; Windows'ta doğrudan çalışmaz: `wsl -d pars-ubuntu -e ./program`.

## Kaynaklar

| Belge | Yol |
| --- | --- |
| Sözdizimi rehberi | [SOZDIZIMI_REHBERI.md](SOZDIZIMI_REHBERI.md) |
| Standart kütüphane | [STANDART_KUTUPHANE.md](STANDART_KUTUPHANE.md) |
| Yerleşik fonksiyonlar | [BUILTIN_FONKSIYONLAR.md](BUILTIN_FONKSIYONLAR.md) |
| parsc derleyicisi | [PARSC_C11_DERLEYICI.md](PARSC_C11_DERLEYICI.md) |
| Sürüm politikası | [SURUM_POLITIKASI.md](SURUM_POLITIKASI.md) |
| 1.0.5 planı ve ertelenenler | [SURUM_1.0.5_PLANI.md](SURUM_1.0.5_PLANI.md) |
| AST mimarisi | [AST_MIMARISI.md](AST_MIMARISI.md) |
| Anlambilim mimarisi | [ANLAMBILIM_MIMARISI.md](ANLAMBILIM_MIMARISI.md) |
| Tip sistemi | [TIP_SISTEMI_MIMARISI.md](TIP_SISTEMI_MIMARISI.md) |
| AST differential | [AST_DIFERANSIYEL_TEST_MIMARISI.md](AST_DIFERANSIYEL_TEST_MIMARISI.md) |
| Python sözdizimi kapsamı | [PYTHON_SOZDIZIMI_KAPSAMI.md](PYTHON_SOZDIZIMI_KAPSAMI.md) |
| Kurulum | [KURULUM.md](KURULUM.md) |
| Eski proje promptu (1.0.0) | [../PARS_PROJE_PROMPTU.md](../PARS_PROJE_PROMPTU.md) |
| README | [../README.md](../README.md) |
| Değişiklik günlüğü | [../CHANGELOG.md](../CHANGELOG.md) |
| LLM başvurusu | [../pars.md](../pars.md) |
