"""Sürüm tutarlılığı testleri (9-devri sürüm politikası)."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pars

PROJE_KOKU = Path(__file__).resolve().parents[1]


def test_surum_bicimi_ve_devir_kurali() -> None:
    """__version__ MAJOR.MINOR.PATCH biçiminde ve 9-devri kuralına uygun."""
    assert re.fullmatch(r"(0|[1-9][0-9]*)\.[0-9]\.[0-9]", pars.__version__)


def test_vscode_uzantisi_surumu_ile_ayni() -> None:
    """VS Code uzantısı, çekirdek PARS sürümüyle aynı numarayı taşımalı."""
    package = PROJE_KOKU / "vscode-uzantisi" / "package.json"
    veri = json.loads(package.read_text(encoding="utf-8"))
    assert veri["version"] == pars.__version__
