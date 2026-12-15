"""AST hattı (parser + anlambilim) ile mevcut çevirici arasında differential testler.

Altyapı `testler/diferansiyel_altyapisi.py` içindedir; bu dosya yalnızca
pytest arayüzünü ve rapor doğrulamalarını sağlar.
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from diferansiyel_altyapisi import (  # noqa: E402
    SENARYOLAR,
    SONUC_SINIFLARI,
    degerlendir,
    json_rapor,
    markdown_rapor,
    sayilar,
    tum_sonuclar,
)


@pytest.mark.parametrize('senaryo', SENARYOLAR, ids=[senaryo.ad for senaryo in SENARYOLAR])
def test_senaryo_sinifi(senaryo):
    sonuc = degerlendir(senaryo)
    assert sonuc.sinif == senaryo.beklenen_sinif, sonuc.ayrinti


def test_en_az_40_senaryo():
    assert len(SENARYOLAR) >= 40


def test_tum_senaryolar_gecerli_sinif():
    for sonuc in tum_sonuclar():
        assert sonuc.sinif in SONUC_SINIFLARI


def test_rapor_sayilari_toplami():
    sonuclar = tum_sonuclar()
    rapor_sayilari = sayilar(sonuclar)
    assert set(rapor_sayilari) == set(SONUC_SINIFLARI)
    assert sum(rapor_sayilari.values()) == len(sonuclar)


def test_json_rapor_deterministik():
    ilk = json_rapor(tum_sonuclar())
    ikinci = json_rapor(tum_sonuclar())
    assert ilk == ikinci
    veri = json.loads(ilk)
    assert veri['toplam'] == len(SENARYOLAR)
    assert set(veri['sayilar']) == set(SONUC_SINIFLARI)


def test_markdown_ve_json_rapor_dosyalari(tmp_path):
    sonuclar = tum_sonuclar()
    (tmp_path / 'rapor.json').write_text(json_rapor(sonuclar), encoding='utf-8')
    (tmp_path / 'rapor.md').write_text(markdown_rapor(sonuclar), encoding='utf-8')

    veri = json.loads((tmp_path / 'rapor.json').read_text(encoding='utf-8'))
    markdown = (tmp_path / 'rapor.md').read_text(encoding='utf-8')
    assert veri['toplam'] == len(sonuclar)
    assert '# AST Differential Test Raporu' in markdown
    for sinif in SONUC_SINIFLARI:
        assert sinif in markdown
