"""PARS'ın kendisini güncelleme sistemi testleri (pars/cli/guncelleme.py).

Ağ ASLA kullanılmaz: PyPI çağrıları ve pip çalıştırması taklit edilir.
"""

from __future__ import annotations

import json
import sys

import pytest

import pars
from pars.cli import guncelleme, komutlar


class SahteYanit:
    """urlopen bağlam yöneticisi taklidi."""

    def __init__(self, veri: bytes) -> None:
        self.veri = veri

    def __enter__(self) -> "SahteYanit":
        return self

    def __exit__(self, *args: object) -> bool:
        return False

    def read(self, *args: object) -> bytes:
        return self.veri


class SahteDagitim:
    """importlib.metadata.Distribution taklidi."""

    def __init__(self, direct_url: str | None) -> None:
        self.direct_url = direct_url

    def read_text(self, dosya: str) -> str | None:
        assert dosya == "direct_url.json"
        return self.direct_url


GUNCEL_SURUM = pars.__version__
# Mevcut sürümden her zaman büyük, 9-devri kuralına uygun bir sonraki major.
YENI_SURUM = f"{int(GUNCEL_SURUM.split('.')[0]) + 1}.0.0"


def _durum(mevcut: str = GUNCEL_SURUM,
           son: str | None = YENI_SURUM) -> guncelleme.GuncellemeDurumu:
    return guncelleme.GuncellemeDurumu(
        mevcut=mevcut,
        son=son,
        kontrol_edildi=son is not None,
        yeni_var_mi=guncelleme.yeni_surum_var_mi(mevcut, son),
    )


class TestSurumCozumleme:
    @pytest.mark.parametrize(
        ("metin", "beklenen"),
        [
            ("1.0.5", (1, 0, 5)),
            ("2", (2,)),
            (" 1.2.3 ", (1, 2, 3)),
            ("0.0.0", (0, 0, 0)),
            ("1.9.9", (1, 9, 9)),
        ],
    )
    def test_gecerli(self, metin: str, beklenen: tuple[int, ...]) -> None:
        assert guncelleme.surum_cozumle(metin) == beklenen

    @pytest.mark.parametrize("metin", ["", "1..2", "1.a", "1.-1", "v1.0.0", "1.0.5-beta", "."])
    def test_gecersiz_turkce_mesaj(self, metin: str) -> None:
        with pytest.raises(ValueError) as bilgi:
            guncelleme.surum_cozumle(metin)
        assert "Geçersiz sürüm biçimi" in str(bilgi.value)

    @pytest.mark.parametrize(
        ("a", "b", "beklenen"),
        [
            ("1.0.5", "1.0.6", -1),
            ("1.0.6", "1.0.5", 1),
            ("1.0.5", "1.0.5", 0),
            ("1.0", "1.0.0", 0),
            ("1.0.9", "1.1.0", -1),
            ("1.9.9", "2.0.0", -1),
        ],
    )
    def test_karsilastir(self, a: str, b: str, beklenen: int) -> None:
        assert guncelleme.surum_karsilastir(a, b) == beklenen

    @pytest.mark.parametrize(
        ("mevcut", "son", "beklenen"),
        [
            ("1.0.5", "1.0.6", True),
            ("1.0.9", "1.1.0", True),
            ("1.0.9", "1.0.5", False),
            ("1.9.9", "2.0.0", True),
            ("1.0.5", "1.0.5", False),
            ("1.0.5", None, False),
        ],
    )
    def test_yeni_surum_var_mi(self, mevcut: str, son: str | None,
                               beklenen: bool) -> None:
        assert guncelleme.yeni_surum_var_mi(mevcut, son) is beklenen


