"""Gölge AST parser'ının Türkçe, kaynak konumlu hata tipi."""

from __future__ import annotations


class ParserHatasi(Exception):
    """PARS kaynağında yakalanan sözdizimi hatası.

    Mesaj her zaman Türkçedir; satır/sütun bilinirse mesaja eklenir.
    """

    def __init__(
        self,
        mesaj: str,
        satir: int | None = None,
        sutun: int | None = None,
    ) -> None:
        self.mesaj = mesaj
        self.satir = satir
        self.sutun = sutun
        yer = ''
        if satir is not None:
            yer = f'satır {satir}'
            if sutun is not None:
                yer += f', sütun {sutun}'
            yer += ': '
        super().__init__(yer + mesaj)


__all__ = ['ParserHatasi']
