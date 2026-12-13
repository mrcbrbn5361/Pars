"""pars derle --native yardımcıları için hızlı birim testleri.

Bu testler WSL veya C derleyicisi gerektirmez; alt süreç çağrıları taklit edilir.
Gerçek uçtan uca akış testler/test_parsc_cekirdek.py içindedir.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from pars.cli import komutlar


class SahteSonuc:
    """subprocess.CompletedProcess yerine kullanılan hafif taklit."""

    def __init__(self, returncode: int = 0, stdout: bytes = b"", stderr: str = "") -> None:
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


def test_wsl_ciktisini_coz_utf16_ve_utf8() -> None:
    """`wsl -l -q` çıktısı UTF-16 (NUL'lu) ya da UTF-8 olabilir."""
    metin = "pars-ubuntu\n"
    assert komutlar._wsl_ciktisini_coz(metin.encode("utf-16-le")) == metin
    assert komutlar._wsl_ciktisini_coz(metin.encode("utf-8")) == metin
    assert komutlar._wsl_ciktisini_coz(b"\xff\xfep\x00") == "p"


def test_wsl_yolu_windows_yolunu_cevirir(tmp_path: Path) -> None:
    """Windows yolu WSL biçimine (gerekirse /mnt/<sürücü>) çevrilir."""
    yol = tmp_path / "alt" / "dosya.pars"
    sonuc = komutlar._wsl_yolu(yol)
    if sys.platform == "win32":
        assert sonuc.startswith("/mnt/")
        assert "\\" not in sonuc
    else:
        assert sonuc == yol.as_posix()
    assert sonuc.endswith("/alt/dosya.pars")


def test_yerel_derleyici_arama(monkeypatch: pytest.MonkeyPatch) -> None:
    """PATH'te derleyici yoksa None, varsa adı döner."""
    monkeypatch.setattr(komutlar.shutil, "which", lambda ad: None)
    monkeypatch.setattr(komutlar, "_mingw_derleyicisi", lambda: None)
    monkeypatch.setattr(komutlar, "_msvc_vcvars", lambda: None)
    assert komutlar._yerel_derleyici() is None
    monkeypatch.setattr(komutlar.shutil, "which", lambda ad: "gcc.exe" if ad == "gcc" else None)
    assert komutlar._yerel_derleyici() == "gcc"


def test_parsc_dizini_depoda_bulunur() -> None:
    """parsc kaynak dizini ve C dosyaları depoda mevcut olmalı."""
    dizin = komutlar._parsc_dizini()
    assert dizin.is_dir()
    assert list(dizin.glob("*.c"))


def test_wsl_dagitimi_wsl_yoksa_none(monkeypatch: pytest.MonkeyPatch) -> None:
    """wsl komutu yoksa dağıtım bulunamaz."""
    monkeypatch.setattr(komutlar.shutil, "which", lambda ad: None)
    assert komutlar._wsl_dagitimi() is None


def test_wsl_dagitimi_gcc_olan_dagitimi_secer(monkeypatch: pytest.MonkeyPatch) -> None:
    """gcc bulunan dağıtım seçilir; pars-ubuntu önce denenir."""
    sorgulanan: list[str] = []

    def sahte_run(komut: list[str], **kwargs: object) -> SahteSonuc:
        if komut[:3] == ["wsl", "-l", "-q"]:
            return SahteSonuc(0, "AzureLinux-4\npars-ubuntu\n".encode("utf-16-le"))
        sorgulanan.append(komut[2])
        if komut[2] == "pars-ubuntu":
            return SahteSonuc(0, b"/usr/bin/gcc\n")
        return SahteSonuc(1)

    monkeypatch.setattr(komutlar.shutil, "which", lambda ad: "wsl.exe" if ad == "wsl" else None)
    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    assert komutlar._wsl_dagitimi() == "pars-ubuntu"
    assert sorgulanan[0] == "pars-ubuntu"


def test_wsl_dagitimi_zaman_asiminda_none(monkeypatch: pytest.MonkeyPatch) -> None:
    """WSL yanıt vermezse dağıtım bulunamaz."""

    def sahte_run(komut: list[str], **kwargs: object) -> SahteSonuc:
        raise subprocess.TimeoutExpired(komut, 1)

    monkeypatch.setattr(komutlar.shutil, "which", lambda ad: "wsl.exe")
    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    assert komutlar._wsl_dagitimi() is None


def test_derle_native_dosya_yoksa_cikis_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Olmayan kaynak dosya için anlaşılır hata ve çıkış kodu 1."""
    with pytest.raises(SystemExit) as hata:
        komutlar._derle_native(str(tmp_path / "yok.pars"))
    assert hata.value.code == 1
    assert "Dosya bulunamadı" in capsys.readouterr().err


def test_derle_native_parsc_yoksa_cikis_1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """parsc kaynakları yoksa derleme başlatılamaz."""
    dosya = tmp_path / "p.pars"
    dosya.write_text("yaz(1)\n", encoding="utf-8")
    bos = tmp_path / "bos"
    bos.mkdir()
    monkeypatch.setattr(komutlar, "_parsc_dizini", lambda: bos)
    with pytest.raises(SystemExit) as hata:
        komutlar._derle_native(str(dosya))
    assert hata.value.code == 1
    assert "parsc C kaynakları bulunamadı" in capsys.readouterr().err


def test_derle_native_derleyici_yoksa_cikis_1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Yerel derleyici ve WSL gcc yoksa açıklayıcı hata verilir."""
    dosya = tmp_path / "p.pars"
    dosya.write_text("yaz(1)\n", encoding="utf-8")
    monkeypatch.setattr(komutlar, "_yerel_derleyici", lambda: None)
    monkeypatch.setattr(komutlar, "_wsl_dagitimi", lambda: None)
    with pytest.raises(SystemExit) as hata:
        komutlar._derle_native(str(dosya))
    assert hata.value.code == 1
    assert "C derleyicisi bulunamadı" in capsys.readouterr().err


def test_derle_native_yerel_derleyici_basarili(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Yerel derleyici ile üç adım (parsc, PARS->C, C->ikili) çalıştırılır."""
    dosya = tmp_path / "p.pars"
    dosya.write_text("yaz(1)\n", encoding="utf-8")
    hedef = tmp_path / "p"
    calistirilan: list[list[str]] = []

    def sahte_run(komut: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        calistirilan.append(komut)
        return subprocess.CompletedProcess(komut, 0, stdout="", stderr="")

    monkeypatch.setattr(komutlar, "_yerel_derleyici", lambda: "gcc")
    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    komutlar._derle_native(str(dosya), str(hedef))
    assert len(calistirilan) == 3
    assert calistirilan[0][0] == "gcc"
    assert calistirilan[-1][-2:] == ["-o", str(hedef)]
    assert "Native derlendi" in capsys.readouterr().out


def test_derle_native_wsl_basarili(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """WSL gcc yolu kullanıldığında tüm adımlar wsl üzerinden çalışır."""
    dosya = tmp_path / "p.pars"
    dosya.write_text("yaz(1)\n", encoding="utf-8")
    hedef = tmp_path / "p"
    calistirilan: list[list[str]] = []

    def sahte_run(komut: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        calistirilan.append(komut)
        return subprocess.CompletedProcess(komut, 0, stdout="", stderr="")

    monkeypatch.setattr(komutlar, "_yerel_derleyici", lambda: None)
    monkeypatch.setattr(komutlar, "_wsl_dagitimi", lambda: "pars-ubuntu")
    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    komutlar._derle_native(str(dosya), str(hedef))
    assert len(calistirilan) == 3
    assert all(komut[0] == "wsl" for komut in calistirilan)
    assert "Linux (ELF)" in capsys.readouterr().out


def test_derle_native_basarisiz_derleme_cikis_1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Derleyici 0 dışı dönerse ayrıntı yazdırılıp çıkılır."""
    dosya = tmp_path / "p.pars"
    dosya.write_text("yaz(1)\n", encoding="utf-8")

    def sahte_run(komut: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(komut, 1, stdout="", stderr="sentry hata")

    monkeypatch.setattr(komutlar, "_yerel_derleyici", lambda: "gcc")
    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    with pytest.raises(SystemExit) as hata:
        komutlar._derle_native(str(dosya))
    assert hata.value.code == 1
    err = capsys.readouterr().err
    assert "Native derleme başarısız" in err
    assert "sentry hata" in err


def test_derle_native_zaman_asimi_cikis_1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Derleme zaman aşımına uğrarsa çıkış kodu 1 ve açıklama yazılır."""
    dosya = tmp_path / "p.pars"
    dosya.write_text("yaz(1)\n", encoding="utf-8")

    def sahte_run(komut: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        raise subprocess.TimeoutExpired(komut, 180)

    monkeypatch.setattr(komutlar, "_yerel_derleyici", lambda: "gcc")
    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    with pytest.raises(SystemExit) as hata:
        komutlar._derle_native(str(dosya))
    assert hata.value.code == 1
    assert "zaman aşımına uğradı" in capsys.readouterr().err


def test_derle_native_secenegi_yonlendirilir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`derle --native -o hedef` doğrudan _derle_native'e yönlenir."""
    dosya = tmp_path / "p.pars"
    dosya.write_text("yaz(1)\n", encoding="utf-8")
    hedef = tmp_path / "cikti"
    cagri: list[tuple[str, str | None]] = []

    def sahte(dosya_yolu: str, hedef_yolu: str | None = None) -> None:
        cagri.append((dosya_yolu, hedef_yolu))

    monkeypatch.setattr(komutlar, "_derle_native", sahte)
    komutlar.main(["derle", str(dosya), "--native", "-o", str(hedef)])
    assert cagri == [(str(dosya), str(hedef))]


def test_derle_girdi_yoksa_kullanim_hatasi(capsys: pytest.CaptureFixture[str]) -> None:
    """Girdi verilmezse kullanım metni ve çıkış kodu 1."""
    with pytest.raises(SystemExit) as hata:
        komutlar.main(["derle", "--native"])
    assert hata.value.code == 1
    assert "Kullanım" in capsys.readouterr().err


def test_wsl_dagitimi_probe_zaman_asiminda_devam_eder(monkeypatch: pytest.MonkeyPatch) -> None:
    """Dağıtım listesi alınır ama yoklama zaman aşarsa dağıtım atlanır."""
    def sahte_run(komut: list[str], **kwargs: object) -> SahteSonuc:
        if komut[:3] == ["wsl", "-l", "-q"]:
            return SahteSonuc(0, "pars-ubuntu\n".encode("utf-16-le"))
        raise subprocess.TimeoutExpired(komut, 1)

    monkeypatch.setattr(komutlar.shutil, "which", lambda ad: "wsl.exe")
    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    assert komutlar._wsl_dagitimi() is None


def test_wsl_dagitimi_gcc_yoksa_none(monkeypatch: pytest.MonkeyPatch) -> None:
    """Hiçbir dağıtımda gcc yoksa None döner."""
    def sahte_run(komut: list[str], **kwargs: object) -> SahteSonuc:
        if komut[:3] == ["wsl", "-l", "-q"]:
            return SahteSonuc(0, "pars-ubuntu\nbotos-build\n".encode("utf-16-le"))
        return SahteSonuc(1)

    monkeypatch.setattr(komutlar.shutil, "which", lambda ad: "wsl.exe")
    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    assert komutlar._wsl_dagitimi() is None


# ── Windows derleyici keşfi ───────────────────────────────────────────────

def test_mingw_derleyicisi_arama(monkeypatch: pytest.MonkeyPatch) -> None:
    """MinGW adayları PATH'te ve kurulum konumlarında aranır."""
    aday = r"C:\Program Files\mingw-w64\x\mingw64\bin\gcc.exe"

    class SahteYol:
        def __init__(self, *_args: object) -> None:
            pass

        def glob(self, _desen: str) -> list[str]:
            return [aday]

    monkeypatch.setattr(komutlar, "_MINGW_ADAYLARI", ())
    monkeypatch.setattr(komutlar, "Path", SahteYol)
    monkeypatch.setattr(komutlar.shutil, "which", lambda ad: None)
    assert komutlar._mingw_derleyicisi() is None
    monkeypatch.setattr(komutlar.shutil, "which", lambda ad: aday if ad == aday else None)
    assert komutlar._mingw_derleyicisi() == aday


def test_msvc_vcvars_vswhere_yoksa_none(monkeypatch: pytest.MonkeyPatch) -> None:
    """vswhere yoksa MSVC vcvars bulunamaz."""
    monkeypatch.setattr(komutlar.shutil, "which", lambda ad: None)
    assert komutlar._msvc_vcvars() is None


def test_msvc_vcvars_bulunur(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    """vswhere kurulum yolunu verirse vcvars64.bat döner."""
    vcvars = tmp_path / "VC" / "Auxiliary" / "Build" / "vcvars64.bat"
    vcvars.parent.mkdir(parents=True)
    vcvars.write_text("@echo off\n", encoding="utf-8")

    class Sonuc:
        returncode = 0
        stdout = str(tmp_path) + "\n"

    monkeypatch.setattr(komutlar.shutil, "which", lambda ad: "vswhere.exe")
    monkeypatch.setattr(komutlar.subprocess, "run", lambda komut, **kwargs: Sonuc())
    assert komutlar._msvc_vcvars() == str(vcvars)


def test_msvc_ortami_ciktidan_okur(monkeypatch: pytest.MonkeyPatch) -> None:
    """vcvars çıktısındaki ortam değişkenleri büyük harfe çevrilerek alınır."""
    class Sonuc:
        returncode = 0
        stdout = "Path=C:\\msvc\\bin\nINCLUDE=C:\\msvc\\include\nGECERSIZ\n"

    monkeypatch.setattr(komutlar.subprocess, "run", lambda komut, **kwargs: Sonuc())
    ortam = komutlar._msvc_ortami(r"C:\fake\vcvars64.bat")
    assert ortam is not None
    assert ortam["PATH"].startswith("C:\\msvc\\bin")
    assert ortam["INCLUDE"] == "C:\\msvc\\include"


def test_msvc_ortami_basarisizsa_none(monkeypatch: pytest.MonkeyPatch) -> None:
    """vcvars başarısız olursa ortam döndürülmez."""
    class Sonuc:
        returncode = 1
        stdout = ""

    monkeypatch.setattr(komutlar.subprocess, "run", lambda komut, **kwargs: Sonuc())
    assert komutlar._msvc_ortami("vcvars") is None


# ── parsc önbelleği ──────────────────────────────────────────────────────

def test_onbellek_etkin_durumlar(monkeypatch: pytest.MonkeyPatch) -> None:
    """Önbellek normal koşuda açık, pytest altında kapalıdır."""
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.delitem(sys.modules, "pytest", raising=False)
    assert komutlar._onbellek_etkin() is True
    monkeypatch.setitem(sys.modules, "pytest", pytest)
    assert komutlar._onbellek_etkin() is False


def test_parsc_onbellek_dizini(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Önbellek dizini geçici dizin altında sabit adla oluşur."""
    monkeypatch.setattr(komutlar.tempfile, "gettempdir", lambda: str(tmp_path))
    assert komutlar._parsc_onbellek_dizini() == tmp_path / komutlar.PARSC_ONBELLEK_ADI


def test_parsc_kaynak_ozeti_deterministik(tmp_path) -> None:
    """Kaynak özeti içerik değişince değişir, aksi halde sabittir."""
    (tmp_path / "a.c").write_text("int a;\n", encoding="utf-8")
    (tmp_path / "b.h").write_text("#define B 1\n", encoding="utf-8")
    ozet = komutlar._parsc_kaynak_ozeti(tmp_path)
    assert ozet == komutlar._parsc_kaynak_ozeti(tmp_path)
    assert len(ozet) == 16 and all(c in "0123456789abcdef" for c in ozet)
    (tmp_path / "a.c").write_text("int a = 2;\n", encoding="utf-8")
    assert komutlar._parsc_kaynak_ozeti(tmp_path) != ozet


def test_arac_zinciri_etiketi() -> None:
    """Etiket yerel derleyici ile WSL araç zincirini ayırır ve dosya adına indirger."""
    assert komutlar._arac_zinciri_etiketi(None, "pars-ubuntu") == "wsl-pars-ubuntu"
    assert komutlar._arac_zinciri_etiketi("gcc", None) == f"gcc-{sys.platform}"
    assert komutlar._arac_zinciri_etiketi("gcc.exe", None) == f"gcc-{sys.platform}"
    if sys.platform == "win32":
        # Windows'ta tam yol verildiğinde de dosya adına indirgenir.
        assert komutlar._arac_zinciri_etiketi(
            r"C:\msys64\mingw64\bin\gcc.exe", None
        ) == "gcc-win32"


def test_onbellek_gecerli_dosya_kontrolleri(tmp_path) -> None:
    """Olmayan ya da boş dosya önbellek için geçerli değildir."""
    hedef = tmp_path / "parsc"
    assert komutlar._onbellek_gecerli(hedef, None) is False
    hedef.write_bytes(b"")
    assert komutlar._onbellek_gecerli(hedef, None) is False


def test_onbellek_gecerli_calistirilabilir(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Çalıştırılabilir önbellek ikilisi geçerli sayılır."""
    hedef = tmp_path / "parsc"
    hedef.write_bytes(b"ikili")
    monkeypatch.setattr(
        komutlar.subprocess,
        "run",
        lambda komut, **kwargs: subprocess.CompletedProcess(komut, 0),
    )
    assert komutlar._onbellek_gecerli(hedef, None) is True


def test_onbellek_gecerli_wsl_ile(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    """WSL dağıtımı verilince ikili wsl üzerinden sınanır."""
    hedef = tmp_path / "parsc"
    hedef.write_bytes(b"ikili")
    calistirilan: list[list[str]] = []

    def sahte_run(komut, **kwargs):
        calistirilan.append(komut)
        return subprocess.CompletedProcess(komut, 0)

    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    assert komutlar._onbellek_gecerli(hedef, "pars-ubuntu") is True
    assert calistirilan[0][:4] == ["wsl", "-d", "pars-ubuntu", "--"]


def test_onbellek_gecerli_zaman_asiminda_false(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    """İkili yanıt vermezse önbellek geçersiz sayılır."""
    hedef = tmp_path / "parsc"
    hedef.write_bytes(b"ikili")

    def sahte_run(komut, **kwargs):
        raise subprocess.TimeoutExpired(komut, 60)

    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    assert komutlar._onbellek_gecerli(hedef, None) is False


def test_onbellege_yaz_kopyalar(tmp_path) -> None:
    """Önbelleğe yazma içeriği birebir kopyalar."""
    kaynak = tmp_path / "parsc"
    kaynak.write_bytes(b"ikili")
    hedef = tmp_path / "onbellek" / "parsc-kopya"
    komutlar._onbellege_yaz(kaynak, hedef)
    assert hedef.read_bytes() == b"ikili"


def test_onbellege_yaz_hatayi_yutar(tmp_path) -> None:
    """Kopyalama başarısız olsa bile önbellek yazımı istisna fırlatmaz."""
    kaynak = tmp_path / "parsc"
    kaynak.write_bytes(b"ikili")
    engel = tmp_path / "engel"
    engel.write_text("dosya", encoding="utf-8")
    komutlar._onbellege_yaz(kaynak, engel / "alt" / "parsc")


def test_derle_native_msvc_yolu(tmp_path, monkeypatch: pytest.MonkeyPatch,
                                capsys: pytest.CaptureFixture[str]) -> None:
    """MSVC bulunduğunda vcvars ortamıyla derlenir ve .exe hedefi çözülür."""
    dosya = tmp_path / "p.pars"
    dosya.write_text("yaz(1)\n", encoding="utf-8")
    hedef = tmp_path / "program"
    calistirilan: list[list[str]] = []

    def sahte_run(komut, **kwargs):
        calistirilan.append(komut)
        Path(str(hedef) + ".exe").write_bytes(b"MZ")
        return subprocess.CompletedProcess(komut, 0, stdout="", stderr="")

    monkeypatch.setattr(komutlar, "_yerel_derleyici", lambda: "cl")
    monkeypatch.setattr(komutlar, "_msvc_vcvars", lambda: r"C:\VS\vcvars64.bat")
    monkeypatch.setattr(komutlar, "_msvc_ortami", lambda vcvars: {"PATH": r"C:\VS\bin"})
    monkeypatch.setattr(komutlar.shutil, "which", lambda ad, *a, **k: None)
    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    komutlar._derle_native(str(dosya), str(hedef))
    assert len(calistirilan) == 3
    assert calistirilan[0][0] == "cl"
    assert "program.exe" in capsys.readouterr().out


def test_derle_native_onbellek_isabeti(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Önbellekte geçerli parsc varsa yeniden derlenmez."""
    dosya = tmp_path / "p.pars"
    dosya.write_text("yaz(1)\n", encoding="utf-8")
    calistirilan: list[list[str]] = []

    def sahte_run(komut, **kwargs):
        calistirilan.append(komut)
        return subprocess.CompletedProcess(komut, 0, stdout="", stderr="")

    monkeypatch.setattr(komutlar, "_onbellek_etkin", lambda: True)
    monkeypatch.setattr(komutlar, "_parsc_onbellek_dizini", lambda: tmp_path)
    monkeypatch.setattr(komutlar, "_onbellek_gecerli", lambda yol, dagitim: True)
    monkeypatch.setattr(komutlar.shutil, "copy2", lambda kaynak, hedef: None)
    monkeypatch.setattr(komutlar, "_yerel_derleyici", lambda: "gcc")
    monkeypatch.setattr(komutlar.subprocess, "run", sahte_run)
    komutlar._derle_native(str(dosya), str(tmp_path / "p"))
    # parsc derlemesi önbellekten geldiği için yalnızca PARS -> C ve C -> ikili çalışır.
    assert len(calistirilan) == 2


def test_vsix_snippet_icerir() -> None:
    """VSIX paketi varsa snippet katkısı paket içinde olmalı."""
    import zipfile

    proje_koku = Path(__file__).resolve().parents[1]
    paketler = sorted((proje_koku / "vscode-uzantisi").glob("*.vsix"))
    if not paketler:
        pytest.skip("VSIX paketi yok")
    with zipfile.ZipFile(paketler[-1]) as paket:
        adlar = paket.namelist()
    assert any(ad.endswith("snippets/pars.json") for ad in adlar), adlar