class TestSonSurum:
    def test_https_ve_json(self, monkeypatch: pytest.MonkeyPatch) -> None:
        cagrilar: list[tuple[str, float | None]] = []

        def sahte_urlopen(adres: str, timeout: float | None = None) -> SahteYanit:
            cagrilar.append((adres, timeout))
            return SahteYanit(json.dumps({"info": {"version": "9.9.9"}}).encode("utf-8"))

        monkeypatch.setattr(guncelleme, "urlopen", sahte_urlopen)
        assert guncelleme.son_surumu_al("ornek-paket", zaman_asimi=3) == "9.9.9"
        assert cagrilar == [("https://pypi.org/pypi/ornek-paket/json", 3)]

    def test_ag_hatasinda_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        def patlayan(*args: object, **kwargs: object) -> SahteYanit:
            raise OSError("ağ yok")

        monkeypatch.setattr(guncelleme, "urlopen", patlayan)
        assert guncelleme.son_surumu_al("ornek-paket") is None

    def test_bozuk_jsonda_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(guncelleme, "urlopen", lambda *a, **k: SahteYanit(b"gecersiz"))
        assert guncelleme.son_surumu_al("ornek-paket") is None

    def test_beklenmeyen_json_yapisinda_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            guncelleme, "urlopen",
            lambda *a, **k: SahteYanit(json.dumps({"info": {"version": 3}}).encode("utf-8")),
        )
        assert guncelleme.son_surumu_al("ornek-paket") is None


class TestPaketAdi:
    def test_pyprojectten_okunur(self) -> None:
        # Depoda pyproject.toml [project] name = "pars-turkce-dil"
        assert guncelleme.varsayilan_paket_adi() == "pars-turkce-dil"

    def test_pyproject_yoksa_metadataya_duser(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: object
    ) -> None:
        monkeypatch.setattr(guncelleme, "PROJE_KOKU", tmp_path)
        monkeypatch.setattr(
            guncelleme.importlib.metadata, "packages_distributions",
            lambda: {"pars": ["ornek-dagitim"]},
        )
        assert guncelleme.varsayilan_paket_adi() == "ornek-dagitim"

    def test_hicbir_kaynak_yoksa_runtime_error(self, monkeypatch: pytest.MonkeyPatch,
                                               tmp_path: object) -> None:
        monkeypatch.setattr(guncelleme, "PROJE_KOKU", tmp_path)
        monkeypatch.setattr(
            guncelleme.importlib.metadata, "packages_distributions", lambda: {}
        )
        with pytest.raises(RuntimeError):
            guncelleme.varsayilan_paket_adi()


