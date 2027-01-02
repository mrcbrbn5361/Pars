# -*- coding: utf-8 -*-
"""PARS otopilot sürüm, durum, envanter, CLI ve katalog testleri.

Testler gerçek ``.autopilot/`` dizinine yazmaz. Sürüm kayıtları ve katalog
depodan okunur. Ağ çağrısı yapılmaz.
"""

import json
import os
import shutil
import sys
from datetime import timezone
from pathlib import Path

import pytest

from tools.pars_autopilot import (
    cli,
    cpython_tarayici,
    inventory,
    state,
    versioning,
)

PROJE_KOKU = Path(__file__).resolve().parents[1]
GERCEK_AUTOPILOT = PROJE_KOKU / '.autopilot'


@pytest.fixture(autouse=True)
def _fsync_hemen_doner(monkeypatch):
    """Disk fsync'i yavaş ortamlarda testleri yavaşlatmasın."""
    monkeypatch.setattr(state.os, 'fsync', lambda _fd: None)


# ── Ortak sentetik durum yardımcıları ────────────────────────────────────

def _ornek_roadmap():
    return {
        'sema_surumu': 1,
        'proje': 'PARS',
        'mevcut_surum': '1.0.5',
        'hedef_surum': '1.0.6',
        'asamalar': [
            {
                'id': 'ASAMA-A',
                'ad': 'Sıfır',
                'durum': 'pending',
                'gorevler': [
                    {'id': '0.1', 'ad': 'Birinci', 'durum': 'pending',
                     'notlar': ''},
                    {'id': '0.2', 'ad': 'İkinci', 'durum': 'pending',
                     'notlar': ''},
                ],
            },
            {
                'id': 'ASAMA-B',
                'ad': 'Bir',
                'durum': 'pending',
                'gorevler': [
                    {'id': '1.1', 'ad': 'Üçüncü', 'durum': 'pending',
                     'notlar': ''},
                ],
            },
        ],
    }


def _ornek_state():
    return {
        'sema_surumu': 1,
        'proje': 'PARS',
        'mevcut_surum': '1.0.5',
        'hedef_surum': '1.0.6',
        'aktif_asama': 'ASAMA-A',
        'aktif_gorev': None,
        'siradaki_gorev': '0.1',
        'durum': 'devam',
        'guncelleme_zamani': '2026-01-01T00:00:00Z',
        'son_calistirma': None,
    }


def _durum_dosyalari_yaz(dizin, surum=None, sonraki=None):
    import pars

    surum = surum or pars.__version__
    sonraki = sonraki or versioning.sonraki_surum_metni(surum)
    roadmap = _ornek_roadmap()
    roadmap['mevcut_surum'] = surum
    roadmap['hedef_surum'] = sonraki
    state_verisi = _ornek_state()
    state_verisi['mevcut_surum'] = surum
    state_verisi['hedef_surum'] = sonraki
    version = {
        'mevcut': surum,
        'sonraki': sonraki,
        'hedef': sonraki,
        'kural': '9-devri',
        'not': 'test notu',
    }
    progress = {
        'sema_surumu': 1,
        'kayitlar': [],
        'ozet': state._ozet_hesapla(roadmap, []),
        'guncelleme_zamani': '2026-01-01T00:00:00Z',
    }
    state.json_yaz('ROADMAP', roadmap, dizin)
    state.json_yaz('STATE', state_verisi, dizin)
    state.json_yaz('VERSION', version, dizin)
    state.json_yaz('PROGRESS', progress, dizin)
    state.json_yaz('FAILURES', {'sema_surumu': 1, 'hatalar': []}, dizin)
    state.json_yaz('LOCK', {'kilitli': False, 'pid': None, 'zaman': None},
                   dizin)
    state.json_yaz('INVENTORY', inventory.envanter_uret(dizin), dizin)
    return dizin


@pytest.fixture
def otopilot_dizini(tmp_path, monkeypatch):
    dizin = tmp_path / 'autopilot'
    _durum_dosyalari_yaz(dizin)
    monkeypatch.setenv('PARS_OTOPILOT_DIZINI', str(dizin))
    return dizin


# ── versioning ───────────────────────────────────────────────────────────

def test_depodaki_surum_kayitlari():
    mevcut = cli._pars_surumu()
    sonraki = versioning.sonraki_surum_metni(mevcut)
    surum = state.json_oku('VERSION', GERCEK_AUTOPILOT)
    assert surum['mevcut'] == mevcut
    assert surum['sonraki'] == surum['hedef'] == sonraki
    for dosya in ('STATE', 'ROADMAP'):
        veri = state.json_oku(dosya, GERCEK_AUTOPILOT)
        assert veri['mevcut_surum'] == mevcut
        assert veri['hedef_surum'] == sonraki


@pytest.mark.parametrize('mevcut,beklenen', [
    ('1.0.0', '1.0.1'),
    ('1.0.7', '1.0.8'),
    ('1.0.8', '1.0.9'),
    ('1.0.9', '1.1.0'),
    ('1.1.0', '1.1.1'),
    ('1.1.9', '1.2.0'),
    ('1.8.9', '1.9.0'),
    ('1.9.9', '2.0.0'),
    ('2.0.0', '2.0.1'),
    ('2.9.9', '3.0.0'),
    ('9.9.9', '10.0.0'),
    ('10.0.0', '10.0.1'),
    ('10.9.9', '11.0.0'),
    ('99.9.9', '100.0.0'),
    ('999.9.9', '1000.0.0'),
])
def test_sonraki_surum_dokuz_devri_sinirlari(mevcut, beklenen):
    assert versioning.gecerli_mi(mevcut) is True
    assert versioning.sonraki_surum_metni(mevcut) == beklenen
    assert versioning.bicimle(versioning.sonraki_surum(mevcut)) == beklenen
    assert versioning.ayristir(mevcut) == tuple(
        int(parca) for parca in mevcut.split('.')
    )


@pytest.mark.parametrize('metin', [
    '1.0.10', '1.10.0', '01.0.0', '1.0', '1.0.5.0', ' 1.0.5', '1.0.5 ',
    'v1.0.5', '-1.0.0', '', '1.-0.1', '1.0.-1', '1.0.a', '1,0,5',
    '00.1.1', '1.00.1', '1.0.05', '1.0.5\n', '1.0.1.0',
])
def test_gecersiz_surumler_reddedilir(metin):
    assert versioning.gecerli_mi(metin) is False
    with pytest.raises(ValueError):
        versioning.ayristir(metin)
    with pytest.raises(ValueError):
        versioning.sonraki_surum(metin)
    with pytest.raises(ValueError):
        versioning.sonraki_surum_metni(metin)


def test_gecerli_mi_ve_ayristir_sinir_durumlari():
    assert versioning.gecerli_mi('0.0.0') is True
    assert versioning.ayristir('0.0.0') == (0, 0, 0)
    assert versioning.ayristir('10.9.9') == (10, 9, 9)
    assert versioning.ayristir('123456789.0.1') == (123456789, 0, 1)
    assert versioning.gecerli_mi('1.0.5') is True
    assert versioning.gecerli_mi(105) is False
    assert versioning.gecerli_mi(None) is False
    with pytest.raises(ValueError):
        versioning.ayristir(123)
    with pytest.raises(ValueError):
        versioning.ayristir(None)


def test_sonraki_surum_demet_girdisi_ve_donusu():
    assert versioning.sonraki_surum((1, 0, 9)) == (1, 1, 0)
    assert versioning.sonraki_surum((1, 9, 9)) == (2, 0, 0)
    assert versioning.sonraki_surum((0, 0, 0)) == (0, 0, 1)
    assert versioning.sonraki_surum((1, 0, 5)) == (1, 0, 6)
    with pytest.raises(ValueError):
        versioning.sonraki_surum((1, 10, 0))
    with pytest.raises(ValueError):
        versioning.sonraki_surum((1, 0))
    with pytest.raises(ValueError):
        versioning.sonraki_surum((-1, 0, 0))
    with pytest.raises(ValueError):
        versioning.sonraki_surum((True, 0, 0))


def test_bicimle_dogrulama():
    assert versioning.bicimle((0, 0, 0)) == '0.0.0'
    assert versioning.bicimle((1, 0, 6)) == '1.0.6'
    assert versioning.bicimle((10, 9, 9)) == '10.9.9'
    assert versioning.bicimle((100, 2, 9)) == '100.2.9'
    for gecersiz in (
        '1.0.5', (1, 0), (1, 0, 5, 0), (-1, 0, 0), (1, 10, 0),
        (1, 0, 10), (1, 0, -1), (True, 0, 0), (1.0, 0, 0), (1, '0', 5),
        None,
    ):
        with pytest.raises(ValueError):
            versioning.bicimle(gecersiz)


