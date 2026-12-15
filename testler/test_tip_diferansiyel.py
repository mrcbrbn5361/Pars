"""Differential tip analizi testleri (AST/runtime karşılaştırmasından bağımsız)."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from diferansiyel_altyapisi import (  # noqa: E402
    TIP_FARK,
    TIP_HATA_FARKI,
    TIP_MATCH,
    TIP_SENARYOLARI,
    TIP_SONUC_SINIFLARI,
    beklenen_tip_sinifi_veya_surum_uyarlamasi,
    tip_degerlendir,
    tip_json_rapor,
    tip_sayilari,
    tum_tip_sonuclari,
)


@pytest.mark.parametrize(
    'senaryo', TIP_SENARYOLARI, ids=[senaryo.ad for senaryo in TIP_SENARYOLARI])
def test_tip_senaryosu(senaryo):
    sonuc = tip_degerlendir(senaryo)
    assert sonuc.sinif == beklenen_tip_sinifi_veya_surum_uyarlamasi(senaryo), sonuc.ayrinti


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


def _tip_senaryosu(ad):
    """Adı verilen tip senaryosunu döndürür."""
    return next(senaryo for senaryo in TIP_SENARYOLARI if senaryo.ad == ad)


@pytest.mark.parametrize('surum', [(3, 10), (3, 11), (3, 12), (3, 13)])
def test_liste_anotasyon_pep649_oncesi(surum):
    """PEP 649 öncesinde liste[T] anotasyonu çalışma zamanında hata verir."""
    senaryo = _tip_senaryosu('liste-anotasyon')
    assert beklenen_tip_sinifi_veya_surum_uyarlamasi(senaryo, surum) == TIP_HATA_FARKI


@pytest.mark.parametrize('surum', [(3, 14), (3, 15)])
def test_liste_anotasyon_pep649_sonrasi(surum):
    """PEP 649 sonrasında anotasyon ertelenir; yalnızca tip farkı kalır."""
    senaryo = _tip_senaryosu('liste-anotasyon')
    assert beklenen_tip_sinifi_veya_surum_uyarlamasi(senaryo, surum) == TIP_FARK


@pytest.mark.parametrize('surum', [(3, 10), (3, 11), (3, 12), (3, 13)])
def test_liste_dogru_pep649_oncesi(surum):
    """PEP 649 öncesinde doğru anotasyon bile çalışma zamanında hata verir."""
    senaryo = _tip_senaryosu('liste-dogru')
    assert beklenen_tip_sinifi_veya_surum_uyarlamasi(senaryo, surum) == TIP_FARK


@pytest.mark.parametrize('surum', [(3, 14), (3, 15)])
def test_liste_dogru_pep649_sonrasi(surum):
    """PEP 649 sonrasında anotasyon değerlendirilmez ve sonuç eşleşir."""
    senaryo = _tip_senaryosu('liste-dogru')
    assert beklenen_tip_sinifi_veya_surum_uyarlamasi(senaryo, surum) == TIP_MATCH


def test_diger_tip_senaryolari_varsayilani_korur():
    """Sürüme bağlı olmayan tip senaryoları tanımlı beklentiyi korur."""
    senaryo = _tip_senaryosu('anotasyon-uyumlu')
    for surum in ((3, 10), (3, 12), (3, 14)):
        assert beklenen_tip_sinifi_veya_surum_uyarlamasi(senaryo, surum) == senaryo.beklenen
