"""Standart kütüphanedeki düşük kapsamlı modüller için ek davranış testleri.

metin, matematik, zaman, yol ve rastgele modüllerinin kamuya açık
fonksiyonları gerçek yürütmeyle sınanır.
"""

from __future__ import annotations

import math
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from pars.standart import matematik, metin, rastgele, yol, zaman


# ── metin ──────────────────────────────────────────────────────────────────

def test_metin_temel_donusumler() -> None:
    assert metin.buyuk_harf("pars") == "PARS"
    assert metin.kucuk_harf("PARS") == "pars"
    assert metin.her_bas_buyuk("pars dili") == "Pars Dili"
    assert metin.bosluk_temizle("  a  ") == "a"
    assert metin.bosluk_temizle("  a  ", "sol") == "a  "
    assert metin.bosluk_temizle("  a  ", "sag") == "  a"


def test_metin_bol_ve_birlestir() -> None:
    assert metin.bol("a,b,c", ",") == ["a", "b", "c"]
    assert metin.bol("a b c") == ["a", "b", "c"]
    assert metin.birlestir("-", [1, 2, 3]) == "1-2-3"
    assert metin.satirlara_bol("a\nb") == ["a", "b"]


def test_metin_arama_ve_degistirme() -> None:
    assert metin.degistir("a-a", "a", "b", 1) == "b-a"
    assert metin.iceriyor_mu("pars", "ar") is True
    assert metin.ile_basliyor_mu("pars", "pa") is True
    assert metin.ile_bitiyor_mu("pars", "rs") is True
    assert metin.bul("abcabc", "bc") == 1
    assert metin.bul("abcabc", "bc", 2) == 4
    assert metin.bul_sagdan("abcabc", "bc") == 4
    assert metin.say("aaa", "a") == 3
    assert metin.tekrarla("ab", 2) == "abab"
    assert metin.tersine_cevir("abc") == "cba"


def test_metin_doldurma_ve_siniflandirma() -> None:
    assert metin.doldur_sola("7", 3, "0") == "007"
    assert metin.doldur_saga("7", 3) == "7  "
    assert metin.ortala("x", 3) == " x "
    assert metin.sayi_mi("3.14") is True
    assert metin.sayi_mi("abc") is False
    assert metin.harf_mi("abc") is True
    assert metin.alfanumerik_mi("a1") is True
    assert metin.bos_mu("  ") is True
    assert metin.buyuk_harf_mi("AB") is True
    assert metin.kucuk_harf_mi("ab") is True


def test_metin_kodlama_ve_regex() -> None:
    veri = metin.sifrele("ç")
    assert veri == "ç".encode("utf-8")
    assert metin.coz(veri) == "ç"
    eslesme = metin.regex_bul("a1b2", r"\d")
    assert eslesme is not None and eslesme.group() == "1"
    assert metin.regex_bul("a1b2", r"\d", tumu=True) == ["1", "2"]
    assert metin.regex_degistir("a1b2", r"\d", "x") == "axbx"
    assert metin.regex_bol("a1b2", r"\d") == ["a", "b", ""]


def test_metin_genisletilmis_yardimcilar() -> None:
    assert metin.kelimeler("a b  c") == ["a", "b", "c"]
    assert metin.satir_sayisi("a\nb") == 2
    assert metin.satir_sayisi("") == 0
    assert metin.kisalt("kısa") == "kısa"
    assert metin.kisalt("x" * 10, 5) == "xx..."
    assert metin.sar("a b c", 1) == "a\nb\nc"
    assert metin.girintile("a\nb") == "    a\n    b"
    assert metin.girinti_kaldir("    a\n    b") == "a\nb"
    assert metin.slug("Türkçe Dil!") == "turkce-dil"
    assert metin.yilan_case("merhabaDünya") == "merhaba_dünya"
    assert metin.deve_case("merhaba dünya") == "merhabaDünya"
    assert metin.yuzde_kodla("a b") == "a%20b"
    assert metin.yuzde_coz("a%20b") == "a b"
    assert metin.html_kacis("<a&b>") == "&lt;a&amp;b&gt;"
    assert metin.html_coz("&lt;a&gt;") == "<a>"
    assert metin.benzerlik("abc", "abc") == 1.0
    assert metin.farklar("a", "b")[0].startswith("---")
    assert metin.bicim("{a}-{b}", a=1, b=2) == "1-2"
    assert metin.tersten("abc") == "cba"
    assert metin.sayi_metni(1234.5) == "1.234,50"
    assert metin.kirp("abcde", 2) == "ab"
    assert metin.son("abcde", 2) == "de"
    assert metin.son("abcde", 0) == ""