def test_versioning_cli_ana(capsys):
    assert versioning._ana(['1.0.5']) == 0
    assert capsys.readouterr().out.strip() == '1.0.6'
    assert versioning._ana(['--dogrula', '1.0.9']) == 0
    assert 'Geçerli sürüm: 1.0.9' in capsys.readouterr().out
    assert versioning._ana(['--dogrula', '1.0.10']) == 1
    assert 'Geçersiz sürüm' in capsys.readouterr().err
    assert versioning._ana(['1.0.10']) == 1
    assert 'Hata:' in capsys.readouterr().err
    with pytest.raises(SystemExit) as hata:
        versioning._ana([])
    assert hata.value.code == 1
    with pytest.raises(SystemExit) as yardim:
        versioning._ana(['--yardim'])
    assert yardim.value.code == 0


# ── state: JSON okuma/yazma ──────────────────────────────────────────────

def test_json_yaz_ve_oku_bicimi(tmp_path):
    veri = {'b': 'türkçe ğüşıöç', 'a': [1, 2, {'x': None}]}
    state.json_yaz('STATE', veri, tmp_path)
    yol = tmp_path / 'STATE.json'
    ham = yol.read_bytes()
    assert not ham.startswith(b'\xef\xbb\xbf')
    metin = ham.decode('utf-8')
    assert '\r' not in metin
    assert metin.endswith('\n')
    assert 'türkçe ğüşıöç' in metin
    assert metin.index('"a"') < metin.index('"b"')
    assert state.json_oku('STATE', tmp_path) == veri
    assert [p.name for p in tmp_path.iterdir()] == ['STATE.json']


def test_json_oku_hata_durumlari(tmp_path):
    with pytest.raises(state.DurumHatasi):
        state.json_oku('STATE', tmp_path)
    (tmp_path / 'STATE.json').write_text('{bozuk', encoding='utf-8')
    with pytest.raises(state.DurumHatasi):
        state.json_oku('STATE', tmp_path)
    (tmp_path / 'STATE.json').write_text('[1, 2]', encoding='utf-8')
    with pytest.raises(state.DurumHatasi):
        state.json_oku('STATE', tmp_path)
    (tmp_path / 'STATE.json').write_bytes(b'\xff\xfe\x00')
    with pytest.raises(state.DurumHatasi):
        state.json_oku('STATE', tmp_path)
    with pytest.raises(state.DurumHatasi):
        state.json_oku('BILINMEYEN', tmp_path)
    with pytest.raises(state.DurumHatasi):
        state.json_yaz('BILINMEYEN', {}, tmp_path)


def test_json_yaz_atomik_hata_temizligi(tmp_path, monkeypatch):
    state.json_yaz('STATE', {'eski': True}, tmp_path)
    onceki = (tmp_path / 'STATE.json').read_text(encoding='utf-8')

    def patlat(*_args, **_kwargs):
        raise OSError('disk dolu')

    monkeypatch.setattr(state.os, 'replace', patlat)
    with pytest.raises(state.DurumHatasi):
        state.json_yaz('STATE', {'yeni': True}, tmp_path)
    assert (tmp_path / 'STATE.json').read_text(encoding='utf-8') == onceki
    assert [p.name for p in tmp_path.iterdir()] == ['STATE.json']


def test_varsayilan_dizin_ortam_degiskeni(tmp_path, monkeypatch):
    monkeypatch.setenv('PARS_OTOPILOT_DIZINI', str(tmp_path / 'ozel'))
    assert state.varsayilan_dizin() == tmp_path / 'ozel'
    monkeypatch.setenv('PARS_OTOPILOT_DIZINI', '   ')
    beklenen = Path(state.__file__).resolve().parents[2] / '.autopilot'
    assert state.varsayilan_dizin() == beklenen
    monkeypatch.delenv('PARS_OTOPILOT_DIZINI', raising=False)
    assert state.varsayilan_dizin() == beklenen


def test_simdi_ve_zaman_yardimcilari():
    simdi = state._simdi_iso()
    assert simdi.endswith('Z')
    cozulen = state._zaman_al(simdi)
    assert cozulen.tzinfo == timezone.utc
    assert state._zaman_al('2026-01-01T00:00:00+00:00').year == 2026
    assert state._zaman_al('2026-01-01T00:00:00').tzinfo == timezone.utc
    with pytest.raises(state.KilitHatasi):
        state._zaman_al('gecersiz')


# ── state: kilit ─────────────────────────────────────────────────────────

def test_kilit_al_dolu_cakisma_birak(tmp_path):
    assert state.kilit_durumu(tmp_path) == {
        'kilitli': False, 'pid': None, 'zaman': None,
    }
    kayit = state.kilit_al(tmp_path)
    assert kayit['kilitli'] is True
    assert kayit['pid'] == os.getpid()
    assert isinstance(kayit['zaman'], str) and kayit['zaman'].endswith('Z')
    assert isinstance(kayit['makine'], str)
    assert state.kilit_durumu(tmp_path) == kayit
    with pytest.raises(state.KilitHatasi):
        state.kilit_al(tmp_path)
    serbest = state.kilit_birak(tmp_path)
    assert serbest == {'kilitli': False, 'pid': None, 'zaman': None}
    assert state.kilit_durumu(tmp_path)['kilitli'] is False
    assert state.kilit_al(tmp_path)['kilitli'] is True


def test_kilit_bayat_devralma(tmp_path):
    state.json_yaz('LOCK', {
        'kilitli': True,
        'pid': 999999,
        'zaman': '2000-01-01T00:00:00Z',
    }, tmp_path)
    yeni = state.kilit_al(tmp_path, bayat_saniye=1800)
    assert yeni['kilitli'] is True
    assert yeni['pid'] == os.getpid()
    assert yeni['zaman'] != '2000-01-01T00:00:00Z'
    # Zamanı eksik/eski kayıtlar da devralınır.
    state.json_yaz('LOCK', {'kilitli': True, 'pid': 1}, tmp_path)
    assert state.kilit_al(tmp_path)['pid'] == os.getpid()
    state.json_yaz('LOCK', {'kilitli': True, 'pid': 1, 'zaman': None},
                   tmp_path)
    assert state.kilit_al(tmp_path)['pid'] == os.getpid()


@pytest.mark.parametrize('zaman', ['gecersiz', '', None])
def test_kilit_bozuk_veya_bos_zaman_devralinir(tmp_path, zaman):
    # Eski davranışta bozuk metin KilitHatasi veriyordu; düzeltme sonrası
    # geçersiz/boş/None zaman bayat kilit sayılıp devralınmalıdır.
    state.json_yaz('LOCK', {
        'kilitli': True, 'pid': 999999, 'zaman': zaman,
    }, tmp_path)
    yeni = state.kilit_al(tmp_path)
    assert yeni['kilitli'] is True
    assert yeni['pid'] == os.getpid()
    assert isinstance(yeni['zaman'], str) and yeni['zaman'].endswith('Z')
    assert yeni['zaman'] != 'gecersiz'
    assert state.kilit_durumu(tmp_path) == yeni


def test_kilit_zaman_alani_eksik_devralinir(tmp_path):
    state.json_yaz('LOCK', {'kilitli': True, 'pid': 999999}, tmp_path)
    yeni = state.kilit_al(tmp_path)
    assert yeni['kilitli'] is True
    assert yeni['pid'] == os.getpid()
    assert isinstance(yeni['zaman'], str) and yeni['zaman'].endswith('Z')
    assert state.kilit_durumu(tmp_path) == yeni


def test_kilit_gecerli_taze_cakisma_reddedilir(tmp_path):
    state.kilit_al(tmp_path)
    onceki = state.kilit_durumu(tmp_path)
    with pytest.raises(state.KilitHatasi):
        state.kilit_al(tmp_path)
    assert state.kilit_durumu(tmp_path) == onceki
    state.json_yaz('LOCK', {
        'kilitli': True, 'pid': 999999, 'zaman': state._simdi_iso(),
    }, tmp_path)
    with pytest.raises(state.KilitHatasi):
        state.kilit_al(tmp_path)


def test_kilit_baglam_yoneticisi_birakir(tmp_path):
    with state.kilit(tmp_path) as kayit:
        assert kayit['kilitli'] is True
        assert state.kilit_durumu(tmp_path)['kilitli'] is True
        with pytest.raises(state.KilitHatasi):
            state.kilit_al(tmp_path)
    assert state.kilit_durumu(tmp_path)['kilitli'] is False
    with pytest.raises(RuntimeError):
        with state.kilit(tmp_path):
            raise RuntimeError('hata')
    assert state.kilit_durumu(tmp_path)['kilitli'] is False


