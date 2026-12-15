"""Mevcut PARS tokenizer'ı üzerine konumlu token katmanı.

`pars/cekirdek/tokenizer.py` değiştirilmez. Tokenizasyon kayıpsız olduğu
için (`''.join(metin) == kaynak`) her tokenın kaynak aralığı yeniden
kurulur; operatörler birleştirilir ve satır başlarında GIRINTI/GERI_GIRINTI
tokenları sentezlenir.
"""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass
from typing import List

from ..tokenizer import tokenize
from .hatalar import ParserHatasi

# Token türleri
ISIM = 'ISIM'
SAYI = 'SAYI'
METIN = 'METIN'
ISLEC = 'ISLEC'
NOKTALAMA = 'NOKTALAMA'
YORUM = 'YORUM'
YENI_SATIR = 'YENI_SATIR'
GIRINTI = 'GIRINTI'
GERI_GIRINTI = 'GERI_GIRINTI'
DOSYA_SONU = 'DOSYA_SONU'

_SAYI_RE = re.compile(
    r'^(?:0[xX][0-9a-fA-F_]+'
    r'|0[bB][01_]+'
    r'|0[oO][0-7_]+'
    r'|(?:\d[\d_]*(?:\.[\d_]*)?|\.[\d_]+)(?:[eE][+-]?\d[\d_]*)?[jJ]?)$'
)
_ISLEC_KARAKTERLERI = set('+-*/%=<>!&|^~@')
_NOKTALAMA_KARAKTERLERI = set('()[]{},:;.')
_BIRLESIK_ISLECLER = {
    '==', '!=', '<=', '>=', ':=', '**', '//', '+=', '-=', '*=', '/=', '%=',
    '->', '<<', '>>',
}
# Sekme genişliği: parsc ile aynı kabul (1 sekme = 4 boşluk).
_GIRINTI_ADIMI = 4


@dataclass(frozen=True)
class Token:
    """Kaynak aralığı taşıyan token."""

    tur: str
    metin: str
    satir: int
    sutun: int
    bitis_satiri: int
    bitis_sutun: int

    def __str__(self) -> str:
        return self.metin


def token_aciklamasi(token: Token) -> str:
    """Hata mesajlarında tokenı insan okunur biçimde gösterir."""
    if token.tur == DOSYA_SONU:
        return 'dosya sonu'
    if token.tur == YENI_SATIR:
        return 'satır sonu'
    if token.tur == GIRINTI:
        return 'girinti'
    if token.tur == GERI_GIRINTI:
        return 'geri girinti'
    return f"'{token.metin}'"


def _satir_baslangiclari(kaynak: str) -> List[int]:
    baslangiclar = [0]
    for i, karakter in enumerate(kaynak):
        if karakter == '\n':
            baslangiclar.append(i + 1)
    return baslangiclar


def _konum_bul(baslangiclar: List[int], konum: int) -> tuple[int, int]:
    satir = bisect.bisect_right(baslangiclar, konum)
    return satir, konum - baslangiclar[satir - 1] + 1


def _girinti_genisligi(satir_metni: str) -> int:
    genislik = 0
    for karakter in satir_metni:
        if karakter == ' ':
            genislik += 1
        elif karakter == '\t':
            genislik += _GIRINTI_ADIMI
        else:
            break
    return genislik


def _temel_tokenlar(kaynak: str) -> List[Token]:
    """Tokenizer çıktısını konumlu ve sınıflandırılmış tokenlara çevirir."""
    baslangiclar = _satir_baslangiclari(kaynak)
    konum = 0
    derinlik = 0
    tokenlar: List[Token] = []

    for ham_tur, metin in tokenize(kaynak):
        if not metin:
            continue
        if kaynak[konum:konum + len(metin)] != metin:
            bulunan = kaynak.find(metin, konum)
            if bulunan < 0:
                raise ParserHatasi(f'token akışı kaynakla uyuşmuyor: {metin!r}')
            konum = bulunan
        bas = konum
        son = konum + len(metin)
        konum = son
        satir, sutun = _konum_bul(baslangiclar, bas)
        bitis_satiri, bitis_sutun = _konum_bul(baslangiclar, son)

        if ham_tur == 'STR':
            tokenlar.append(Token(METIN, metin, satir, sutun, bitis_satiri, bitis_sutun))
        elif ham_tur == 'YORUM':
            tokenlar.append(Token(YORUM, metin, satir, sutun, bitis_satiri, bitis_sutun))
        elif ham_tur == 'ISIM':
            tokenlar.append(Token(ISIM, metin, satir, sutun, bitis_satiri, bitis_sutun))
        elif metin == '\n':
            if derinlik == 0:
                tokenlar.append(Token(YENI_SATIR, metin, satir, sutun, bitis_satiri, bitis_sutun))
        elif metin.isspace():
            continue
        elif metin in '([{':
            derinlik += 1
            tokenlar.append(Token(NOKTALAMA, metin, satir, sutun, bitis_satiri, bitis_sutun))
        elif metin in ')]}':
            if derinlik > 0:
                derinlik -= 1
            tokenlar.append(Token(NOKTALAMA, metin, satir, sutun, bitis_satiri, bitis_sutun))
        elif _SAYI_RE.match(metin):
            if metin.startswith('.') and len(metin) > 1 and metin[1] == '_':
                # '.__init__' gibi: mevcut sayı regex'i '.__' parçasını
                # yakalıyor; nokta ve tanımlayıcı olarak ayır.
                tokenlar.append(Token(
                    NOKTALAMA, '.', satir, sutun, satir, sutun + 1))
                tokenlar.append(Token(
                    ISIM, metin[1:], satir, sutun + 1, bitis_satiri, bitis_sutun))
            else:
                tokenlar.append(Token(
                    SAYI, metin, satir, sutun, bitis_satiri, bitis_sutun))
        elif metin[0] in _ISLEC_KARAKTERLERI:
            tokenlar.append(Token(ISLEC, metin, satir, sutun, bitis_satiri, bitis_sutun))
        elif metin[0] in _NOKTALAMA_KARAKTERLERI:
            tokenlar.append(Token(NOKTALAMA, metin, satir, sutun, bitis_satiri, bitis_sutun))
        else:
            raise ParserHatasi(f'tanınmayan karakter: {metin!r}', satir, sutun)
    return tokenlar


