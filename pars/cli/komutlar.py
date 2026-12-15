"""
PARS CLI Komutları
------------------
Komut satırı arayüzü.

Kullanım:
  pars <dosya.pars>          → .pars dosyası çalıştır
  pars <dosya.prs>           → Eski .prs dosyası çalıştır (uyumluluk)
  pars <dosya.kolay>         → Kolay PARS dosyası çalıştır
  pars <dosya.py>            → Python dosyası çalıştır (parspy gibi)
  pars -g                    → Etkileşimli mod (REPL)
  pars -çevir <dosya.pars>   → Python karşılığını göster
  pars -p <dosya.pars>       → Çalıştır + Python kodunu göster
  pars -kontrol <dosya.pars> → Sözdizimi kontrolü
  pars derle <dosya.pars>    → .py dosyasına derle
  pars köprü <modül>         → Python kütüphanesini PARS'a uyarla
  pars -s / --sürüm          → Versiyon bilgisi
  pars paket ...             → Paket yönetimi (parskur / parspip)
  pars python ...            → Python modu (parspy)
  pars yeni <proje_adı>      → Yeni proje iskeleti oluştur (--kutuphane ile kütüphane)
  pars çalıştır <komut>      → Sistem komutu çalıştır
"""

import argparse
import hashlib
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from pars import __version__
from pars.cekirdek import kodlama
from pars.cekirdek.ceviri import cevir, cevir_ve_goster, syntax_kontrol
from pars.cekirdek.yurutucu import calistir
from pars.cekirdek.repl import repl_baslat
from pars.cekirdek.kolay import kolay_dosya_calistir

PARS_UZANTILARI = ('.pars', '.prs')
KOLAY_UZANTILARI = ('.kolay',)


def _dosya_oku(dosya_yolu: str) -> str:
    """Dosyayı UTF-8 ile oku."""
    with open(dosya_yolu, 'r', encoding='utf-8') as f:
        return f.read()


def _paket_adi(ad: str) -> str:
    """Kullanıcı adını ASCII Python paket adına çevir."""
    esleme = str.maketrans('çğıİöşüÇĞÖŞÜ', 'cgiiosuCGOSU')
    temiz = ad.translate(esleme).lower()
    temiz = ''.join(k if (k.isalnum() and k.isascii()) else '_' for k in temiz)
    return temiz.strip('_') or 'pars_paketi'


def _kutuphane_iskeleti(yol: Path, proje_adi: str) -> None:
    """Yayınlanabilir bir PARS kütüphanesi oluştur."""
    paket = _paket_adi(proje_adi)
    (yol / paket).mkdir(parents=True)
    (yol / 'testler').mkdir()

    (yol / paket / '__init__.py').write_text(
        f'"""{proje_adi} PARS paketi."""\n'
        f'import sys\n'
        f'from pathlib import Path\n\n'
        f'sys.path.insert(0, str(Path(__file__).resolve().parent))\n'
        f'try:\n'
        f'    from pars.cekirdek.ice_aktarma import kur\n'
        f'    kur()\n'
        f'except ImportError:\n'
        f'    pass\n',
        encoding='utf-8'
    )
    (yol / paket / '__init__.pars').write_text(
        f'# {proje_adi} - PARS kutuphanesi\n\n'
        f'fonksiyon selamla(isim: str = "Dünya") -> str:\n'
        f'    döndür f"Merhaba, {{isim}}!"\n\n'
        f'__tum__ = ["selamla"]\n',
        encoding='utf-8'
    )

    (yol / 'pyproject.toml').write_text(
        f'[build-system]\n'
        f'requires = ["setuptools>=77", "wheel"]\n'
        f'build-backend = "setuptools.build_meta"\n\n'
        f'[project]\n'
        f'name = "{paket.replace("_", "-")}"\n'
        f'version = "0.1.0"\n'
        f'description = "PARS ile yazılmış bir kütüphane."\n'
        f'readme = "README.md"\n'
        f'requires-python = ">=3.10"\n'
        f'license = "MIT"\n\n'
        f'[tool.setuptools]\n'
        f'packages = ["{paket}"]\n\n'
        f'[tool.setuptools.package-data]\n'
        f'"{paket}" = ["*.pars"]\n',
        encoding='utf-8'
    )

    (yol / 'testler' / f'test_{paket}.pars').write_text(
        f'# {proje_adi} testleri\n\n'
        f'den_aktar {paket} içe_aktar selamla\n\n'
        f'iddia selamla("PARS") == "Merhaba, PARS!"\n'
        f'yaz("Tüm testler geçti!")\n',
        encoding='utf-8'
    )

    (yol / 'README.md').write_text(
        f'# {proje_adi}\n\n'
        f'PARS ile yazılmış bir kütüphane.\n\n'
        f'## Kurulum\n\n'
        f'```bash\nparskur yükle {paket.replace("_", "-")}\n```\n\n'
        f'## Kullanım\n\n'
        f'```pars\n'
        f'den_aktar {paket} içe_aktar selamla\n'
        f'yaz(selamla("Dünya"))\n'
        f'```\n\n'
        f'## Geliştirme\n\n'
        f'```bash\npars testler/test_{paket}.pars\n```\n\n'
        f'## Yayınlama\n\n'
        f'```bash\nparskur yükle build twine\npython -m build\nparskur yayınla dist/*.whl\n```\n',
        encoding='utf-8'
    )

    (yol / '.gitignore').write_text(
        '__pycache__/\n*.pyc\n.pars_cache/\ndist/\nbuild/\n*.egg-info/\n',
        encoding='utf-8'
    )

    print(f'Kütüphane oluşturuldu: {proje_adi}/ (paket: {paket})')
    print(f'  cd {proje_adi}')
    print(f'  pars testler/test_{paket}.pars')
    print('  python -m build')