def test_kilit_durumu_bozuk_dosya(tmp_path):
    (tmp_path / 'LOCK.json').write_text('{bozuk', encoding='utf-8')
    with pytest.raises(state.KilitHatasi):
        state.kilit_durumu(tmp_path)


# ── state: görev durumu ve ilerleme ──────────────────────────────────────

def test_asama_durumu_turetme():
    def g(*durumlar):
        return [{'durum': durum} for durum in durumlar]

    assert state._asama_durumu([]) == 'pending'
    assert state._asama_durumu(g('pending', 'pending')) == 'pending'
    assert state._asama_durumu(g('pending', 'in_progress')) == 'in_progress'
    assert state._asama_durumu(g('implemented')) == 'in_progress'
    assert state._asama_durumu(g('testing', 'pending')) == 'in_progress'
    assert state._asama_durumu(g('passed', 'passed')) == 'passed'
    assert state._asama_durumu(g('passed', 'failed')) == 'failed'
    assert state._asama_durumu(g('pending', 'failed')) == 'failed'
    assert state._asama_durumu(g('blocked', 'pending')) == 'blocked'
    assert state._asama_durumu(g('blocked', 'in_progress')) == 'in_progress'
    assert state._asama_durumu(g('passed', 'implemented')) == 'in_progress'
    # Durumsuz kayıt 'pending' sayılır.
    assert state._asama_durumu([{}]) == 'pending'


def test_gorev_durumu_guncelle_asama_ve_state_turetir(tmp_path):
    roadmap = _ornek_roadmap()
    state.json_yaz('ROADMAP', roadmap, tmp_path)
    state.json_yaz('STATE', _ornek_state(), tmp_path)
    gorev = state.gorev_durumu_guncelle(
        '0.1', 'in_progress', 'başladı', dizin=tmp_path
    )
    assert gorev['id'] == '0.1'
    assert gorev['durum'] == 'in_progress'
    assert gorev['notlar'] == 'başladı'
    yeni_roadmap = state.json_oku('ROADMAP', tmp_path)
    asamalar = {a['id']: a for a in yeni_roadmap['asamalar']}
    assert asamalar['ASAMA-A']['durum'] == 'in_progress'
    assert asamalar['ASAMA-B']['durum'] == 'pending'
    state_verisi = state.json_oku('STATE', tmp_path)
    assert state_verisi['aktif_asama'] == 'ASAMA-A'
    assert state_verisi['aktif_gorev'] == '0.1'
    assert state_verisi['siradaki_gorev'] == '0.2'
    assert state_verisi['guncelleme_zamani'].endswith('Z')

    state.gorev_durumu_guncelle('0.1', 'implemented', dizin=tmp_path)
    assert state.json_oku('ROADMAP', tmp_path)['asamalar'][0][
        'durum'
    ] == 'in_progress'
    assert state.json_oku('STATE', tmp_path)['siradaki_gorev'] == '0.2'
    state.gorev_durumu_guncelle('0.1', 'passed', dizin=tmp_path)
    state.gorev_durumu_guncelle('0.2', 'passed', dizin=tmp_path)
    yeni_roadmap = state.json_oku('ROADMAP', tmp_path)
    asamalar = {a['id']: a for a in yeni_roadmap['asamalar']}
    assert asamalar['ASAMA-A']['durum'] == 'passed'
    state_verisi = state.json_oku('STATE', tmp_path)
    assert state_verisi['aktif_asama'] == 'ASAMA-B'
    assert state_verisi['aktif_gorev'] is None
    assert state_verisi['siradaki_gorev'] == '1.1'


def test_state_guncelle_asama_0_in_progress_korunur(tmp_path):
    roadmap = _ornek_roadmap()
    roadmap['asamalar'][0]['id'] = 'ASAMA-0'
    roadmap['asamalar'][1]['id'] = 'ASAMA-1'
    state.json_yaz('ROADMAP', roadmap, tmp_path)
    state_verisi = _ornek_state()
    state_verisi['aktif_asama'] = 'ASAMA-0'
    state.json_yaz('STATE', state_verisi, tmp_path)
    # ASAMA-0 in_progress olurken ASAMA-1 pending kalır; eski sentinel hatası
    # aktif_asama'yı yanlışlıkla ASAMA-1'e eziyordu.
    state.gorev_durumu_guncelle('0.1', 'in_progress', dizin=tmp_path)
    yeni_roadmap = state.json_oku('ROADMAP', tmp_path)
    asamalar = {a['id']: a for a in yeni_roadmap['asamalar']}
    assert asamalar['ASAMA-0']['durum'] == 'in_progress'
    assert asamalar['ASAMA-1']['durum'] == 'pending'
    state_verisi = state.json_oku('STATE', tmp_path)
    assert state_verisi['aktif_asama'] == 'ASAMA-0'
    assert state_verisi['aktif_gorev'] == '0.1'
    assert state_verisi['siradaki_gorev'] == '0.2'

    # Doğrudan _state_guncelle çağrısında da ASAMA-0 korunur.
    roadmap['asamalar'][0]['durum'] = 'in_progress'
    roadmap['asamalar'][1]['durum'] = 'pending'
    state._state_guncelle(roadmap, tmp_path)
    assert state.json_oku('STATE', tmp_path)['aktif_asama'] == 'ASAMA-0'


def test_gorev_durumu_guncelle_idempotent_ve_not(tmp_path):
    state.json_yaz('ROADMAP', _ornek_roadmap(), tmp_path)
    state.json_yaz('STATE', _ornek_state(), tmp_path)
    state.gorev_durumu_guncelle('0.1', 'implemented', 'ilk', dizin=tmp_path)
    roadmap_yolu = tmp_path / 'ROADMAP.json'
    icerik = roadmap_yolu.read_text(encoding='utf-8')
    mtime = roadmap_yolu.stat().st_mtime_ns
    state.gorev_durumu_guncelle('0.1', 'implemented', dizin=tmp_path)
    state.gorev_durumu_guncelle('0.1', 'implemented', 'ilk', dizin=tmp_path)
    assert roadmap_yolu.read_text(encoding='utf-8') == icerik
    assert roadmap_yolu.stat().st_mtime_ns == mtime
    gorev = state.gorev_durumu_guncelle(
        '0.1', 'implemented', 'yeni not', dizin=tmp_path
    )
    assert gorev['notlar'] == 'yeni not'
    assert state.json_oku('ROADMAP', tmp_path)['asamalar'][0][
        'gorevler'
    ][0]['notlar'] == 'yeni not'


def test_gorev_durumu_guncelle_gecersiz_girdiler(tmp_path):
    state.json_yaz('ROADMAP', _ornek_roadmap(), tmp_path)
    with pytest.raises(ValueError):
        state.gorev_durumu_guncelle('0.1', 'bilinmeyen', dizin=tmp_path)
    with pytest.raises(state.DurumHatasi):
        state.gorev_durumu_guncelle('9.9', 'passed', dizin=tmp_path)


def test_gorev_durumu_guncelle_failures_tekil_kayit(tmp_path):
    state.json_yaz('ROADMAP', _ornek_roadmap(), tmp_path)
    state.gorev_durumu_guncelle('0.1', 'failed', 'ilk hata', dizin=tmp_path)
    state.gorev_durumu_guncelle('0.1', 'failed', 'ikinci not',
                                dizin=tmp_path)
    hatalar = state.json_oku('FAILURES', tmp_path)['hatalar']
    assert len(hatalar) == 1
    kayit = hatalar[0]
    assert kayit['id'] == '0.1'
    assert kayit['asama'] == 'ASAMA-A'
    assert kayit['durum'] == 'failed'
    assert kayit['notlar'] == 'ilk hata'
    assert isinstance(kayit['zaman'], str)
    assert state.json_oku('ROADMAP', tmp_path)['asamalar'][0][
        'gorevler'
    ][0]['durum'] == 'failed'
    state.gorev_durumu_guncelle('0.1', 'blocked', 'engel', dizin=tmp_path)
    state.gorev_durumu_guncelle('0.2', 'failed', 'başka', dizin=tmp_path)
    hatalar = state.json_oku('FAILURES', tmp_path)['hatalar']
    assert len(hatalar) == 3
    assert {(h['id'], h['durum']) for h in hatalar} == {
        ('0.1', 'failed'), ('0.1', 'blocked'), ('0.2', 'failed'),
    }
    assert 'guncelleme_zamani' in state.json_oku('FAILURES', tmp_path)


