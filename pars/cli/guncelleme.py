"""PARS'ın kendisini güncelleme yardımcıları.

Bu modül dilin kendisini (``pars-turkce-dil`` dağıtımını) PyPI üzerinden
denetler ve istenirse pip ile yükseltir. PARS paketlerinin yönetimi ayrıdır;
onlar ``parskur güncelle`` ile güncellenir.

Güvenlik: yalnızca HTTPS (https://pypi.org) kullanılır, kullanıcı açıkça
``pars güncelle`` demeden hiçbir indirme/kurulum başlatılmaz.
"""

from __future__ import annotations

import dataclasses
import importlib.metadata
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Callable, Optional
from urllib.request import urlopen

from pars import __version__

__all__ = [
    "GuncellemeDurumu",
    "guncelle",
    "guncelleme_durumu",
    "son_surumu_al",
    "surum_bildirimi",
    "surum_cozumle",
    "surum_karsilastir",
    "varsayilan_paket_adi",
    "yeni_surum_var_mi",
]

# PyPI JSON API kökü. Yalnızca HTTPS kullanılır; http asla denenmez.
PYPI_ADRESI = "https://pypi.org/pypi"

# Ortam değişkeni: "1" ise `pars --sürüm` çıktısına yeni sürüm bildirimi eklenir.
BILDIRIM_ORTAM_DEGISKENI = "PARS_GUNCELLEME_KONTROLU"

PROJE_KOKU = Path(__file__).resolve().parents[2]


def surum_cozumle(surum: str) -> tuple[int, ...]:
    """``"1.0.5"`` gibi bir sürüm metnini doğal tamsayı demetine çevirir.

    Bileşenler nokta ile ayrılır ve her biri yalnızca rakamlardan oluşmalıdır.
    Geçersiz biçimde Türkçe mesajlı ``ValueError`` fırlatılır.
    """
    metin = surum.strip()
    parcalar = metin.split(".")
    if not metin or any(not parca.isdigit() for parca in parcalar):
        raise ValueError(
            f"Geçersiz sürüm biçimi: {surum!r} (beklenen: MAJOR.MINOR.PATCH, örn. 1.0.5)"
        )
    return tuple(int(parca) for parca in parcalar)


def surum_karsilastir(a: str, b: str) -> int:
    """İki sürümü karşılaştırır: ``a < b`` için -1, eşitlik için 0, ``a > b`` için 1.

    Doğal tamsayı demeti karşılaştırması 9-devri kuralıyla uyumludur:
    her bileşen 0-9 aralığında olduğundan ``1.0.9 < 1.1.0`` ve
    ``1.9.9 < 2.0.0`` olur. Eksik bileşenler sıfır sayılır (``1.0 == 1.0.0``).
    """
    sol = surum_cozumle(a)
    sag = surum_cozumle(b)
    uzunluk = max(len(sol), len(sag))
    sol += (0,) * (uzunluk - len(sol))
    sag += (0,) * (uzunluk - len(sag))
    return (sol > sag) - (sol < sag)


def yeni_surum_var_mi(mevcut: str, son: Optional[str]) -> bool:
    """``son`` bilinmiyorsa False; biliniyorsa mevcut sürümden yeni mi diye bakar."""
    if son is None:
        return False
    return surum_karsilastir(son, mevcut) > 0


def _pyproject_paket_adi() -> Optional[str]:
    """Depodaki pyproject.toml dosyasından [project] name değerini okur."""
    try:
        import tomllib
    except ImportError:  # Python 3.10: tomllib standart kütüphanede yok.
        return None
    dosya = PROJE_KOKU / "pyproject.toml"
    try:
        with open(dosya, "rb") as f:
            veri = tomllib.load(f)
    except (OSError, ValueError):
        return None
    proje = veri.get("project")
    if not isinstance(proje, dict):
        return None
    ad = proje.get("name")
    return ad if isinstance(ad, str) and ad else None


def varsayilan_paket_adi() -> str:
    """Dağıtım adını pyproject.toml'dan, yoksa kurulu metadata'dan okur.

    Ad modül içinde sabit kodlanmaz. Kaynak ağacında pyproject.toml,
    kurulu bir tekerlekte ise ``importlib.metadata.packages_distributions``
    (``pars`` üst düzey paketini sağlayan dağıtım) kullanılır.
    """
    ad = _pyproject_paket_adi()
    if ad:
        return ad
    try:
        adaylar = importlib.metadata.packages_distributions().get("pars") or []
    except Exception:
        adaylar = []
    if adaylar:
        return adaylar[0]
    raise RuntimeError(
        "PARS dağıtım adı belirlenemedi (pyproject.toml ve kurulu metadata bulunamadı)."
    )


def son_surumu_al(paket_adi: str, zaman_asimi: float = 5) -> Optional[str]:
    """PyPI'daki en son sürümü döndürür; ağ/JSON hatasında None.

    Yalnızca ``https://pypi.org/pypi/<ad>/json`` adresine urllib ile bağlanır.
    """
    adres = f"{PYPI_ADRESI}/{paket_adi}/json"
    if not adres.startswith("https://pypi.org/"):
        # Savunmacı denetim: şema asla http'ye düşmemeli.
        return None
    try:
        with urlopen(adres, timeout=zaman_asimi) as yanit:
            veri = json.load(yanit)
    except (OSError, ValueError):
        return None
    if not isinstance(veri, dict):
        return None
    bilgi = veri.get("info")
    if not isinstance(bilgi, dict):
        return None
    son = bilgi.get("version")
    return son if isinstance(son, str) and son else None


