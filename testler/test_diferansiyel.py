"""Differential testing: Python arka ucu ile parsc native motoru aynı
PARS programında aynı çıktıyı ve aynı çıkış kodunu vermelidir.

Native derleme için gerçek kullanıcı yolu olan `pars derle --native`
kullanılır. C derleyicisi bulunamazsa testler atlanır.
"""

from __future__ import annotations

import functools
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

PROJE_KOKU = Path(__file__).resolve().parents[1]
ZAMAN_ASIMI = 180

# İki motorun ortak desteklediği alt küme. Çıktılar yalnızca sayı ve ASCII
# metindir; Türkçe karakterler tanımlayıcılarda sınanır (çıktı kodlaması
# platformlar arasında farklılaşmasın diye).
PROGRAMLAR: dict[str, str] = {
    "aritmetik": 'x = 15\ny = 27\nyaz(x + y)\n',
    "islem_onceligi": 'yaz(2 + 3 * 4)\nyaz((2 + 3) * 4)\nyaz(10 % 3)\n',
    "kosul": 'x = 5\neğer x > 3:\n    yaz("buyuk")\ndeğilse:\n    yaz("kucuk")\n',
    "iken_dongusu": 'i = 0\ntoplam = 0\niken i < 5:\n    toplam = toplam + i\n    i = i + 1\nyaz(toplam)\n',
    "liste_ekle": 'sayilar = [10, 20]\nsayilar.ekle(30)\niçin x içinde sayilar:\n    yaz(x)\n',
    "aralik": 'toplam = 0\niçin i içinde aralık(5):\n    toplam = toplam + i\nyaz(toplam)\n',
    "fonksiyon": 'fonksiyon topla(a, b):\n    döndür a + b\nyaz(topla(10, 20))\n',
    "ozyineleme": (
        'fonksiyon faktoriyel(n):\n'
        '    eğer n <= 1:\n'
        '        döndür 1\n'
        '    döndür n * faktoriyel(n - 1)\n'
        'yaz(faktoriyel(5))\n'
    ),
    "metin": 'isim = "PARS"\nyaz("Merhaba " + isim)\n',
    "liste_indeks_uzunluk": 'sayilar = [10, 20, 30]\nyaz(sayilar[1])\nyaz(uzunluk(sayilar))\n',
    "mantiksal": 'eğer 1 < 2 ve 3 > 2:\n    yaz("evet")\neğer 1 > 2 veya 3 > 2:\n    yaz("veya")\n',
    "kes_devam": (
        'için i içinde aralık(6):\n'
        '    eğer i == 2:\n'
        '        devam\n'
        '    eğer i == 5:\n'
        '        kes\n'
        '    yaz(i)\n'
    ),
    "turkce_tanimlayici": 'şeker = 5\nağaç = 2\nyaz(şeker + ağaç)\n',
}


def _ortam() -> dict[str, str]:
    """Alt süreçlerde parsc önbelleğinin etkin olması için pytest işaretini kaldırır."""
    ortam = dict(os.environ)
    ortam.pop("PYTEST_CURRENT_TEST", None)
    return ortam


def _calistir(komut: list[str], calisma_dizini: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        komut,
        cwd=str(calisma_dizini),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=ZAMAN_ASIMI,
        env=_ortam(),
    )


def _ikili_yolu(hedef: Path) -> Path | None:
    """MSVC `/Fe` çıktısına `.exe` ekleyebildiği için iki adayı da dener."""
    for aday in (hedef, hedef.with_suffix(".exe")):
        if aday.exists():
            return aday
    return None


def _wsl_yolu(yol: Path) -> str:
    posix = yol.resolve().as_posix()
    if len(posix) >= 2 and posix[1] == ":":
        return "/mnt/" + posix[0].lower() + posix[2:]
    return posix