def _islecleri_birlestir(tokenlar: List[Token]) -> List[Token]:
    """Bitişik işleçleri (ör. '=' '=' ya da ':' '=') tek tokenda birleştirir."""
    sonuc: List[Token] = []
    i = 0
    while i < len(tokenlar):
        t = tokenlar[i]
        if i + 1 < len(tokenlar):
            u = tokenlar[i + 1]
            birlesik = t.metin + u.metin
            if (birlesik in _BIRLESIK_ISLECLER
                    and t.tur in (ISLEC, NOKTALAMA)
                    and u.tur == ISLEC
                    and u.satir == t.bitis_satiri
                    and u.sutun == t.bitis_sutun):
                sonuc.append(Token(
                    ISLEC, birlesik,
                    t.satir, t.sutun, u.bitis_satiri, u.bitis_sutun))
                i += 2
                continue
        sonuc.append(t)
        i += 1
    return sonuc


def _girintileri_ekle(tokenlar: List[Token], kaynak: str) -> List[Token]:
    """Satır başlarına GIRINTI/GERI_GIRINTI ekler ve DOSYA_SONU üretir."""
    satirlar = kaynak.split('\n')
    sonuc: List[Token] = []
    yigin = [0]
    satir_basi = True

    for t in tokenlar:
        if t.tur == YENI_SATIR:
            sonuc.append(t)
            satir_basi = True
            continue
        if t.tur == YORUM:
            sonuc.append(t)
            continue
        if satir_basi:
            satir_basi = False
            genislik = _girinti_genisligi(satirlar[t.satir - 1])
            if genislik > yigin[-1]:
                yigin.append(genislik)
                sonuc.append(Token(GIRINTI, '', t.satir, t.sutun, t.satir, t.sutun))
            else:
                while genislik < yigin[-1]:
                    yigin.pop()
                    sonuc.append(Token(GERI_GIRINTI, '', t.satir, t.sutun, t.satir, t.sutun))
                if genislik != yigin[-1]:
                    raise ParserHatasi('tutarsız girinti', t.satir, t.sutun)
        sonuc.append(t)

    son = tokenlar[-1] if tokenlar else Token(DOSYA_SONU, '', 1, 1, 1, 1)
    while len(yigin) > 1:
        yigin.pop()
        sonuc.append(Token(
            GERI_GIRINTI, '',
            son.bitis_satiri, son.bitis_sutun, son.bitis_satiri, son.bitis_sutun))
    sonuc.append(Token(
        DOSYA_SONU, '',
        son.bitis_satiri, son.bitis_sutun, son.bitis_satiri, son.bitis_sutun))
    return sonuc


def _isimleri_birlestir(tokenlar: List[Token]) -> List[Token]:
    """Bitişik ISIM parçalarını birleştirir (ör. '__' + 'init__' → '__init__')."""
    sonuc: List[Token] = []
    for t in tokenlar:
        if (sonuc and t.tur == ISIM and sonuc[-1].tur == ISIM
                and t.satir == sonuc[-1].bitis_satiri
                and t.sutun == sonuc[-1].bitis_sutun):
            onceki = sonuc.pop()
            sonuc.append(Token(
                ISIM, onceki.metin + t.metin,
                onceki.satir, onceki.sutun, t.bitis_satiri, t.bitis_sutun))
        else:
            sonuc.append(t)
    return sonuc


def tokenlestir(kaynak: str) -> List[Token]:
    """PARS kaynağını konumlu token listesine çevirir."""
    if kaynak.startswith('\ufeff'):
        kaynak = kaynak[1:]
    temel = _temel_tokenlar(kaynak)
    temel = _isimleri_birlestir(temel)
    temel = _islecleri_birlestir(temel)
    return _girintileri_ekle(temel, kaynak)


__all__ = [
    'Token',
    'tokenlestir',
    'token_aciklamasi',
    'ISIM',
    'SAYI',
    'METIN',
    'ISLEC',
    'NOKTALAMA',
    'YORUM',
    'YENI_SATIR',
    'GIRINTI',
    'GERI_GIRINTI',
    'DOSYA_SONU',
]