class TestGuncellemeDurumu:
    def test_yeni_surum(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(guncelleme, "varsayilan_paket_adi", lambda: "ornek")
        monkeypatch.setattr(
            guncelleme, "son_surumu_al", lambda ad, zaman_asimi=5: "99.0.0"
        )
        durum = guncelleme.guncelleme_durumu()
        assert durum.mevcut == pars.__version__
        assert durum.son == "99.0.0"
        assert durum.kontrol_edildi is True
        assert durum.yeni_var_mi is True

    def test_cozumlenemeyen_on_surum_guvenli(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(guncelleme, "varsayilan_paket_adi", lambda: "ornek")
        monkeypatch.setattr(
            guncelleme, "son_surumu_al", lambda ad, zaman_asimi=5: "1.1.0rc1"
        )
        durum = guncelleme.guncelleme_durumu()
        assert durum.son == "1.1.0rc1"
        assert durum.kontrol_edildi is False
        assert durum.yeni_var_mi is False

    def test_cevrimdisi(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(guncelleme, "varsayilan_paket_adi", lambda: "ornek")
        monkeypatch.setattr(guncelleme, "son_surumu_al", lambda ad, zaman_asimi=5: None)
        durum = guncelleme.guncelleme_durumu()
        assert durum.kontrol_edildi is False
        assert durum.yeni_var_mi is False


class TestEditableKurulum:
    def test_direct_url_editable(self, monkeypatch: pytest.MonkeyPatch) -> None:
        veri = [SahteDagitim('{"dir_info": {"editable": true}, "url": "file:///D:/Pars"}')]
        monkeypatch.setattr(
            guncelleme.importlib.metadata, "distributions", lambda **k: iter(veri)
        )
        assert guncelleme._duzenlenebilir_kurulum_mu("ornek") is True

    def test_editable_olmayan_ve_bozuk_kayitlar(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        veri = [
            SahteDagitim(None),
            SahteDagitim("{bozuk"),
            SahteDagitim('{"url": "https://pypi.org/x.whl"}'),
        ]
        monkeypatch.setattr(
            guncelleme.importlib.metadata, "distributions", lambda **k: iter(veri)
        )
        assert guncelleme._duzenlenebilir_kurulum_mu("ornek") is False


class TestGuncelle:
    def test_kontrol_modu_yalnizca_bildirir(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        cagrilar: list[list[str]] = []
        monkeypatch.setattr(guncelleme, "guncelleme_durumu", lambda: _durum())
        kod = guncelleme.guncelle(
            kontrol_et=True, calistirici=lambda k: cagrilar.append(k) or 0
        )
        assert kod == 0
        assert cagrilar == []
        assert f"Yeni sürüm mevcut: {YENI_SURUM}" in capsys.readouterr().out

    def test_uygulama_modu_pip_cagrisi(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        cagrilar: list[list[str]] = []
        monkeypatch.setattr(guncelleme, "guncelleme_durumu", lambda: _durum())
        monkeypatch.setattr(guncelleme, "varsayilan_paket_adi", lambda: "ornek-paket")
        monkeypatch.setattr(guncelleme, "_duzenlenebilir_kurulum_mu", lambda ad: False)
        assert guncelleme.guncelle(calistirici=lambda k: cagrilar.append(k) or 0) == 0
        assert cagrilar == [
            [sys.executable, "-m", "pip", "install", "--upgrade", "ornek-paket"]
        ]
        assert "pip install --upgrade ornek-paket" in capsys.readouterr().out

    def test_pip_cikis_kodu_aynen_doner(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(guncelleme, "guncelleme_durumu", lambda: _durum())
        monkeypatch.setattr(guncelleme, "varsayilan_paket_adi", lambda: "ornek")
        monkeypatch.setattr(guncelleme, "_duzenlenebilir_kurulum_mu", lambda ad: False)
        assert guncelleme.guncelle(calistirici=lambda k: 3) == 3

        class Sonuc:
            returncode = 7

        assert guncelleme.guncelle(calistirici=lambda k: Sonuc()) == 7

    def test_cevrimdisi_mesaj_ve_kod(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        monkeypatch.setattr(
            guncelleme, "guncelleme_durumu", lambda: _durum(son=None)
        )
        assert guncelleme.guncelle(kontrol_et=True) == 0
        assert "denetimi yapılamadı" in capsys.readouterr().err.lower()
        assert guncelleme.guncelle() == 1
        assert "denetimi yapılamadı" in capsys.readouterr().err.lower()

    def test_en_guncel_surum(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        monkeypatch.setattr(
            guncelleme, "guncelleme_durumu", lambda: _durum(son=pars.__version__)
        )
        assert guncelleme.guncelle() == 0
        cikti = capsys.readouterr().out
        assert "En güncel sürümdesiniz" in cikti
        assert pars.__version__ in cikti

    def test_editable_kurulumda_yukseltme_yok(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        cagrilar: list[list[str]] = []
        monkeypatch.setattr(guncelleme, "guncelleme_durumu", lambda: _durum())
        monkeypatch.setattr(guncelleme, "varsayilan_paket_adi", lambda: "ornek")
        monkeypatch.setattr(guncelleme, "_duzenlenebilir_kurulum_mu", lambda ad: True)
        kod = guncelleme.guncelle(calistirici=lambda k: cagrilar.append(k) or 0)
        assert kod == 1
        assert cagrilar == []
        hata = capsys.readouterr().err
        assert "editable" in hata
        assert "git pull" in hata and "pip install -e ." in hata


class TestSurumBildirimi:
    def test_env_kapaliyken_ag_cagrisi_yok(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        monkeypatch.delenv(guncelleme.BILDIRIM_ORTAM_DEGISKENI, raising=False)

        def patla(*args: object, **kwargs: object) -> guncelleme.GuncellemeDurumu:
            raise AssertionError("ağ çağrısı yapılmamalı")

        monkeypatch.setattr(guncelleme, "guncelleme_durumu", patla)
        assert komutlar.main(["--sürüm"]) is None
        assert capsys.readouterr().out == f"PARS v{pars.__version__}\n"

    def test_env_acik_yeni_surum_bildirir(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        monkeypatch.setenv(guncelleme.BILDIRIM_ORTAM_DEGISKENI, "1")
        monkeypatch.setattr(guncelleme, "guncelleme_durumu", lambda **k: _durum())
        assert komutlar.main(["--sürüm"]) is None
        cikti = capsys.readouterr().out
        assert f"PARS v{pars.__version__}" in cikti
        assert f"Yeni sürüm mevcut: {YENI_SURUM} (güncellemek için: pars güncelle)" in cikti

    def test_env_acik_cevrimdisi_sessiz(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        monkeypatch.setenv(guncelleme.BILDIRIM_ORTAM_DEGISKENI, "1")
        monkeypatch.setattr(guncelleme, "guncelleme_durumu", lambda **k: _durum(son=None))
        assert komutlar.main(["--sürüm"]) is None
        assert capsys.readouterr().out == f"PARS v{pars.__version__}\n"

    def test_env_acik_guncel_surum_sessiz(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        monkeypatch.setenv(guncelleme.BILDIRIM_ORTAM_DEGISKENI, "1")
        monkeypatch.setattr(
            guncelleme, "guncelleme_durumu", lambda **k: _durum(son=pars.__version__)
        )
        assert komutlar.main(["--sürüm"]) is None
        assert capsys.readouterr().out == f"PARS v{pars.__version__}\n"


class TestCliDagitimi:
    def _hazirla(self, monkeypatch: pytest.MonkeyPatch) -> tuple[list[bool], list[int]]:
        cagrilar: list[bool] = []
        cikislar: list[int] = []
        monkeypatch.setattr(
            guncelleme, "guncelle",
            lambda kontrol_et=False: cagrilar.append(kontrol_et) or 0,
        )
        monkeypatch.setattr(komutlar.sys, "exit", lambda k=0: cikislar.append(k))
        return cagrilar, cikislar

    def test_pars_guncelle_kontrol_et(self, monkeypatch: pytest.MonkeyPatch) -> None:
        cagrilar, cikislar = self._hazirla(monkeypatch)
        assert komutlar.main(["güncelle", "--kontrol-et"]) is None
        assert cagrilar == [True]
        assert cikislar == [0]

    def test_ascii_takma_ad(self, monkeypatch: pytest.MonkeyPatch) -> None:
        cagrilar, cikislar = self._hazirla(monkeypatch)
        assert komutlar.main(["guncelle"]) is None
        assert cagrilar == [False]
        assert cikislar == [0]

    def test_cikis_kodu_aynen_aktarilir(self, monkeypatch: pytest.MonkeyPatch) -> None:
        cikislar: list[int] = []
        monkeypatch.setattr(guncelleme, "guncelle", lambda kontrol_et=False: 2)
        monkeypatch.setattr(komutlar.sys, "exit", lambda k=0: cikislar.append(k))
        komutlar.main(["güncelle"])
        assert cikislar == [2]

    def test_yardim_metni_ayrimi_belirtir(self) -> None:
        yardim = komutlar._yardim_metni()
        assert "pars güncelle" in yardim
        assert "PARS'ın kendisini güncelle" in yardim
        assert "parskur güncelle" in yardim
        assert "dilin kendisi: pars güncelle" in yardim
