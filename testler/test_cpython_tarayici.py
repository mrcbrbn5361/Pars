# -*- coding: utf-8 -*-
"""CPython kaynak tabanlı API katalog tarayıcısı birim testleri.

Tüm testler çevrimdışıdır: CPython arşivi indirilmez, ağ çağrısı
yapılmaz; sentetik RST/gramer/ASDL/kaynak ağaçları ve sahte PyPI
yanıtları kullanılır. Gerçek ``.autopilot/PYTHON_KATALOGU.json`` yalnızca
okunur.
"""

import ast
import io
import json
import tarfile
import urllib.error
from pathlib import Path

import pytest

from tools.pars_autopilot import cpython_tarayici, state

SENTETIK_DAGLAR = (('3.0', '3.0.1'), ('3.1', '3.1.5'))


@pytest.fixture(autouse=True)
def _fsync_hemen_doner(monkeypatch):
    """Disk fsync'i yavaş ortamlarda testleri yavaşlatmasın."""
    monkeypatch.setattr(state.os, 'fsync', lambda _fd: None)


def _iki_suruma_ayarla(monkeypatch):
    monkeypatch.setattr(
        cpython_tarayici, 'CPYTHON_DAGLARI', SENTETIK_DAGLAR
    )
    monkeypatch.setattr(
        cpython_tarayici, 'SURUMLER',
        tuple(dal for dal, _surum in SENTETIK_DAGLAR),
    )


def _yaz(yol, metin):
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(metin, encoding='utf-8', newline='\n')
    return yol


def _tar_olustur(yol, icerikler, ekler=None):
    with tarfile.open(yol, 'w:gz') as tar:
        for ad, metin in icerikler.items():
            veri = metin.encode('utf-8')
            bilgi = tarfile.TarInfo(ad)
            bilgi.size = len(veri)
            bilgi.mtime = 0
            tar.addfile(bilgi, io.BytesIO(veri))
        for bilgi in ekler or []:
            tar.addfile(bilgi)
    return yol


# ── Sabitler, yollar ve genel yardımcılar ────────────────────────────────

def test_paket_sabitleri():
    assert cpython_tarayici.KATALOG_DOSYA_ADI == 'PYTHON_KATALOGU.json'
    assert cpython_tarayici.SEMASI_SURUMU == 1
    assert len(cpython_tarayici.SURUMLER) == 16
    assert cpython_tarayici.SURUMLER[0] == '3.0'
    assert cpython_tarayici.SURUMLER[-1] == '3.15'
    assert cpython_tarayici.SURUMLER == tuple(
        dal for dal, _surum in cpython_tarayici.CPYTHON_DAGLARI
    )
    assert len(cpython_tarayici.CPYTHON_DAGLARI) == 16
    assert cpython_tarayici.CPYTHON_DAGLARI[-1] == ('3.15', '3.15.3')
    assert len(cpython_tarayici.KATEGORILER) == 12
    assert len(set(cpython_tarayici.KATEGORILER)) == 12
    assert issubclass(cpython_tarayici.KatalogHatasi, state.DurumHatasi)


def test_yol_ve_url_yardimcilari(tmp_path, monkeypatch):
    assert cpython_tarayici._url('3.0.1') == (
        'https://www.python.org/ftp/python/3.0.1/Python-3.0.1.tgz'
    )
    assert cpython_tarayici._arsiv_yolu('3.0.1', tmp_path) == (
        tmp_path / 'arsivler' / 'Python-3.0.1.tgz'
    )
    assert cpython_tarayici._agac_yolu('3.0.1', tmp_path) == (
        tmp_path / 'agaclar' / 'Python-3.0.1'
    )
    assert cpython_tarayici._meta_yolu(tmp_path) == (
        tmp_path / 'kaynak_meta.json'
    )
    monkeypatch.setenv('PARS_CPYTHON_KAYNAK', str(tmp_path / 'kaynak'))
    assert cpython_tarayici.kaynak_dizini() == tmp_path / 'kaynak'
    monkeypatch.setenv('PARS_CPYTHON_KAYNAK', '  ')
    varsayilan = cpython_tarayici.kaynak_dizini()
    assert isinstance(varsayilan, Path)
    assert varsayilan.name == 'cpython-kaynak'
    monkeypatch.delenv('PARS_CPYTHON_KAYNAK', raising=False)
    assert isinstance(cpython_tarayici.kaynak_dizini(), Path)


def test_json_metni_sha256_ve_atomik_yaz(tmp_path, monkeypatch):
    assert cpython_tarayici._json_metni({'b': 1, 'a': 'ç'}) == (
        '{\n  "a": "ç",\n  "b": 1\n}\n'
    )
    bos = tmp_path / 'bos.bin'
    bos.write_bytes(b'')
    assert cpython_tarayici._sha256(bos) == (
        'e3b0c44298fc1c149afbf4c8996fb924'
        '27ae41e4649b934ca495991b7852b855'
    )
    abc = tmp_path / 'abc.bin'
    abc.write_bytes(b'abc')
    assert cpython_tarayici._sha256(abc) == (
        'ba7816bf8f01cfea414140de5dae2223'
        'b00361a396177a9cb410ff61f20015ad'
    )
    hedef = tmp_path / 'alt' / 'dosya.json'
    cpython_tarayici._atomik_yaz(hedef, '{"a": 1}\n')
    assert hedef.read_text(encoding='utf-8') == '{"a": 1}\n'
    assert [p.name for p in hedef.parent.iterdir()] == ['dosya.json']
    cpython_tarayici._atomik_yaz(hedef, '{"a": 2}\n')
    assert hedef.read_text(encoding='utf-8') == '{"a": 2}\n'

    def patlat(*_args, **_kwargs):
        raise OSError('yazma hatası')

    monkeypatch.setattr(cpython_tarayici.os, 'replace', patlat)
    with pytest.raises(cpython_tarayici.KatalogHatasi):
        cpython_tarayici._atomik_yaz(hedef, '{"a": 3}\n')
    assert hedef.read_text(encoding='utf-8') == '{"a": 2}\n'
    assert [p.name for p in hedef.parent.iterdir()] == ['dosya.json']


def test_meta_oku_ve_yaz(tmp_path):
    assert cpython_tarayici._meta_oku(tmp_path) == {}
    _yaz(cpython_tarayici._meta_yolu(tmp_path), '{bozuk')
    assert cpython_tarayici._meta_oku(tmp_path) == {}
    _yaz(cpython_tarayici._meta_yolu(tmp_path), '[]')
    assert cpython_tarayici._meta_oku(tmp_path) == {}
    veri = {'3.0.1': {'url': 'https://ornek', 'boyut': 3, 'sha256': 'a' * 64}}
    cpython_tarayici._meta_yaz(tmp_path, veri)
    assert cpython_tarayici._meta_oku(tmp_path) == veri
    assert cpython_tarayici._simdi_iso().endswith('Z')


def test_kategori_bul_en_uzun_onek():
    for kategori in cpython_tarayici.KATEGORILER:
        assert cpython_tarayici._kategori_bul(
            f'{kategori}:ornek'
        ) == kategori
    assert cpython_tarayici._kategori_bul(
        'module:class.method:math.sin'
    ) == 'module:class.method'
    assert cpython_tarayici._kategori_bul('module:class:Kutu') == (
        'module:class'
    )
    with pytest.raises(cpython_tarayici.KatalogHatasi):
        cpython_tarayici._kategori_bul('bilinmeyen:kategori')
    with pytest.raises(cpython_tarayici.KatalogHatasi):
        cpython_tarayici._kategori_bul('ast:node')


# ── Güvenli arşiv çıkarma ────────────────────────────────────────────────

def test_guvenli_cikar_normal_ve_dizin(tmp_path):
    arsiv = _tar_olustur(
        tmp_path / 'iyi.tgz',
        {
            'Python-3.0.1/Lib/a.py': 'x = 1\n',
            'Python-3.0.1/Doc/library/a.rst': '.. module:: a\n',
        },
        ekler=[
            _dizin_bilgisi('Python-3.0.1/bos_dizin'),
            _symlink_bilgisi('Python-3.0.1/link', '/etc/passwd'),
        ],
    )
    hedef = tmp_path / 'cikti'
    cpython_tarayici._guvenli_cikar(arsiv, hedef)
    assert (hedef / 'Python-3.0.1' / 'Lib' / 'a.py').read_text(
        encoding='utf-8'
    ) == 'x = 1\n'
    assert (hedef / 'Python-3.0.1' / 'Doc' / 'library' / 'a.rst').is_file()
    assert (hedef / 'Python-3.0.1' / 'bos_dizin').is_dir()
    assert not (hedef / 'Python-3.0.1' / 'link').exists()


def _dizin_bilgisi(ad):
    bilgi = tarfile.TarInfo(ad)
    bilgi.type = tarfile.DIRTYPE
    bilgi.mtime = 0
    return bilgi


def _symlink_bilgisi(ad, hedef):
    bilgi = tarfile.TarInfo(ad)
    bilgi.type = tarfile.SYMTYPE
    bilgi.linkname = hedef
    bilgi.mtime = 0
    return bilgi


@pytest.mark.parametrize('kotu_ad', [
    '../kotu.txt',
    'Python-3.0.1/../../kotu.txt',
    '/mutlak.txt',
    'C:/surucu.txt',
    'C:\\surucu.txt',
])
def test_guvenli_cikar_path_traversal_reddi(tmp_path, kotu_ad):
    arsiv = _tar_olustur(
        tmp_path / 'kotu.tgz',
        {'Python-3.0.1/Lib/iyi.py': 'x = 1\n', kotu_ad: 'kotu'},
    )
    hedef = tmp_path / 'hedef'
    with pytest.raises(cpython_tarayici.KatalogHatasi):
        cpython_tarayici._guvenli_cikar(arsiv, hedef)
    assert not (tmp_path / 'kotu.txt').exists()
    assert not (hedef.parent / 'kotu.txt').exists()
    assert not Path('/mutlak.txt').exists()


def test_guvenli_cikar_bozuk_arsiv(tmp_path):
    arsiv = tmp_path / 'bozuk.tgz'
    arsiv.write_bytes(b'bu bir tar arsivi degil')
    with pytest.raises(cpython_tarayici.KatalogHatasi):
        cpython_tarayici._guvenli_cikar(arsiv, tmp_path / 'hedef')


