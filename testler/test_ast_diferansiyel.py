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
    AST_ONLY,
    MATCH,
    SENARYOLAR,
    SONUC_SINIFLARI,
    beklenen_sinifi_veya_surum_uyarlamasi,
    degerlendir,
    json_rapor,
    markdown_rapor,
    sayilar,
    tum_sonuclar,
)


@pytest.mark.parametrize('senaryo', SENARYOLAR, ids=[senaryo.ad for senaryo in SENARYOLAR])
def test_senaryo_sinifi(senaryo):
    sonuc = degerlendir(senaryo)
    assert sonuc.sinif == beklenen_sinifi_veya_surum_uyarlamasi(senaryo), sonuc.ayrinti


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


def _senaryo(ad):
    """Adı verilen AST senaryosunu döndürür."""
    return next(senaryo for senaryo in SENARYOLAR if senaryo.ad == ad)


PEP695_SENARYOLARI = (
    'tip-parametresi-fonksiyon',
    'tip-parametresi-sinif',
    'genel-sinif',
    'genel-fonksiyon-cagri',
)


@pytest.mark.parametrize('surum', [(3, 10), (3, 11)])
@pytest.mark.parametrize('ad', PEP695_SENARYOLARI)
def test_pep695_desteklenmeyen_surumde_ast_only(ad, surum):
    """PEP 695 generic sözdizimi 3.12 öncesinde çeviricide AST_ONLY verir."""
    assert beklenen_sinifi_veya_surum_uyarlamasi(_senaryo(ad), surum) == AST_ONLY


@pytest.mark.parametrize('surum', [(3, 12), (3, 13), (3, 14)])
@pytest.mark.parametrize('ad', PEP695_SENARYOLARI)
def test_pep695_desteklenen_surumde_match(ad, surum):
    """PEP 695 3.12 ve sonrasında iki hat da kabul eder: MATCH."""
    assert beklenen_sinifi_veya_surum_uyarlamasi(_senaryo(ad), surum) == MATCH


def test_dene_yildiz_surum_uyarlamasi():
    """except* 3.11'de geldi: 3.10'da AST_ONLY, sonrasında MATCH."""
    senaryo = _senaryo('dene-yildiz')
    assert beklenen_sinifi_veya_surum_uyarlamasi(senaryo, (3, 10)) == AST_ONLY
    assert beklenen_sinifi_veya_surum_uyarlamasi(senaryo, (3, 11)) == MATCH
    assert beklenen_sinifi_veya_surum_uyarlamasi(senaryo, (3, 12)) == MATCH


def test_dene_yildiz_karisik_ve_ciblak_surumden_bagimsiz():
    """Karışık/çıplak except* her sürümde aynı sınıfı korur (uyarlama yok)."""
    for ad in ('dene-yildiz-karisik', 'dene-yildiz-ciblak'):
        senaryo = _senaryo(ad)
        for surum in ((3, 10), (3, 11), (3, 12), (3, 14)):
            assert beklenen_sinifi_veya_surum_uyarlamasi(senaryo, surum) == senaryo.beklenen_sinif


def test_surum_uyarlamasi_varsayilani_korur():
    """Sürüme bağlı olmayan senaryolar her sürümde tanımlı beklentiyi korur."""
    senaryo = _senaryo('sayi-sabiti')
    for surum in ((3, 10), (3, 11), (3, 12), (3, 14)):
        assert beklenen_sinifi_veya_surum_uyarlamasi(senaryo, surum) == senaryo.beklenen_sinif


def test_surum_bilgisi_varsayilan_calisan_surum():
    """Sürüm verilmezse çalışan Python sürümü kullanılır."""
    senaryo = _senaryo('dene-yildiz')
    assert (beklenen_sinifi_veya_surum_uyarlamasi(senaryo)
            == beklenen_sinifi_veya_surum_uyarlamasi(senaryo, sys.version_info))
