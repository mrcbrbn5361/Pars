"""PARS 9-devri sürüm hesaplama motoru.

Kural: MAJOR basamağı sınırsızdır; MINOR ve PATCH yalnızca 0–9 arasındadır.
PATCH 9'dan sonra MINOR bir artar ve PATCH sıfırlanır; MINOR da 9'daysa
MAJOR bir artar ve MINOR/PATCH sıfırlanır.

Örnekler:
    1.0.5 → 1.0.6    1.0.9 → 1.1.0    1.9.9 → 2.0.0
    9.9.9 → 10.0.0   99.9.9 → 100.0.0

Doğrudan çalıştırma:
    python -m tools.pars_autopilot.versioning 1.0.5
    python -m tools.pars_autopilot.versioning --dogrula 1.0.9
    python -m tools.pars_autopilot.versioning --yardim
"""

from __future__ import annotations

import argparse
import re
import sys
from typing import Union

__all__ = [
    'ayristir',
    'gecerli_mi',
    'bicimle',
    'sonraki_surum',
    'sonraki_surum_metni',
]

_SURUM_DUZENI = re.compile(r'^(0|[1-9][0-9]*)\.([0-9])\.([0-9])$')

Surum = tuple[int, int, int]
SurumGirdisi = Union[str, Surum]


def ayristir(metin: str) -> Surum:
    """Sürüm metnini katı doğrulayarak ``(major, minor, patch)`` demetine çevirir.

    Geçerli biçim ``MAJOR.MINOR.PATCH`` şeklindedir: MAJOR önde sıfırsız
    sıfır veya pozitif tam sayı, MINOR ve PATCH tek basamaklı (0–9) rakamdır.
    Boşluk, ``v`` öneki, negatif işaret ve fazla basamak kabul edilmez.

    Raises:
        ValueError: Metin katı sürüm düzenine uymuyorsa.
    """
    if not isinstance(metin, str):
        raise ValueError(f'Sürüm metni str olmalıdır: {metin!r}')
    eslesme = _SURUM_DUZENI.fullmatch(metin)
    if eslesme is None:
        raise ValueError(
            f'Geçersiz sürüm: {metin!r} '
            '(beklenen: MAJOR.MINOR.PATCH; MAJOR önde sıfırsız, MINOR/PATCH 0-9)'
        )
    return (int(eslesme.group(1)), int(eslesme.group(2)), int(eslesme.group(3)))


def gecerli_mi(metin: str) -> bool:
    """Sürüm metninin 9-devri kuralına uygunluğunu doğrular."""
    try:
        ayristir(metin)
    except ValueError:
        return False
    return True


def bicimle(surum: Surum) -> str:
    """``(major, minor, patch)`` demetini sürüm metnine dönüştürür.

    Raises:
        ValueError: Basamaklar geçersizse veya MINOR/PATCH 0–9 aralığında değilse.
    """
    if not isinstance(surum, tuple) or len(surum) != 3:
        raise ValueError(f'Sürüm üç basamaklı demet olmalıdır: {surum!r}')
    major, minor, patch = surum
    for basamak in (major, minor, patch):
        if isinstance(basamak, bool) or not isinstance(basamak, int):
            raise ValueError(f'Sürüm basamakları tam sayı olmalıdır: {surum!r}')
    if major < 0 or not (0 <= minor <= 9) or not (0 <= patch <= 9):
        raise ValueError(
            f'Geçersiz sürüm basamakları: {surum!r} '
            '(MAJOR >= 0, MINOR ve PATCH 0-9)'
        )
    return f'{major}.{minor}.{patch}'


def sonraki_surum(surum: SurumGirdisi) -> Surum:
    """9-devri kuralına göre bir sonraki sürüm demetini hesaplar.

    Args:
        surum: ``'1.0.5'`` biçiminde metin veya doğrulanmış üçlü demet.

    Returns:
        Bir sonraki ``(major, minor, patch)`` demeti.
    """
    if isinstance(surum, str):
        major, minor, patch = ayristir(surum)
    else:
        major, minor, patch = ayristir(bicimle(surum))

    if patch < 9:
        return (major, minor, patch + 1)
    if minor < 9:
        return (major, minor + 1, 0)
    return (major + 1, 0, 0)


def sonraki_surum_metni(metin: str) -> str:
    """Sürüm metninden bir sonraki sürüm metnini üretir."""
    return bicimle(sonraki_surum(ayristir(metin)))


class _TurkceArgumanParser(argparse.ArgumentParser):
    """Kullanım hatalarında çıkış kodu 1 döndüren yardımcı ayrıştırıcı."""

    def error(self, message: str) -> None:  # type: ignore[override]
        self.print_usage(sys.stderr)
        sys.stderr.write(f'Hata: {message}\n')
        raise SystemExit(1)


def _akisi_koru() -> None:
    """Konsol kodlaması ne olursa olsun güvenli UTF-8 çıktısı sağlar."""
    for akis in (sys.stdout, sys.stderr):
        reconfigure = getattr(akis, 'reconfigure', None)
        if callable(reconfigure):
            try:
                reconfigure(encoding='utf-8', errors='replace')
            except (OSError, ValueError):
                pass


def _ana(argv: list[str] | None = None) -> int:
    """Komut satırı arayüzü; başarıda 0, kullanım/veri hatasında 1 döner."""
    _akisi_koru()
    parser = _TurkceArgumanParser(
        prog='python -m tools.pars_autopilot.versioning',
        description='PARS 9-devri sürüm motoru.',
        add_help=False,
    )
    parser.add_argument('--yardim', '-h', action='help',
                        help='Bu yardım metnini gösterir ve çıkar.')
    parser.add_argument('--dogrula', metavar='SURUM',
                        help='Sürümü doğrular; geçerliyse 0, geçersizse 1 döner.')
    parser.add_argument('surum', nargs='?',
                        help='Bir sonraki sürümü hesaplanacak sürüm (örn. 1.0.5).')

    args = parser.parse_args(argv)
    if args.dogrula is not None:
        try:
            ayristir(args.dogrula)
        except ValueError as hata:
            sys.stderr.write(f'Geçersiz sürüm: {hata}\n')
            return 1
        sys.stdout.write(f'Geçerli sürüm: {args.dogrula}\n')
        return 0

    if args.surum is None:
        parser.error('Bir sürüm metni veya --dogrula seçeneği verilmelidir.')

    try:
        sys.stdout.write(sonraki_surum_metni(args.surum) + '\n')
    except ValueError as hata:
        sys.stderr.write(f'Hata: {hata}\n')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(_ana())