def _yeni_proje_olustur(proje_adi: str, kutuphane: bool = False) -> None:
    """Yeni PARS proje iskeleti oluştur."""
    yol = Path(proje_adi)
    if yol.exists():
        print(f'Hata: "{proje_adi}" dizini zaten var.', file=sys.stderr)
        sys.exit(1)

    if kutuphane:
        _kutuphane_iskeleti(yol, proje_adi)
        return

    yol.mkdir(parents=True)
    (yol / 'testler').mkdir()

    (yol / 'ana.pars').write_text(
        f'# {proje_adi} — PARS Projesi\n'
        f'# "Pars gibi hızlı. Türkçe gibi güzel."\n\n'
        f'yaz("{proje_adi} projesine hoş geldiniz!")\n\n'
        f'fonksiyon merhaba(isim: str) -> str:\n'
        f'    döndür f"Merhaba, {{isim}}!"\n\n'
        f'yaz(merhaba("Dünya"))\n\n'f'bilgi = sözlük(ad="{proje_adi}", sürüm="1.0.0")\n'f'yaz(bilgi["ad"])\n',
        encoding='utf-8'
    )

    (yol / 'kutuphane.pars').write_text(
        f'# {proje_adi} — Ortak Fonksiyonlar\n\n'
        f'fonksiyon bilgi() -> str:\n'
        f'    döndür "{proje_adi} v1.0.0"\n',
        encoding='utf-8'
    )

    (yol / 'testler' / 'test_ana.pars').write_text(
        f'# {proje_adi} Testleri\n\n'
        f'den_aktar kutuphane içe_aktar bilgi\n\n'
        f'iddia bilgi() == "{proje_adi} v1.0.0"\n'
        f'yaz("Tüm testler geçti!")\n',
        encoding='utf-8'
    )

    (yol / 'README.md').write_text(
        f'# {proje_adi}\n\n'
        f'PARS ile yazılmış bir proje.\n\n'
        f'## Çalıştırma\n\n'
        f'```bash\npars ana.pars\n```\n\n'
        f'## Bağımlılıklar\n\n'
        f'```bash\nparskur yükle <paket>\n```\n',
        encoding='utf-8'
    )

    (yol / '.gitignore').write_text(
        '__pycache__/\n*.pyc\n.env\n*.egg-info/\ndist/\nbuild/\n',
        encoding='utf-8'
    )

    (yol / 'gereksinimler.txt').write_text(
        '# PARS projesi bağımlılıkları\n'
        '# Yüklemek için: parskur içe gereksinimler.txt\n',
        encoding='utf-8'
    )

    print(f'Proje oluşturuldu: {proje_adi}/')
    print(f'  cd {proje_adi}')
    print('  pars ana.pars')


