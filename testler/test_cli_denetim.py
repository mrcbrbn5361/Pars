"""`pars --denetle` CLI denetim modu testleri."""

from pars.cli import komutlar


def _calistir(tmp_path, capsys, kod):
    dosya = tmp_path / 'denetim.pars'
    dosya.write_text(kod, encoding='utf-8')
    try:
        komutlar.main(['--denetle', str(dosya)])
        cikis_kodu = 0
    except SystemExit as cikis:
        cikis_kodu = cikis.code
    return cikis_kodu, capsys.readouterr()


def test_temiz_dosya(tmp_path, capsys):
    kod, cikti = _calistir(tmp_path, capsys, 'x = 1\nyaz(x)\n')
    assert kod == 0
    assert 'PARS Type Checker' in cikti.out
    assert '0 hata, 0 uyarı' in cikti.out


def test_tip_hatasi(tmp_path, capsys):
    kod, cikti = _calistir(tmp_path, capsys, 'x: tam_sayı = "a"\n')
    assert kod == 1
    assert '[HATA]' in cikti.out
    assert 'satır 1' in cikti.out
    assert '1 hata' in cikti.out


def test_anlambilim_hatasi(tmp_path, capsys):
    kod, cikti = _calistir(tmp_path, capsys, 'yaz(tanimlanmamis)\n')
    assert kod == 1
    assert 'tanımlanmamış' in cikti.out


def test_sozdizimi_hatasi(tmp_path, capsys):
    kod, cikti = _calistir(tmp_path, capsys, 'eğer x\n    yaz(1)\n')
    assert kod == 1
    assert '[HATA]' in cikti.out


def test_kod_calistirilmaz(tmp_path, capsys):
    kod, cikti = _calistir(tmp_path, capsys, 'yaz("CALISMAMALI")\n')
    assert kod == 0
    assert 'CALISMAMALI' not in cikti.out


def test_olmayan_dosya(tmp_path, capsys):
    try:
        komutlar.main(['--denetle', str(tmp_path / 'yok.pars')])
        kod = 0
    except SystemExit as cikis:
        kod = cikis.code
    assert kod == 1


def test_coklu_hata_toplanir(tmp_path, capsys):
    kod, cikti = _calistir(tmp_path, capsys, 'a: tam_sayı = "x"\nb: metin = 1\n')
    assert kod == 1
    assert cikti.out.count('[HATA]') == 2


def test_ornek_denetim_dosyalari(capsys):
    """CI kalite kapısının kullandığı örnek dosyalar beklendiği gibi davranır."""
    from pathlib import Path

    kok = Path(__file__).resolve().parent
    try:
        komutlar.main(['--denetle', str(kok / 'denetim_temiz.pars')])
        temiz_kod = 0
    except SystemExit as cikis:
        temiz_kod = cikis.code
    assert temiz_kod == 0
    capsys.readouterr()
    try:
        komutlar.main(['--denetle', str(kok / 'denetim_hatali.pars')])
        hatali_kod = 0
    except SystemExit as cikis:
        hatali_kod = cikis.code
    assert hatali_kod == 1