@functools.lru_cache(maxsize=1)
def _wsl_gcc_dagitimi() -> str | None:
    """ELF ikiliyi çalıştırabilmek için gcc içeren bir WSL dağıtımı arar."""
    if shutil.which("wsl") is None:
        return None
    try:
        sonuc = subprocess.run(["wsl", "-l", "-q"], capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    ham = sonuc.stdout or b""
    metin = ham.decode("utf-16-le", errors="replace") if b"\x00" in ham else ham.decode(
        "utf-8", errors="replace"
    )
    for satir in metin.splitlines():
        ad = satir.replace("\x00", "").strip().strip("\ufeff")
        if not ad:
            continue
        try:
            dene = subprocess.run(
                ["wsl", "-d", ad, "--", "bash", "-c", "command -v gcc"],
                capture_output=True,
                timeout=60,
            )
        except (OSError, subprocess.TimeoutExpired):
            continue
        if dene.returncode == 0:
            return ad
    return None


def _ikiliyi_calistir(ikili: Path) -> subprocess.CompletedProcess[str]:
    """İkiliyi çalıştırır; Windows'ta ELF ise WSL üzerinden çalıştırır."""
    try:
        return subprocess.run(
            [str(ikili)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=ZAMAN_ASIMI,
        )
    except OSError:
        dagitim = _wsl_gcc_dagitimi() if sys.platform == "win32" else None
        if dagitim is None:
            raise
        return subprocess.run(
            ["wsl", "-d", dagitim, _wsl_yolu(ikili)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=ZAMAN_ASIMI,
        )


@pytest.fixture(scope="module")
def native_hazir(tmp_path_factory: pytest.TempPathFactory) -> None:
    """İlk native derlemeyi yapar; derleyici yoksa modülü atlar."""
    dizin = tmp_path_factory.mktemp("diferansiyel")
    kaynak = dizin / "isinma.pars"
    kaynak.write_text("yaz(1)\n", encoding="utf-8")
    hedef = dizin / "isinma_bin"
    sonuc = _calistir(
        [sys.executable, "-m", "pars", "derle", str(kaynak), "--native", "-o", str(hedef)],
        PROJE_KOKU,
    )
    if sonuc.returncode != 0:
        metin = (sonuc.stdout + sonuc.stderr).lower()
        if "derleyici bulunamad" in metin or "wsl" in metin:
            pytest.skip(f"C derleyicisi bulunamadı: {metin.strip()[:200]}")
        pytest.fail(f"native ısınma derlemesi başarısız:\n{sonuc.stdout}\n{sonuc.stderr}")
    if _ikili_yolu(hedef) is None:
        pytest.fail(f"native derleme ikili üretmedi: {hedef}")


@pytest.mark.parametrize("ad,kaynak", list(PROGRAMLAR.items()), ids=list(PROGRAMLAR))
def test_python_ve_native_ayni_sonuc(
    native_hazir: None, tmp_path: Path, ad: str, kaynak: str
) -> None:
    dosya = tmp_path / f"{ad}.pars"
    dosya.write_text(kaynak, encoding="utf-8")

    python_sonuc = _calistir([sys.executable, "-m", "pars", str(dosya)], PROJE_KOKU)

    hedef = tmp_path / f"{ad}_bin"
    derleme = _calistir(
        [sys.executable, "-m", "pars", "derle", str(dosya), "--native", "-o", str(hedef)],
        PROJE_KOKU,
    )
    assert derleme.returncode == 0, f"native derleme başarısız:\n{derleme.stdout}\n{derleme.stderr}"

    ikili = _ikili_yolu(hedef)
    assert ikili is not None, f"ikili üretilmedi: {hedef}"
    native_sonuc = _ikiliyi_calistir(ikili)

    assert native_sonuc.stdout.strip() == python_sonuc.stdout.strip(), (
        f"çıktı farkı ({ad}):\nPython: {python_sonuc.stdout!r}\nNative: {native_sonuc.stdout!r}"
    )
    assert native_sonuc.returncode == python_sonuc.returncode