def test_gorev_durumu_guncelle_state_yoksa_calismaz_hata_vermez(tmp_path):
    state.json_yaz('ROADMAP', _ornek_roadmap(), tmp_path)
    gorev = state.gorev_durumu_guncelle('0.1', 'passed', dizin=tmp_path)
    assert gorev['durum'] == 'passed'
    assert not (tmp_path / 'STATE.json').exists()


def test_ilerleme_kaydet_ekleme_guncelleme_ve_ozet(tmp_path):
    roadmap = _ornek_roadmap()
    state.json_yaz('ROADMAP', roadmap, tmp_path)
    state.json_yaz('STATE', _ornek_state(), tmp_path)
    state.json_yaz('PROGRESS', {
        'sema_surumu': 1, 'kayitlar': [],
        'ozet': state._ozet_hesapla(roadmap, []),
    }, tmp_path)
    ilk = state.ilerleme_kaydet({
        'calistirma_id': 'calisma-1',
        'toplam': 10,
        'basarili': 9,
        'basarisiz': 1,
        'lint': 'temiz',
        'mypy': 'temiz',
        'notlar': 'ilk koşu',
    }, dizin=tmp_path)
    assert len(ilk['kayitlar']) == 1
    kayit = ilk['kayitlar'][0]
    assert kayit['calistirma_id'] == 'calisma-1'
    assert kayit['toplam'] == 10
    assert isinstance(kayit['zaman'], str)
    ozet = ilk['ozet']
    assert ozet['toplam_gorev'] == 3
    assert ozet['tamamlanan_gorev'] == 0
    assert ozet['gecen_gorev'] == 0
    assert ozet['basarisiz_gorev'] == 0
    assert ozet['engelli_gorev'] == 0
    assert ozet['kayit_sayisi'] == 1
    assert ozet['gorev_durum_sayilari']['pending'] == 3
    assert ozet['asama_durumlari'] == {
        'ASAMA-A': 'pending', 'ASAMA-B': 'pending',
    }
    assert ozet['son_calistirma']['calistirma_id'] == 'calisma-1'
    assert 'son_guncelleme' in ozet
    state_verisi = state.json_oku('STATE', tmp_path)
    assert state_verisi['son_calistirma']['calistirma_id'] == 'calisma-1'
    assert state_verisi['guncelleme_zamani'] == ozet['son_guncelleme']

    # Aynı calistirma_id yeni kayıt eklemez, mevcut kaydı günceller.
    ikinci = state.ilerleme_kaydet({
        'calistirma_id': 'calisma-1',
        'toplam': 10,
        'basarili': 10,
        'basarisiz': 0,
        'notlar': 'ikinci koşu',
    }, dizin=tmp_path)
    assert len(ikinci['kayitlar']) == 1
    assert ikinci['kayitlar'][0]['basarili'] == 10
    assert ikinci['kayitlar'][0]['basarisiz'] == 0
    assert ikinci['kayitlar'][0]['notlar'] == 'ikinci koşu'
    assert ikinci['kayitlar'][0]['lint'] == 'temiz'
    assert ikinci['ozet']['kayit_sayisi'] == 1
    assert ikinci['ozet']['son_calistirma']['basarili'] == 10

    # Görev durumu değişince özet yeniden hesaplanır.
    state.gorev_durumu_guncelle('0.1', 'passed', dizin=tmp_path)
    ucuncu = state.ilerleme_kaydet({
        'calistirma_id': 'calisma-2', 'toplam': 12, 'basarili': 12,
        'basarisiz': 0,
    }, dizin=tmp_path)
    assert ucuncu['ozet']['kayit_sayisi'] == 2
    assert ucuncu['ozet']['gecen_gorev'] == 1
    assert ucuncu['ozet']['tamamlanan_gorev'] == 1
    assert ucuncu['ozet']['gorev_durum_sayilari']['passed'] == 1
    assert ucuncu['ozet']['asama_durumlari']['ASAMA-A'] == 'in_progress'


def test_ilerleme_kaydet_hatalari(tmp_path):
    with pytest.raises(state.DurumHatasi):
        state.ilerleme_kaydet({'toplam': 1}, dizin=tmp_path)
    with pytest.raises(state.DurumHatasi):
        state.ilerleme_kaydet({'calistirma_id': '  '}, dizin=tmp_path)
    state.json_yaz('PROGRESS', {'kayitlar': 'liste değil'}, tmp_path)
    state.json_yaz('ROADMAP', _ornek_roadmap(), tmp_path)
    with pytest.raises(state.DurumHatasi):
        state.ilerleme_kaydet({'calistirma_id': 'x'}, dizin=tmp_path)


def test_siradaki_gorev_sec_kilitsiz_ve_kilitli(tmp_path):
    state.json_yaz('ROADMAP', _ornek_roadmap(), tmp_path)
    state.json_yaz('STATE', _ornek_state(), tmp_path)
    secilmeyen = state.siradaki_gorev_sec(tmp_path, kilitle=False)
    assert secilmeyen['id'] == '0.1'
    assert secilmeyen['durum'] == 'pending'
    assert state.json_oku('ROADMAP', tmp_path)['asamalar'][0][
        'gorevler'
    ][0]['durum'] == 'pending'

    secilen = state.siradaki_gorev_sec(tmp_path)
    assert secilen['id'] == '0.1'
    assert secilen['durum'] == 'in_progress'
    assert state.json_oku('ROADMAP', tmp_path)['asamalar'][0][
        'gorevler'
    ][0]['durum'] == 'in_progress'
    state_verisi = state.json_oku('STATE', tmp_path)
    assert state_verisi['aktif_gorev'] == '0.1'
    assert state_verisi['siradaki_gorev'] == '0.2'

    state.gorev_durumu_guncelle('0.1', 'passed', dizin=tmp_path)
    state.gorev_durumu_guncelle('0.2', 'passed', dizin=tmp_path)
    state.gorev_durumu_guncelle('1.1', 'implemented', dizin=tmp_path)
    assert state.siradaki_gorev_sec(tmp_path) is None


def test_durum_ozeti(tmp_path):
    state.json_yaz('ROADMAP', _ornek_roadmap(), tmp_path)
    state.json_yaz('STATE', _ornek_state(), tmp_path)
    state.json_yaz('VERSION', {
        'mevcut': '1.0.5', 'sonraki': '1.0.6', 'hedef': '1.0.6',
    }, tmp_path)
    ozet = state.durum_ozeti(tmp_path)
    assert ozet['proje'] == 'PARS'
    assert ozet['mevcut_surum'] == '1.0.5'
    assert ozet['hedef_surum'] == '1.0.6'
    assert ozet['aktif_asama'] == 'ASAMA-A'
    assert ozet['aktif_gorev'] is None
    assert ozet['siradaki_gorev'] == '0.1'
    assert ozet['durum'] == 'devam'
    assert ozet['asama_sayisi'] == 2
    assert ozet['gorev_sayisi'] == 3
    assert ozet['gorev_durum_sayilari']['pending'] == 3
    assert ozet['asama_durumlari'] == {
        'ASAMA-A': 'pending', 'ASAMA-B': 'pending',
    }
    assert ozet['version_mevcut'] == '1.0.5'
    assert ozet['version_sonraki'] == '1.0.6'
    assert ozet['version_hedef'] == '1.0.6'
    assert ozet['kilitli'] is False
    state.kilit_al(tmp_path)
    assert state.durum_ozeti(tmp_path)['kilitli'] is True


# ── inventory ────────────────────────────────────────────────────────────