# ── matematik ─────────────────────────────────────────────────────────────

def test_matematik_trigonometri() -> None:
    assert matematik.sinus(0) == 0
    assert matematik.kosinus(0) == 1
    assert matematik.tanjant(0) == 0
    assert matematik.ark_sinus(1) == pytest.approx(math.pi / 2)
    assert matematik.ark_kosinus(1) == 0
    assert matematik.ark_tanjant(1) == pytest.approx(math.pi / 4)
    assert matematik.ark_tanjant2(1, 1) == pytest.approx(math.pi / 4)
    assert matematik.derece_radyan(180) == pytest.approx(math.pi)
    assert matematik.radyan_derece(math.pi) == pytest.approx(180)
    assert matematik.hipotenus(3, 4) == 5


def test_matematik_logaritma() -> None:
    assert matematik.logaritma(math.e) == pytest.approx(1)
    assert matematik.logaritma(8, 2) == pytest.approx(3)
    assert matematik.log10(100) == 2
    assert matematik.log2(8) == 3
    assert matematik.exp(0) == 1
    assert matematik.log1p(0) == 0
    assert matematik.expm1(0) == 0
    assert matematik.olcek_log(100) == pytest.approx(2)


def test_matematik_kombinatorik() -> None:
    assert matematik.faktoriyel(5) == 120
    assert matematik.kombinasyon(5, 2) == 10
    assert matematik.permutasyon(5, 2) == 20
    assert matematik.permutasyon(3) == 6
    assert matematik.obeb(12, 18) == 6
    assert matematik.okek(4, 6) == 12


def test_matematik_istatistik() -> None:
    veri = [1, 2, 3, 4]
    assert matematik.ortalama(veri) == 2.5
    assert matematik.medyan(veri) == 2.5
    assert matematik.mod_istatistik([1, 2, 2, 3]) == 2
    assert matematik.standart_sapma(veri) == pytest.approx(1.2909944, rel=1e-6)
    assert matematik.varyans(veri) == pytest.approx(5 / 3)
    assert matematik.kovaryans([1, 2, 3], [2, 4, 6]) == pytest.approx(2.0)


def test_matematik_temel_ve_gelismis() -> None:
    assert matematik.kare_kok(16) == 4
    assert matematik.us(2, 10) == 1024
    assert matematik.mutlak(-3) == 3
    assert matematik.yuvarlak(3.14159, 2) == 3.14
    assert matematik.tavan(1.2) == 2
    assert matematik.taban_al(1.8) == 1
    assert matematik.mod(7, 3) == 1
    assert matematik.kare(3) == 9
    assert matematik.kup(2) == 8
    assert matematik.isaret(-5) == -1
    assert matematik.isaret(0) == 0
    assert matematik.isaret(5) == 1
    assert matematik.olcek(5, 0, 10) == 0.5
    assert matematik.olcek(5, 5, 5) == 0
    assert matematik.sinirla(15, 0, 10) == 10
    assert matematik.yaklasik_esit(1.0, 1.0 + 1e-12) is True
    assert matematik.asal_mi(1) is False
    assert matematik.asal_mi(2) is True
    assert matematik.asal_mi(25) is False
    assert matematik.asal_mi(17) is True
    assert matematik.tam_bolenler(0) == []
    assert matematik.tam_bolenler(12) == [1, 2, 3, 4, 6, 12]
    assert matematik.kare_kok_tam(17) == 4
    assert matematik.carpanlar(12) == [2, 2, 3]
    assert matematik.en_yakin(4.6, [1, 5, 9]) == 5
    assert matematik.dizi_toplami([0.1] * 10) == pytest.approx(1.0)
    assert matematik.toplam([1, 2, 3]) == 6


# ── zaman ─────────────────────────────────────────────────────────────────

def test_zaman_sabitler_ve_temel() -> None:
    assert len(zaman.TURKCE_GUNLER) == 7
    assert len(zaman.TURKCE_AYLAR) == 12
    assert isinstance(zaman.simdi(), datetime)
    assert isinstance(zaman.bugun(), date)
    assert zaman.simdi_utc().tzinfo is not None
    assert zaman.zaman_damgasi() > 0
    zaman.bekle(0)
    zaman.uyu(0)
    assert zaman.sure_olc() > 0
    assert zaman.monotonik() > 0
    assert zaman.time() > 0


