"""Akış duyarlı tip daraltma testleri (Aşama 4.1)."""

from pars.cekirdek.tipler import tip_analiz_et


def _dar(kod, ad='dar'):
    sonuc = tip_analiz_et(kod)
    tur = next((t for isim, t in reversed(sonuc.cikarilan) if isim == ad), None)
    return tur, sonuc


def test_yok_daraltmasi():
    tur, sonuc = _dar(
        'değer: tam_sayı | metin | yok = 10\n'
        'eğer değer dır değil yok:\n'
        '    dar = değer\n')
    assert sonuc.basarili
    assert str(tur) == 'tam sayı | metin'


def test_esit_yok_daraltmasi():
    tur, _ = _dar('değer: tam_sayı | yok = 1\neğer değer != yok:\n    dar = değer\n')
    assert str(tur) == 'tam sayı'


def test_erken_donus_daraltmasi():
    tur, sonuc = _dar(
        'fonksiyon f(değer: tam_sayı | yok) -> tam_sayı:\n'
        '    eğer değer == yok:\n'
        '        döndür 0\n'
        '    dar = değer\n'
        '    döndür dar\n')
    assert sonuc.basarili
    assert str(tur) == 'tam sayı'


def test_erken_yukselt_daraltmasi():
    tur, sonuc = _dar(
        'fonksiyon f(değer: tam_sayı | yok) -> tam_sayı:\n'
        '    eğer değer == yok:\n'
        '        yükselt DeğerHatası("yok")\n'
        '    dar = değer\n'
        '    döndür dar\n')
    assert sonuc.basarili
    assert str(tur) == 'tam sayı'


def test_turunden_mi_daraltmasi():
    tur, _ = _dar(
        'değer: tam_sayı | metin = 1\n'
        'eğer türünden_mi(değer, metin):\n'
        '    dar = değer\n')
    assert str(tur) == 'metin'


def test_degil_turunden_mi():
    tur, _ = _dar(
        'değer: tam_sayı | metin = 1\n'
        'eğer değil türünden_mi(değer, metin):\n'
        '    dar = değer\n')
    assert str(tur) == 'tam sayı'


def test_ve_daraltmasi():
    tur, _ = _dar(
        'değer: tam_sayı | metin | yok = 1\n'
        'eğer değer dır değil yok ve türünden_mi(değer, metin):\n'
        '    dar = değer\n')
    assert str(tur) == 'metin'


def test_veya_yanlis_daraltmasi():
    tur, _ = _dar(
        'değer: tam_sayı | yok = 1\n'
        'eğer değer dır yok veya değer == yok:\n'
        '    geç\n'
        'değilse:\n'
        '    dar = değer\n')
    assert str(tur) == 'tam sayı'


def test_daraltma_dal_disina_sizmaz():
    sonuc = tip_analiz_et(
        'değer: tam_sayı | yok = 1\n'
        'eğer değer dır değil yok:\n'
        '    iç = değer\n'
        'dış = değer\n')
    iç = next(t for a, t in sonuc.cikarilan if a == 'iç')
    dış = next(t for a, t in sonuc.cikarilan if a == 'dış')
    assert str(iç) == 'tam sayı'
    assert str(dış) == 'tam sayı | yok'


def test_dallar_yeniden_birlestirilir():
    sonuc = tip_analiz_et(
        'değer: tam_sayı | yok = 1\n'
        'eğer değer dır yok:\n'
        '    x = değer\n'
        'değilse:\n'
        '    x = değer\n')
    assert str(sonuc.son_tipler['değer']) == 'tam sayı | yok'


def test_iken_daraltmasi():
    tur, _ = _dar(
        'değer: tam_sayı | yok = 1\n'
        'iken değer dır değil yok:\n'
        '    dar = değer\n'
        '    değer = yok\n')
    assert str(tur) == 'tam sayı'


def test_esles_sinif_daraltmasi():
    tur, sonuc = _dar(
        'sınıf A:\n    geç\nsınıf B:\n    geç\n'
        'nesne: A | B = A()\n'
        'eşleş nesne:\n'
        '    kalıp A():\n'
        '        dar = nesne\n'
        '    kalıp _:\n'
        '        geç\n')
    assert sonuc.basarili
    assert str(tur) == 'A'