def test_envanter_uret_anahtarlari_ve_tutarlilik(tmp_path):
    import pars.standart as standart
    from pars.cekirdek import dinamik_kopru, esleme, yurutucu

    envanter = inventory.envanter_uret(tmp_path)
    beklenen_anahtarlar = {
        'sema_surumu', 'tarayici', 'python_yerlesikleri',
        'pars_yerlesikleri', 'pars_istisnalari', 'yerlesik_eslesmesi',
        'yerlesik_kapsami', 'python_metotlari', 'metot_eslesmesi',
        'metot_kapsami', 'standart_kutuphane', 'turkce_eslemeler',
        'python_surumleri', 'python_katalogu', 'pypi_kategorileri',
        'uyumluluk_ozeti',
    }
    assert set(envanter) == beklenen_anahtarlar
    assert envanter['sema_surumu'] == 1
    tarayici = envanter['tarayici']
    assert tarayici['ad'] == 'tools.pars_autopilot.inventory'
    assert tarayici['python_surumu'] == sys.version.split()[0]
    assert 'builtins' in tarayici['kaynaklar']

    yerlesikler = envanter['python_yerlesikleri']
    assert yerlesikler == sorted(yerlesikler)
    assert 'int' in yerlesikler and 'print' in yerlesikler
    assert all(not ad.startswith('_') for ad in yerlesikler)
    pars_yerlesikleri = envanter['pars_yerlesikleri']
    assert pars_yerlesikleri == sorted(esleme.PARS_BUILTINS)
    assert 'küçük_harf' in pars_yerlesikleri
    eslesme = envanter['yerlesik_eslesmesi']
    assert set(eslesme) <= set(pars_yerlesikleri)
    assert eslesme['yaz'] == 'print'
    assert eslesme['doğru'] == 'True'
    assert 'küçük_harf' not in eslesme
    kapsam = envanter['yerlesik_kapsami']
    assert kapsam['pars_yerlesik_sayisi'] == len(esleme.PARS_BUILTINS)
    assert kapsam['eslenen_pars_yerlesik_sayisi'] == len(eslesme)
    assert kapsam['eslenmeyen_pars_yerlesikler'] == sorted(
        set(pars_yerlesikleri) - set(eslesme)
    )
    assert 'küçük_harf' in kapsam['eslenmeyen_pars_yerlesikler']
    assert kapsam['python_yerlesik_sayisi'] == len(yerlesikler)
    assert kapsam['eslenen_python_yerlesik_sayisi'] == len(
        set(eslesme.values())
    )
    assert kapsam['eslenmeyen_python_yerlesikler'] == sorted(
        set(yerlesikler) - set(eslesme.values())
    )
    assert 0.0 < kapsam['python_kapsam_orani'] <= 1.0
    assert 0.0 < kapsam['pars_kapsam_orani'] <= 1.0
    assert 'print' in kapsam['sarmalayicilar']
    assert 'yaz' in kapsam['sarmalayicilar']['print']

    assert envanter['metot_eslesmesi'] == dict(
        sorted(esleme.METOT_ESLEME.items())
    )
    assert set(envanter['metot_kapsami']) == set(envanter['python_metotlari'])
    for tip_adi, bilgi in envanter['metot_kapsami'].items():
        metotlar = set(envanter['python_metotlari'][tip_adi])
        eslenen = set(bilgi['eslenen_metotlar'])
        eslenmeyen = set(bilgi['eslenmeyen_metotlar'])
        assert eslenen | eslenmeyen == metotlar
        assert eslenen.isdisjoint(eslenmeyen)
        assert bilgi['python_metot_sayisi'] == len(metotlar)
        assert bilgi['eslenen_sayisi'] == len(eslenen)
        assert 0.0 <= bilgi['kapsam_orani'] <= 1.0

    turkce = envanter['turkce_eslemeler']
    assert turkce['anahtar_kelimeler'] == dict(
        sorted(esleme.KELIME_ESLEME.items())
    )
    assert turkce['sayisi'] == len(esleme.KELIME_ESLEME)
    assert turkce['benzersiz_sayisi'] == len(
        set(esleme.KELIME_ESLEME.values())
    )
    assert turkce['turkce_karakterli_sayisi'] + turkce['ascii_sayisi'] == \
        turkce['sayisi']
    assert turkce['dinamik_kopru_eslemeleri'] == dict(
        sorted(dinamik_kopru.KELIME_ESLEME.items())
    )
    assert turkce['dinamik_kopru_esleme_sayisi'] == len(
        dinamik_kopru.KELIME_ESLEME
    )
    kategori = turkce['kategori_sayilari']
    assert kategori['anahtar_kelime'] == len(esleme.KELIME_ESLEME)
    assert kategori['yerlesik'] == len(esleme.PARS_BUILTINS)
    assert kategori['istisna'] == len(esleme.PARS_ISTISNALAR)
    assert kategori['metot'] == len(esleme.METOT_ESLEME)
    assert kategori['dinamik_kopru'] == len(dinamik_kopru.KELIME_ESLEME)

    kutuphane = envanter['standart_kutuphane']
    assert kutuphane['modul_sayisi'] == 35
    assert kutuphane['all_sayisi'] == 35
    assert len(kutuphane['moduller']) == 35
    assert kutuphane['pars_standart_all'] == sorted(standart.__all__)
    assert kutuphane['tanimli_adlar'] == sorted(
        {kayit[0] for kayit in yurutucu.STANDART_MODULLER}
    )
    assert [m['ad'] for m in kutuphane['moduller']] == sorted(
        m['ad'] for m in kutuphane['moduller']
    )
    turkce_modul = [
        m for m in kutuphane['moduller'] if m['ad'] == 'türkçe'
    ]
    assert turkce_modul == [{
        'ad': 'türkçe',
        'gorunen_ad': 'turkce',
        'yol': 'pars.standart.turkce',
    }]
    assert kutuphane['dinamik_kopru'] is True
    assert kutuphane['dinamik_kopru_modulu'] == dinamik_kopru.__name__

    assert len(envanter['python_surumleri']) == 16
    assert envanter['pypi_kategorileri']
    assert envanter['python_katalogu']['dosya'] == 'PYTHON_KATALOGU.json'
    assert envanter['python_katalogu']['mevcut'] is False

    ozet = envanter['uyumluluk_ozeti']
    assert ozet['python_surumu'] == tarayici['python_surumu']
    assert ozet['standart_modul_sayisi'] == 35
    assert ozet['pars_standart_all_sayisi'] == 35
    assert ozet['python_surum_sayisi'] == 16
    assert ozet['python_ozellik_sayisi'] == sum(
        len(s.get('ozellikler', [])) for s in envanter['python_surumleri']
    )
    assert ozet['pypi_kategori_sayisi'] == len(
        envanter['pypi_kategorileri']
    )
    assert ozet['pypi_paket_sayisi'] == sum(
        len(k.get('paketler', [])) for k in envanter['pypi_kategorileri']
    )
    assert ozet['istisna_sayisi'] == len(esleme.PARS_ISTISNALAR)
    assert ozet['benzersiz_python_istisna_sayisi'] <= ozet['istisna_sayisi']
    assert ozet['anahtar_kelime_sayisi'] == len(esleme.KELIME_ESLEME)
    assert ozet['metot_esleme_sayisi'] == len(esleme.METOT_ESLEME)
    assert ozet['eslenen_pars_yerlesik_sayisi'] == len(eslesme)
    assert ozet['eslenen_python_yerlesik_sayisi'] == len(
        set(eslesme.values())
    )
    assert 0.0 < ozet['yerlesik_kapsam_orani'] <= 1.0
    assert 0.0 < ozet['ortalama_metot_kapsam_orani'] <= 1.0
    assert json.dumps(envanter, ensure_ascii=False, sort_keys=True)


def test_envanter_yaz_idempotent_mtime_korunur(tmp_path):
    veri = inventory.envanter_yaz(tmp_path)
    yol = tmp_path / 'INVENTORY.json'
    assert yol.is_file()
    icerik = yol.read_text(encoding='utf-8')
    mtime = yol.stat().st_mtime_ns
    ikinci = inventory.envanter_yaz(tmp_path)
    assert ikinci == veri
    assert yol.read_text(encoding='utf-8') == icerik
    assert yol.stat().st_mtime_ns == mtime
    assert '\r' not in icerik and icerik.endswith('\n')
    assert state.json_oku('INVENTORY', tmp_path) == veri


def test_envanter_python_katalogu_ozeti_dali(tmp_path):
    katalog = {
        'sema_surumu': 1,
        'olusturma_zamani': '2026-01-01T00:00:00Z',
        'hesaplanan_toplamlar': {
            'benzersiz_api_tarihsel_birlesim': 5,
            'bu_aralikta_hala_mevcut': 4,
            'bu_aralikta_kaldirilmis': 1,
            'kategori_bazinda': {
                'ast:node': {
                    'benzersiz': 5, '3.15_mevcut': 4, 'kaldirilmis': 1,
                },
            },
        },
    }
    (tmp_path / 'PYTHON_KATALOGU.json').write_text(
        json.dumps(katalog), encoding='utf-8'
    )
    ozet = inventory._python_katalogu_ozeti(tmp_path)
    assert ozet['mevcut'] is True
    assert ozet['sema_surumu'] == 1
    assert ozet['olusturma_zamani'] == '2026-01-01T00:00:00Z'
    assert ozet['benzersiz_api_tarihsel_birlesim'] == 5
    assert ozet['bu_aralikta_hala_mevcut'] == 4
    assert ozet['bu_aralikta_kaldirilmis'] == 1
    assert ozet['kategori_bazinda'] == {
        'ast:node': {'benzersiz': 5, '3.15_mevcut': 4, 'kaldirilmis': 1},
    }
    (tmp_path / 'PYTHON_KATALOGU.json').write_text('{bozuk', encoding='utf-8')
    assert inventory._python_katalogu_ozeti(tmp_path)['mevcut'] is False
    assert 'hata' in inventory._python_katalogu_ozeti(tmp_path)
    (tmp_path / 'PYTHON_KATALOGU.json').write_text('[]', encoding='utf-8')
    ozet = inventory._python_katalogu_ozeti(tmp_path)
    assert ozet['mevcut'] is False
    assert 'JSON nesnesi' in ozet['hata']
    (tmp_path / 'PYTHON_KATALOGU.json').write_text(
        json.dumps({'hesaplanan_toplamlar': []}), encoding='utf-8'
    )
    ozet = inventory._python_katalogu_ozeti(tmp_path)
    assert ozet['mevcut'] is True
    assert ozet['kategori_bazinda'] == {}
    assert inventory._python_katalogu_ozeti(tmp_path)['dosya'] == (
        'PYTHON_KATALOGU.json'
    )