# ── Kaynak listesi, meta ve indirme (ağsız) ──────────────────────────────

def test_kaynak_listesi_meta_ve_arsiv_yedegi(tmp_path, monkeypatch):
    _iki_suruma_ayarla(monkeypatch)
    with pytest.raises(cpython_tarayici.KatalogHatasi):
        cpython_tarayici._kaynak_listesi(tmp_path)

    meta = {
        '3.0.1': {
            'url': cpython_tarayici._url('3.0.1'),
            'boyut': 10,
            'sha256': 'a' * 64,
        },
        '3.1.5': {
            'url': 'https://ornek.invalid/Python-3.1.5.tgz',
            'boyut': 20,
            'sha256': 'b' * 64,
        },
    }
    cpython_tarayici._meta_yaz(tmp_path, meta)
    liste = cpython_tarayici._kaynak_listesi(tmp_path)
    assert [k['dal'] for k in liste] == ['3.0', '3.1']
    assert [k['surum'] for k in liste] == ['3.0.1', '3.1.5']
    assert liste[0]['boyut'] == 10
    assert liste[1]['url'] == 'https://ornek.invalid/Python-3.1.5.tgz'
    assert cpython_tarayici._meta_oku(tmp_path) == meta

    # Meta yokken mevcut arşivlerin SHA256'sı hesaplanıp meta yazılır.
    diger = tmp_path / 'arsivli'
    for surum in ('3.0.1', '3.1.5'):
        arsiv = cpython_tarayici._arsiv_yolu(surum, diger)
        arsiv.parent.mkdir(parents=True, exist_ok=True)
        arsiv.write_bytes(f'arsiv-{surum}'.encode('utf-8'))
    liste = cpython_tarayici._kaynak_listesi(diger)
    assert len(liste) == 2
    meta2 = cpython_tarayici._meta_oku(diger)
    assert set(meta2) == {'3.0.1', '3.1.5'}
    assert meta2['3.0.1']['boyut'] == len(b'arsiv-3.0.1')
    assert len(meta2['3.0.1']['sha256']) == 64
    # Kayıtlı boyut/özet geçersizse arşiv yoksa hata verir.
    _yaz(tmp_path / 'kaynak_meta.json', json.dumps({
        '3.0.1': {'url': 'https://x', 'boyut': 0, 'sha256': 'a' * 64},
        '3.1.5': {'url': 'https://x', 'boyut': 0, 'sha256': 'b' * 64},
    }))
    with pytest.raises(cpython_tarayici.KatalogHatasi):
        cpython_tarayici._kaynak_listesi(tmp_path)


def test_kaynaklari_indir_mevcut_arsiv_agin_kullanilmaz(tmp_path, monkeypatch):
    _iki_suruma_ayarla(monkeypatch)
    kok = tmp_path / 'kaynak'
    meta = {}
    for dal, surum in SENTETIK_DAGLAR:
        arsiv = cpython_tarayici._arsiv_yolu(surum, kok)
        arsiv.parent.mkdir(parents=True, exist_ok=True)
        arsiv.write_bytes(f'arsiv-{surum}'.encode('utf-8'))
        from tools.pars_autopilot import cpython_tarayici as ct
        meta[surum] = {
            'url': ct._url(surum),
            'boyut': arsiv.stat().st_size,
            'sha256': ct._sha256(arsiv),
        }
        agac = cpython_tarayici._agac_yolu(surum, kok)
        (agac / 'Lib').mkdir(parents=True)
        (agac / 'Doc').mkdir(parents=True)
    cpython_tarayici._meta_yaz(kok, meta)

    def indirme_yasak(*_args, **_kwargs):
        raise AssertionError('ağ indirmesi yapılmamalıydı')

    monkeypatch.setattr(cpython_tarayici, '_arsiv_indir', indirme_yasak)
    mesajlar = []
    sonuc = cpython_tarayici.kaynaklari_indir(
        dizin=kok, yazdir=mesajlar.append
    )
    assert len(sonuc) == 2
    assert sonuc[0]['dal'] == '3.0'
    assert sonuc[1]['surum'] == '3.1.5'
    assert sonuc[0]['sha256'] == meta['3.0.1']['sha256']
    assert sum('arşiv mevcut, SHA256 aynı, indirilmedi.' in m
               for m in mesajlar) == 2
    assert cpython_tarayici._meta_oku(kok) == meta


def test_kaynaklari_indir_meta_yoksa_ozet_kaydedilir(tmp_path, monkeypatch):
    _iki_suruma_ayarla(monkeypatch)
    kok = tmp_path / 'kaynak'
    for _dal, surum in SENTETIK_DAGLAR:
        arsiv = cpython_tarayici._arsiv_yolu(surum, kok)
        arsiv.parent.mkdir(parents=True, exist_ok=True)
        arsiv.write_bytes(f'mevcut-{surum}'.encode('utf-8'))
        agac = cpython_tarayici._agac_yolu(surum, kok)
        (agac / 'Lib').mkdir(parents=True)
        (agac / 'Doc').mkdir(parents=True)
    monkeypatch.setattr(
        cpython_tarayici, '_arsiv_indir',
        lambda *_a, **_k: (_ for _ in ()).throw(
            AssertionError('ağ indirmesi yapılmamalıydı')
        ),
    )
    mesajlar = []
    sonuc = cpython_tarayici.kaynaklari_indir(
        dizin=kok, yazdir=mesajlar.append
    )
    assert len(sonuc) == 2
    assert sum('mevcut arşivin SHA256 kaydedildi.' in m
               for m in mesajlar) == 2
    meta = cpython_tarayici._meta_oku(kok)
    assert set(meta) == {'3.0.1', '3.1.5'}
    assert 'indirme_zamani' not in meta['3.0.1']


def test_kaynaklari_indir_sha_uyusmazligi_yeniden_indirir(
    tmp_path, monkeypatch
):
    _iki_suruma_ayarla(monkeypatch)
    kok = tmp_path / 'kaynak'
    meta = {}
    cagrilar = []
    for _dal, surum in SENTETIK_DAGLAR:
        arsiv = cpython_tarayici._arsiv_yolu(surum, kok)
        arsiv.parent.mkdir(parents=True, exist_ok=True)
        arsiv.write_bytes(f'eski-{surum}'.encode('utf-8'))
        meta[surum] = {
            'url': cpython_tarayici._url(surum),
            'boyut': arsiv.stat().st_size,
            'sha256': '0' * 64,
        }
        agac = cpython_tarayici._agac_yolu(surum, kok)
        (agac / 'Lib').mkdir(parents=True)
        (agac / 'Doc').mkdir(parents=True)
    cpython_tarayici._meta_yaz(kok, meta)

    def sahte_indir(url, hedef):
        cagrilar.append(url)
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_bytes(f'yeni-{url.rsplit("/", 1)[-1]}'.encode('utf-8'))

    monkeypatch.setattr(cpython_tarayici, '_arsiv_indir', sahte_indir)
    mesajlar = []
    sonuc = cpython_tarayici.kaynaklari_indir(
        dizin=kok, yazdir=mesajlar.append
    )
    assert len(cagrilar) == 2
    assert len(sonuc) == 2
    assert sum('kayıtlı SHA256 tutmadı, yeniden indiriliyor...' in m
               for m in mesajlar) == 2
    yeni_meta = cpython_tarayici._meta_oku(kok)
    assert yeni_meta['3.0.1']['sha256'] != '0' * 64
    assert yeni_meta['3.0.1']['sha256'] == cpython_tarayici._sha256(
        cpython_tarayici._arsiv_yolu('3.0.1', kok)
    )
    assert 'indirme_zamani' in yeni_meta['3.0.1']


def test_kaynaklari_indir_arsivi_indirir_ve_cikarir(tmp_path, monkeypatch):
    _iki_suruma_ayarla(monkeypatch)
    kok = tmp_path / 'kaynak'
    cagrilar = []

    def sahte_indir(url, hedef):
        cagrilar.append(url)
        hedef.parent.mkdir(parents=True, exist_ok=True)
        surum = hedef.name[len('Python-'):-len('.tgz')]
        _tar_olustur(hedef, {
            f'Python-{surum}/Lib/ornek.py': 'x = 1\n',
            f'Python-{surum}/Doc/library/ornek.rst': '.. module:: ornek\n',
        })

    monkeypatch.setattr(cpython_tarayici, '_arsiv_indir', sahte_indir)
    mesajlar = []
    sonuc = cpython_tarayici.kaynaklari_indir(
        dizin=kok, yazdir=mesajlar.append
    )
    assert len(cagrilar) == 2
    assert len(sonuc) == 2
    assert sum('indiriliyor' in m for m in mesajlar) == 2
    assert sum('arşiv güvenli biçimde çıkarılıyor...' in m
               for m in mesajlar) == 2
    for _dal, surum in SENTETIK_DAGLAR:
        agac = cpython_tarayici._agac_yolu(surum, kok)
        assert (agac / 'Lib' / 'ornek.py').is_file()
        assert (agac / 'Doc' / 'library' / 'ornek.rst').is_file()
    meta = cpython_tarayici._meta_oku(kok)
    assert set(meta) == {'3.0.1', '3.1.5'}
    assert all('indirme_zamani' in kayit for kayit in meta.values())


def test_kaynaklari_indir_beklenmeyen_agac_hatasi(tmp_path, monkeypatch):
    monkeypatch.setattr(
        cpython_tarayici, 'CPYTHON_DAGLARI', (('3.0', '3.0.1'),)
    )
    kok = tmp_path / 'kaynak'

    def eksik_indir(_url, hedef):
        hedef.parent.mkdir(parents=True, exist_ok=True)
        _tar_olustur(hedef, {'Python-3.0.1/Lib/ornek.py': 'x = 1\n'})

    monkeypatch.setattr(cpython_tarayici, '_arsiv_indir', eksik_indir)
    with pytest.raises(cpython_tarayici.KatalogHatasi):
        cpython_tarayici.kaynaklari_indir(dizin=kok, yazdir=lambda _m: None)


# ── RST çıkarıcıları ─────────────────────────────────────────────────────

