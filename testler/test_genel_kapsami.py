"""`genel` (global) anahtar kelimesinin eşleme ve gerçek yürütme testleri."""

from __future__ import annotations

import pytest

from pars.cekirdek.esleme import KELIME_ESLEME
from pars.cekirdek.yurutucu import calistir


def test_genel_global_olarak_eslenir() -> None:
    assert KELIME_ESLEME['genel'] == 'global'


def test_genel_fonksiyon_icinde_ust_duzey_degiskeni_gunceller(
    capsys: pytest.CaptureFixture[str],
) -> None:
    kod = (
        "x = 0\n"
        "fonksiyon guncelle():\n"
        "    genel x\n"
        "    x = 42\n"
        "guncelle()\n"
        "yaz(x)\n"
    )
    assert calistir(kod) is True
    assert capsys.readouterr().out.strip() == "42"
