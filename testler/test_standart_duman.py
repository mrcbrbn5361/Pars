"""Standart kütüphane duman testleri: 35 modül yüklenir + temel çağrılar."""

import importlib

import pytest

MODULLER = [
    'matematik', 'istatistik', 'metin', 'liste', 'koleksiyonlar',
    'yinelenebilirler', 'fonksiyonel', 'dosya', 'yol', 'zaman', 'takvim',
    'sistem', 'isletim', 'surec', 'iplik', 'gunluk', 'rastgele',
    'sifreleme', 'sikistirma', 'sayi', 'kopya', 'veri', 'veri_siniflari',
    'ag', 'veritabani', 'arguman', 'deneme', 'kopru',
    'ikili_arama', 'islemci', 'karmasik', 'kesir', 'oncelikli_kuyruk', 'ondalik',
    'turkce',
]


@pytest.mark.parametrize('ad', MODULLER)
def test_modul_yuklenir(ad):
    modul = importlib.import_module(f'pars.standart.{ad}')
    assert modul is not None
    assert modul.__name__ == f'pars.standart.{ad}'


def test_metin_temel():
    from pars.standart import metin
    assert metin.bos_mu('') is True
    assert metin.bos_mu('a') is False
    assert metin.bosluk_temizle('  pars  ') == 'pars'
    assert metin.bas_buyuk('pars') == 'Pars'


def test_sifreleme_hash_ve_base64():
    from pars.standart import sifreleme
    ozet = sifreleme.hash_hesapla('pars')
    assert isinstance(ozet, str) and len(ozet) == 64
    kod = sifreleme.base64_kodla(b'pars')
    assert sifreleme.base64_coz(kod) == b'pars'


def test_sikistirma_gzip():
    from pars.standart import sikistirma
    veri = b'pars ' * 50
    sikisik = sikistirma.gzip_sikistir(veri)
    assert sikistirma.gzip_ac(sikisik) == veri


def test_kopya_ve_esitlik():
    from pars.standart import kopya
    kaynak = {'a': [1, 2]}
    kopya_veri = kopya.derin_kopyala(kaynak)
    kopya_veri['a'].append(3)
    assert kaynak == {'a': [1, 2]}
    assert kopya.esit_mi(kopya_veri, {'a': [1, 2, 3]})


def test_rastgele_uzunluk():
    from pars.standart import rastgele
    assert len(rastgele.rastgele_metin(12)) == 12


def test_zaman_temel():
    from pars.standart import zaman
    assert zaman.time() > 0
    zaman.bekle(0)


def test_kopru_turkce_ad():
    from pars.standart import kopru
    assert kopru.turkce_ad('status_code') == 'durum_kodu'


def test_karmasik_hem_donusturucu_hem_modul():
    from pars.cekirdek.yurutucu import ad_alani_olustur
    alan = ad_alani_olustur()
    assert alan['karmasik'](2) == 2 + 0j
    assert alan['karmasik'].__name__ == 'pars.standart.karmasik'


def test_yurutucu_standart_modulleri_tam():
    import pars.standart as standart
    from pars.cekirdek.yurutucu import STANDART_MODULLER
    kayitli = {yol.rsplit('.', 1)[-1] for _tr, _ascii, yol in STANDART_MODULLER}
    assert kayitli == set(standart.__all__)


def test_all_listesi_dosyalarla_eslesir():
    from pathlib import Path
    import pars.standart as standart
    assert len(standart.__all__) == 35
    dizin = Path(standart.__file__).parent
    dosyalar = {p.stem for p in dizin.glob('*.py')} - {'__init__'}
    assert set(standart.__all__) == dosyalar
