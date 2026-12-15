"""Sürüm tutarlılığı testleri (9-devri sürüm politikası)."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pars

PROJE_KOKU = Path(__file__).resolve().parents[1]


def test_surum_bicimi_ve_devir_kurali() -> None:
    """__version__ MAJOR.MINOR.PATCH biçiminde ve 9-devri kuralına uygun."""
    assert re.fullmatch(r"\d+\.\d+\.\d+", pars.__version__)
    bilesenler = [int(parca) for parca in pars.__version__.split(".")]
    # 1.0.5 politikası: hiçbir bileşen 10'a ulaşmaz; 9'dan sonra üst düzey artar.
    assert all(0 <= parca <= 9 for parca in bilesenler), pars.__version__


def test_vscode_uzantisi_surumu_ile_ayni() -> None:
    """VS Code uzantısı, çekirdek PARS sürümüyle aynı numarayı taşımalı."""
    package = PROJE_KOKU / "vscode-uzantisi" / "package.json"
    veri = json.loads(package.read_text(encoding="utf-8"))
    assert veri["version"] == pars.__version__