def test_yonergeler_ve_yonerge_adi():
    metin = (
        '.. module:: ornek.mod\n'
        '  .. Function:: al(x, y)\n'
        '\t.. method:: K.metot(z)\n'
        '.. data:: SABIT\n'
        '.. function:: bozuk$\n'
        '.. function:: 123\n'
        'düz metin :: yok\n'
    )
    yonergeler = list(cpython_tarayici._yonergeler(metin))
    assert (0, 'module', 'ornek.mod') in yonergeler
    assert (2, 'function', 'al(x, y)') in yonergeler
    assert (8, 'method', 'K.metot(z)') in yonergeler
    assert (0, 'data', 'SABIT') in yonergeler
    assert len(yonergeler) == 6
    assert cpython_tarayici._yonerge_adi('foo(a, b)') == 'foo'
    assert cpython_tarayici._yonerge_adi('foo') == 'foo'
    assert cpython_tarayici._yonerge_adi('foo bar') == 'foo'
    assert cpython_tarayici._yonerge_adi('a.b.c(x)') == 'a.b.c'
    assert cpython_tarayici._yonerge_adi('foo[bar]') == 'foo'
    assert cpython_tarayici._yonerge_adi('foo, bar') == 'foo'
    assert cpython_tarayici._yonerge_adi('foo$') is None
    assert cpython_tarayici._yonerge_adi('foo)') is None
    assert cpython_tarayici._yonerge_adi('123') is None
    assert cpython_tarayici._yonerge_adi('') is None


def test_ad_gerekli_filtreler():
    metin = (
        '.. function:: al(x)\n'
        '.. class:: Kutu\n'
        '.. method:: K.ciz()\n'
        '.. data:: DEGER\n'
        '.. function:: ikinci(x)\n'
    )
    assert cpython_tarayici._ad_gerekli({'function'}, metin) == {
        'al', 'ikinci',
    }
    assert cpython_tarayici._ad_gerekli({'class'}, metin) == {'Kutu'}
    assert cpython_tarayici._ad_gerekli({'data'}, metin) == {'DEGER'}
    assert cpython_tarayici._ad_gerekli(set(), metin) == set()


def test_ozet_tablo_adlari():
    metin = (
        'Başlık :func:`disarida`\n'
        '\n'
        '+----+----+\n'
        '| :func:`abs` | :func:`all` |\n'
        '+----+----+\n'
        '| |func-yaz|_ | |func-oku|_ |\n'
        '+----+----+\n'
        '\n'
        'Son :func:`disarida2`\n'
    )
    assert cpython_tarayici._ozet_tablo_adlari(metin) == {
        'abs', 'all', 'yaz', 'oku',
    }
    assert cpython_tarayici._ozet_tablo_adlari('tablo yok') == set()
    assert cpython_tarayici._ozet_tablo_adlari('') == set()


def test_bltinmodule_c_adlari(tmp_path):
    _yaz(tmp_path / 'Python' / 'bltinmodule.c', (
        'static PyMethodDef builtin_methods[] = {\n'
        '    {"yaz", (PyCFunction)builtin_print, METH_VARARGS, NULL},\n'
        '    {"__build_class__", NULL, 0, NULL},\n'
        '    {"__lazy_import__", NULL, 0, NULL},\n'
        '    {NULL, NULL, 0, NULL}\n'
        '};\n'
    ))
    _yaz(tmp_path / 'Python' / 'clinic' / 'bltinmodule.c.h', (
        '#define BUILTIN_OKU_METHODDEF    \\\n'
        '    {"oku", (PyCFunction)builtin_input, METH_VARARGS, NULL},\n'
        '#define BUILTIN_YOK_METHODDEF    \\\n'
        '    {"yok", (PyCFunction)builtin_x, METH_VARARGS, NULL},\n'
    ))
    assert cpython_tarayici._bltinmodule_c_adlari(tmp_path) == {
        'yaz', 'oku', 'yok',
    }
    bos = tmp_path / 'bos'
    bos.mkdir()
    assert cpython_tarayici._bltinmodule_c_adlari(bos) == set()


def _builtins_dosyalari_yaz(kok, alt='library'):
    taban = kok / 'Doc' / alt
    _yaz(taban / 'functions.rst', (
        '+----+\n'
        '| :func:`mutlak` |\n'
        '+----+\n'
        '\n'
        '.. function:: mutlak(x)\n'
        '\n'
        '.. class:: kutu\n'
    ))
    _yaz(taban / 'stdtypes.rst', (
        '.. function:: eski_tur(x)\n'
        '\n'
        '.. class:: metin\n'
    ))
    _yaz(taban / 'exceptions.rst', (
        '.. exception:: Hata\n'
        '\n'
        '.. exception:: YeniHata\n'
    ))
    _yaz(taban / 'constants.rst', '.. data:: DOGRU\n')
    _yaz(taban / 'builtins.rst', (
        '.. module:: builtins\n'
        '\n'
        '.. function:: dahili(x)\n'
    ))
    _yaz(kok / 'Python' / 'bltinmodule.c', (
        'static PyMethodDef builtin_methods[] = {\n'
        '    {"yaz", NULL, 0, NULL},\n'
        '};\n'
    ))


def test_builtins_tara_sentetik(tmp_path):
    _builtins_dosyalari_yaz(tmp_path)
    taranamayan = []
    kategoriler, bilgi = cpython_tarayici._builtins_tara(
        tmp_path, taranamayan
    )
    assert taranamayan == []
    assert kategoriler['builtins:function'] == {
        'builtins:function:mutlak',
        'builtins:function:eski_tur',
    }
    assert kategoriler['builtins:type'] == {
        'builtins:type:kutu',
        'builtins:type:metin',
    }
    assert kategoriler['builtins:exception'] == {
        'builtins:exception:Hata',
        'builtins:exception:YeniHata',
    }
    assert kategoriler['builtins:constant'] == {
        'builtins:constant:DOGRU',
    }
    assert kategoriler['builtins:function'].isdisjoint({
        'builtins:type:kutu',
    })
    assert bilgi['functions_rst_yolu'] == 'Doc/library/functions.rst'
    assert bilgi['stdtypes_rst_yolu'] == 'Doc/library/stdtypes.rst'
    assert bilgi['exceptions_rst_yolu'] == 'Doc/library/exceptions.rst'
    assert bilgi['constants_rst_yolu'] == 'Doc/library/constants.rst'
    assert bilgi['builtins_rst_yolu'] == 'Doc/library/builtins.rst'
    assert bilgi['ozet_tablo'] == {'mutlak'}
    assert bilgi['bltinmodule_c'] == {'yaz'}
    assert bilgi['builtins_rst_api_yonergeleri'] == {'function:dahili'}
    assert bilgi['functions_rst_sinif'] == {'kutu'}
    assert bilgi['stdtypes_rst_sinif'] == {'metin'}


def test_builtins_tara_doc_builtins_onceligi_ve_eksikler(tmp_path):
    alt = tmp_path / 'builtins_alt'
    _builtins_dosyalari_yaz(alt, alt='builtins')
    taranamayan = []
    kategoriler, bilgi = cpython_tarayici._builtins_tara(
        alt, taranamayan
    )
    assert taranamayan == []
    assert bilgi['functions_rst_yolu'] == 'Doc/builtins/functions.rst'
    assert 'builtins:function:mutlak' in kategoriler['builtins:function']

    bos = tmp_path / 'bos'
    bos.mkdir()
    taranamayan = []
    kategoriler, bilgi = cpython_tarayici._builtins_tara(bos, taranamayan)
    assert len(taranamayan) == 4
    assert all('bulunamadı' in kayit['neden'] for kayit in taranamayan)
    assert all(not deger for deger in kategoriler.values())
    assert bilgi['functions_rst_yolu'] is None
    assert bilgi['builtins_rst_yolu'] is None
    assert bilgi['ozet_tablo'] == set()
    assert bilgi['bltinmodule_c'] == set()


def test_builtins_73_karsilastirmasi_birim():
    bilgi = {
        'ozet_tablo': {f'f{i}' for i in range(73)},
        'functions_rst_fonksiyon': {'a', 'b'},
        'functions_rst_sinif': {'C'},
        'stdtypes_rst_fonksiyon': {'b', 'c'},
        'stdtypes_rst_sinif': {'D'},
        'exceptions_rst_istisna': {'E'},
        'constants_rst_veri': {'X'},
        'bltinmodule_c': {'yaz'},
        'builtins_rst_api_yonergeleri': {'function:dahili'},
        'builtins_rst_yolu': 'Doc/library/builtins.rst',
    }
    kategoriler = {k: set() for k in cpython_tarayici.KATEGORILER}
    kategoriler['builtins:function'] = {
        'builtins:function:a', 'builtins:function:b',
        'builtins:function:c',
    }
    kategoriler['builtins:type'] = {
        'builtins:type:C', 'builtins:type:D',
    }
    kategoriler['builtins:exception'] = {'builtins:exception:E'}
    kategoriler['builtins:constant'] = {'builtins:constant:X'}
    sonuc = cpython_tarayici._builtins_73_karsilastirmasi(bilgi, kategoriler)
    assert sonuc['iddia'] == 73
    assert sonuc['surum'] == '3.15.3'
    assert len(sonuc['tanimlar']) == 11
    sayilar = {kayit['tanim']: kayit['sayi'] for kayit in sonuc['tanimlar']}
    assert sayilar['functions.rst özet tablosu (:func: rolleri + '
                   '|func-X| yerel hedefleri)'] == 73
    assert sayilar['functions.rst .. function:: benzersiz adlar'] == 2
    assert sayilar['functions.rst .. function:: + .. class:: '
                   'benzersiz adlar'] == 3
    assert sayilar[
        'functions.rst + stdtypes.rst .. function::/.. class:: '
        'benzersiz adlar'
    ] == 5
    assert sayilar['katalog builtins:function (3.15)'] == 3
    assert sayilar['katalog builtins:type (3.15)'] == 2
    assert sayilar['katalog builtins:function + builtins:type (3.15)'] == 5
    assert sayilar[
        'katalog builtins:function + builtins:type + '
        'builtins:exception (3.15)'
    ] == 6
    assert sayilar[
        'katalog tüm builtins (function + type + exception + constant, '
        '3.15)'
    ] == 7
    assert sayilar['Python/bltinmodule.c + clinic sabit metot adları'] == 1
    assert sayilar['builtins.rst API yönergeleri (.. module:: dışı)'] == 1
    eslesenler = [k for k in sonuc['tanimlar'] if k['esit_73']]
    assert len(eslesenler) == 1
    assert 'özet tablo' in eslesenler[0]['tanim']
    assert len(sonuc['ozet_tablo_adlari']) == 73
    assert sonuc['bltinmodule_c_adlari'] == ['yaz']
    assert sonuc['builtins_rst_api_yonergeleri'] == ['function:dahili']
    assert sonuc['builtins_rst_yolu'] == 'Doc/library/builtins.rst'
    assert 'yalnızca şu tanımla birebir doğrulanır' in sonuc['sonuc']
    assert "73'e zorlanmamıştır" in sonuc['sonuc']
    assert '73 değildir' in sonuc['sonuc']

    bos = cpython_tarayici._builtins_73_karsilastirmasi(
        {}, {k: set() for k in cpython_tarayici.KATEGORILER}
    )
    assert all(not k['esit_73'] for k in bos['tanimlar'])
    assert 'hiçbiri 73 vermedi' in bos['sonuc']
    assert bos['ozet_tablo_adlari'] == []
    assert bos['bltinmodule_c_adlari'] == []
    assert bos['builtins_rst_yolu'] is None


