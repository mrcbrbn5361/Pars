"""Kodlama (UTF-8) altyapısı için Aşama A testleri.

(a) pars/**/*.py kaynaklarında BOM/mojibake/U+FFFD denetimi
(b) ortami_utf8_yap() sahte akış davranışı
(c) aç() builtin'inin UTF-8 varsayılanı ve açık kodlama/ikili mod koruması
(d) CRLF satır sonlu .pars dosyasının çalıştırılması
(e) her CLI giriş noktasının ortami_utf8_yap() çağırması
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pars
from pars.cekirdek import esleme, kodlama, repl
from pars.cli import komutlar, kopru, paket, python_modu

PROJE_KOKU = Path(__file__).resolve().parents[1]
PARS_DIZINI = PROJE_KOKU / "pars"
ATLANAN_DIZINLER = {"__pycache__", ".pars_cache", ".mypy_cache", ".pytest_cache"}


def _kaynak_dosyalari() -> list[Path]:
    dosyalar = []
    for yol in sorted(PARS_DIZINI.rglob("*.py")):
        parcalar = set(yol.relative_to(PARS_DIZINI).parts[:-1])
        if parcalar & ATLANAN_DIZINLER:
            continue
        dosyalar.append(yol)
    return dosyalar


# ── (a) BOM / mojibake / U+FFFD ─────────────────────────────────────────────

def test_kaynaklarda_bom_mojibake_ve_fffd_yok() -> None:
    """pars/ altındaki tüm .py kaynakları temiz UTF-8 olmalı."""
    sorunlar = []
    for yol in _kaynak_dosyalari():
        veri = yol.read_bytes()
        if veri.startswith(b"\xef\xbb\xbf"):
            sorunlar.append(f"BOM: {yol}")
        try:
            metin = veri.decode("utf-8")
        except UnicodeDecodeError as hata:
            sorunlar.append(f"geçersiz UTF-8 ({hata}): {yol}")
            continue
        if "\ufffd" in metin:
            sorunlar.append(f"U+FFFD: {yol}")
        bozuk = re.search(r"Ã[\u0080-\u00BF]", metin)
        if bozuk is not None:
            sorunlar.append(f"mojibake {bozuk.group()!r}: {yol}")
    assert not sorunlar, "\n".join(sorunlar)


# ── (b) ortami_utf8_yap ────────────────────────────────────────────────────

class SahteAkis:
    """reconfigure çağrılarını kaydeden sahte akış."""

    def __init__(self, hata: Exception | None = None) -> None:
        self.cagrilar: list[dict] = []
        self.hata = hata

    def reconfigure(self, **secenekler) -> None:
        if self.hata is not None:
            raise self.hata
        self.cagrilar.append(secenekler)


def test_ortami_utf8_yap_akis_ayarlari(monkeypatch) -> None:
    giris, cikis, hata = SahteAkis(), SahteAkis(), SahteAkis()
    monkeypatch.setattr(sys, "stdin", giris)
    monkeypatch.setattr(sys, "stdout", cikis)
    monkeypatch.setattr(sys, "stderr", hata)

    kodlama.ortami_utf8_yap()

    assert giris.cagrilar == [{"encoding": "utf-8", "errors": "strict"}]
    assert cikis.cagrilar == [{"encoding": "utf-8", "errors": "replace"}]
    assert hata.cagrilar == [{"encoding": "utf-8", "errors": "replace"}]


def test_ortami_utf8_yap_uygunsuz_akislari_yutar(monkeypatch) -> None:
    class AkisDegil:
        pass

    monkeypatch.setattr(sys, "stdin", None)
    monkeypatch.setattr(sys, "stdout", AkisDegil())
    monkeypatch.setattr(sys, "stderr", SahteAkis(hata=ValueError("kapanmış akış")))

    kodlama.ortami_utf8_yap()  # istisna sızmamalı


# ── (c) aç() builtin'i ────────────────────────────────────────────────────

def test_acik_metin_modunda_utf8_varsayilani(tmp_path) -> None:
    dosya = tmp_path / "turkce.txt"
    icerik = "Türkçe şğİı → 中文\n"
    dosya.write_text(icerik, encoding="utf-8")

    with esleme.PARS_BUILTINS["açık"](dosya) as akis:
        assert akis.read() == icerik


def test_acik_konumsal_buffering_ile_de_utf8(tmp_path) -> None:
    dosya = tmp_path / "satirlar.txt"
    dosya.write_text("şğ\n", encoding="utf-8")

    with esleme._utf8_acik(dosya, "r", 1) as akis:
        assert akis.read() == "şğ\n"


def test_acik_acik_kodlama_korunur(tmp_path) -> None:
    dosya = tmp_path / "latin.txt"
    dosya.write_bytes("café".encode("latin-1"))

    with esleme._utf8_acik(dosya, encoding="latin-1") as akis:
        assert akis.read() == "café"


def test_acik_konumsal_kodlama_cift_verilmez(tmp_path) -> None:
    dosya = tmp_path / "latin2.txt"
    dosya.write_bytes("é".encode("latin-1"))

    with esleme._utf8_acik(dosya, "r", -1, "latin-1") as akis:
        assert akis.read() == "é"


def test_acik_ikili_mod_korunur(tmp_path) -> None:
    dosya = tmp_path / "veri.bin"
    dosya.write_bytes(b"\xff\xfe\x00")

    with esleme._utf8_acik(dosya, "rb") as akis:
        assert akis.read() == b"\xff\xfe\x00"


# ── (d) CRLF .pars ────────────────────────────────────────────────────────

def test_crlf_satir_sonlu_pars_calisir(tmp_path, capsys) -> None:
    dosya = tmp_path / "crlf.pars"
    dosya.write_bytes(
        'yaz("merhaba")\r\ntoplam = 2 + 3\r\nyaz(toplam)\r\n'.encode("utf-8"))
    kod = dosya.read_bytes().decode("utf-8")  # satır sonları çevrilmeden

    assert pars.calistir(kod, dosya_adi=str(dosya)) is True
    cikti = capsys.readouterr().out
    assert "merhaba" in cikti
    assert "5" in cikti


# ── (e) CLI giriş noktaları ───────────────────────────────────────────────

def _yardimciyi_izle(monkeypatch) -> list[bool]:
    cagrilar: list[bool] = []
    monkeypatch.setattr(
        kodlama, "ortami_utf8_yap", lambda: cagrilar.append(True))
    return cagrilar


def test_komutlar_main_yardimciyi_cagirir(monkeypatch, capsys) -> None:
    cagrilar = _yardimciyi_izle(monkeypatch)
    assert komutlar.main(["--sürüm"]) is None
    assert cagrilar == [True]


def test_paket_main_yardimciyi_cagirir(monkeypatch, capsys) -> None:
    cagrilar = _yardimciyi_izle(monkeypatch)
    assert paket.main([]) == 0
    assert cagrilar == [True]


def test_python_modu_main_yardimciyi_cagirir(monkeypatch) -> None:
    cagrilar = _yardimciyi_izle(monkeypatch)
    assert python_modu.main(["-c", "x = 1"]) == 0
    assert cagrilar == [True]


def test_kopru_main_yardimciyi_cagirir(monkeypatch, capsys) -> None:
    cagrilar = _yardimciyi_izle(monkeypatch)
    assert kopru.main(["--yardım"]) == 0
    assert cagrilar == [True]


def test_repl_yardimciyi_cagirir(monkeypatch, capsys) -> None:
    cagrilar = _yardimciyi_izle(monkeypatch)

    def sahte_girdi(*_argumanlar, **_secenekler):
        raise EOFError

    monkeypatch.setattr("builtins.input", sahte_girdi)
    repl.repl_baslat()
    assert cagrilar == [True]
