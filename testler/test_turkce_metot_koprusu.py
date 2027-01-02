"""Türkçe metot köprüsü testleri."""

import pytest

from pars.cekirdek.ceviri import cevir

METOTLAR = [
    ("l.ekle(1)", "l.ekle(1)"),
    ("l.uzat([2])", "l.extend([2])"),
    ("l.araya_ekle(0, 0)", "l.insert(0, 0)"),
    ("l.çıkar()", "l.pop()"),
    ("l.temizle()", "l.clear()"),
    ("l.sırala()", "l.sort()"),
    ("l.ters_çevir()", "l.reverse()"),
    ('m.böl(",")', 'm.split(",")'),
    ('"-".birleştir(x)', '"-".join(x)'),
    ("m.kırp()", "m.strip()"),
    ('m.değiştir("a", "b")', 'm.replace("a", "b")'),
    ("m.büyüt()", "m.upper()"),
    ("m.küçült()", "m.lower()"),
    ('m.başlıyor_mu("a")', 'm.startswith("a")'),
    ('m.bitiyor_mu("a")', 'm.endswith("a")'),
    ('m.ön_eki_kaldır("ön")', 'm.ön_eki_kaldır("ön")'),
    ('m.son_eki_kaldır("son")', 'm.son_eki_kaldır("son")'),
    ("d.anahtarlar()", "d.keys()"),
    ("d.değerler()", "d.values()"),
    ("d.öğeler()", "d.items()"),
    ('d.al("x")', 'd.get("x")'),
    ("f.satır_oku()", "f.readline()"),
    ("f.satırları_oku()", "f.readlines()"),
]


@pytest.mark.parametrize("pars_kodu,python_kodu", METOTLAR)
def test_metot_cevirisi(pars_kodu, python_kodu):
    assert cevir(pars_kodu) == python_kodu


def test_string_literal_korunur():
    assert cevir('x = "l.ekle(2)"') == 'x = "l.ekle(2)"'


def test_yorum_korunur():
    assert cevir("# l.ekle(2)") == "# l.ekle(2)"


def test_bilinmeyen_nitelik_korunur():
    assert cevir("nesne.özel(1)") == "nesne.özel(1)"


def test_noktasiz_ad_degismez():
    assert cevir("ekle(1)") == "ekle(1)"


def test_calisma_zamani():
    from pars.cekirdek.yurutucu import calistir
    assert calistir('l = [2, 1]\nl.sırala()\nyaz(l)') is True


def test_ek_kaldirma_metin_bayt_ve_ozel_sinif():
    from pars.cekirdek.yurutucu import calistir
    assert calistir(
        'iddia "ön-ön-metin".ön_eki_kaldır("ön-") == "ön-metin"\n'
        'iddia "metin-son-son".son_eki_kaldır("-son") == "metin-son"\n'
        'iddia "metin".son_eki_kaldır("") == "metin"\n'
        'iddia b"metin".ön_eki_kaldır(b"yok") == b"metin"\n'
        'sınıf Metin:\n'
        '    fonksiyon ön_eki_kaldır(öz, ek):\n'
        '        döndür ek\n'
        'iddia Metin().ön_eki_kaldır("özel") == "özel"\n'
    )


def test_bolum_kalan():
    from pars.cekirdek.yurutucu import calistir
    assert calistir(
        'iddia bölüm_kalan(17, 5) == (3, 2)\n'
        'iddia bölüm_kalan(-17, 5) == (-4, 3)\n'
    )


def test_matematik_asal():
    from pars.standart import matematik
    assert matematik.asal_mi(97) is True
    assert matematik.asal_mi(8) is False


def test_rastgele_metin():
    from pars.standart import rastgele
    assert len(rastgele.rastgele_metin(8)) == 8


def test_liste_modulu():
    from pars.standart import liste
    assert liste is not None


def test_ekle_liste_ve_ozel_sinif():
    from pars.cekirdek.yurutucu import calistir
    assert calistir('l = [1, 2]\nl.ekle(3)\niddia l == [1, 2, 3]')
    assert calistir(
        'sınıf Kutu:\n'
        '    fonksiyon ekle(öz, x):\n'
        '        öz.x = x\n'
        '        döndür öz.x\n'
        'k = Kutu()\n'
        'iddia k.ekle(5) == 5\n'
        'kutu = Kutu()\n'
        'kutu.ekle(7)\n'
        'iddia kutu.x == 7\n'
    )
