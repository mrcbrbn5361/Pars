"""parsc C11 derleyici çekirdeği için uçtan uca testler.

Testler parsc C kaynaklarını derler, küçük bir PARS programını C koduna
çevirir, üretilen C kodunu derler ve çalıştırıp çıktıyı doğrular.
C derleyicisi bulunamazsa testler atlanır (pytest.skip).
"""

from __future__ import annotations

import functools
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import pytest

PROJE_KOKU = Path(__file__).resolve().parents[1]
PARSC_DIZINI = PROJE_KOKU / "parsc"
DERLEYICI_ADLARI = ("cc", "gcc", "clang", "zig", "cl")
ZAMAN_ASIMI = 120
# WSL soğuk başlangıçta yavaş açılabilir; keşif bu yüzden cömert zaman aşımı kullanır.
KESIF_ZAMAN_ASIMI = 120


@dataclass(frozen=True)
class DerleyiciOrtami:
    """C derleyicisinin adını ve WSL üzerinden mi çalıştığını taşır."""

    ad: str
    wsl_dagitimi: Optional[str] = None

    @property
    def wsl_mi(self) -> bool:
        return self.wsl_dagitimi is not None

    @property
    def windows_mu(self) -> bool:
        return not self.wsl_mi and sys.platform == "win32"


@dataclass(frozen=True)
class ParscOrtami:
    """Hazır derlenmiş parsc ve üzerinde çalıştığı ortam."""

    ortam: DerleyiciOrtami
    calisma_dizini: Path
    parsc: Path


def _wsl_ciktisini_coz(ham: bytes) -> str:
    """`wsl -l -q` çıktısını çözer; çıktı UTF-16 olabilir ve NUL içerebilir."""
    if ham.startswith(b"\xff\xfe") or ham.startswith(b"\xfe\xff"):
        return ham.decode("utf-16", errors="replace")
    if b"\x00" in ham:
        return ham.decode("utf-16-le", errors="replace")
    return ham.decode("utf-8", errors="replace")


