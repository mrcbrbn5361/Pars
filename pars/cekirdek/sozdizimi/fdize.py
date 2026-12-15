"""F-dizesi içerik ayrıştırma yardımcıları.

`f"Merhaba {isim} {2 + 3!r:>5}"` gibi bir tokenı metin ve ifade parçalarına
ayırır. Gömülü ifadelerin AST'ye çevrilmesi `parser.py`'nin işidir; bu modül
yalnızca parçalama ve metin kaçış çözümü yapar. Mevcut tokenizer değişmez.
"""

from __future__ import annotations

import ast as python_ast
from dataclasses import dataclass
from typing import List, Optional, Tuple, Union


@dataclass(frozen=True)
class FOnek:
    """F-dizesi tokenının çözülmüş biçimi."""

    onek: str    # f hariç önek (ör. 'r')
    tirnak: str  # ", ', \"\"\" veya '''
    icerik: str  # tırnaklar arası ham içerik


@dataclass(frozen=True)
class MetinParcasi:
    """F-dizesi içindeki düz metin parçası (ham, henüz kaçışı çözülmemiş)."""

    metin: str


@dataclass(frozen=True)
class IfadeParcasi:
    """F-dizesi içindeki {ifade!dönüşüm:biçim} parçası."""

    ifade: str
    donusum: str
    bicim: str


Parca = Union[MetinParcasi, IfadeParcasi]


def coz(metin: str) -> Optional[FOnek]:
    """F-dizesi tokenını çözer; token f-dizesi değilse None döner."""
    i = 0
    while i < len(metin) and metin[i] in 'rRbBuUfF':
        i += 1
    onek = metin[:i]
    if 'f' not in onek.lower():
        return None
    kalan = metin[i:]
    for tirnak in ('"""', "'''", '"', "'"):
        if (kalan.startswith(tirnak) and kalan.endswith(tirnak)
                and len(kalan) >= 2 * len(tirnak)):
            return FOnek(
                ''.join(k for k in onek if k in 'rR'),
                tirnak,
                kalan[len(tirnak):-len(tirnak)],
            )
    return None


def parcala(icerik: str) -> List[Parca]:
    """F-dizesi içeriğini metin ve ifade parçalarına ayırır."""
    parcalar: List[Parca] = []
    tampon: List[str] = []
    i = 0
    n = len(icerik)
    while i < n:
        karakter = icerik[i]
        if karakter == '{':
            if i + 1 < n and icerik[i + 1] == '{':
                tampon.append('{')
                i += 2
                continue
            if tampon:
                parcalar.append(MetinParcasi(''.join(tampon)))
                tampon = []
            kapanis = _eslesen_kapanis(icerik, i)
            if kapanis is None:
                raise ValueError("f-dizesinde kapanmamış '{'")
            parca = _ifade_parcasi(icerik[i + 1:kapanis])
            if parca[0]:
                parcalar.append(MetinParcasi(parca[0]))
            parcalar.append(parca[1])
            i = kapanis + 1
            continue
        if karakter == '}':
            if i + 1 < n and icerik[i + 1] == '}':
                tampon.append('}')
                i += 2
                continue
            raise ValueError("f-dizesinde eşleşmeyen '}'")
        tampon.append(karakter)
        i += 1
    if tampon:
        parcalar.append(MetinParcasi(''.join(tampon)))
    return parcalar


def metin_coz(parca: str, onek: str, tirnak: str) -> str:
    """Metin parçasındaki kaçış dizilerini çözer (Türkçe karakterleri korur)."""
    if not parca:
        return ''
    try:
        cozulen: object = python_ast.literal_eval(onek + tirnak + parca + tirnak)
    except (SyntaxError, ValueError):
        return parca
    return cozulen if isinstance(cozulen, str) else parca


def _ifade_parcasi(govde: str) -> Tuple[str, IfadeParcasi]:
    """(varsa hata ayıklama metin öneki, ifade parçası) döndürür."""
    ayrac = _ust_duzey_ayrac(govde)
    if ayrac is None:
        ifade, donusum, bicim = govde, '', ''
    else:
        kesme, tur = ayrac
        ifade = govde[:kesme]
        kalan = govde[kesme:]
        donusum = ''
        bicim = ''
        if tur == '!':
            donusum, _ayrac2, bicim = kalan[1:].partition(':')
        else:
            bicim = kalan[1:]
    kirpik = ifade.rstrip()
    onek = ''
    if (kirpik.endswith('=')
            and not kirpik.endswith(('==', '!=', '<=', '>=', ':='))):
        # Hata ayıklama biçimi: f"{x=}" → "x=" + repr(x)
        onek = kirpik[:-1].strip() + '='
        ifade = kirpik[:-1]
        if not donusum:
            donusum = 'r'
    ifade = ifade.strip()
    if not ifade:
        raise ValueError('f-dizesinde boş ifade')
    return onek, IfadeParcasi(ifade, donusum, bicim)


def _eslesen_kapanis(metin: str, baslangic: int) -> Optional[int]:
    """baslangic'taki '{' için eşleşen '}' indeksini döndürür."""
    derinlik = 0
    tirnak: Optional[str] = None
    i = baslangic
    while i < len(metin):
        karakter = metin[i]
        if tirnak is not None:
            if karakter == '\\':
                i += 2
                continue
            if karakter == tirnak:
                tirnak = None
            i += 1
            continue
        if karakter in ('"', "'"):
            tirnak = karakter
        elif karakter in '([{':
            derinlik += 1
        elif karakter in ')]}':
            derinlik -= 1
            if derinlik == 0 and karakter == '}':
                return i
        i += 1
    return None


def _ust_duzey_ayrac(metin: str) -> Optional[Tuple[int, str]]:
    """Parantez/string dışındaki ilk ':' veya '!' konumunu döndürür."""
    derinlik = 0
    tirnak: Optional[str] = None
    i = 0
    while i < len(metin):
        karakter = metin[i]
        if tirnak is not None:
            if karakter == '\\':
                i += 2
                continue
            if karakter == tirnak:
                tirnak = None
            i += 1
            continue
        if karakter in ('"', "'"):
            tirnak = karakter
        elif karakter in '([{':
            derinlik += 1
        elif karakter in ')]}':
            derinlik -= 1
        elif derinlik == 0 and karakter in (':', '!'):
            if i + 1 < len(metin) and metin[i + 1] == '=':
                i += 2
                continue
            return i, karakter
        i += 1
    return None


__all__ = [
    'FOnek',
    'MetinParcasi',
    'IfadeParcasi',
    'Parca',
    'coz',
    'parcala',
    'metin_coz',
]