PARSC_ZAMAN_ASIMI = 180


def _wsl_ciktisini_coz(ham: bytes) -> str:
    """`wsl -l -q` çıktısını çözer; Windows'ta çıktı UTF-16 olabilir."""
    if ham.startswith(b"\xff\xfe") or ham.startswith(b"\xfe\xff"):
        return ham.decode("utf-16", errors="replace")
    if b"\x00" in ham:
        return ham.decode("utf-16-le", errors="replace")
    return ham.decode("utf-8", errors="replace")


def _wsl_dagitimi() -> str | None:
    """gcc bulunan bir WSL dağıtımı döndürür; yoksa None."""
    if shutil.which("wsl") is None:
        return None
    try:
        sonuc = subprocess.run(["wsl", "-l", "-q"], capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if sonuc.returncode != 0:
        return None
    adlar = []
    for satir in _wsl_ciktisini_coz(sonuc.stdout).splitlines():
        ad = satir.replace("\x00", "").strip().strip("\ufeff")
        if ad:
            adlar.append(ad)
    # PARS'in kendi dağıtımı önce denenir.
    adlar.sort(key=lambda ad: ad != "pars-ubuntu")
    for ad in adlar:
        try:
            kontrol = subprocess.run(
                ["wsl", "-d", ad, "--", "bash", "-c", "command -v gcc"],
                capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if kontrol.returncode == 0:
            return ad
    return None


# Windows'ta yaygın derleyici konumları
_VSWHERE_YOLU = r"C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe"
_MINGW_ADAYLARI = (
    r"C:\msys64\mingw64\bin\gcc.exe",
    r"C:\msys64\ucrt64\bin\gcc.exe",
    r"C:\msys64\clang64\bin\clang.exe",
    r"C:\mingw64\bin\gcc.exe",
    r"C:\mingw32\bin\gcc.exe",
)


def _mingw_derleyicisi() -> str | None:
    """MinGW-w64 derleyicisini yaygın kurulum konumlarında arar."""
    adaylar = list(_MINGW_ADAYLARI)
    for kok in (r"C:\Program Files\mingw-w64", r"C:\Program Files (x86)\mingw-w64"):
        try:
            adaylar.extend(
                str(yol) for yol in sorted(Path(kok).glob(r"*\mingw64\bin\gcc.exe"))
            )
        except OSError:
            continue
    for aday in adaylar:
        if shutil.which(aday) is not None:
            return aday
    return None


def _msvc_vcvars() -> str | None:
    """MSVC kuruluysa vcvars64.bat yolunu döndürür."""
    vswhere = shutil.which(_VSWHERE_YOLU) or shutil.which("vswhere")
    if vswhere is None:
        return None
    try:
        sonuc = subprocess.run(
            [vswhere, "-latest", "-products", "*",
             "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
             "-property", "installationPath"],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if sonuc.returncode != 0 or not sonuc.stdout:
        return None
    for satir in sonuc.stdout.splitlines():
        aday = satir.strip()
        vcvars = Path(aday) / "VC" / "Auxiliary" / "Build" / "vcvars64.bat"
        if aday and vcvars.is_file():
            return str(vcvars)
    return None


def _msvc_ortami(vcvars: str) -> dict[str, str] | None:
    """vcvars64.bat sonrası ortamı (PATH, INCLUDE, LIB...) döndürür."""
    try:
        sonuc = subprocess.run(
            ["cmd", "/c", "call", vcvars, ">nul", "&&", "set"],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if sonuc.returncode != 0:
        return None
    # Windows ortam değişkenleri büyük/küçük harfe duyarsızdır; "Path"/"PATH"
    # çiftlenmesini önlemek için anahtarları tek biçime getir.
    ortam = {ad.upper(): deger for ad, deger in os.environ.items()}
    for satir in (sonuc.stdout or "").splitlines():
        ad, ayirac, deger = satir.partition("=")
        if ayirac and ad:
            ortam[ad.upper()] = deger
    return ortam


def _yerel_derleyici() -> str | None:
    """Kullanılabilir yerel C derleyicisini döndürür (varsa).

    Sıra: PATH (cc/gcc/clang/cl/zig) → MinGW-w64 konumları → MSVC (vswhere).
    MSVC bulunduğunda "cl" döner; derleme vcvars64 ortamıyla yapılır.
    """
    for ad in ("cc", "gcc", "clang", "cl", "zig"):
        if shutil.which(ad) is not None:
            return ad
    mingw = _mingw_derleyicisi()
    if mingw is not None:
        return mingw
    if _msvc_vcvars() is not None:
        return "cl"
    return None


def _wsl_yolu(yol: str | Path) -> str:
    """Windows yolunu WSL'in /mnt/<sürücü>/... biçimine çevirir."""
    posix = Path(yol).resolve().as_posix()
    if len(posix) >= 2 and posix[1] == ":":
        return "/mnt/" + posix[0].lower() + posix[2:]
    return posix


def _parsc_dizini() -> Path:
    """Depodaki parsc C kaynak dizinini bulur."""
    return Path(__file__).resolve().parents[2] / "parsc"


PARSC_ONBELLEK_ADI = "pars-parsc-onbellek"


def _onbellek_etkin() -> bool:
    """Birim testleri alt süreçleri taklit ettiğinden önbellek testte kapalı."""
    return "PYTEST_CURRENT_TEST" not in os.environ and "pytest" not in sys.modules


def _parsc_onbellek_dizini() -> Path:
    """parsc ikililerinin önbelleklendiği kullanıcı geçici dizini."""
    return Path(tempfile.gettempdir()) / PARSC_ONBELLEK_ADI


def _parsc_kaynak_ozeti(parsc_dizini: Path) -> str:
    """parsc'nin tüm .c/.h dosyalarının içerik özeti (sha256, kısaltılmış)."""
    ozet = hashlib.sha256()
    for dosya in sorted(parsc_dizini.glob("*.c")) + sorted(parsc_dizini.glob("*.h")):
        ozet.update(dosya.name.encode("utf-8"))
        ozet.update(dosya.read_bytes())
    return ozet.hexdigest()[:16]


def _arac_zinciri_etiketi(derleyici: str | None, dagitim: str | None) -> str:
    """Önbellek anahtarına araç zincirini ekler (yerel gcc/cl ile WSL karışmasın)."""
    if derleyici is None:
        return f"wsl-{dagitim}"
    ad = Path(derleyici).name.lower()
    if ad.endswith(".exe"):
        ad = ad[:-4]
    return f"{ad}-{sys.platform}"


def _onbellek_gecerli(yol: Path, dagitim: str | None) -> bool:
    """Önbellekteki parsc ikilisi mevcut ve çalıştırılabilir mi?"""
    try:
        if not yol.is_file() or yol.stat().st_size == 0:
            return False
    except OSError:
        return False
    try:
        if dagitim is not None:
            sonuc = subprocess.run(
                ["wsl", "-d", dagitim, "--", _wsl_yolu(yol), "-h"],
                capture_output=True, timeout=60)
        else:
            sonuc = subprocess.run([str(yol), "-h"], capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return sonuc.returncode == 0


def _onbellege_yaz(ikili: Path, hedef: Path) -> None:
    """Derlenen parsc ikilisini önbelleğe atomik olarak kopyalar."""
    try:
        hedef.parent.mkdir(parents=True, exist_ok=True)
        gecici = hedef.with_name(hedef.name + ".tmp")
        shutil.copy2(ikili, gecici)
        os.replace(gecici, hedef)
    except OSError:
        pass


def _derle_native(dosya_yolu: str, hedef: str | None = None) -> None:
    """parsc ile C'ye çevirip yerel C derleyicisi (yoksa WSL gcc) ile ikili üret."""
    kaynak = Path(dosya_yolu)
    if not kaynak.exists():
        print(f'Dosya bulunamadı: {dosya_yolu}', file=sys.stderr)
        sys.exit(1)
    parsc_dizini = _parsc_dizini()
    kaynaklar = sorted(parsc_dizini.glob("*.c"))
    if not kaynaklar:
        print(f'parsc C kaynakları bulunamadı: {parsc_dizini}', file=sys.stderr)
        sys.exit(1)

    derleyici = _yerel_derleyici()
    dagitim = None if derleyici else _wsl_dagitimi()
    if derleyici is None and dagitim is None:
        print(
            'Native derleme için C derleyicisi bulunamadı. '
            'Windows\'ta MSVC, MinGW veya WSL (pars-ubuntu) gcc gerekir.',
            file=sys.stderr,
        )
        sys.exit(1)

    if hedef is None:
        hedef = str(kaynak.with_suffix(""))
    hedef_yolu = Path(hedef)
    gecici = Path(tempfile.mkdtemp(prefix="parsc-"))
    try:
        parsc_adi = "parsc.exe" if derleyici is not None and sys.platform == "win32" else "parsc"
        parsc_ikili = gecici / parsc_adi
        c_dosyasi = gecici / "uretilen.c"
        gecici_wsl = shlex.quote(_wsl_yolu(gecici))

        def wsl(komut: str) -> list[str]:
            assert dagitim is not None
            return ["wsl", "-d", dagitim, "--", "bash", "-c", komut]

        derleyici_adi = Path(derleyici).name.lower() if derleyici is not None else ""
        msvc = derleyici_adi in ("cl", "cl.exe")
        msvc_ortami = None
        msvc_derleyici = derleyici
        if msvc:
            vcvars = _msvc_vcvars()
            if vcvars is not None:
                msvc_ortami = _msvc_ortami(vcvars)
                if msvc_ortami is not None:
                    msvc_derleyici = (
                        shutil.which("cl", path=msvc_ortami.get("PATH", ""))
                        or derleyici
                    )

        def calistir(komut: list[str], aciklama: str, cwd: str | None = None,
                     env: dict[str, str] | None = None) -> None:
            try:
                sonuc = subprocess.run(
                    komut, capture_output=True, text=True, encoding="utf-8",
                    errors="replace", timeout=PARSC_ZAMAN_ASIMI, cwd=cwd, env=env)
            except subprocess.TimeoutExpired:
                print(f'Native derleme zaman aşımına uğradı: {aciklama}',
                      file=sys.stderr)
                sys.exit(1)
            if sonuc.returncode != 0:
                ayrinti = (sonuc.stderr or sonuc.stdout or "").strip()
                print(f'Native derleme başarısız: {aciklama}', file=sys.stderr)
                if ayrinti:
                    print(ayrinti, file=sys.stderr)
                sys.exit(1)

        # parsc ikilisi: kaynak içerik özeti + araç zinciri anahtarıyla önbelleklenir.
        onbellek_ikili = None
        if _onbellek_etkin():
            etiket = _arac_zinciri_etiketi(derleyici, dagitim)
            uzanti = ".exe" if parsc_adi.endswith(".exe") else ""
            onbellek_ikili = (
                _parsc_onbellek_dizini()
                / f"parsc-{_parsc_kaynak_ozeti(parsc_dizini)}-{etiket}{uzanti}"
            )

        if onbellek_ikili is not None and _onbellek_gecerli(onbellek_ikili, dagitim):
            shutil.copy2(onbellek_ikili, parsc_ikili)
        else:
            if derleyici is not None:
                derleyici_komutu = [derleyici]
                if derleyici_adi in ("zig", "zig.exe"):
                    derleyici_komutu.append("cc")
                if msvc:
                    msvc_komutu = [
                        str(msvc_derleyici), "/nologo", "/O2", "/std:c11",
                        *map(str, kaynaklar), f"/Fe:{parsc_ikili}",
                    ]
                    calistir(msvc_komutu, "parsc derleniyor (MSVC)",
                             cwd=str(gecici), env=msvc_ortami)
                else:
                    calistir([*derleyici_komutu, "-std=c11", "-O2",
                              *map(str, kaynaklar), "-o", str(parsc_ikili)],
                             "parsc derleniyor")
            else:
                kaynaklar_wsl = " ".join(shlex.quote(_wsl_yolu(k)) for k in kaynaklar)
                calistir(wsl(
                    f"cd {gecici_wsl} && gcc -std=c11 -O2 {kaynaklar_wsl} -o parsc"
                ), "parsc derleniyor (WSL)")
            if onbellek_ikili is not None:
                _onbellege_yaz(parsc_ikili, onbellek_ikili)

        if derleyici is not None:
            calistir([str(parsc_ikili), str(kaynak), "-o", str(c_dosyasi)], "PARS -> C")
        else:
            calistir(wsl(
                f"cd {gecici_wsl} && ./parsc {shlex.quote(_wsl_yolu(kaynak))} "
                f"-o uretilen.c"
            ), "PARS -> C (WSL)")

        if derleyici is not None:
            if msvc:
                msvc_komutu = [str(msvc_derleyici), "/nologo", "/O2",
                               str(c_dosyasi), f"/Fe:{hedef_yolu}"]
                calistir(msvc_komutu, "C -> ikili (MSVC)",
                         cwd=str(gecici), env=msvc_ortami)
                if not hedef_yolu.exists():
                    # cl, uzantısız /Fe hedefine .exe ekleyebilir.
                    alternatif = Path(str(hedef_yolu) + ".exe")
                    if alternatif.exists():
                        hedef_yolu = alternatif
            else:
                derleyici_komutu = [derleyici]
                if derleyici_adi in ("zig", "zig.exe"):
                    derleyici_komutu.append("cc")
                calistir([*derleyici_komutu, "-std=c11", "-O2", str(c_dosyasi),
                          "-o", str(hedef_yolu)], "C -> ikili")
        else:
            calistir(wsl(
                f"cd {gecici_wsl} && gcc -std=c11 -O2 uretilen.c "
                f"-o {shlex.quote(_wsl_yolu(hedef_yolu))}"
            ), "C -> ikili (WSL)")
    finally:
        shutil.rmtree(gecici, ignore_errors=True)

    print(f'Native derlendi: {hedef_yolu}')
    if dagitim is not None:
        print(f'Not: üretilen ikili Linux (ELF). Çalıştırmak için: '
              f'wsl -d {dagitim} -e {_wsl_yolu(hedef_yolu)}')


def _derle(dosya_yolu: str, hedef: str | None = None) -> None:
    """PARS dosyasını Python dosyasına derle."""
    kod = _dosya_oku(dosya_yolu)
    python_kodu = cevir(kod)
    if hedef is None:
        hedef = str(Path(dosya_yolu).with_suffix('.py'))
    Path(hedef).write_text(python_kodu, encoding='utf-8')
    print(f'Derlendi: {hedef}')


def _yardim_metni() -> str:
    return f"""
PARS v{__version__} - Türkçe Programlama Dili
"Pars gibi hızlı. Türkçe gibi güzel."

Kullanım:
  pars <dosya.pars>           .pars (ve eski .prs) dosyasını çalıştır
  pars <dosya.kolay>          Kolay PARS dosyasını çalıştır
  pars <dosya.py>             Python dosyasını çalıştır
  pars --giriş                Etkileşimli mod (konsol)
  pars -çevir <dosya.pars>    Python karşılığını göster
  pars göster <dosya.pars>    Çalıştır + Python kodunu göster
  pars -kontrol <dosya.pars>  Sözdizimi kontrolü
  pars --denetle <dosya.pars> Tip ve anlambilim denetimi (kodu çalıştırmaz)
  pars derle <dosya.pars>     Python dosyasına derle
  pars derle <dosya.pars> --native   Native ikili üret (parsc + C derleyicisi/WSL)
  pars köprü <modül>          Python kütüphanesini PARS'a uyarla
  pars köprü dışa <modül>     PARS sarmalayıcı (.pars) dosyası üret
  pars --sürüm                Sürüm bilgisi
  pars yeni <proje_adı>       Yeni proje oluştur (--kutuphane: kütüphane)
  pars çalıştır <komut>       Sistem komutu çalıştır
  pars güncelle             PARS'ın kendisini güncelle (--kontrol-et yalnızca bildirir)

Ayrı komutlar:
  parskur yükle <paket>       Paket yükle
  parskur güncelle <paket>   PARS paketlerini güncelle (dilin kendisi: pars güncelle)
  parskur kaldır <paket>      Paket kaldır
  parskur listele             Yüklü paketleri listele
  parskur dışa                Bağımlılıkları dışa aktar
  parskur indeks              Paket indeksi ayarlarını göster
  parskur yayınla <dosya>     Paketi PARS deposuna yükle
  parskopru <modül>           Köprü komutu (ayrı giriş)

Not: Eski/İngilizce takma adlar (parspip, parspy, --version, --help, --repl)
geri uyumluluk için çalışmaya devam eder.

Daha fazla: https://parsdil.com
"""


def _arguman_ayristirici() -> argparse.ArgumentParser:
    ay = argparse.ArgumentParser(
        prog='pars',
        description='PARS — Türkçe Programlama Dili',
        add_help=False,
    )
    ay.add_argument('komut', nargs='?')
    ay.add_argument('argumanlar', nargs=argparse.REMAINDER)
    return ay


def _denetle(dosya_yolu: str) -> int:
    """AST + anlambilim + tip denetimi yapar; kaynak kodu ÇALIŞTIRMAZ.

    0: temiz, 1: hata var. Dosya sistemi üzerinde yan etki oluşturmaz.
    """
    from pars.cekirdek.anlambilim import analiz_et
    from pars.cekirdek.sozdizimi import ParserHatasi, parse_ast
    from pars.cekirdek.tipler import tip_analiz_et_dugum

    print('PARS Type Checker')
    try:
        kaynak = _dosya_oku(dosya_yolu)
    except OSError as hata:
        print(f'[HATA] Dosya okunamadı: {hata}', file=sys.stderr)
        return 1
    try:
        agac = parse_ast(kaynak)
    except ParserHatasi as hata:
        print(f'[HATA] {hata}')
        print()
        print('Denetim tamamlandı.')
        print('1 hata, 0 uyarı.')
        return 1

    anlambilim = analiz_et(agac)
    tip = tip_analiz_et_dugum(agac)
    hatalar = list(anlambilim.hatalar) + list(tip.hatalar)
    uyarilar = list(tip.uyarilar)
    for problem in hatalar:
        print(f'[HATA] {problem}')
    for uyari in uyarilar:
        print(f'[UYARI] {uyari}')
    print()
    print('Denetim tamamlandı.')
    print(f'{len(hatalar)} hata, {len(uyarilar)} uyarı.')
    return 0 if not hatalar else 1


def _komutlari_calistir(argv=None) -> None:
    """CLI giriş noktası."""
    argumanlar = list(sys.argv[1:] if argv is None else argv)

    if not argumanlar:
        repl_baslat()
        return

    komut = argumanlar[0]
    kalan = argumanlar[1:]

    # Sürüm
    if komut in ('-s', '--surum', '--sürüm', '--version'):
        print(f'PARS v{__version__}')
        from pars.cli import guncelleme
        bildirim = guncelleme.surum_bildirimi()
        if bildirim:
            print(bildirim)
        return

    # Yardım
    if komut in ('-h', '--help', '--yardım', '--yardim', 'yardim', 'yardım'):
        print(_yardim_metni())
        return

    # Etkileşimli mod
    if komut in ('-g', '--giris', '--giriş', '--repl'):
        repl_baslat()
        return

    # Paket yönetimi → parskur / parspip
    if komut in ('paket', 'parskur', 'parspip', 'pip'):
        from pars.cli.paket import main as paket_main
        sys.exit(paket_main(kalan))
        return

    # PARS'ın kendisini güncelle (parskur güncelle PARS paketlerini günceller)
    if komut in ('güncelle', 'guncelle', 'update'):
        from pars.cli import guncelleme
        kontrol_et = '--kontrol-et' in kalan
        sys.exit(guncelleme.guncelle(kontrol_et=kontrol_et))
        return

    # Python modu → parspy
    if komut in ('python', 'parspy'):
        from pars.cli.python_modu import main as python_main
        sys.exit(python_main(kalan))
        return

    # Python kütüphanesi köprüsü
    if komut in ('köprü', 'kopru', 'bridge'):
        from pars.cli.kopru import main as kopru_main
        sys.exit(kopru_main(kalan))
        return

    # Yeni proje / kütüphane
    if komut in ('yeni', 'new'):
        kutuphane = '--kutuphane' in kalan or '--kütüphane' in kalan
        adlar = [a for a in kalan if not a.startswith('--')]
        if not adlar:
            print('Kullanım: pars yeni <proje_adı> [--kutuphane]', file=sys.stderr)
            sys.exit(1)
        _yeni_proje_olustur(adlar[0], kutuphane=kutuphane)
        return

    # Sistem komutu çalıştır (güvenli: kabuk yok)
    if komut in ('calistir', 'çalıştır'):
        if not kalan:
            print('Kullanım: pars çalıştır <komut>', file=sys.stderr)
            sys.exit(1)
        from pars.standart.surec import calistir as surec_calistir
        sonuc = surec_calistir(kalan)
        sys.stdout.write(sonuc['cikti'])
        sys.stderr.write(sonuc['hata'])
        sys.exit(sonuc['kod'])
        return

    # Dosya çevir
    if komut in ('-cevir', '-çevir', 'cevir', 'çevir'):
        if not kalan:
            print('Kullanım: pars -çevir <dosya.pars>', file=sys.stderr)
            sys.exit(1)
        kod = _dosya_oku(kalan[0])
        print(cevir_ve_goster(kod))
        return

    # Python kodunu göster + çalıştır
    if komut in ('-p', '--goster', 'goster', 'göster'):
        if not kalan:
            print('Kullanım: pars -p <dosya.pars>', file=sys.stderr)
            sys.exit(1)
        kod = _dosya_oku(kalan[0])
        calistir(kod, dosya_adi=kalan[0], python_goster=True)
        return

    # Sözdizimi kontrolü
    if komut in ('-kontrol', 'kontrol'):
        if not kalan:
            print('Kullanım: pars -kontrol <dosya.pars>', file=sys.stderr)
            sys.exit(1)
        kod = _dosya_oku(kalan[0])
        gecerli, hata = syntax_kontrol(kod, kalan[0])
        if gecerli:
            print('Sözdizimi doğru.')
        else:
            print(f'Sözdizimi hatası: {hata}', file=sys.stderr)
            sys.exit(1)
        return

    # Tip ve anlambilim denetimi (kodu çalıştırmaz)
    if komut in ('--denetle', '-denetle', 'denetle'):
        if not kalan:
            print('Kullanım: pars --denetle <dosya.pars>', file=sys.stderr)
            sys.exit(2)
        denetim_kodu = _denetle(kalan[0])
        if denetim_kodu != 0:
            sys.exit(denetim_kodu)
        return

    # Derle
    if komut in ('derle', 'compile'):
        native = '--native' in kalan or '--yerel' in kalan
        hedef = None
        if '-o' in kalan:
            i = kalan.index('-o')
            if i + 1 < len(kalan):
                hedef = kalan[i + 1]
        girdiler = []
        atla = False
        for arg in kalan:
            if atla:
                atla = False
                continue
            if arg == '-o':
                atla = True
                continue
            if arg in ('--native', '--yerel'):
                continue
            girdiler.append(arg)
        if not girdiler:
            print('Kullanım: pars derle <dosya.pars> [-o çıktı] [--native]',
                  file=sys.stderr)
            sys.exit(1)
        if native:
            _derle_native(girdiler[0], hedef)
        else:
            _derle(girdiler[0], hedef)
        return

    # .kolay dosyası çalıştır
    if komut.endswith(KOLAY_UZANTILARI):
        kod = kolay_dosya_calistir(komut)
        basarili = calistir(kod, dosya_adi=komut)
        if not basarili:
            sys.exit(1)
        return

    # .py dosyası → parspy gibi çalıştır
    if komut.endswith('.py') and Path(komut).exists():
        from pars.cli.python_modu import main as python_main
        sys.exit(python_main([komut] + list(kalan)))
        return

    # .pars / .prs (uyumluluk) / diğer mevcut dosyalar
    if komut.endswith(PARS_UZANTILARI) or Path(komut).exists():
        dosya_yolu = komut
        if not Path(dosya_yolu).exists():
            print(f'Dosya bulunamadı: {dosya_yolu}', file=sys.stderr)
            sys.exit(1)
        kod = _dosya_oku(dosya_yolu)
        basarili = calistir(kod, dosya_adi=dosya_yolu)
        if not basarili:
            sys.exit(1)
        return

    print(f'Bilinmeyen komut: {komut}', file=sys.stderr)
    print('Yardım için: pars --yardım', file=sys.stderr)
    sys.exit(1)


def _ortami_hazirla() -> None:
    """UTF-8 giriş/çıkış ve .pars içe aktarma kancasını hazırla."""
    kodlama.ortami_utf8_yap()
    try:
        from pars.cekirdek.ice_aktarma import kur, yol_ekle
        kur()
        yol_ekle(os.getcwd())
    except Exception:
        pass


def main(argv=None) -> None:
    _ortami_hazirla()
    return _komutlari_calistir(argv)


if __name__ == '__main__':
    main()