# ── Kütüphane RST ve Lib AST taraması ────────────────────────────────────

def test_metot_anahtari():
    assert cpython_tarayici._metot_anahtari(
        'mod', [(4, 'Sinif')], 'Sinif.metot'
    ) == 'mod.Sinif.metot'
    assert cpython_tarayici._metot_anahtari(
        'mod', [(4, 'Sinif')], 'metot'
    ) == 'mod.Sinif.metot'
    assert cpython_tarayici._metot_anahtari(
        'mod', [(4, 'Sinif')], 'Sinif.metot(x)'
    ) == 'mod.Sinif.metot(x)'
    assert cpython_tarayici._metot_anahtari(
        'mod', [(4, 'Dis'), (8, 'Dis.Ic')], 'Dis.Ic.metot'
    ) == 'mod.Dis.Ic.metot'
    assert cpython_tarayici._metot_anahtari(
        'mod', [(4, 'Dis'), (8, 'Dis.Ic')], 'Ic.metot'
    ) == 'mod.Dis.Ic.metot'


def test_kutuphane_rst_tara_sentetik(tmp_path):
    kutuphane = tmp_path / 'Doc' / 'library'
    _yaz(kutuphane / 'belge.rst', (
        '.. module:: belge\n'
        '\n'
        '.. function:: al(x)\n'
        '\n'
        '.. async function:: esz_al(x)\n'
        '\n'
        '.. class:: Kutu\n'
        '\n'
        '   .. method:: ver(self)\n'
        '\n'
        '   .. async method:: esz_ver(self)\n'
        '\n'
        '   .. classmethod:: sinif_metodu(cls)\n'
        '\n'
        '   .. staticmethod:: statik(x)\n'
        '\n'
        '   .. data:: SINIF_VERISI\n'
        '\n'
        '.. data:: MODUL_VERISI\n'
        '\n'
        '.. currentmodule:: baska.mod\n'
        '\n'
        '.. function:: eylem()\n'
        '\n'
        '.. module:: _gizli\n'
        '\n'
        '.. function:: gizli_al()\n'
        '\n'
        '.. module:: None\n'
        '\n'
        '.. function:: sahipsiz()\n'
    ))
    _yaz(kutuphane / 'serbest.rst', (
        '.. module:: serbest\n'
        '\n'
        '.. method:: cozumsuz()\n'
        '\n'
        '.. method:: Dis.K.metot()\n'
    ))
    _yaz(kutuphane / 'functions.rst', (
        '.. module:: functions\n'
        '.. function:: yerlesik_gibi()\n'
    ))
    _yaz(kutuphane / 'alt' / 'ek.rst', (
        '.. module:: alt.ek\n'
        '\n'
        '.. function:: ek_fonksiyon()\n'
    ))
    kategoriler, moduller, haric, uyarilar = (
        cpython_tarayici._kutuphane_rst_tara(tmp_path, '3.0')
    )
    assert kategoriler['module:function'] == {
        'module:function:belge.al',
        'module:function:belge.esz_al',
        'module:function:baska.mod.eylem',
        'module:function:alt.ek.ek_fonksiyon',
    }
    assert kategoriler['module:class'] == {
        'module:class:belge.Kutu',
    }
    assert kategoriler['module:class.method'] == {
        'module:class.method:belge.Kutu.ver',
        'module:class.method:belge.Kutu.esz_ver',
        'module:class.method:belge.Kutu.sinif_metodu',
        'module:class.method:belge.Kutu.statik',
        'module:class.method:serbest.Dis.K.metot',
    }
    assert kategoriler['module:data'] == {
        'module:data:belge.Kutu.SINIF_VERISI',
        'module:data:belge.MODUL_VERISI',
    }
    assert moduller == {'belge', 'baska.mod', 'alt.ek', 'serbest'}
    assert haric == {'_gizli'}
    assert len(uyarilar) == 1
    assert 'Sınıf bağlamı olmayan çıplak metot atlandı: cozumsuz' in (
        uyarilar[0]['neden']
    )
    assert uyarilar[0]['surum'] == '3.0'
    assert uyarilar[0]['kaynak'] == 'Doc/library/serbest.rst'

    bos = tmp_path / 'bos'
    bos.mkdir()
    kat, mod, hrc, uy = cpython_tarayici._kutuphane_rst_tara(bos, '3.0')
    assert all(not deger for deger in kat.values())
    assert mod == set() and hrc == set()
    assert len(uy) == 1
    assert 'Kütüphane belge dizini bulunamadı' in uy[0]['neden']


def test_govde_tanimlari_ve_ast_tanimlarini_topa():
    kaynak = (
        'def ust(x):\n'
        '    return x\n'
        '\n'
        'def _gizli():\n'
        '    pass\n'
        '\n'
        'class Dis:\n'
        '    def metot(self):\n'
        '        pass\n'
        '\n'
        '    class Ic:\n'
        '        def ic_metot(self):\n'
        '            pass\n'
        '\n'
        'if True:\n'
        '    def kosullu():\n'
        '        pass\n'
        'else:\n'
        '    def alternatif():\n'
        '        pass\n'
        '\n'
        'with open("x"):\n'
        '    class BaglamSinifi:\n'
        '        pass\n'
        '\n'
        'try:\n'
        '    def dene_fonk():\n'
        '        pass\n'
        'except Exception:\n'
        '    def hata_fonk():\n'
        '        pass\n'
        'else:\n'
        '    def degilse_fonk():\n'
        '        pass\n'
        'finally:\n'
        '    def sonunda_fonk():\n'
        '        pass\n'
        '\n'
        'match 1:\n'
        '    case 1:\n'
        '        def kalip_fonk():\n'
        '            pass\n'
    )
    agac = ast.parse(kaynak)
    fonksiyonlar = set()
    siniflar = set()
    metotlar = set()
    cpython_tarayici._ast_tanimlarini_topa(
        cpython_tarayici._govde_tanimlari(agac.body),
        'mod', '', fonksiyonlar, siniflar, metotlar,
    )
    assert fonksiyonlar == {
        'mod.ust', 'mod.kosullu', 'mod.alternatif', 'mod.dene_fonk',
        'mod.hata_fonk', 'mod.degilse_fonk', 'mod.sonunda_fonk',
        'mod.kalip_fonk',
    }
    assert siniflar == {'mod.Dis', 'mod.Dis.Ic', 'mod.BaglamSinifi'}
    assert metotlar == {'mod.Dis.metot', 'mod.Dis.Ic.ic_metot'}


def test_regex_tanimlari_yedegi():
    kaynak = (
        '# yorum\n'
        '\n'
        'def _gizli(x):\n'
        '    return x\n'
        '\n'
        'def acik(x):\n'
        '    return x\n'
        '\n'
        'async def esz(x):\n'
        '    return x\n'
        '\n'
        'class Kutu:\n'
        '    def metot(self):\n'
        '        return 1\n'
        '\n'
        '    def _ozel(self):\n'
        '        return 2\n'
        '\n'
        'class _GizliSinif:\n'
        '    def atla(self):\n'
        '        return 3\n'
        '\n'
        'class Alt(Kutu):\n'
        '    class Ic:\n'
        '        def ic(self):\n'
        '            return 4\n'
    )
    fonksiyonlar, siniflar, metotlar = (
        cpython_tarayici._regex_tanimlari(kaynak)
    )
    assert fonksiyonlar == {'acik', 'esz'}
    assert siniflar == {'Kutu', 'Alt', 'Alt.Ic'}
    assert metotlar == {'Kutu.metot', 'Alt.Ic.ic'}


def test_lib_ast_tara_sentetik(tmp_path):
    kutuphane = tmp_path / 'Doc' / 'library'
    _yaz(kutuphane / 'moduller.rst', (
        '.. module:: belge\n'
        '.. module:: bozuk\n'
        '.. module:: alt_modul\n'
        '.. module:: alt.paket\n'
    ))
    _yaz(tmp_path / 'Lib' / 'belge.py', (
        'def acik(x):\n'
        '    return x\n'
        '\n'
        'def _kapali():\n'
        '    pass\n'
        '\n'
        'class Sinif:\n'
        '    def metot(self):\n'
        '        return 1\n'
        '\n'
        '    def _ozel(self):\n'
        '        return 2\n'
    ))
    _yaz(tmp_path / 'Lib' / 'bozuk.py', (
        'def k():\n'
        'def diger(x):\n'
        '    return x\n'
    ))
    _yaz(tmp_path / 'Lib' / 'alt_modul.py', (
        'def alt_fonksiyon():\n'
        '    return 1\n'
        '\n'
        'class AltSinif:\n'
        '    pass\n'
    ))
    _yaz(tmp_path / 'Lib' / 'alt' / 'paket' / '__init__.py', (
        'def paket_fonksiyonu():\n'
        '    return 1\n'
    ))
    _yaz(tmp_path / 'Lib' / 'belgesiz.py', 'def yok():\n    pass\n')
    _yaz(tmp_path / 'Lib' / '_ozel.py', 'def gizli():\n    pass\n')
    _yaz(tmp_path / 'Lib' / 'test' / 'test_ornek.py', (
        'def test_x():\n    pass\n'
    ))
    belgelenen = {'belge', 'bozuk', 'alt_modul', 'alt.paket'}
    taranamayan = []
    kategoriler, istatistik = cpython_tarayici._lib_ast_tara(
        tmp_path, '3.0', belgelenen, taranamayan
    )
    assert taranamayan == []
    assert kategoriler['module:function'] == {
        'module:function:belge.acik',
        'module:function:bozuk.k',
        'module:function:bozuk.diger',
        'module:function:alt_modul.alt_fonksiyon',
    }
    assert kategoriler['module:class'] == {
        'module:class:belge.Sinif',
        'module:class:alt_modul.AltSinif',
    }
    assert kategoriler['module:class.method'] == {
        'module:class.method:belge.Sinif.metot',
    }
    assert istatistik['belgelenen_modul_sayisi'] == 4
    assert istatistik['taranan_dosya_sayisi'] == 3
    assert istatistik['ast_basarili'] == 2
    assert istatistik['regex_yedek'] == 1
    assert istatistik['regex_yedek_dosyalar'] == ['Lib/bozuk.py']
    assert istatistik['belgesiz_atlanan_dosya_sayisi'] == 1
    assert istatistik['ozel_atlanan_dosya_sayisi'] == 3

    bos = tmp_path / 'bos'
    bos.mkdir()
    taranamayan = []
    kat, ist = cpython_tarayici._lib_ast_tara(bos, '3.0', set(), taranamayan)
    assert all(not deger for deger in kat.values())
    assert len(taranamayan) == 1
    assert 'Lib dizini bulunamadı' in taranamayan[0]['neden']
    assert ist['taranan_dosya_sayisi'] == 0


