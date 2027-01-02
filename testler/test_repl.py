"""
REPL testleri
"""

from pars import __version__
from pars.cekirdek.repl import PARS_SURUM, BANNER, YARDIM, repl_baslat


class TestREPL:

    def test_surum(self):
        assert PARS_SURUM == __version__

    def test_banner(self):
        assert "PARS" in BANNER
        assert __version__ in BANNER
        assert "Pars gibi" in BANNER

    def test_yardim(self):
        assert "PARS" in YARDIM
        assert "fonksiyon" in YARDIM
        assert "yaz" in YARDIM
        assert ".yardim" in YARDIM or ".yardım" in YARDIM

    def test_turkce_metot_cagrilari(self, monkeypatch, capsys):
        girisler = iter([
            'metin = "ön-metin-son".ön_eki_kaldır("ön-")',
            'metin.son_eki_kaldır("-son")',
            '.çıkış',
        ])
        monkeypatch.setattr("builtins.input", lambda _: next(girisler))
        repl_baslat()
        assert "'metin'" in capsys.readouterr().out.splitlines()
