"""Differential tip analizi testleri (AST/runtime karşılaştırmasından bağımsız)."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from diferansiyel_altyapisi import (  # noqa: E402
    TIP_SENARYOLARI,
    TIP_SONUC_SINIFLARI,
    tip_degerlendir,
    tip_json_rapor,
    tip_sayilari,
    tum_tip_sonuclari,
)


@pytest.mark.parametrize(
    'senaryo', TIP_SENARYOLARI, ids=[senaryo.ad for senaryo in TIP_SENARYOLARI])
def test_tip_senaryosu(senaryo):
    sonuc = tip_degerlendir(senaryo)
    assert sonuc.sinif == senaryo.beklenen, sonuc.ayrinti


def test_en_az_20_tip_senaryosu():
    assert len(TIP_SENARYOLARI) >= 20


def test_tip_siniflari_gecerli():
    for sonuc in tum_tip_sonuclari():
        assert sonuc.sinif in TIP_SONUC_SINIFLARI


def test_tip_sayilari_toplami():
    sonuclar = tum_tip_sonuclari()
    assert sum(tip_sayilari(sonuclar).values()) == len(sonuclar)


def test_tip_json_raporu_deterministik():
    ilk = tip_json_rapor(tum_tip_sonuclari())
    ikinci = tip_json_rapor(tum_tip_sonuclari())
    assert ilk == ikinci
    veri = json.loads(ilk)
    assert veri['toplam'] == len(TIP_SENARYOLARI)
    assert set(veri['sayilar']) == set(TIP_SONUC_SINIFLARI)