def test_zaman_tarih_ve_saat_olusturma() -> None:
    assert zaman.tarih(2026, 12, 13) == date(2026, 12, 13)
    saat = zaman.saat_olustur(12, 30, 15)
    assert (saat.hour, saat.minute, saat.second) == (12, 30, 15)


def test_zaman_fark() -> None:
    assert zaman.fark(date(2026, 1, 1), date(2026, 1, 3)) == timedelta(days=2)
    assert zaman.fark(datetime(2026, 1, 1), datetime(2026, 1, 2)) == timedelta(days=1)
    with pytest.raises(TypeError):
        zaman.fark(datetime(2026, 1, 1), date(2026, 1, 2))


def test_zaman_bicimle_ve_cozmle() -> None:
    an = datetime(2026, 12, 13, 14, 5, 6)
    metin_degeri = zaman.bicimle(an)
    assert metin_degeri == "13.12.2026 14:05:06"
    assert zaman.cozmle(metin_degeri, "%d.%m.%Y %H:%M:%S") == an
    assert zaman.bicimle(an, "%Y") == "2026"


def test_zaman_erisimcileri() -> None:
    an = datetime(2026, 12, 13, 14, 5, 6)
    assert zaman.iso_metin(an) == "2026-12-13T14:05:06"
    assert zaman.turkce_tarih(an) == "13 Aralık 2026 Pazar"
    assert zaman.gun_adi(an) == "Pazar"
    assert zaman.ay_adi(an) == "Aralık"
    assert zaman.hafta_numarasi(an) == an.isocalendar()[1]
    assert zaman.yil(an) == 2026
    assert zaman.ay(an) == 12
    assert zaman.gun(an) == 13
    assert zaman.saat(an) == 14
    assert zaman.dakika(an) == 5
    assert zaman.saniye(an) == 6
    assert isinstance(zaman.ctime(0), str)


def test_zaman_gun_kontrolu_ve_ekleme() -> None:
    pazartesi = date(2026, 12, 14)
    assert zaman.is_gunu_mu(pazartesi) is True
    assert zaman.hafta_sonu_mu(pazartesi) is False
    assert zaman.is_gunu_mu(date(2026, 12, 13)) is False
    assert zaman.hafta_sonu_mu(date(2026, 12, 13)) is True
    assert zaman.gun_ekle(date(2026, 12, 30), 3) == date(2027, 1, 2)
    assert zaman.ay_ekle(date(2026, 12, 13), 2) == date(2027, 2, 13)


@pytest.mark.parametrize("an", [datetime(2026, 12, 13, 12, 0), datetime(2027, 3, 31, 23, 59, 59)])
def test_zaman_gecti_mi_ve_kalan_sure(an: datetime, monkeypatch: pytest.MonkeyPatch) -> None:
    """Geçmiş/gelecek ve kalan süre metinleri sabit bir 'şimdi' değerine göre doğrulanır."""

    class SabitDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(an.year, an.month, an.day, an.hour, an.minute, an.second)

    class SabitDate(date):
        @classmethod
        def today(cls):
            return cls(an.year, an.month, an.day)

    def sabit_datetime(delta: timedelta) -> datetime:
        hedef = an + delta
        return SabitDatetime(hedef.year, hedef.month, hedef.day,
                             hedef.hour, hedef.minute, hedef.second)

    monkeypatch.setattr(zaman, "datetime", SabitDatetime)
    monkeypatch.setattr(zaman, "date", SabitDate)

    bugun = SabitDate(an.year, an.month, an.day)
    assert zaman.gecti_mi(bugun - timedelta(days=1)) is True
    assert zaman.gecti_mi(bugun + timedelta(days=1)) is False
    assert zaman.gec_ti_mi(sabit_datetime(timedelta(hours=-1))) is True
    assert zaman.gec_ti_mi(sabit_datetime(timedelta(hours=1))) is False

    assert zaman.kalan_sure(sabit_datetime(timedelta(days=-2))) == "Geçmiş"
    assert zaman.kalan_sure(bugun) == "Bugün"
    assert zaman.kalan_sure(bugun + timedelta(days=1)) == "Yarın"
    assert zaman.kalan_sure(bugun + timedelta(days=3)) == "3 gün kaldı"
    assert zaman.kalan_sure(bugun + timedelta(days=10)) == "1 hafta kaldı"
    assert zaman.kalan_sure(bugun + timedelta(days=40)) == "1 ay kaldı"
    assert zaman.kalan_sure(bugun + timedelta(days=400)) == "1 yıl kaldı"
    assert zaman.kalan_sure(sabit_datetime(timedelta(days=2))) == "2 gün kaldı"