# ── Gramer, anahtar kelime ve ASDL ───────────────────────────────────────

def test_peg_eylem_ve_yorum_temizle_ve_sabit_siniflandir():
    metin = (
        "@trailer '''\n"
        'atılan blok\n'
        "'''\n"
        '# yorum satırı\n'
        "start[mod_ty]: a=stmt+ { seq(a) } 'if' \"match\" '+=' '(' '!'\n"
        "stmt: NAME ':' NEWLINE\n"
        "kural2: NAME { y = \"}\" } 'else'\n"
    )
    temiz, sabitler = cpython_tarayici._peg_eylem_ve_yorum_temizle(metin)
    assert 'atılan blok' not in temiz
    assert 'yorum satırı' not in temiz
    assert 'seq(a)' not in temiz
    assert 'y =' not in temiz
    assert "start[mod_ty]: a=stmt+" in temiz
    assert "kural2: NAME" in temiz
    assert ('\'', 'if') in sabitler
    assert ('"', 'match') in sabitler
    assert ('\'', '+=') in sabitler
    assert ('\'', '(') in sabitler
    assert ('\'', '!') in sabitler
    assert ('\'', ':') in sabitler
    assert ('\'', 'else') in sabitler
    sert, yumusak, islem, ayrac = (
        cpython_tarayici._sabit_siniflandir(sabitler)
    )
    assert sert == {'if', 'else'}
    assert yumusak == {'match'}
    assert islem == {'+='}
    assert ayrac == {'(', ':'}
    assert '!' not in islem
    assert cpython_tarayici._sabit_siniflandir([]) == (
        set(), set(), set(), set()
    )


def test_keyword_py_oku_ve_yedek(tmp_path):
    iyi = _yaz(tmp_path / 'iyi.py', (
        'kwlist = ["False", "None", "async"]\n'
        'softkwlist = ["_", "case", "match"]\n'
    ))
    assert cpython_tarayici._keyword_py_oku(iyi) == (
        {'False', 'None', 'async'}, {'_', 'case', 'match'},
    )
    assert cpython_tarayici._keyword_py_oku(tmp_path / 'yok.py') == (
        set(), set(),
    )
    bozuk = _yaz(tmp_path / 'bozuk.py', (
        "kwlist = ['eski', \"ikinci\"]\n"
        'bozuk = !!!\n'
    ))
    assert cpython_tarayici._keyword_py_oku(bozuk) == (
        {'eski', 'ikinci'}, set(),
    )


def test_gramer_dosyasi_onceligi(tmp_path):
    kok = tmp_path / 'kok'
    assert cpython_tarayici._gramer_dosyasi(kok, '3.8') == (None, '')
    assert cpython_tarayici._gramer_dosyasi(kok, '3.9') == (None, '')
    grammar = _yaz(kok / 'Grammar' / 'Grammar', 'file_input: NAME\n')
    assert cpython_tarayici._gramer_dosyasi(kok, '3.8') == (
        grammar, 'grammar',
    )
    assert cpython_tarayici._gramer_dosyasi(kok, '3.9') == (
        grammar, 'grammar',
    )
    python_gram = _yaz(
        kok / 'Grammar' / 'python.gram', 'file_input: NAME\n'
    )
    assert cpython_tarayici._gramer_dosyasi(kok, '3.8') == (
        grammar, 'grammar',
    )
    assert cpython_tarayici._gramer_dosyasi(kok, '3.9') == (
        python_gram, 'python.gram',
    )


def test_gramer_tara_eski_grammar_bicimi(tmp_path):
    kok = tmp_path / 'kok'
    _yaz(kok / 'Grammar' / 'Grammar', (
        '# 3.8 grameri\n'
        'file_input: (NEWLINE | stmt)* ENDMARKER\n'
        'stmt: simple_stmt | compound_stmt\n'
        'simple_stmt: test NEWLINE\n'
        "compound_stmt: 'if' test ':' suite | 'while' test ':' suite\n"
        'suite: stmt+\n'
        "test: atom (('<' | '>' | '<>') atom)*\n"
        "atom: NAME | NUMBER | '(' test ')' | '[' test ']'\n"
    ))
    _yaz(kok / 'Lib' / 'keyword.py', (
        'kwlist = ["False", "None", "and", "if"]\n'
        'softkwlist = ["_", "match", "if"]\n'
    ))
    taranamayan = []
    kurallar, sert, yumusak, islem, ayrac = (
        cpython_tarayici._gramer_tara(kok, '3.8', taranamayan)
    )
    assert taranamayan == []
    assert kurallar == {
        'file_input', 'stmt', 'simple_stmt', 'compound_stmt',
        'suite', 'test', 'atom',
    }
    assert sert == {'if', 'while', 'False', 'None', 'and'}
    assert yumusak == {'_', 'match'}
    assert islem == {'<', '>', '<>'}
    assert ayrac == {'(', ')', '[', ']', ':'}


def test_gramer_tara_peg_python_gram_bicimi(tmp_path):
    kok = tmp_path / 'peg'
    _yaz(kok / 'Grammar' / 'python.gram', (
        "@trailer '''\n"
        'atılacak\n'
        "'''\n"
        '# yorum\n'
        'start[mod_ty]: a=stmt+ { seq(a) } ENDMARKER\n'
        "stmt: 'pass' | \"case\" NAME\n"
    ))
    taranamayan = []
    kurallar, sert, yumusak, islem, ayrac = (
        cpython_tarayici._gramer_tara(kok, '3.9', taranamayan)
    )
    assert kurallar == {'start', 'stmt'}
    assert sert == {'pass'}
    assert yumusak == {'case'}
    assert islem == set()
    assert ayrac == set()
    assert len(taranamayan) == 1
    assert taranamayan[0]['kaynak'] == 'Lib/keyword.py'

    bos = tmp_path / 'bos'
    bos.mkdir()
    taranamayan = []
    kurallar, sert, yumusak, islem, ayrac = (
        cpython_tarayici._gramer_tara(bos, '3.9', taranamayan)
    )
    assert kurallar == set() and sert == set() and yumusak == set()
    assert islem == set() and ayrac == set()
    assert len(taranamayan) == 2


def test_asdl_dugumleri_bicimi():
    metin = (
        '-- yorum satırı\n'
        'module Python\n'
        '{\n'
        '    mod = Module(stmt* body)\n'
        '        | Interactive(stmt* body)\n'
        '    stmt = FunctionDef(identifier name, arguments args)\n'
        '         | If(expr test, stmt* body)\n'
        '         | Return(expr? value)\n'
        '    expr_context = Load | Store | Del\n'
        '    excepthandler = ExceptHandler(expr? type, identifier? name)\n'
        '    attributes (int lineno, int col_offset)\n'
        '}\n'
    )
    dugumler = cpython_tarayici._asdl_dugumleri(metin)
    assert {
        'mod', 'Module', 'Interactive', 'stmt', 'FunctionDef', 'If',
        'Return', 'expr_context', 'Load', 'Store', 'Del',
        'excepthandler', 'ExceptHandler',
    } <= dugumler
    assert 'attributes' not in dugumler
    assert 'yorum' not in dugumler
    assert 'module' not in dugumler
    assert cpython_tarayici._asdl_dugumleri('') == set()


def test_asdl_tara_yol_ve_yedek(tmp_path):
    kok = tmp_path / 'kok'
    taranamayan = []
    assert cpython_tarayici._asdl_tara(kok, '3.0', taranamayan) == set()
    assert len(taranamayan) == 1
    assert 'ASDL dosyası bulunamadı' in taranamayan[0]['neden']

    _yaz(kok / 'Parser' / 'Python.asdl', (
        'module Python\n{\n'
        '    mod = Module(stmt* body)\n'
        '    stmt = Expr(expr value)\n'
        '}\n'
    ))
    taranamayan = []
    dugumler = cpython_tarayici._asdl_tara(kok, '3.0', taranamayan)
    assert taranamayan == []
    assert {'mod', 'Module', 'stmt', 'Expr'} <= dugumler

    diger = tmp_path / 'diger'
    _yaz(diger / 'Lib' / 'parser' / 'Python.asdl', (
        'module Python\n{\n    mod = Module(stmt* body)\n}\n'
    ))
    taranamayan = []
    dugumler = cpython_tarayici._asdl_tara(diger, '3.0', taranamayan)
    assert {'mod', 'Module'} <= dugumler
    assert len(taranamayan) == 1
    assert 'Beklenen yolda yok' in taranamayan[0]['neden']
    assert 'Lib/parser/Python.asdl' in taranamayan[0]['neden']


# ── Sentetik tam kaynak ağacı ile tarama ve katalog ─────────────────────