@functools.lru_cache(maxsize=1)
def wsl_dagitimlari() -> tuple[str, ...]:
    """Kurulu WSL dağıtımlarını listeler (sonuç önbelleğe alınır)."""
    if shutil.which("wsl") is None:
        return ()
    try:
        sonuc = subprocess.run(
            ["wsl", "-l", "-q"],
            capture_output=True,
            timeout=KESIF_ZAMAN_ASIMI,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ()
    if sonuc.returncode != 0:
        return ()
    metin = _wsl_ciktisini_coz(sonuc.stdout)
    adlar = []
    for satir in metin.splitlines():
        ad = satir.replace("\x00", "").strip().strip("\ufeff")
        if ad:
            adlar.append(ad)
    return tuple(adlar)


def _wsl_gcc_var_mi(dagitim: str) -> bool:
    """Bir WSL dağıtımında gcc olup olmadığını kısa zaman aşımıyla kontrol eder."""
    try:
        sonuc = subprocess.run(
            ["wsl", "-d", dagitim, "--", "bash", "-c", "command -v gcc"],
            capture_output=True,
            timeout=KESIF_ZAMAN_ASIMI,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return sonuc.returncode == 0


@functools.lru_cache(maxsize=1)
def derleyici_bul() -> Optional[DerleyiciOrtami]:
    """Yerel C derleyicisini, yoksa gcc bulunan bir WSL dağıtımını döndürür."""
    for ad in DERLEYICI_ADLARI:
        if shutil.which(ad) is not None:
            return DerleyiciOrtami(ad=ad)
    for dagitim in wsl_dagitimlari():
        if _wsl_gcc_var_mi(dagitim):
            return DerleyiciOrtami(ad="gcc", wsl_dagitimi=dagitim)
    return None


def ortam_yolu(ortam: DerleyiciOrtami, yol: Path) -> str:
    """Windows yolunu gerektiğinde WSL'in /mnt/<sürücü>/... biçimine çevirir."""
    if not ortam.wsl_mi:
        return str(yol)
    posix = yol.resolve().as_posix()
    if len(posix) >= 2 and posix[1] == ":":
        return "/mnt/" + posix[0].lower() + posix[2:]
    return posix


# WSL kaynaklı geçici hatalar: tek denemelik yeniden deneme ile tolere edilir.
GECICI_HATA_DESENLERI = (
    "cannot open",
    "assembler",
    "ERROR_TIMEOUT",
    "Wsl/Service",
    "connection refused",
    "bağlantı koptu",
    "timed out",
)


def _gecici_hata_mi(sonuc: subprocess.CompletedProcess[str]) -> bool:
    """Komut çıktısında WSL kaynaklı geçici hata izi var mı?"""
    metin = ((sonuc.stdout or "") + (sonuc.stderr or "")).lower()
    return any(desen.lower() in metin for desen in GECICI_HATA_DESENLERI)


def _komut_calistir_bir_kez(
    ortam: DerleyiciOrtami,
    komut: list[str],
    calisma_dizini: Path,
    zaman_asimi: int,
) -> subprocess.CompletedProcess[str]:
    """Komutu tek denemede yerelde ya da WSL içinde çalıştırır."""
    if ortam.wsl_mi:
        betik = "cd {dizin} && {komut}".format(
            dizin=shlex.quote(ortam_yolu(ortam, calisma_dizini)),
            komut=" ".join(shlex.quote(parca) for parca in komut),
        )
        tam_komut = ["wsl", "-d", ortam.wsl_dagitimi or "", "--", "bash", "-c", betik]
        return subprocess.run(
            tam_komut,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=zaman_asimi,
        )
    return subprocess.run(
        komut,
        cwd=str(calisma_dizini),
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=zaman_asimi,
    )


def komut_calistir(
    ortam: DerleyiciOrtami,
    komut: list[str],
    calisma_dizini: Path,
    zaman_asimi: int = ZAMAN_ASIMI,
) -> subprocess.CompletedProcess[str]:
    """Komutu çalıştırır; WSL geçici hata verirse bir kez yeniden dener.

    İkinci deneme de başarısız olursa son sonuç döner; böylece kalıcı hatalar
    gizlenmez ve testler eskisi gibi hata verir.
    """
    sonuc = _komut_calistir_bir_kez(ortam, komut, calisma_dizini, zaman_asimi)
    if ortam.wsl_mi and _gecici_hata_mi(sonuc):
        sonuc = _komut_calistir_bir_kez(ortam, komut, calisma_dizini, zaman_asimi)
    return sonuc


def hata_mesaji(sonuc: subprocess.CompletedProcess[str]) -> str:
    """Başarısız bir komutun çıktısını test mesajına ekler."""
    return (
        "komut: {komut}\n"
        "çıkış kodu: {kod}\n"
        "stdout:\n{stdout}\n"
        "stderr:\n{stderr}"
    ).format(
        komut=sonuc.args,
        kod=sonuc.returncode,
        stdout=sonuc.stdout,
        stderr=sonuc.stderr,
    )


def c_derle_komutu(
    ortam: DerleyiciOrtami,
    kaynaklar: list[str],
    cikti: str,
    ek_bayraklar: tuple[str, ...] = (),
) -> list[str]:
    """Derleyiciye göre C derleme komutunu üretir; ek bayraklar araya eklenir."""
    if ortam.ad == "zig":
        return ["zig", "cc", "-std=c11", "-O2", *ek_bayraklar, "-o", cikti, *kaynaklar]
    if ortam.ad == "cl":
        return ["cl", "/nologo", "/std:c11", *ek_bayraklar, "/Fe:{}".format(cikti), *kaynaklar]
    return [ortam.ad, "-std=c11", "-O2", *ek_bayraklar, "-o", cikti, *kaynaklar]


@pytest.fixture(scope="module")
def parsc_ortami(tmp_path_factory: pytest.TempPathFactory) -> ParscOrtami:
    """parsc'yi geçici dizinde derler; C derleyicisi yoksa testi atlar."""
    ortam = derleyici_bul()
    if ortam is None:
        pytest.skip("C derleyicisi bulunamadı (yerel cc/gcc/clang/zig/cl yok, WSL'de gcc yok)")
    calisma_dizini = tmp_path_factory.mktemp("parsc")
    kaynaklar = sorted(PARSC_DIZINI.glob("*.c"))
    assert kaynaklar, "parsc C kaynakları bulunamadı: {}".format(PARSC_DIZINI)
    parsc = calisma_dizini / ("parsc.exe" if ortam.windows_mu else "parsc")
    komut = c_derle_komutu(
        ortam,
        [ortam_yolu(ortam, kaynak) for kaynak in kaynaklar],
        ortam_yolu(ortam, parsc),
    )
    sonuc = komut_calistir(ortam, komut, calisma_dizini)
    assert sonuc.returncode == 0, "parsc derlenemedi:\n" + hata_mesaji(sonuc)
    return ParscOrtami(ortam=ortam, calisma_dizini=calisma_dizini, parsc=parsc)


def _pars_ikilisi_uret(parsc_ortami: ParscOrtami, kod: str) -> Path:
    """PARS kodunu C'ye çevirip derler; çalıştırılabilir dosyanın yolunu döndürür."""
    ortam = parsc_ortami.ortam
    calisma_dizini = parsc_ortami.calisma_dizini
    pars_dosyasi = calisma_dizini / "program.pars"
    c_dosyasi = calisma_dizini / "uretilen.c"
    calistirilabilir = calisma_dizini / ("program.exe" if ortam.windows_mu else "program")
    pars_dosyasi.write_text(kod, encoding="utf-8")

    sonuc = komut_calistir(
        ortam,
        [
            ortam_yolu(ortam, parsc_ortami.parsc),
            ortam_yolu(ortam, pars_dosyasi),
            "-o",
            ortam_yolu(ortam, c_dosyasi),
        ],
        calisma_dizini,
    )
    assert sonuc.returncode == 0, "parsc PARS kodunu C'ye çeviremedi:\n" + hata_mesaji(sonuc)
    assert c_dosyasi.exists(), "parsc C kodu üretmedi: {}".format(c_dosyasi)

    sonuc = komut_calistir(
        ortam,
        c_derle_komutu(
            ortam,
            [ortam_yolu(ortam, c_dosyasi)],
            ortam_yolu(ortam, calistirilabilir),
        ),
        calisma_dizini,
    )
    assert sonuc.returncode == 0, "üretilen C kodu derlenemedi:\n" + hata_mesaji(sonuc)
    return calistirilabilir


def _pars_programini_calistir(parsc_ortami: ParscOrtami, kod: str) -> str:
    """PARS kodunu derleyip çalıştırır ve standart çıktısını döndürür."""
    ortam = parsc_ortami.ortam
    calistirilabilir = _pars_ikilisi_uret(parsc_ortami, kod)
    sonuc = komut_calistir(
        ortam, [ortam_yolu(ortam, calistirilabilir)], parsc_ortami.calisma_dizini
    )
    assert sonuc.returncode == 0, "üretilen program çalıştırılamadı:\n" + hata_mesaji(sonuc)
    return sonuc.stdout.strip()


def _parsc_calistir(parsc_ortami: ParscOrtami, kod: str) -> subprocess.CompletedProcess[str]:
    """PARS kodunu yalnızca C'ye çevirir (derleyip çalıştırmaz) ve sonucu döndürür."""
    ortam = parsc_ortami.ortam
    calisma_dizini = parsc_ortami.calisma_dizini
    pars_dosyasi = calisma_dizini / "hata.pars"
    c_dosyasi = calisma_dizini / "hata.c"
    pars_dosyasi.write_text(kod, encoding="utf-8")
    return komut_calistir(
        ortam,
        [
            ortam_yolu(ortam, parsc_ortami.parsc),
            ortam_yolu(ortam, pars_dosyasi),
            "-o",
            ortam_yolu(ortam, c_dosyasi),
        ],
        calisma_dizini,
    )


def test_parsc_aritmetik_ucdan_uca(parsc_ortami: ParscOrtami) -> None:
    """x = 15, y = 27, yaz(x + y) programı 42 yazmalı."""
    cikti = _pars_programini_calistir(parsc_ortami, "x = 15\ny = 27\nyaz(x + y)\n")
    assert cikti == "42", "beklenen '42', alınan '{}'".format(cikti)


def test_parsc_dongu_ve_kosul(parsc_ortami: ParscOrtami) -> None:
    """iken/eğer/değilse içeren program doğru dalı çalıştırmalı."""
    kod = (
        "sayac = 0\n"
        "toplam = 0\n"
        "iken sayac < 3:\n"
        "    toplam = toplam + sayac\n"
        "    sayac = sayac + 1\n"
        "eğer toplam == 3:\n"
        '    yaz("tamam")\n'
        "değilse:\n"
        '    yaz("hata")\n'
    )
    cikti = _pars_programini_calistir(parsc_ortami, kod)
    assert cikti == "tamam", "beklenen 'tamam', alınan '{}'".format(cikti)


def test_parsc_fonksiyon_parametreli_ve_ozyinelemeli(parsc_ortami: ParscOrtami) -> None:
    """Parametreli ve özyinelemeli fonksiyonlar doğru sonuç üretmeli."""
    kod = (
        "fonksiyon topla(a, b):\n"
        "    döndür a + b\n"
        "\n"
        "fonksiyon faktoriyel(n):\n"
        "    eğer n <= 1:\n"
        "        döndür 1\n"
        "    döndür n * faktoriyel(n - 1)\n"
        "\n"
        "yaz(topla(10, 20))\n"
        "yaz(faktoriyel(5))\n"
    )
    cikti = _pars_programini_calistir(parsc_ortami, kod)
    assert cikti == "30\n120", "beklenen '30\\n120', alınan {!r}".format(cikti)


def test_parsc_metin_liste_ve_uzunluk(parsc_ortami: ParscOrtami) -> None:
    """Metin birleştirme, liste indeksleme ve uzunluk doğru çalışmalı."""
    kod = (
        'isim = "PARS"\n'
        'yaz("Merhaba " + isim)\n'
        "sayilar = [10, 20, 30]\n"
        "yaz(sayilar[1])\n"
        "yaz(uzunluk(sayilar))\n"
    )
    cikti = _pars_programini_calistir(parsc_ortami, kod)
    assert cikti == "Merhaba PARS\n20\n3", "beklenmeyen çıktı: {!r}".format(cikti)


def test_parsc_sozluk_ve_kume(parsc_ortami: ParscOrtami) -> None:
    """Sözlük ve küme: oluşturma, indeks, uzunluk, ekle ve yineleme."""
    kod = (
        'd = {"a": 1, "b": 2}\n'
        'yaz(d["a"])\n'
        "yaz(uzunluk(d))\n"
        "k = {1, 2, 2}\n"
        "yaz(k)\n"
        "k.ekle(3)\n"
        "yaz(uzunluk(k))\n"
        "için x içinde k:\n"
        "    yaz(x)\n"
        "için anahtar içinde d:\n"
        "    yaz(anahtar)\n"
    )
    cikti = _pars_programini_calistir(parsc_ortami, kod)
    assert cikti == "1\n2\n{1, 2}\n3\n1\n2\n3\na\nb", "beklenmeyen çıktı: {!r}".format(cikti)


def test_parsc_sozluk_anahtar_hatasi(parsc_ortami: ParscOrtami) -> None:
    """Olmayan anahtar Türkçe hatayla sonlanmalı."""
    ortam = parsc_ortami.ortam
    calistirilabilir = _pars_ikilisi_uret(
        parsc_ortami, 'd = {"a": 1}\nyaz(d["b"])\n'
    )
    sonuc = komut_calistir(
        ortam, [ortam_yolu(ortam, calistirilabilir)], parsc_ortami.calisma_dizini
    )
    assert sonuc.returncode != 0, "olmayan anahtar hata vermedi:\n" + hata_mesaji(sonuc)
    assert "anahtar bulunamadı" in (sonuc.stderr or ""), hata_mesaji(sonuc)


@pytest.mark.parametrize(
    ("ad", "kod", "beklenen_satir", "beklenen_parca"),
    [
        (
            "yanlis-parametre-sayisi",
            "fonksiyon topla(a, b):\n    döndür a + b\n\nyaz(topla(1))\n",
            4,
            "2 parametre bekliyor",
        ),
        (
            "tanimsiz-fonksiyon",
            "x = 1\nyaz(yok(1))\n",
            2,
            "tanımsız fonksiyon",
        ),
    ],
)
def test_parsc_hata_yolu(
    parsc_ortami: ParscOrtami,
    ad: str,
    kod: str,
    beklenen_satir: int,
    beklenen_parca: str,
) -> None:
    """Hatalı programda parsc 0 dışı çıkış vermeli ve satır numaralı Türkçe hata yazmalı."""
    sonuc = _parsc_calistir(parsc_ortami, kod)
    assert sonuc.returncode != 0, "{}: parsc hata vermedi\n{}".format(ad, hata_mesaji(sonuc))
    bilesik_cikti = (sonuc.stdout or "") + (sonuc.stderr or "")
    assert "derleme hatası" in bilesik_cikti, "{}: hata metni yok: {!r}".format(ad, bilesik_cikti)
    assert "satır {}".format(beklenen_satir) in bilesik_cikti, (
        "{}: satır numarası yok: {!r}".format(ad, bilesik_cikti)
    )
    assert beklenen_parca in bilesik_cikti, (
        "{}: beklenen parça {!r} yok: {!r}".format(ad, beklenen_parca, bilesik_cikti)
    )


# Kapsamlı örnek: liste metodu, için/aralık, devam_et ve ve/veya/değil.
KAPSAMLI_PROGRAM = (
    "sayilar = [10, 20]\n"
    "sayilar.ekle(30)\n"
    "için x içinde sayilar:\n"
    "    eğer x == 20:\n"
    "        devam_et\n"
    "    yaz(x)\n"
    "toplam = 0\n"
    "için i içinde aralık(5):\n"
    "    toplam = toplam + i\n"
    "yaz(toplam)\n"
    "eğer 1 < 2 ve 3 > 2:\n"
    '    yaz("ve dogru")\n'
    "eğer 1 > 2 veya 3 > 2:\n"
    '    yaz("veya dogru")\n'
    "eğer değil 0:\n"
    '    yaz("degil dogru")\n'
)
KAPSAMLI_CIKTI = "10\n30\n10\nve dogru\nveya dogru\ndegil dogru"
SANITIZER_BAYRAKLARI = ("-g", "-fsanitize=address,undefined", "-fno-omit-frame-pointer")
NATIVE_ZAMAN_ASIMI = ZAMAN_ASIMI * 3


def test_parsc_dongu_aralik_liste_ve_mantik(parsc_ortami: ParscOrtami) -> None:
    """için/aralık, liste .ekle, devam_et ve ve/veya/değil birlikte doğru çalışmalı."""
    cikti = _pars_programini_calistir(parsc_ortami, KAPSAMLI_PROGRAM)
    assert cikti == KAPSAMLI_CIKTI, "beklenmeyen çıktı: {!r}".format(cikti)


def _sanitizer_destekli_mi(ortam: DerleyiciOrtami, calisma_dizini: Path) -> tuple[bool, str]:
    """Sanitizer bayraklarıyla küçük bir C dosyası derlemeyi dener.

    ASan/UBSan çalışma zamanı (ör. MinGW'de -lasan/-lubsan) yoksa derleme
    bağlama aşamasında başarısız olur; bu durumda çağıran test atlanır.
    """
    kaynak = calisma_dizini / "sanitizer_deneme.c"
    cikti = calisma_dizini / ("sanitizer_deneme.exe" if ortam.windows_mu else "sanitizer_deneme")
    kaynak.write_text("int main(void) { return 0; }\n", encoding="utf-8")
    try:
        sonuc = komut_calistir(
            ortam,
            c_derle_komutu(
                ortam,
                [ortam_yolu(ortam, kaynak)],
                ortam_yolu(ortam, cikti),
                SANITIZER_BAYRAKLARI,
            ),
            calisma_dizini,
        )
    except subprocess.TimeoutExpired:
        return False, "derleme zaman asimina ugradi"
    ayrinti = (sonuc.stderr or sonuc.stdout or "").strip()
    return sonuc.returncode == 0, ayrinti


def test_parsc_sanitizer_temiz(parsc_ortami: ParscOrtami, tmp_path: Path) -> None:
    """Hem parsc hem üretilen C programı ASan/UBSan altında temiz çalışmalı."""
    ortam = parsc_ortami.ortam
    if ortam.ad == "cl":
        pytest.skip("MSVC cl ile address/undefined sanitizer bayrakları desteklenmiyor")
    destekli, ayrinti = _sanitizer_destekli_mi(ortam, tmp_path)
    if not destekli:
        pytest.skip("sanitizer calisma zamani yok: {}".format(ayrinti or "derleme basarisiz"))
    kaynaklar = sorted(PARSC_DIZINI.glob("*.c"))
    parsc = tmp_path / ("parsc.exe" if ortam.windows_mu else "parsc")
    sonuc = komut_calistir(
        ortam,
        c_derle_komutu(
            ortam,
            [ortam_yolu(ortam, kaynak) for kaynak in kaynaklar],
            ortam_yolu(ortam, parsc),
            SANITIZER_BAYRAKLARI,
        ),
        tmp_path,
    )
    assert sonuc.returncode == 0, "parsc sanitizer ile derlenemedi:\n" + hata_mesaji(sonuc)

    pars_dosyasi = tmp_path / "sanitizer.pars"
    c_dosyasi = tmp_path / "sanitizer.c"
    ikili = tmp_path / ("sanitizer.exe" if ortam.windows_mu else "sanitizer")
    pars_dosyasi.write_text(KAPSAMLI_PROGRAM, encoding="utf-8")
    sonuc = komut_calistir(
        ortam,
        [
            ortam_yolu(ortam, parsc),
            ortam_yolu(ortam, pars_dosyasi),
            "-o",
            ortam_yolu(ortam, c_dosyasi),
        ],
        tmp_path,
    )
    assert sonuc.returncode == 0, "PARS -> C (sanitizer) basarisiz:\n" + hata_mesaji(sonuc)
    sonuc = komut_calistir(
        ortam,
        c_derle_komutu(
            ortam,
            [ortam_yolu(ortam, c_dosyasi)],
            ortam_yolu(ortam, ikili),
            SANITIZER_BAYRAKLARI,
        ),
        tmp_path,
    )
    assert sonuc.returncode == 0, "üretilen C sanitizer ile derlenemedi:\n" + hata_mesaji(sonuc)
    sonuc = komut_calistir(ortam, [ortam_yolu(ortam, ikili)], tmp_path)
    assert sonuc.returncode == 0, "sanitizer hatası (ASan/UBSan çıktısı):\n" + hata_mesaji(sonuc)
    assert sonuc.stdout.strip() == KAPSAMLI_CIKTI, "beklenmeyen çıktı: {!r}".format(sonuc.stdout)


def test_pars_derle_native_cli(parsc_ortami: ParscOrtami, tmp_path: Path) -> None:
    """`pars derle --native` ikili üretmeli ve ikili doğru çıktı vermeli."""
    ortam = parsc_ortami.ortam
    kaynak = tmp_path / "prog.pars"
    hedef = tmp_path / ("prog.exe" if ortam.windows_mu else "prog")
    kaynak.write_text(KAPSAMLI_PROGRAM, encoding="utf-8")
    sonuc = subprocess.run(
        [sys.executable, "-m", "pars", "derle", str(kaynak), "--native", "-o", str(hedef)],
        cwd=str(PROJE_KOKU),
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=NATIVE_ZAMAN_ASIMI,
    )
    assert sonuc.returncode == 0, "pars derle --native basarisiz:\n" + hata_mesaji(sonuc)
    # MSVC /Fe hedefe .exe uzantısı ekleyebilir; gerçek çıktı yolunu çöz.
    ikili = hedef if hedef.exists() else Path(str(hedef) + ".exe")
    assert ikili.exists(), "native ikili üretilmedi: {}".format(hedef)
    if ikili.suffix.lower() == ".exe" or not ortam.wsl_mi:
        kosum = subprocess.run(
            [str(ikili)],
            cwd=str(tmp_path),
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=ZAMAN_ASIMI,
        )
    else:
        kosum = komut_calistir(ortam, [ortam_yolu(ortam, ikili)], tmp_path)
    assert kosum.returncode == 0, "native ikili çalıştırılamadı:\n" + hata_mesaji(kosum)
    assert kosum.stdout.strip() == KAPSAMLI_CIKTI, "beklenmeyen çıktı: {!r}".format(kosum.stdout)


def test_parsc_aralik_adimli(parsc_ortami: ParscOrtami) -> None:
    """aralık pozitif ve negatif adımla Python range gibi davranmalı."""
    kod = (
        "için i içinde aralık(2, 10, 2):\n"
        "    yaz(i)\n"
        "için i içinde aralık(5, 0, -2):\n"
        "    yaz(i)\n"
    )
    cikti = _pars_programini_calistir(parsc_ortami, kod)
    assert cikti == "2\n4\n6\n8\n5\n3\n1", "beklenmeyen çıktı: {!r}".format(cikti)


def test_parsc_aralik_sifir_adim_hatasi(parsc_ortami: ParscOrtami) -> None:
    """aralık adımı 0 olursa üretilen program Türkçe hatayla sonlanmalı."""
    ortam = parsc_ortami.ortam
    calistirilabilir = _pars_ikilisi_uret(
        parsc_ortami, "için i içinde aralık(0, 5, 0):\n    yaz(i)\n"
    )
    sonuc = komut_calistir(
        ortam, [ortam_yolu(ortam, calistirilabilir)], parsc_ortami.calisma_dizini
    )
    assert sonuc.returncode != 0, "adım 0 hata vermedi:\n" + hata_mesaji(sonuc)
    assert "adımı 0 olamaz" in (sonuc.stderr or ""), hata_mesaji(sonuc)


def test_parsc_genel_ust_duzey_degiskeni_gunceller(parsc_ortami: ParscOrtami) -> None:
    """Fonksiyon içinde `genel x` üst düzeydeki x'i güncellemeli."""
    kod = (
        "fonksiyon guncelle():\n"
        "    genel x\n"
        "    x = 42\n"
        "    döndür 0\n"
        "\n"
        "x = 0\n"
        "yaz(guncelle())\n"
        "yaz(x)\n"
    )
    cikti = _pars_programini_calistir(parsc_ortami, kod)
    assert cikti == "0\n42", "beklenen '0\\n42', alınan {!r}".format(cikti)


def test_parsc_ondalikli_mod(parsc_ortami: ParscOrtami) -> None:
    """Ondalıklı % Python semantiğiyle, tam sayı % ise eskisi gibi çalışmalı."""
    kod = (
        "yaz(7.5 % 2)\n"
        "yaz(-7.5 % 2)\n"
        "yaz(7 % 2)\n"
        "yaz(8 % 3)\n"
    )
    cikti = _pars_programini_calistir(parsc_ortami, kod)
    assert cikti == "1.5\n0.5\n1\n2", "beklenmeyen çıktı: {!r}".format(cikti)


def test_gecici_hata_desenleri_ayirt_edilir() -> None:
    """Yalnızca WSL kaynaklı geçici hata izleri yeniden denemeyi tetikler."""
    gecici = [
        subprocess.CompletedProcess([], 1, "", "ld.exe: cannot open output file"),
        subprocess.CompletedProcess([], -1, "", "Wsl/Service/CreateInstance/ERROR_TIMEOUT"),
        subprocess.CompletedProcess([], 1, "", "Assembler messages:"),
    ]
    for sonuc in gecici:
        assert _gecici_hata_mi(sonuc) is True
    kalici = subprocess.CompletedProcess(
        [], 1, "", "parsc: derleme hatası: satır 2: tanımsız değişken: 'x'"
    )
    assert _gecici_hata_mi(kalici) is False


def test_parsc_negatif_tam_sayi_mod(parsc_ortami: ParscOrtami) -> None:
    """Negatif tam sayılarda % Python semantiğini izlemeli."""
    kod = "yaz(-7 % 2)\nyaz(7 % -2)\n"
    cikti = _pars_programini_calistir(parsc_ortami, kod)
    assert cikti == "1\n-1", "beklenen '1\\n-1', alınan {!r}".format(cikti)


def test_parsc_aralik_ondalik_parametre_hatasi(parsc_ortami: ParscOrtami) -> None:
    """aralık ondalıklı parametre alınca Türkçe hatayla sonlanmalı."""
    ortam = parsc_ortami.ortam
    for ifade, beklenen in (("aralık(0, 2.5)", "bitiş = 2.5"), ("aralık(1.5, 5)", "başlangıç = 1.5")):
        calistirilabilir = _pars_ikilisi_uret(parsc_ortami, "yaz({})\n".format(ifade))
        sonuc = komut_calistir(
            ortam, [ortam_yolu(ortam, calistirilabilir)], parsc_ortami.calisma_dizini
        )
        assert sonuc.returncode != 0, "{} hata vermedi:\n{}".format(ifade, hata_mesaji(sonuc))
        assert "tam sayı parametre bekliyor" in (sonuc.stderr or ""), hata_mesaji(sonuc)
        assert beklenen in (sonuc.stderr or ""), hata_mesaji(sonuc)


def test_parsc_ic_ice_liste_kaynak_siniri(parsc_ortami: ParscOrtami) -> None:
    """~300 düzey iç içe liste kaynağı Türkçe hata vermeli, çökmemeli."""
    kod = "x = " + "[" * 300 + "]" * 300 + "\nyaz(x)\n"
    sonuc = _parsc_calistir(parsc_ortami, kod)
    assert sonuc.returncode != 0, "derin liste hata vermedi:\n" + hata_mesaji(sonuc)
    bilesik = (sonuc.stdout or "") + (sonuc.stderr or "")
    assert "iç içe" in bilesik and "çok derin" in bilesik, hata_mesaji(sonuc)


def test_parsc_ic_ice_liste_yazdirma_siniri(parsc_ortami: ParscOrtami) -> None:
    """Çalışma anında 300 düzey derinleşen liste yazdırılırken Türkçe hata vermeli."""
    kod = (
        "x = []\n"
        "için i içinde aralık(300):\n"
        "    x = [x]\n"
        "yaz(x)\n"
    )
    ortam = parsc_ortami.ortam
    calistirilabilir = _pars_ikilisi_uret(parsc_ortami, kod)
    sonuc = komut_calistir(
        ortam, [ortam_yolu(ortam, calistirilabilir)], parsc_ortami.calisma_dizini
    )
    assert sonuc.returncode in (0, 1), "çökme olabilir:\n" + hata_mesaji(sonuc)
    assert "iç içe liste çok derin" in (sonuc.stderr or ""), hata_mesaji(sonuc)


def test_parsc_metin_uzunlugu_kod_noktasi(parsc_ortami: ParscOrtami) -> None:
    """uzunluk() Türkçe karakterleri bayt değil kod noktası saymalı."""
    cikti = _pars_programini_calistir(parsc_ortami, 'yaz(uzunluk("şğİı"))\n')
    assert cikti == "4", "beklenen '4', alınan '{}'".format(cikti)


def test_parsc_gecersiz_utf8_reddedilir(parsc_ortami: ParscOrtami) -> None:
    """Geçersiz UTF-8 bayt dizileri sessizce kabul edilmemeli."""
    ortam = parsc_ortami.ortam
    calisma_dizini = parsc_ortami.calisma_dizini
    pars_dosyasi = calisma_dizini / "bozuk.pars"
    c_dosyasi = calisma_dizini / "bozuk.c"
    pars_dosyasi.write_bytes('yaz("'.encode("utf-8") + b"\xff\xfe" + b'")\n')
    sonuc = komut_calistir(
        ortam,
        [
            ortam_yolu(ortam, parsc_ortami.parsc),
            ortam_yolu(ortam, pars_dosyasi),
            "-o",
            ortam_yolu(ortam, c_dosyasi),
        ],
        calisma_dizini,
    )
    assert sonuc.returncode != 0, "geçersiz UTF-8 kabul edildi:\n" + hata_mesaji(sonuc)
    assert "UTF-8" in (sonuc.stderr or ""), hata_mesaji(sonuc)