def test_yol_temel(tmp_path: Path) -> None:
    assert yol.yol("a", "b") == Path("a") / "b"
    assert yol.simdiki() == Path.cwd()
    assert yol.ev() == Path.home()
    assert yol.birlestir(tmp_path, "a", "b") == tmp_path / "a" / "b"


def test_yol_dosya_islemleri(tmp_path: Path) -> None:
    dizin = tmp_path / "alt"
    yol.olustur(dizin)
    assert yol.var_mi(dizin) is True
    assert yol.klasor_mi(dizin) is True
    assert yol.dosya_mi(dizin) is False
    dosya = dizin / "x.txt"
    yol.yaz(dosya, "merhaba")
    assert yol.oku(dosya) == "merhaba"
    yol.ekle(dosya, " dünya")
    assert yol.oku(dosya) == "merhaba dünya"
    yol.yaz_bayt(dosya, b"\x00\x01")
    assert yol.oku_bayt(dosya) == b"\x00\x01"
    assert yol.boyut(dosya) == 2
    assert yol.uzanti(dosya) == ".txt"
    assert yol.ad(dosya) == "x.txt"
    assert yol.kok(dosya) == "x"
    assert yol.ust(dosya) == dizin
    assert yol.coz(dosya).is_absolute()
    assert yol.baglanti_mi(dosya) is False


def test_yol_listeleme_ve_degistirme(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "b.txt").write_text("b", encoding="utf-8")
    assert [p.name for p in yol.listele(tmp_path, "*.txt")] == ["a.txt", "b.txt"]
    assert [p.name for p in yol.glob(tmp_path, "a*")] == ["a.txt"]
    assert yol.degistir(tmp_path / "a.txt", ".md").name == "a.md"
    assert yol.goreli(tmp_path / "a.txt", tmp_path) == Path("a.txt")
    assert yol.goreli(tmp_path / "a.txt") == tmp_path / "a.txt"
    assert isinstance(yol.mutlak(tmp_path / "a.txt"), Path)
    assert yol.parcalar(tmp_path / "a.txt")[-1] == "a.txt"


def test_yol_kopyala_tasi_sil(tmp_path: Path) -> None:
    kaynak = tmp_path / "k.txt"
    kaynak.write_text("veri", encoding="utf-8")
    hedef = tmp_path / "h.txt"
    yol.kopyala(kaynak, hedef)
    assert hedef.read_text(encoding="utf-8") == "veri"
    tasinan = tmp_path / "t.txt"
    yol.tasi(hedef, tasinan)
    assert not hedef.exists() and tasinan.exists()
    yol.sil(tasinan)
    assert not tasinan.exists()
    bos = tmp_path / "bos"
    yol.olustur(bos)
    yol.sil(bos)
    assert not bos.exists()
    dolu = tmp_path / "dolu"
    (dolu / "alt").mkdir(parents=True)
    (dolu / "alt" / "x").write_text("x", encoding="utf-8")
    yol.sil(dolu, zorla=True)
    assert not dolu.exists()


# ── rastgele ──────────────────────────────────────────────────────────────

def test_rastgele_tohumlu_uretim() -> None:
    rastgele.tohum_ata(42)
    sayi = rastgele.rastgele_sayi(1, 10)
    assert 1 <= sayi <= 10
    rastgele.tohum_ata(42)
    assert rastgele.rastgele_sayi(1, 10) == sayi
    assert 0.0 <= rastgele.rastgele_ondalikli() <= 1.0
    assert rastgele.rastgele_sec([7]) == 7


def test_rastgele_koleksiyon_ve_kimlik() -> None:
    rastgele.tohum_ata(1)
    liste = [1, 2, 3, 4]
    karisik = rastgele.rastgele_karistir(liste)
    assert sorted(karisik) == liste and karisik is not liste
    ornek = rastgele.rastgele_ornek(liste, 2)
    assert len(ornek) == 2 and len(set(ornek)) == 2
    assert rastgele.rastgele_agirlikli(["a", "b"], [0, 1]) == "b"
    assert len(rastgele.rastgele_metin(8)) == 8
    kimlik = rastgele.rastgele_id()
    assert len(kimlik) == 36 and kimlik.count("-") == 4