def _sentetik_kok(tmp_path):
    kok = tmp_path / 'cpython'
    meta = {}
    for dal, surum in SENTETIK_DAGLAR:
        agac = kok / 'agaclar' / f'Python-{surum}'
        for alt in (
            'Lib', 'Doc/library', 'Grammar', 'Parser', 'Python/clinic',
        ):
            (agac / alt).mkdir(parents=True)
        meta[surum] = {
            'url': cpython_tarayici._url(surum),
            'boyut': 100 + len(surum),
            'sha256': ('a' if dal == '3.0' else 'b') * 64,
        }
        eski = dal == '3.0'
        if not eski:
            _yaz(agac / 'Doc' / 'library' / 'sahte.rst', (
                '.. module:: sahte\n'
                '\n'
                '.. function:: al(x)\n'
                '\n'
                '.. function:: yeni_al(x)\n'
                '\n'
                '.. class:: Kutu\n'
                '\n'
                '   .. method:: ver(self)\n'
                '\n'
                '   .. data:: SAYI\n'
            ))
        else:
            _yaz(agac / 'Doc' / 'library' / 'sahte.rst', (
                '.. module:: sahte\n'
                '\n'
                '.. function:: eski_al(x)\n'
                '\n'
                '.. function:: al(x)\n'
                '\n'
                '.. class:: Kutu\n'
                '\n'
                '   .. method:: ver(self)\n'
                '\n'
                '   .. data:: SAYI\n'
            ))
        _yaz(agac / 'Doc' / 'library' / '_gizli.rst', (
            '.. module:: _gizli\n'
            '\n'
            '.. function:: gizli_al(x)\n'
        ))
        _yaz(agac / 'Doc' / 'library' / 'functions.rst', (
            '+------+\n'
            '| :func:`mutlak` |\n'
            '+------+\n'
            '\n'
            '.. function:: mutlak(x)\n'
            '\n'
            '.. class:: kutu\n'
        ))
        _yaz(agac / 'Doc' / 'library' / 'stdtypes.rst', (
            '.. function:: eski_tur(x)\n'
            '\n'
            '.. class:: metin\n'
        ))
        _yaz(agac / 'Doc' / 'library' / 'exceptions.rst', (
            '.. exception:: Hata\n'
            '\n'
            '.. exception:: YeniHata\n'
        ))
        _yaz(agac / 'Doc' / 'library' / 'constants.rst', (
            '.. data:: DOGRU\n'
        ))
        _yaz(agac / 'Doc' / 'library' / 'builtins.rst', (
            '.. module:: builtins\n'
            '\n'
            '.. function:: dahili(x)\n'
        ))
        _yaz(agac / 'Python' / 'bltinmodule.c', (
            'static PyMethodDef builtin_methods[] = {\n'
            '    {"yaz", NULL, 0, NULL},\n'
            '    {"__build_class__", NULL, 0, NULL},\n'
            '};\n'
        ))
        _yaz(agac / 'Python' / 'clinic' / 'bltinmodule.c.h', (
            '#define BUILTIN_OKU_METHODDEF    \\\n'
            '    {"oku", (PyCFunction)builtin_input, METH_VARARGS, NULL},\n'
        ))
        _yaz(agac / 'Lib' / 'keyword.py', (
            'kwlist = ["False", "None", "and"]\n'
            'softkwlist = ["_", "match"]\n'
        ))
        if eski:
            _yaz(agac / 'Lib' / 'sahte.py', (
                'def eski_al(x):\n'
                '    return x\n'
                '\n'
                'def al(x):\n'
                '    return x\n'
                '\n'
                'class Kutu:\n'
                '    def ver(self):\n'
                '        return 1\n'
                '\n'
                'def _gizli_fonksiyon():\n'
                '    return 2\n'
            ))
            _yaz(agac / 'Grammar' / 'Grammar', (
                '# 3.0 grameri\n'
                'file_input: (NEWLINE | stmt)* ENDMARKER\n'
                'stmt: simple_stmt | compound_stmt\n'
                'simple_stmt: test NEWLINE\n'
                "compound_stmt: 'if' test ':' suite\n"
                'suite: stmt+\n'
                "test: atom (('<' | '>' | '<>') atom)*\n"
                "atom: NAME | NUMBER | '(' test ')' | '[' test ']'\n"
            ))
            _yaz(agac / 'Parser' / 'Python.asdl', (
                '-- 3.0 ASDL\n'
                'module Python\n'
                '{\n'
                '    mod = Module(stmt* body)\n'
                '        | Interactive(stmt* body)\n'
                '    stmt = FunctionDef(identifier name, arguments args)\n'
                '         | If(expr test, stmt* body)\n'
                '         | Return(expr? value)\n'
                '    expr = BinOp(expr left, operator op, expr right)\n'
                '         | Constant(constant value)\n'
                '    excepthandler = ExceptHandler(expr? type, '
                'identifier? name)\n'
                '    attributes (int lineno, int col_offset)\n'
                '}\n'
            ))
        else:
            _yaz(agac / 'Lib' / 'sahte.py', (
                'def al(x):\n'
                '    return x\n'
                '\n'
                'def yeni_al(x):\n'
                '    return x\n'
                '\n'
                'class Kutu:\n'
                '    def ver(self):\n'
                '        return 1\n'
                '\n'
                'def _gizli_fonksiyon():\n'
                '    return 2\n'
            ))
            _yaz(agac / 'Grammar' / 'python.gram', (
                "@trailer '''\n"
                'atılacak blok\n'
                "'''\n"
                '# 3.1 PEG grameri\n'
                'file_input[mod_ty]: a=stmt+ ENDMARKER { Module(a) }\n'
                'stmt: simple_stmt | compound_stmt\n'
                'simple_stmt: test NEWLINE\n'
                "compound_stmt: 'if' test ':' suite | "
                "'while' test ':' suite\n"
                'suite: stmt+\n'
                "test: atom (('<' | '>') atom)* | atom ':=' atom\n"
                "atom: NAME | NUMBER | '(' test ')' | '[' test ']'\n"
            ))
            _yaz(agac / 'Parser' / 'Python.asdl', (
                '-- 3.1 ASDL\n'
                'module Python\n'
                '{\n'
                '    mod = Module(stmt* body)\n'
                '        | Interactive(stmt* body)\n'
                '    stmt = FunctionDef(identifier name, arguments args)\n'
                '         | If(expr test, stmt* body)\n'
                '         | Return(expr? value)\n'
                '         | YeniDugum(expr value)\n'
                '    expr = BinOp(expr left, operator op, expr right)\n'
                '         | Constant(constant value)\n'
                '    excepthandler = ExceptHandler(expr? type, '
                'identifier? name)\n'
                '    attributes (int lineno, int col_offset)\n'
                '}\n'
            ))
    cpython_tarayici._meta_yaz(kok, meta)
    return kok


def test_sentetik_surum_tara(tmp_path):
    kok = _sentetik_kok(tmp_path)
    agac30 = cpython_tarayici._agac_yolu('3.0.1', kok)
    sonuc = cpython_tarayici._surum_tara(agac30, '3.0')
    assert sonuc['taranamayan'] == []
    kat = sonuc['kategoriler']
    assert 'module:function:sahte.eski_al' in kat['module:function']
    assert 'module:function:sahte.yeni_al' not in kat['module:function']
    assert 'module:class:sahte.Kutu' in kat['module:class']
    assert 'module:class.method:sahte.Kutu.ver' in (
        kat['module:class.method']
    )
    assert 'module:data:sahte.Kutu.SAYI' in kat['module:data']
    assert 'builtins:function:mutlak' in kat['builtins:function']
    assert 'builtins:type:kutu' in kat['builtins:type']
    assert 'syntax:keyword:if' in kat['syntax:keyword']
    assert 'syntax:keyword:while' not in kat['syntax:keyword']
    assert 'syntax:operator:<>' in kat['syntax:operator']
    assert 'syntax:operator::=' not in kat['syntax:operator']
    assert 'ast:node:YeniDugum' not in kat['ast:node']
    assert 'ast:node:ExceptHandler' in kat['ast:node']
    assert sonuc['haric_moduller'] == {'_gizli'}
    assert 'if' not in sonuc['yumusak_kelimeler']
    assert '_' in sonuc['yumusak_kelimeler']
    assert sonuc['ast_istatistik']['ast_basarili'] == 1
    assert sonuc['ast_istatistik']['regex_yedek'] == 0

    agac31 = cpython_tarayici._agac_yolu('3.1.5', kok)
    sonuc31 = cpython_tarayici._surum_tara(agac31, '3.1')
    assert sonuc31['taranamayan'] == []
    kat31 = sonuc31['kategoriler']
    assert 'module:function:sahte.yeni_al' in kat31['module:function']
    assert 'module:function:sahte.eski_al' not in (
        kat31['module:function']
    )
    assert 'syntax:keyword:while' in kat31['syntax:keyword']
    assert 'syntax:operator::=' in kat31['syntax:operator']
    assert 'syntax:operator:<>' not in kat31['syntax:operator']
    assert 'ast:node:YeniDugum' in kat31['ast:node']