@dataclasses.dataclass(frozen=True)
class GuncellemeDurumu:
    """Tek bir sürüm denetiminin sonucu."""

    mevcut: str
    son: Optional[str]
    kontrol_edildi: bool
    yeni_var_mi: bool


def guncelleme_durumu(paket_adi: Optional[str] = None,
                      zaman_asimi: float = 5) -> GuncellemeDurumu:
    """Mevcut ve PyPI'daki son sürümü karşılaştırır.

    Ağ çağrısı bu tek fonksiyonda toplanır; testler ``son_surumu_al``
    veya bu fonksiyonu taklit edebilir.
    """
    mevcut = __version__
    son = son_surumu_al(paket_adi or varsayilan_paket_adi(), zaman_asimi)
    kontrol_edildi = son is not None
    try:
        yeni_var_mi = yeni_surum_var_mi(mevcut, son)
    except ValueError:
        # PyPI sayısal olmayan bir ön sürüm (ör. "1.1.0rc1") döndürürse
        # karşılaştırma yapılamaz; otomatik yükseltme başlatmamak için
        # denetim başarısız sayılır.
        kontrol_edildi = False
        yeni_var_mi = False
    return GuncellemeDurumu(
        mevcut=mevcut,
        son=son,
        kontrol_edildi=kontrol_edildi,
        yeni_var_mi=yeni_var_mi,
    )


def _duzenlenebilir_kurulum_mu(paket_adi: str) -> bool:
    """Editable (geliştirme) kurulum mu? direct_url.json üzerinden bakar."""
    try:
        dagitimlar = list(importlib.metadata.distributions(name=paket_adi))
    except Exception:
        return False
    for dagitim in dagitimlar:
        try:
            ham = dagitim.read_text("direct_url.json")
        except Exception:
            continue
        if not ham:
            continue
        try:
            veri = json.loads(ham)
        except ValueError:
            continue
        if isinstance(veri, dict) and veri.get("dir_info", {}).get("editable"):
            return True
    return False


def guncelle(kontrol_et: bool = False,
             calistirici: Optional[Callable[..., object]] = None) -> int:
    """PARS'ı denetler ve (istenirse) pip ile yükseltir; çıkış kodu döndürür.

    - Denetim her zaman önce yapılır.
    - Çevrimdışı: ``--kontrol-et`` modunda 0, uygulama modunda 1.
    - Yeni sürüm yok: 0. Yeni sürüm var + ``kontrol_et``: yalnızca bildir, 0.
    - Uygulama modu: ``[sys.executable, "-m", "pip", "install", "--upgrade", ad]``
      çalıştırılır ve pip'in çıkış kodu aynen döner.
    - Editable kurulumda yükseltme yapılmaz; uyarı verilip 1 döner.
    """
    durum = guncelleme_durumu()
    if not durum.kontrol_edildi:
        print(
            "Yeni sürüm denetimi yapılamadı (ağ bağlantısı yok ya da PyPI'ya ulaşılamadı).",
            file=sys.stderr,
        )
        return 0 if kontrol_et else 1
    if not durum.yeni_var_mi:
        print(f"En güncel sürümdesiniz: PARS v{durum.mevcut}")
        return 0

    print(f"Yeni sürüm mevcut: {durum.son} (mevcut: PARS v{durum.mevcut})")
    if kontrol_et:
        return 0

    try:
        paket_adi = varsayilan_paket_adi()
    except RuntimeError as hata:
        print(f"Güncelleme yapılamadı: {hata}", file=sys.stderr)
        return 1

    if _duzenlenebilir_kurulum_mu(paket_adi):
        print(
            "Geliştirme (editable) kurulumu algılandı; otomatik yükseltme yapılmadı.",
            file=sys.stderr,
        )
        print("Yükseltmek için: git pull + pip install -e .", file=sys.stderr)
        return 1

    komut = [sys.executable, "-m", "pip", "install", "--upgrade", paket_adi]
    print(f"Çalıştırılıyor: {' '.join(komut)}")
    sonuc = (calistirici or subprocess.run)(komut)
    if isinstance(sonuc, int):
        return sonuc
    return int(getattr(sonuc, "returncode", 1))


def surum_bildirimi(zaman_asimi: float = 2) -> Optional[str]:
    """``PARS_GUNCELLEME_KONTROLU=1`` ise yeni sürüm bildirim satırını döndürür.

    Değişken ayarlı değilse ağ çağrısı yapılmaz ve None döner. Çevrimdışı
    durumda sessiz kalınır; kısa zaman aşımı gecikmeyi sınırlar.
    """
    if os.environ.get(BILDIRIM_ORTAM_DEGISKENI) != "1":
        return None
    try:
        durum = guncelleme_durumu(zaman_asimi=zaman_asimi)
    except Exception:
        return None
    if durum.yeni_var_mi and durum.son:
        return f"Yeni sürüm mevcut: {durum.son} (güncellemek için: pars güncelle)"
    return None