def test_json_yuku_ve_orani(tmp_path, monkeypatch):
    monkeypatch.setattr(inventory, '_VERILER_DIZINI', tmp_path)
    with pytest.raises(state.DurumHatasi):
        inventory._json_yuku('yok.json')
    (tmp_path / 'bozuk.json').write_text('{bozuk', encoding='utf-8')
    with pytest.raises(state.DurumHatasi):
        inventory._json_yuku('bozuk.json')
    (tmp_path / 'liste.json').write_text('[]', encoding='utf-8')
    with pytest.raises(state.DurumHatasi):
        inventory._json_yuku('liste.json')
    (tmp_path / 'iyi.json').write_text('{"a": 1}', encoding='utf-8')
    assert inventory._json_yuku('iyi.json') == {'a': 1}
    assert inventory._orani(1, 3) == 0.3333
    assert inventory._orani(2, 4) == 0.5
    assert inventory._orani(5, 0) == 0.0
    assert inventory._tip_al('int') is int
    assert inventory._tip_al('io.TextIOWrapper').__name__ == 'TextIOWrapper'


# ── CLI ──────────────────────────────────────────────────────────────────

def test_cli_durum_ve_bos_cagri(otopilot_dizini, capsys):
    import pars

    assert cli.main(['durum']) == 0
    cikti = capsys.readouterr().out
    assert 'PARS Otopilot Durumu' in cikti
    assert f'Mevcut sürüm    : {pars.__version__}' in cikti
    assert 'Sıradaki görev  : 0.1' in cikti
    assert 'Aşama / Görev   : 2 / 3' in cikti
    assert 'Kilit           : serbest' in cikti
    assert 'Kayıt sayısı    : 0' in cikti
    assert cli.main([]) == 0
    yardim = capsys.readouterr().out
    assert 'durum' in yardim and 'kontrol' in yardim


def test_cli_bilinmeyen_komut_ve_hatali_gorev(otopilot_dizini, capsys):
    with pytest.raises(SystemExit) as hata:
        cli.main(['bilinmeyen-komut'])
    assert hata.value.code == 1
    assert 'Hata:' in capsys.readouterr().err
    assert cli.main(['gorev', '0.1', 'gecersiz-durum']) == 1
    assert 'Hata:' in capsys.readouterr().err
    assert cli.main(['gorev', 'olmayan', 'passed']) == 1
    assert 'Hata:' in capsys.readouterr().err
    assert state.kilit_durumu(otopilot_dizini)['kilitli'] is False
    with pytest.raises(SystemExit) as yardim:
        cli.main(['--yardim'])
    assert yardim.value.code == 0


def test_cli_surum_komutu(otopilot_dizini, capsys):
    import pars

    mevcut = pars.__version__
    beklenen = versioning.sonraki_surum_metni(mevcut)
    assert cli._pars_surumu() == mevcut
    assert cli.main(['surum', '--sonraki']) == 0
    assert capsys.readouterr().out.strip() == beklenen
    assert cli.main(['surum']) == 0
    cikti = capsys.readouterr().out
    assert f'Mevcut sürüm : {mevcut}' in cikti
    assert f'Sonraki sürüm: {beklenen}' in cikti
    assert 'Kural        : 9-devri' in cikti
    assert cli.main(['surum', '--yaz']) == 0
    version = state.json_oku('VERSION', otopilot_dizini)
    assert version['mevcut'] == mevcut
    assert version['sonraki'] == beklenen
    assert version['hedef'] == beklenen
    assert version['kural'] == '9-devri'
    assert version['not'] == 'test notu'
    assert version['guncelleme_zamani'].endswith('Z')
    (otopilot_dizini / 'VERSION.json').unlink()
    assert cli.main(['surum', '--yaz']) == 0
    version = state.json_oku('VERSION', otopilot_dizini)
    assert 'not' not in version
    assert version['mevcut'] == mevcut


def test_cli_envanter_komutlari(otopilot_dizini, capsys):
    assert cli.main(['envanter']) == 0
    cikti = capsys.readouterr().out
    assert 'PARS Çalışma Zamanı Envanteri (canlı)' in cikti
    assert 'Standart modüller   : 35' in cikti
    assert 'Python sürüm kataloğu: 16 sürüm' in cikti
    assert cli.main(['envanter', '--yaz']) == 0
    cikti = capsys.readouterr().out
    assert 'Envanter dosyası:' in cikti
    assert 'İçerik değişmedi, yeniden yazılmadı.' in cikti
    state.json_yaz('INVENTORY', {'sema_surumu': 0}, otopilot_dizini)
    assert cli.main(['envanter', '--yaz']) == 0
    cikti = capsys.readouterr().out
    assert 'Envanter yazıldı.' in cikti
    assert state.json_oku('INVENTORY', otopilot_dizini)['sema_surumu'] == 1


def test_cli_kontrol_basarili_ve_katalog_ozeti(otopilot_dizini, capsys):
    assert cli.main(['kontrol']) == 0
    assert 'Kontrol başarılı: tüm durum dosyaları tutarlı.' in (
        capsys.readouterr().out
    )
    katalog_yolu = otopilot_dizini / cpython_tarayici.KATALOG_DOSYA_ADI
    katalog_yolu.write_text(
        json.dumps({'sema_surumu': 1, 'surum_sirasi': list(
            cpython_tarayici.SURUMLER
        )}),
        encoding='utf-8',
    )
    assert cli.main(['kontrol']) == 1
    assert capsys.readouterr().err
    katalog_yolu.write_text('{bozuk', encoding='utf-8')
    assert cli.main(['kontrol']) == 1
    assert 'PYTHON_KATALOGU.json okunamadı' in capsys.readouterr().err


def test_cli_kontrol_hata_yollari(otopilot_dizini, capsys):
    # Eksik dosya
    (otopilot_dizini / 'FAILURES.json').unlink()
    assert cli.main(['kontrol']) == 1
    assert 'Eksik durum dosyası' in capsys.readouterr().err
    _durum_dosyalari_yaz(otopilot_dizini)
    # Bozuk JSON
    (otopilot_dizini / 'PROGRESS.json').write_text('{bozuk', encoding='utf-8')
    assert cli.main(['kontrol']) == 1
    assert 'Hata:' in capsys.readouterr().err
    _durum_dosyalari_yaz(otopilot_dizini)
    # Sürüm uyuşmazlığı
    state_verisi = state.json_oku('STATE', otopilot_dizini)
    state_verisi['mevcut_surum'] = '9.9.9'
    state.json_yaz('STATE', state_verisi, otopilot_dizini)
    assert cli.main(['kontrol']) == 1
    assert 'uyuşmuyor' in capsys.readouterr().err
    _durum_dosyalari_yaz(otopilot_dizini)
    # Aşama durumu uyuşmazlığı
    roadmap = state.json_oku('ROADMAP', otopilot_dizini)
    roadmap['asamalar'][0]['durum'] = 'passed'
    state.json_yaz('ROADMAP', roadmap, otopilot_dizini)
    assert cli.main(['kontrol']) == 1
    assert 'aşama durumu' in capsys.readouterr().err
    _durum_dosyalari_yaz(otopilot_dizini)
    # Yinelenen görev kimliği
    roadmap = state.json_oku('ROADMAP', otopilot_dizini)
    roadmap['asamalar'][0]['gorevler'][1]['id'] = '0.1'
    state.json_yaz('ROADMAP', roadmap, otopilot_dizini)
    assert cli.main(['kontrol']) == 1
    assert 'Yinelenen veya boş görev kimliği' in capsys.readouterr().err
    _durum_dosyalari_yaz(otopilot_dizini)
    # Envanter uyuşmazlığı
    envanter = state.json_oku('INVENTORY', otopilot_dizini)
    envanter['sema_surumu'] = 2
    state.json_yaz('INVENTORY', envanter, otopilot_dizini)
    assert cli.main(['kontrol']) == 1
    assert 'INVENTORY.sema_surumu' in capsys.readouterr().err
    _durum_dosyalari_yaz(otopilot_dizini)
    # FAILURES bilinmeyen görev
    state.json_yaz('FAILURES', {
        'sema_surumu': 1,
        'hatalar': [{'id': '99.9', 'durum': 'failed'}],
    }, otopilot_dizini)
    assert cli.main(['kontrol']) == 1
    assert 'FAILURES bilinmeyen göreve' in capsys.readouterr().err
    _durum_dosyalari_yaz(otopilot_dizini)
    # LOCK tipi hatalı
    state.json_yaz('LOCK', {'kilitli': 'evet'}, otopilot_dizini)
    assert cli.main(['kontrol']) == 1
    assert 'LOCK.kilitli' in capsys.readouterr().err