def test_sentetik_tarama_yap_ve_katalog_dogrula(tmp_path, monkeypatch):
    _iki_suruma_ayarla(monkeypatch)
    kok = _sentetik_kok(tmp_path)
    veri = cpython_tarayici.tarama_yap(kok)
    assert veri['sema_surumu'] == 1
    assert veri['surum_sirasi'] == ['3.0', '3.1']
    assert len(veri['kaynaklar']) == 2
    assert veri['kaynaklar'][0]['dal'] == '3.0'
    assert veri['kaynaklar'][1]['surum'] == '3.1.5'
    assert veri['taranamayan_kaynaklar'] == []
    assert veri['haric_tutulan_moduller'] == ['_gizli']
    assert veri['ayraclar']['benzersiz_tarihsel'] == sorted(
        veri['ayraclar']['benzersiz_tarihsel']
    )
    assert ':' in veri['ayraclar']['3.0']
    assert veri['builtins_73_karsilastirmasi'] == {}
    assert veri['ek_bilgiler'] == {'3.15': {}}
    assert 'pypi_durumu' not in veri

    api = veri['api']
    assert api['module:function:sahte.eski_al'] == {
        'ilk': '3.0', 'son': '3.0', 'kaldirildi': True, 'maske': 1,
    }
    assert api['module:function:sahte.yeni_al'] == {
        'ilk': '3.1', 'son': '3.1', 'kaldirildi': False, 'maske': 2,
    }
    assert api['module:function:sahte.al']['maske'] == 3
    assert api['module:class.method:sahte.Kutu.ver']['maske'] == 3
    assert api['syntax:operator:<>'] == {
        'ilk': '3.0', 'son': '3.0', 'kaldirildi': True, 'maske': 1,
    }
    assert api['syntax:operator::=']['ilk'] == '3.1'
    assert api['syntax:operator::=']['kaldirildi'] is False
    assert api['syntax:keyword:while']['ilk'] == '3.1'
    assert api['syntax:keyword:if']['ilk'] == '3.0'
    assert api['ast:node:YeniDugum']['ilk'] == '3.1'
    assert api['ast:node:Constant']['maske'] == 3
    assert api['builtins:function:mutlak']['maske'] == 3

    assert veri['kaldirilanlar'] == [
        'module:function:sahte.eski_al',
        'syntax:operator:<>',
    ]
    yeni = veri['yeni_eklenenler_surume_gore']
    assert set(yeni) == {'3.1'}
    assert yeni['3.1'] == sorted([
        'module:function:sahte.yeni_al',
        'syntax:operator::=',
        'syntax:keyword:while',
        'ast:node:YeniDugum',
    ])
    toplam = veri['hesaplanan_toplamlar']
    assert toplam['benzersiz_api_tarihsel_birlesim'] == len(api)
    assert toplam['bu_aralikta_kaldirilmis'] == 2
    assert toplam['bu_aralikta_hala_mevcut'] == len(api) - 2
    assert sum(
        deger['benzersiz']
        for deger in toplam['kategori_bazinda'].values()
    ) == len(api)
    assert toplam['kategori_bazinda']['module:function'] == {
        'benzersiz': 3, '3.15_mevcut': 2, 'kaldirilmis': 1,
    }
    assert toplam['kategori_bazinda']['syntax:operator'] == {
        'benzersiz': 4, '3.15_mevcut': 3, 'kaldirilmis': 1,
    }
    assert veri['kategoriler']['module:function']['3.0'] == 2
    assert veri['kategoriler']['module:function']['3.1'] == 2
    assert veri['kategoriler']['module:function']['benzersiz_tarihsel'] == 3
    assert veri['kategoriler']['module:function']['kaldirilan'] == 1
    assert veri['kategoriler']['ast:node']['3.0'] == 12
    assert veri['kategoriler']['ast:node']['3.1'] == 13
    assert veri['kategoriler']['syntax:keyword']['3.0'] == 6
    assert veri['kategoriler']['syntax:keyword']['3.1'] == 7

    def pypi_sahte(*_args, **_kwargs):
        return {'projeler': 100, 'release_kayitlari': 200,
                'dosyalar': 300}

    monkeypatch.setattr(cpython_tarayici, 'pypi_sayilari_getir', pypi_sahte)
    katalog = cpython_tarayici.katalog_uret(kok)
    assert katalog['pypi_durumu']['projeler'] == 100
    assert katalog['pypi_durumu']['release_kayitlari'] == 200
    assert katalog['pypi_durumu']['dosyalar'] == 300
    assert katalog['pypi_durumu']['kaynak'] == 'https://pypi.org/'
    assert katalog['pypi_durumu']['dogrulama_zamani'].endswith('Z')
    assert 'PyPI depo geneli' in katalog['pypi_durumu']['not']
    assert isinstance(katalog['olusturma_zamani'], str)
    assert cpython_tarayici.katalog_dogrula(katalog) == []

    tekrar = cpython_tarayici.katalog_uret(kok, mevcut=katalog)
    assert tekrar == katalog
    assert tekrar['olusturma_zamani'] == katalog['olusturma_zamani']
    assert tekrar['pypi_durumu']['dogrulama_zamani'] == (
        katalog['pypi_durumu']['dogrulama_zamani']
    )


def test_sentetik_katalog_dogrula_bozuk_ornekler(tmp_path, monkeypatch):
    _iki_suruma_ayarla(monkeypatch)
    kok = _sentetik_kok(tmp_path)
    monkeypatch.setattr(
        cpython_tarayici, 'pypi_sayilari_getir',
        lambda *_a, **_k: {'projeler': 1, 'release_kayitlari': 2,
                           'dosyalar': 3},
    )
    katalog = cpython_tarayici.katalog_uret(kok)
    assert cpython_tarayici.katalog_dogrula(katalog) == []
    assert cpython_tarayici.katalog_dogrula(None) == [
        'Katalog kökü JSON nesnesi değil.',
    ]
    assert cpython_tarayici.katalog_dogrula([]) == [
        'Katalog kökü JSON nesnesi değil.',
    ]

    def denetle(**degisiklikler):
        veri = dict(katalog)
        veri.update(degisiklikler)
        return cpython_tarayici.katalog_dogrula(veri)

    assert denetle(sema_surumu=2)
    assert denetle(surum_sirasi=['3.0'])
    assert denetle(olusturma_zamani='')
    assert denetle(olusturma_zamani=None)
    assert any('boş' in s for s in denetle(api={}))

    api = dict(katalog['api'])
    api['ast:node:Add'] = {'ilk': '3.0', 'son': '3.15',
                           'kaldirildi': False, 'maske': 0}
    assert any('maske geçersiz' in s for s in denetle(api=api))
    api = dict(katalog['api'])
    api['ast:node:Add'] = {'ilk': '3.0', 'son': '3.15',
                           'kaldirildi': False, 'maske': True}
    assert any('maske geçersiz' in s for s in denetle(api=api))
    api = dict(katalog['api'])
    api['ast:node:Add'] = {'ilk': '3.1', 'son': '3.15',
                           'kaldirildi': False, 'maske': 3}
    assert any('ilk/son' in s for s in denetle(api=api))
    api = dict(katalog['api'])
    api['ast:node:Add'] = {'ilk': '3.0', 'son': '3.1',
                           'kaldirildi': True, 'maske': 3}
    assert any('kaldirildi' in s for s in denetle(api=api))
    api = dict(katalog['api'])
    api['bilinmeyen:kategori:x'] = {'ilk': '3.0', 'son': '3.1',
                                    'kaldirildi': False, 'maske': 1}
    assert any('Bilinmeyen kategori' in s for s in denetle(api=api))
    api = dict(katalog['api'])
    api['bozuk'] = 'nesne değil'
    assert denetle(api=api)

    kategoriler = dict(katalog['kategoriler'])
    kategoriler.pop('ast:node')
    assert any('Kategori eksik' in s for s in denetle(kategoriler=kategoriler))
    kategoriler = dict(katalog['kategoriler'])
    kategoriler['ek:sekiz'] = {}
    assert any('12 kategori' in s for s in denetle(kategoriler=kategoriler))
    kategoriler = dict(katalog['kategoriler'])
    ozet = dict(kategoriler['module:function'])
    ozet['3.0'] = 999
    kategoriler['module:function'] = ozet
    assert any('3.0' in s for s in denetle(kategoriler=kategoriler))
    kategoriler = dict(katalog['kategoriler'])
    ozet = dict(kategoriler['module:function'])
    ozet['benzersiz_tarihsel'] = 999
    kategoriler['module:function'] = ozet
    assert denetle(kategoriler=kategoriler)
    kategoriler = dict(katalog['kategoriler'])
    ozet = dict(kategoriler['module:function'])
    ozet['kaldirilan'] = 999
    kategoriler['module:function'] = ozet
    assert denetle(kategoriler=kategoriler)
    assert denetle(kategoriler=[])

    toplam = dict(katalog['hesaplanan_toplamlar'])
    toplam['benzersiz_api_tarihsel_birlesim'] = 1
    assert denetle(hesaplanan_toplamlar=toplam)
    toplam = dict(katalog['hesaplanan_toplamlar'])
    toplam['bu_aralikta_hala_mevcut'] = 1
    assert denetle(hesaplanan_toplamlar=toplam)
    toplam = dict(katalog['hesaplanan_toplamlar'])
    toplam['bu_aralikta_kaldirilmis'] = 1
    assert denetle(hesaplanan_toplamlar=toplam)
    toplam = dict(katalog['hesaplanan_toplamlar'])
    toplam['kategori_bazinda'] = {}
    assert denetle(hesaplanan_toplamlar=toplam)
    toplam = dict(katalog['hesaplanan_toplamlar'])
    toplam['yontem_notu'] = ' '
    assert denetle(hesaplanan_toplamlar=toplam)
    assert denetle(hesaplanan_toplamlar=[])

    assert denetle(kaldirilanlar=[])
    yeni = dict(katalog['yeni_eklenenler_surume_gore'])
    yeni.pop('3.1')
    assert denetle(yeni_eklenenler_surume_gore=yeni)
    yeni = dict(katalog['yeni_eklenenler_surume_gore'])
    yeni['3.1'] = []
    assert denetle(yeni_eklenenler_surume_gore=yeni)
    assert denetle(yeni_eklenenler_surume_gore=[])

    kaynaklar = list(katalog['kaynaklar'])
    kaynaklar[0] = dict(kaynaklar[0])
    kaynaklar[0]['sha256'] = 'kisa'
    assert denetle(kaynaklar=kaynaklar)
    kaynaklar = list(katalog['kaynaklar'])
    kaynaklar[0] = dict(kaynaklar[0])
    kaynaklar[0]['url'] = 'http://guvensiz'
    assert denetle(kaynaklar=kaynaklar)
    kaynaklar = list(katalog['kaynaklar'])
    kaynaklar[0] = dict(kaynaklar[0])
    kaynaklar[0]['boyut'] = 0
    assert denetle(kaynaklar=kaynaklar)
    kaynaklar = list(katalog['kaynaklar'])
    kaynaklar[0] = 'nesne değil'
    assert denetle(kaynaklar=kaynaklar)
    kaynaklar = list(katalog['kaynaklar'])
    kaynaklar.pop()
    assert denetle(kaynaklar=kaynaklar)
    assert denetle(kaynaklar=[])

    assert denetle(yontem={})
    yontem = dict(katalog['yontem'])
    yontem['surumler'] = []
    assert denetle(yontem=yontem)
    yontem = dict(katalog['yontem'])
    yontem['bilinen_sinirlar'] = []
    assert denetle(yontem=yontem)

    assert denetle(pypi_durumu=None)
    pypi = dict(katalog['pypi_durumu'])
    pypi['projeler'] = 0
    assert denetle(pypi_durumu=pypi)
    pypi = dict(katalog['pypi_durumu'])
    pypi['kaynak'] = 'https://ornek.invalid/'
    assert denetle(pypi_durumu=pypi)
    pypi = dict(katalog['pypi_durumu'])
    pypi['dogrulama_zamani'] = ''
    assert denetle(pypi_durumu=pypi)
    pypi = dict(katalog['pypi_durumu'])
    pypi['not'] = ''
    assert denetle(pypi_durumu=pypi)

    assert denetle(taranamayan_kaynaklar=None)
    assert denetle(haric_tutulan_moduller=None)
    assert denetle(ayraclar=[])


