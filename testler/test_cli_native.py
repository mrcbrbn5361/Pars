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