def test_cli_gorev_sonraki_ve_kilidi_ac(otopilot_dizini, capsys):
    assert cli.main(['sonraki']) == 0
    cikti = capsys.readouterr().out
    assert 'Sıradaki: 0.1 [ASAMA-A] — Birinci' in cikti
    assert cli.main(['sonraki', '--sec']) == 0
    cikti = capsys.readouterr().out
    assert 'Seçildi: 0.1 [ASAMA-A] — Birinci' in cikti
    assert 'Durum: in_progress' in cikti
    state_verisi = state.json_oku('STATE', otopilot_dizini)
    assert state_verisi['aktif_gorev'] == '0.1'
    assert state_verisi['siradaki_gorev'] == '0.2'
    assert cli.main(['gorev', '0.1', 'passed', '--not', 'tamam']) == 0
    cikti = capsys.readouterr().out
    assert 'Görev güncellendi: 0.1 → passed' in cikti
    assert 'Not: tamam' in cikti
    roadmap = state.json_oku('ROADMAP', otopilot_dizini)
    assert roadmap['asamalar'][0]['gorevler'][0]['durum'] == 'passed'
    assert roadmap['asamalar'][0]['gorevler'][0]['notlar'] == 'tamam'
    assert cli.main(['gorev', '0.2', 'passed']) == 0
    capsys.readouterr()
    assert cli.main(['gorev', '1.1', 'implemented']) == 0
    capsys.readouterr()
    assert cli.main(['sonraki']) == 0
    assert 'Sırada bekleyen görev yok.' in capsys.readouterr().out
    assert cli.main(['kilidi-ac']) == 0
    assert 'Kilit açıldı.' in capsys.readouterr().out
    assert state.kilit_durumu(otopilot_dizini)['kilitli'] is False
    with state.kilit(otopilot_dizini):
        assert state.kilit_durumu(otopilot_dizini)['kilitli'] is True
    assert cli.main(['kilidi-ac']) == 0
    assert state.kilit_durumu(otopilot_dizini)['kilitli'] is False


def test_cli_ilerleme_komutu(otopilot_dizini, capsys):
    assert cli.main([
        'ilerleme', '--calistirma-id', 'calisma-1',
        '--toplam', '10', '--basarili', '9', '--basarisiz', '1',
        '--lint', 'temiz', '--mypy', 'temiz', '--not', 'ilk koşu',
    ]) == 0
    cikti = capsys.readouterr().out
    assert 'İlerleme kaydedildi: calisma-1' in cikti
    assert 'Başarılı: 9/10, başarısız: 1' in cikti
    assert 'Görev özeti: 0/3 tamamlandı, 0 geçti' in cikti
    progress = state.json_oku('PROGRESS', otopilot_dizini)
    assert len(progress['kayitlar']) == 1
    kayit = progress['kayitlar'][0]
    assert kayit['lint'] == 'temiz'
    assert kayit['mypy'] == 'temiz'
    assert kayit['notlar'] == 'ilk koşu'
    state_verisi = state.json_oku('STATE', otopilot_dizini)
    assert state_verisi['son_calistirma']['calistirma_id'] == 'calisma-1'
    assert cli.main([
        'ilerleme', '--calistirma-id', 'calisma-1',
        '--toplam', '10', '--basarili', '10', '--basarisiz', '0',
    ]) == 0
    capsys.readouterr()
    progress = state.json_oku('PROGRESS', otopilot_dizini)
    assert len(progress['kayitlar']) == 1
    assert progress['kayitlar'][0]['basarili'] == 10
    assert cli.main([
        'ilerleme', '--calistirma-id', 'x',
        '--toplam', '5', '--basarili', '4', '--basarisiz', '2',
    ]) == 1
    assert 'Hata:' in capsys.readouterr().err
    assert cli.main([
        'ilerleme', '--calistirma-id', 'x',
        '--toplam', '-1', '--basarili', '0', '--basarisiz', '0',
    ]) == 1
    assert 'Hata:' in capsys.readouterr().err
    # Durum komutu son çalıştırmayı gösterir.
    assert cli.main(['durum']) == 0
    assert 'Son çalıştırma  : calisma-1 (10/10 başarılı)' in (
        capsys.readouterr().out
    )