def test_katalog_yaz_oku_ozet_ve_idempotent(tmp_path, monkeypatch):
    _iki_suruma_ayarla(monkeypatch)
    kok = _sentetik_kok(tmp_path / 'kaynak')
    durum = tmp_path / 'durum'
    monkeypatch.setattr(
        cpython_tarayici, 'pypi_sayilari_getir',
        lambda *_a, **_k: {'projeler': 11, 'release_kayitlari': 22,
                           'dosyalar': 33},
    )
    veri, degisti, yol = cpython_tarayici.katalog_uret_ve_yaz(
        kaynak_kok=kok, dizin=durum
    )
    assert degisti is True
    assert yol == durum / 'PYTHON_KATALOGU.json'
    assert cpython_tarayici.katalog_dogrula(veri) == []
    okunan = cpython_tarayici.katalog_oku(durum)
    assert okunan == veri
    assert okunan['pypi_durumu']['projeler'] == 11
    mtime = yol.stat().st_mtime_ns

    veri2, degisti2, yol2 = cpython_tarayici.katalog_uret_ve_yaz(
        kaynak_kok=kok, dizin=durum
    )
    assert degisti2 is False
    assert yol2 == yol
    assert veri2 == veri
    assert yol.stat().st_mtime_ns == mtime
    assert cpython_tarayici.katalog_oku(durum)['olusturma_zamani'] == (
        veri['olusturma_zamani']
    )

    metin = cpython_tarayici.katalog_ozet_metni(veri)
    assert 'Python 3.0–3.15 kaynak tabanlı API kataloğu' in metin
    assert 'Şema sürümü      : 1' in metin
    assert 'Oluşturma zamanı :' in metin
    assert 'Kaynak arşivleri : 2 CPython .tgz' in metin
    assert 'Toplam API       : ' in metin
    assert 'benzersiz' in metin
    assert 'PyPI canlı deposu (uyumluluk değil): 11 proje' in metin
    for kategori in cpython_tarayici.KATEGORILER:
        assert kategori in metin
    assert cpython_tarayici.katalog_ozet_metni({}) == (
        'Python 3.0–3.15 kaynak tabanlı API kataloğu\n'
        '  Şema sürümü      : -\n'
        '  Kaynak arşivleri : 0 CPython .tgz\n'
        '  Toplam API       : 0 benzersiz '
        '(3.15’te mevcut: 0, kaldırılmış: 0)\n'
        '  Kategori bazında (benzersiz / 3.15 mevcut / kaldırılan):'
    )

    yalniz = tmp_path / 'yalniz'
    assert cpython_tarayici.katalog_yaz({'a': 1}, yalniz) == (
        True, yalniz / 'PYTHON_KATALOGU.json',
    )
    assert cpython_tarayici.katalog_oku(yalniz) == {'a': 1}
    mtime_yalniz = (yalniz / 'PYTHON_KATALOGU.json').stat().st_mtime_ns
    assert cpython_tarayici.katalog_yaz({'a': 1}, yalniz) == (
        False, yalniz / 'PYTHON_KATALOGU.json',
    )
    assert (yalniz / 'PYTHON_KATALOGU.json').stat().st_mtime_ns == (
        mtime_yalniz
    )

    with pytest.raises(cpython_tarayici.KatalogHatasi):
        cpython_tarayici.katalog_oku(tmp_path / 'bos_dizin')
    _yaz(yalniz / 'PYTHON_KATALOGU.json', '{bozuk')
    with pytest.raises(cpython_tarayici.KatalogHatasi):
        cpython_tarayici.katalog_oku(yalniz)
    _yaz(yalniz / 'PYTHON_KATALOGU.json', '[]')
    with pytest.raises(cpython_tarayici.KatalogHatasi):
        cpython_tarayici.katalog_oku(yalniz)


def test_katalog_uret_mevcut_zaman_damgasini_korur(tmp_path, monkeypatch):
    _iki_suruma_ayarla(monkeypatch)
    kok = _sentetik_kok(tmp_path)
    pypi = {'projeler': 5, 'release_kayitlari': 6, 'dosyalar': 7}
    monkeypatch.setattr(
        cpython_tarayici, 'pypi_sayilari_getir',
        lambda *_a, **_k: dict(pypi),
    )
    zamanlar = iter(['T-ILK', 'T-AYNI', 'T-AYNI2', 'T-YENI'])
    monkeypatch.setattr(
        cpython_tarayici, '_simdi_iso', lambda: next(zamanlar)
    )
    ilk = cpython_tarayici.katalog_uret(kok)
    assert ilk['olusturma_zamani'] == 'T-ILK'
    assert ilk['pypi_durumu']['dogrulama_zamani'] == 'T-ILK'
    # Aynı içerik mevcut zaman damgasını korur.
    assert cpython_tarayici.katalog_uret(kok, mevcut=ilk) == ilk
    # pypi_yenile=True aynı canlı sayılarda doğrulama zamanını korur.
    ayni = cpython_tarayici.katalog_uret(kok, mevcut=ilk, pypi_yenile=True)
    assert ayni == ilk
    # Farklı canlı sayılar yeni zaman damgası üretir.
    monkeypatch.setattr(
        cpython_tarayici, 'pypi_sayilari_getir',
        lambda *_a, **_k: {'projeler': 50, 'release_kayitlari': 60,
                           'dosyalar': 70},
    )
    farkli = cpython_tarayici.katalog_uret(
        kok, mevcut=ilk, pypi_yenile=True
    )
    assert farkli['pypi_durumu']['projeler'] == 50
    assert farkli['pypi_durumu']['dogrulama_zamani'] == 'T-YENI'
    assert farkli['olusturma_zamani'] == 'T-YENI'


# ── PyPI anlık görüntüsü (ağsız sahte yanıtlar) ──────────────────────────

class _SahteYanit:
    def __init__(self, icerik):
        self._icerik = icerik

    def read(self, _boyut=-1):
        return self._icerik

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


def test_pypi_sayilari_getir_cevrimdisi(monkeypatch):
    icerik = b'1,234 projects 5,678 releases 9,012 files'
    monkeypatch.setattr(
        cpython_tarayici.urllib.request, 'urlopen',
        lambda *_a, **_k: _SahteYanit(icerik),
    )
    assert cpython_tarayici.pypi_sayilari_getir() == {
        'projeler': 1234,
        'release_kayitlari': 5678,
        'dosyalar': 9012,
    }
    monkeypatch.setattr(
        cpython_tarayici.urllib.request, 'urlopen',
        lambda *_a, **_k: _SahteYanit(b'1,234 projects 5,678 releases'),
    )
    assert cpython_tarayici.pypi_sayilari_getir() is None
    monkeypatch.setattr(
        cpython_tarayici.urllib.request, 'urlopen',
        lambda *_a, **_k: _SahteYanit(b'0 projects 5 releases 6 files'),
    )
    assert cpython_tarayici.pypi_sayilari_getir() is None

    def ag_hatasi(*_args, **_kwargs):
        raise urllib.error.URLError('ağ yok')

    monkeypatch.setattr(
        cpython_tarayici.urllib.request, 'urlopen', ag_hatasi
    )
    assert cpython_tarayici.pypi_sayilari_getir() is None


def test_pypi_durumu_uret_dallari(monkeypatch):
    cagri = {'sayi': 0, 'deger': None}

    def sahte():
        cagri['sayi'] += 1
        return cagri['deger']

    monkeypatch.setattr(cpython_tarayici, 'pypi_sayilari_getir', sahte)
    cagri['deger'] = {'projeler': 1, 'release_kayitlari': 2, 'dosyalar': 3}
    sonuc = cpython_tarayici._pypi_durumu_uret(None, False, 'T1')
    assert sonuc['dogrulama_zamani'] == 'T1'
    assert sonuc['projeler'] == 1
    assert sonuc['kaynak'] == 'https://pypi.org/'
    assert 'PyPI depo geneli' in sonuc['not']
    assert 'DEĞİLDİR' in sonuc['not']
    assert cagri['sayi'] == 1

    cagri['deger'] = None
    bos = cpython_tarayici._pypi_durumu_uret(None, False, 'T2')
    assert bos['projeler'] is None
    assert bos['dogrulama_zamani'] is None
    assert 'okunamadı' in bos['not']

    onceki = {
        'projeler': 1, 'release_kayitlari': 2, 'dosyalar': 3,
        'dogrulama_zamani': 'T0',
    }
    mevcut = {'pypi_durumu': dict(onceki)}
    cagri['sayi'] = 0
    korunan = cpython_tarayici._pypi_durumu_uret(mevcut, False, 'T3')
    assert cagri['sayi'] == 0
    assert korunan['dogrulama_zamani'] == 'T0'
    assert korunan['kaynak'] == 'https://pypi.org/'
    assert 'kaynak' not in mevcut['pypi_durumu']

    cagri['deger'] = {'projeler': 1, 'release_kayitlari': 2, 'dosyalar': 3}
    ayni = cpython_tarayici._pypi_durumu_uret(mevcut, True, 'T4')
    assert ayni['dogrulama_zamani'] == 'T0'
    cagri['deger'] = {'projeler': 9, 'release_kayitlari': 8, 'dosyalar': 7}
    yeni = cpython_tarayici._pypi_durumu_uret(mevcut, True, 'T5')
    assert yeni['dogrulama_zamani'] == 'T5'
    assert yeni['projeler'] == 9
    cagri['deger'] = None
    cekilen = cpython_tarayici._pypi_durumu_uret(mevcut, True, 'T6')
    assert cekilen['dogrulama_zamani'] == 'T0'

    gecersiz_mevcut = {
        'pypi_durumu': {
            'projeler': 0, 'release_kayitlari': 2, 'dosyalar': 3,
            'dogrulama_zamani': 'T0',
        },
    }
    cagri['deger'] = {'projeler': 4, 'release_kayitlari': 5, 'dosyalar': 6}
    tazel = cpython_tarayici._pypi_durumu_uret(gecersiz_mevcut, False, 'T7')
    assert tazel['dogrulama_zamani'] == 'T7'
    assert tazel['projeler'] == 4
