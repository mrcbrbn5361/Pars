"""Benchmark doğrulama kuralları Docker gerektirmeden sınanır."""

import json
import sys

import pytest

from benchmark.olc import olc, sonuc_dogru
from tools import pars_benchmark


@pytest.mark.parametrize(("cikti", "beklenen"), [
    ("333283335000\n", True),
    ("333283335000.0\n", True),
    ("313283335000", False),
    ("Satır 1\n333283335000", False),
    ("NaN", False),
])
def test_benchmark_tek_dogru_sayisal_ciktiyi_kabul_eder(cikti, beklenen):
    assert sonuc_dogru(cikti, "333283335000") is beklenen


def test_turkce_python_basligi_olcum_ciktisindan_ayrilir():
    cikti = (
        "Türkçe Python v1.1\n----- ÇEVRİLMİŞ PYTHON KODU -----\n"
        "print(333283335000)\n\n---------------------------------\n333283335000\n"
    )
    assert sonuc_dogru(cikti, "333283335000", "türkçe-python")
    assert not sonuc_dogru(cikti + "Hata\n", "333283335000", "türkçe-python")


def test_benchmark_yanlis_sonucu_olcum_olarak_kaydetmez(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    kayit = olc([sys.executable, "-c", "print(2)"], "3", 2)
    assert kayit["durum"] == "başarısız"
    assert "örnekler_ms" not in kayit


def test_benchmark_surum_kaydi_gorsel_ve_plani_denetler(tmp_path, monkeypatch):
    plan = tmp_path / "PLAN.md"
    plan.write_text("## 1.0.8\n\n### Doğrulama\n\n### Sonraki sürüm\n", encoding="utf-8")
    monkeypatch.setattr(pars_benchmark, "PLAN", plan)
    monkeypatch.setattr(pars_benchmark, "__version__", "1.0.8")
    monkeypatch.setattr(pars_benchmark, "girdi_ozeti", lambda: "girdi")
    gorsel = tmp_path / "benchmark.png"
    gorsel.write_bytes(b"grafik")
    hedefler = [
        {"ad": ad, "durum": "geçti", "örnekler_ms": [1.0] * 5}
        for ad in ("CPython", "PARS")
    ]
    rapor = {
        "sürüm": "1.0.8", "girdi_sha256": "girdi", "tekrar": 5,
        "grafik_sha256": pars_benchmark.ozet(gorsel), "hedefler": hedefler,
    }
    (tmp_path / "sonuclar.json").write_text(json.dumps(rapor), encoding="utf-8")
    ayar = {"hedefler": hedefler}
    pars_benchmark.surum_kaydini_dogrula(ayar, tmp_path)

    plan.write_text("## 1.0.9\n", encoding="utf-8")
    with pytest.raises(ValueError, match="PLAN"):
        pars_benchmark.surum_kaydini_dogrula(ayar, tmp_path)

    gorsel.write_bytes(b"degisti")
    with pytest.raises(ValueError, match="görseli"):
        pars_benchmark.surum_kaydini_dogrula(ayar, tmp_path)