def test_cli_katalog_komutu_gecici_dizin(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv('PARS_OTOPILOT_DIZINI', str(tmp_path))
    assert cli.main(['katalog']) == 1
    assert 'Katalog okunamadı' in capsys.readouterr().err
    shutil.copyfile(
        GERCEK_AUTOPILOT / cpython_tarayici.KATALOG_DOSYA_ADI,
        tmp_path / cpython_tarayici.KATALOG_DOSYA_ADI,
    )
    assert cli.main(['katalog']) == 0
    cikti = capsys.readouterr().out
    assert 'Python 3.0–3.15 kaynak tabanlı API kataloğu' in cikti
    assert 'Toplam API       : 13384 benzersiz' in cikti
    assert cli.main(['katalog', '--ozet']) == 0
    cikti = capsys.readouterr().out
    assert '3.15 builtins 73 doğrulaması' in cikti


# ── Gerçek katalog (.autopilot/PYTHON_KATALOGU.json, salt okunur) ────────

@pytest.fixture(scope='module')
def katalog():
    return cpython_tarayici.katalog_oku(GERCEK_AUTOPILOT)


def test_katalog_dogrula_temiz(katalog):
    assert cpython_tarayici.katalog_dogrula(katalog) == []
    assert katalog['sema_surumu'] == 1
    assert katalog['surum_sirasi'] == [
        '3.0', '3.1', '3.2', '3.3', '3.4', '3.5', '3.6', '3.7',
        '3.8', '3.9', '3.10', '3.11', '3.12', '3.13', '3.14', '3.15',
    ]
    assert len(katalog['surum_sirasi']) == 16
    assert len(katalog['kategoriler']) == 12
    assert set(katalog['kategoriler']) == set(cpython_tarayici.KATEGORILER)
    for kategori in cpython_tarayici.KATEGORILER:
        ozet = katalog['kategoriler'][kategori]
        for dal in katalog['surum_sirasi']:
            assert isinstance(ozet[dal], int)
            assert ozet[dal] >= 0
        assert isinstance(ozet['benzersiz_tarihsel'], int)
        assert isinstance(ozet['kaldirilan'], int)
        assert ozet['benzersiz_tarihsel'] >= ozet['kaldirilan'] >= 0
    assert len(katalog['kaynaklar']) == 16


def test_katalog_toplamlari_ve_kategori_tutarliligi(katalog):
    api = katalog['api']
    toplam = katalog['hesaplanan_toplamlar']
    assert len(api) == 13384
    assert toplam['benzersiz_api_tarihsel_birlesim'] == 13384
    assert toplam['bu_aralikta_hala_mevcut'] == 10975
    assert toplam['bu_aralikta_kaldirilmis'] == 2409
    assert 13384 == 10975 + 2409
    assert len(katalog['kaldirilanlar']) == 2409
    assert katalog['kaldirilanlar'] == sorted(katalog['kaldirilanlar'])
    assert len(katalog['kaldirilanlar']) == len(
        set(katalog['kaldirilanlar'])
    )
    assert set(katalog['kaldirilanlar']) == {
        kimlik for kimlik, kayit in api.items() if kayit['kaldirildi']
    }
    assert toplam['bu_aralikta_hala_mevcut'] == sum(
        1 for kayit in api.values() if not kayit['kaldirildi']
    )
    kategori_bazinda = toplam['kategori_bazinda']
    assert set(kategori_bazinda) == set(cpython_tarayici.KATEGORILER)
    assert sum(v['benzersiz'] for v in kategori_bazinda.values()) == 13384
    assert sum(v['3.15_mevcut'] for v in kategori_bazinda.values()) == 10975
    assert sum(v['kaldirilmis'] for v in kategori_bazinda.values()) == 2409
    for kategori, deger in kategori_bazinda.items():
        ozet = katalog['kategoriler'][kategori]
        assert deger['benzersiz'] == ozet['benzersiz_tarihsel']
        assert deger['kaldirilmis'] == ozet['kaldirilan']
        assert deger['3.15_mevcut'] == ozet['3.15']
        assert deger['3.15_mevcut'] == deger['benzersiz'] - deger[
            'kaldirilmis'
        ]
    assert 'yontem_notu' in toplam and toplam['yontem_notu'].strip()
    assert isinstance(katalog['taranamayan_kaynaklar'], list)
    assert isinstance(katalog['yontem']['bilinen_sinirlar'], list)
    assert katalog['yontem']['bilinen_sinirlar']
    assert katalog['yontem']['surumler'] == katalog['surum_sirasi']
    assert katalog['yontem']['surum_eslemesi']['3.15'] == '3.15.3'


def _maske_bekle(ilk, son=None):
    son = son or '3.15'
    surumler = list(cpython_tarayici.SURUMLER)
    return sum(
        1 << i for i in range(surumler.index(ilk), surumler.index(son) + 1)
    )


@pytest.mark.parametrize('kimlik,ilk,kaldirildi,son', [
    ('syntax:keyword:async', '3.7', False, '3.15'),
    ('syntax:keyword:await', '3.7', False, '3.15'),
    ('syntax:keyword:match', '3.10', False, '3.15'),
    ('syntax:keyword:case', '3.10', False, '3.15'),
    ('syntax:keyword:type', '3.12', False, '3.15'),
    ('syntax:keyword:lazy', '3.15', False, '3.15'),
    ('syntax:operator::=', '3.8', False, '3.15'),
    ('syntax:operator:<>', '3.1', True, '3.8'),
    ('ast:node:TryStar', '3.11', False, '3.15'),
    ('ast:node:TypeAlias', '3.12', False, '3.15'),
    ('ast:node:TypeVar', '3.12', False, '3.15'),
    ('ast:node:Match', '3.10', False, '3.15'),
    ('ast:node:NamedExpr', '3.8', False, '3.15'),
    ('ast:node:Constant', '3.6', False, '3.15'),
    ('ast:node:JoinedStr', '3.6', False, '3.15'),
    ('ast:node:AsyncFor', '3.5', False, '3.15'),
    ('ast:node:TemplateStr', '3.14', False, '3.15'),
])
def test_katalog_tarihsel_matris_ornekleri(katalog, kimlik, ilk, kaldirildi,
                                           son):
    kayit = katalog['api'][kimlik]
    assert kayit['ilk'] == ilk
    assert kayit['son'] == son
    assert kayit['kaldirildi'] is kaldirildi
    assert kayit['maske'] == _maske_bekle(ilk, son)
    if kaldirildi:
        assert kimlik in katalog['kaldirilanlar']
    else:
        assert kimlik not in katalog['kaldirilanlar']
    if ilk == '3.0':
        assert all(kimlik not in liste for liste in katalog[
            'yeni_eklenenler_surume_gore'
        ].values())
    else:
        assert kimlik in katalog['yeni_eklenenler_surume_gore'][ilk]


def test_katalog_yeni_eklenenler_tutarliligi(katalog):
    yeni = katalog['yeni_eklenenler_surume_gore']
    assert set(yeni) == set(katalog['surum_sirasi'][1:])
    toplam = 0
    for dal, liste in yeni.items():
        assert liste == sorted(liste)
        assert len(liste) == len(set(liste))
        toplam += len(liste)
        for kimlik in liste:
            assert katalog['api'][kimlik]['ilk'] == dal
    ilk_sifir_olmayan = sum(
        1 for kayit in katalog['api'].values() if kayit['ilk'] != '3.0'
    )
    assert toplam == ilk_sifir_olmayan
    assert 'ast:node:TryStar' in yeni['3.11']
    assert 'ast:node:TypeAlias' in yeni['3.12']
    assert 'ast:node:TemplateStr' in yeni['3.14']
    assert 'syntax:keyword:lazy' in yeni['3.15']
    assert 'ast:node:Match' in yeni['3.10']
    assert 'ast:node:AsyncFor' in yeni['3.5']
    assert 'ast:node:Constant' in yeni['3.6']
    assert 'syntax:keyword:async' in yeni['3.7']
    assert 'syntax:operator::=' in yeni['3.8']
    assert 'ast:node:NamedExpr' in yeni['3.8']


def test_katalog_builtins_73_karsilastirmasi(katalog):
    b73 = katalog['builtins_73_karsilastirmasi']
    assert b73['iddia'] == 73
    assert b73['surum'] == '3.15.3'
    assert len(b73['tanimlar']) == 11
    for kayit in b73['tanimlar']:
        assert isinstance(kayit['tanim'], str) and kayit['tanim']
        assert isinstance(kayit['sayi'], int)
        assert kayit['esit_73'] is (kayit['sayi'] == 73)
    eslesenler = [k for k in b73['tanimlar'] if k['esit_73']]
    assert len(eslesenler) == 1
    assert eslesenler[0]['sayi'] == 73
    assert 'özet tablo' in eslesenler[0]['tanim']
    assert len(b73['ozet_tablo_adlari']) == 73
    assert b73['ozet_tablo_adlari'] == sorted(b73['ozet_tablo_adlari'])
    assert len(set(b73['ozet_tablo_adlari'])) == 73
    assert 'abs' in b73['ozet_tablo_adlari']
    assert 'zip' in b73['ozet_tablo_adlari']
    assert b73['bltinmodule_c_adlari'] == sorted(
        b73['bltinmodule_c_adlari']
    )
    assert b73['bltinmodule_c_adlari']
    assert isinstance(b73['sonuc'], str) and '73' in b73['sonuc']
    assert isinstance(b73['not'], str) and b73['not'].strip()
    assert isinstance(b73['builtins_rst_api_yonergeleri'], list)
    assert isinstance(b73['builtins_rst_yolu'], (str, type(None)))
    assert katalog['ek_bilgiler']['3.15']['yumusak_kelimeler'] == [
        '_', 'case', 'lazy', 'match', 'type',
    ]
    assert len(katalog['ek_bilgiler']['3.15']['lib_ast_istatistik'][
        'regex_yedek_dosyalar'
    ]) == katalog['ek_bilgiler']['3.15']['lib_ast_istatistik'][
        'regex_yedek'
    ]


def test_katalog_haric_tutulan_moduller(katalog):
    haric = katalog['haric_tutulan_moduller']
    assert haric == sorted(haric)
    assert len(haric) == len(set(haric))
    assert '_thread' in haric
    assert '_tkinter' in haric
    assert '_dummy_thread' in haric
    assert all(modul.startswith('_') for modul in haric)
    api = katalog['api']
    modul_kimlikleri = [
        kimlik.split(':', 2)[2] for kimlik in api
        if kimlik.startswith('module:')
    ]
    assert modul_kimlikleri
    alt_cizgili = [
        ad for ad in modul_kimlikleri
        if ad.split('.')[0].startswith('_')
    ]
    assert alt_cizgili == []
    for modul in ('_thread', '_tkinter', '_dummy_thread', '__future__'):
        assert not any(
            kimlik.startswith(f'module:function:{modul}.')
            for kimlik in api
        )


def test_katalog_ozet_metni_gercek_katalog(katalog):
    metin = cpython_tarayici.katalog_ozet_metni(katalog)
    assert 'Python 3.0–3.15 kaynak tabanlı API kataloğu' in metin
    assert 'Şema sürümü      : 1' in metin
    assert 'Oluşturma zamanı :' in metin
    assert 'Kaynak arşivleri : 16 CPython .tgz' in metin
    assert 'Toplam API       : 13384 benzersiz' in metin
    assert '3.15’te mevcut: 10975' in metin
    assert 'kaldırılmış: 2409' in metin
    for kategori in cpython_tarayici.KATEGORILER:
        assert kategori in metin
    assert '3.15 builtins 73 doğrulaması' in metin
    assert '= 73' in metin
    assert 'PyPI canlı deposu (uyumluluk değil):' in metin
    assert 'Atlanan/uyarı kaydı:' in metin
    minimal = cpython_tarayici.katalog_ozet_metni({})
    assert isinstance(minimal, str)
    assert 'Python 3.0–3.15 kaynak tabanlı API kataloğu' in minimal
