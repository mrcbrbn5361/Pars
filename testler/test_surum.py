"""Sürüm tutarlılığı ve 9-devri sürüm politikası testleri."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pars
from tools.pars_autopilot.versioning import sonraki_surum, surumu_coz

PROJE_KOKU = Path(__file__).resolve().parents[1]


def test_surum_bicimi_ve_devir_kurali() -> None:
    """z.y.x biçiminde z sınırsız; y ve x tek basamaklıdır."""
    assert re.fullmatch(r"\d+\.\d\.\d", pars.__version__)
    major, minor, patch = surumu_coz(pars.__version__)
    assert major >= 0
    assert 0 <= minor <= 9
    assert 0 <= patch <= 9


def test_ozel_surum_devir_oruntusu() -> None:
    """Her bileşen kendi sınırında devredilir; ana sürüm sınırsız büyür."""
    ornekler = {
        "1.0.5": "1.0.6",
        "1.0.8": "1.0.9",
        "1.0.9": "1.1.0",
        "1.1.9": "1.2.0",
        "1.8.9": "1.9.0",
        "1.9.9": "2.0.0",
        "2.9.9": "3.0.0",
        "9.9.9": "10.0.0",
        "10.9.9": "11.0.0",
        "11.9.9": "12.0.0",
    }
    for mevcut, beklenen in ornekler.items():
        assert sonraki_surum(mevcut) == beklenen


def test_gecersiz_surum_bilesenlerini_reddet() -> None:
    """MINOR/PATCH iki basamaklı olamaz."""
    for gecersiz in ("1.10.0", "1.0.10", "01.0.0", "1.-1.0", "1.0"):
        try:
            surumu_coz(gecersiz)
        except ValueError:
            continue
        raise AssertionError(f"Geçersiz sürüm kabul edildi: {gecersiz}")


def test_vscode_uzantisi_surumu_ile_ayni() -> None:
    """VS Code uzantısı, çekirdek PARS sürümüyle aynı numarayı taşımalı."""
    package = PROJE_KOKU / "vscode-uzantisi" / "package.json"
    veri = json.loads(package.read_text(encoding="utf-8"))
    assert veri["version"] == pars.__version__


from tools.pars_autopilot.versioning import sonraki_surum, surumu_coz


def test_ozel_surum_devir_oruntusu() -> None:
    """Her bileşen kendi sınırında devredilir; ana sürüm sınırsız büyür."""
    ornekler = {
        "1.0.5": "1.0.6",
        "1.0.8": "1.0.9",
        "1.0.9": "1.1.0",
        "1.1.9": "1.2.0",
        "1.8.9": "1.9.0",
        "1.9.9": "2.0.0",
        "2.9.9": "3.0.0",
        "9.9.9": "10.0.0",
        "10.9.9": "11.0.0",
        "11.9.9": "12.0.0",
    }
    for mevcut, beklenen in ornekler.items():
        assert sonraki_surum(mevcut) == beklenen


def test_gecersiz_surum_bilesenlerini_reddet() -> None:
    """MINOR/PATCH iki basamaklı olamaz."""
    for gecersiz in ("1.10.0", "1.0.10", "01.0.0", "1.-1.0", "1.0"):
        try:
            surumu_coz(gecersiz)
        except ValueError:
            continue
        raise AssertionError(f"Geçersiz sürüm kabul edildi: {gecersiz}")
