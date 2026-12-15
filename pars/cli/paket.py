"""
PARS Paket Yöneticisi (parskur)
-------------------------------
`pip` yerine kullanılan Türkçe paket yönetim arayüzü.

Kullanım:
  parskur yükle requests numpy
  parskur kaldır requests
  parskur güncelle requests
  parskur listele
  parskur göster requests
  parskur dışa gereksinimler.txt
  parskur içe gereksinimler.txt

Bu araç Python paketlerini yönetir; arka planda `python -m pip` kullanır.
Kullanıcıya her zaman PARS markalı, Türkçe çıktı verir.
"""

import argparse
import os
import re
import subprocess
import sys
from typing import Iterable, List, Optional
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import urlopen

from pars import __version__
from pars.cekirdek import kodlama

PROGRAM = 'parskur'

_INDEKS_ENV = 'PARS_INDEKS_URL'
_EK_INDEKS_ENV = 'PARS_INDEKS_EK_URL'

_YUKLE = 'yükle'
_KALDIR = 'kaldır'
_GUNCELLE = 'güncelle'
_LISTELE = 'listele'
_GOSTER = 'göster'
_DISA = 'dışa'
_ICE = 'içe'
_ARA = 'ara'


def indeks_ayarlari(indeks: Optional[str] = None,
                    ek_indeks: Optional[str] = None) -> List[str]:
    """Açık argüman veya ortam değişkeninden pip indeks seçenekleri üret."""
    indeks = indeks or os.environ.get(_INDEKS_ENV)
    ek_indeks = ek_indeks or os.environ.get(_EK_INDEKS_ENV)
    secenekler: List[str] = []
    if indeks:
        secenekler += ['--index-url', indeks]
        # Yerel HTTP depoları pip tarafından "güvensiz" sayılır; açıkça izin ver.
        parca = urlparse(indeks)
        if parca.scheme == 'http' and parca.hostname:
            secenekler += ['--trusted-host', parca.hostname]
    if ek_indeks:
        secenekler += ['--extra-index-url', ek_indeks]
    return secenekler


def _depo_adresi(indeks: str) -> str:
    """Basit indeks adresinden (…/simple/) yükleme (depo) adresini üret."""
    adres = indeks.rstrip('/')
    if adres.endswith('/simple'):
        adres = adres[:-len('/simple')]
    return adres


def _pip_calistir(argumanlar: List[str]) -> int:
    """pip'i alt süreç olarak çalıştır ve dönüş kodunu ver."""
    komut = [sys.executable, '-m', 'pip'] + argumanlar
    try:
        return subprocess.call(komut)
    except FileNotFoundError:
        print('Hata: pip bulunamadı. Python kurulumunuzu kontrol edin.',
              file=sys.stderr)
        return 1


def paket_yukle(*paketler: str, gereksinim: Optional[str] = None,
                sessiz: bool = False, indeks: Optional[str] = None,
                ek_indeks: Optional[str] = None) -> bool:
    """Paket(ler)i yükle. Başarılıysa True döndür."""
    if not paketler and not gereksinim:
        print('Hata: yüklenecek paket belirtilmedi.', file=sys.stderr)
        return False

    argumanlar = ['install'] + indeks_ayarlari(indeks, ek_indeks)
    if sessiz:
        argumanlar.append('--quiet')
    if gereksinim:
        argumanlar += ['-r', gereksinim]
    argumanlar += list(paketler)

    etiket = ', '.join(paketler) if paketler else gereksinim
    print(f'▶  PARS paketi yükleniyor: {etiket}')
    kod = _pip_calistir(argumanlar)
    if kod == 0:
        print('✓  Paket yükleme tamamlandı.')
        return True
    print('✗  Paket yüklenemedi.', file=sys.stderr)
    return False


def paket_kaldir(*paketler: str) -> bool:
    if not paketler:
        print('Hata: kaldırılacak paket belirtilmedi.', file=sys.stderr)
        return False
    print(f'▶  PARS paketi kaldırılıyor: {", ".join(paketler)}')
    kod = _pip_calistir(['uninstall', '-y', *paketler])
    if kod == 0:
        print('✓  Paket kaldırma tamamlandı.')
        return True
    print('✗  Paket kaldırılamadı.', file=sys.stderr)
    return False


def paket_guncelle(*paketler: str, indeks: Optional[str] = None,
                   ek_indeks: Optional[str] = None) -> bool:
    hedef = list(paketler) if paketler else ['--all']
    print(f'▶  PARS paketi güncelleniyor: {", ".join(hedef)}')
    kod = _pip_calistir(['install', '--upgrade',
                         *indeks_ayarlari(indeks, ek_indeks), *hedef])
    if kod == 0:
        print('✓  Güncelleme tamamlandı.')
        return True
    print('✗  Güncelleme başarısız.', file=sys.stderr)
    return False


def paket_listele(eski: bool = False) -> int:
    argumanlar = ['list', '--outdated'] if eski else ['list']
    return _pip_calistir(argumanlar)


def paket_goster(paket: str) -> int:
    return _pip_calistir(['show', paket])


def paket_disa(dosya: Optional[str] = None) -> int:
    if dosya:
        try:
            with open(dosya, 'w', encoding='utf-8') as f:
                return subprocess.call(
                    [sys.executable, '-m', 'pip', 'freeze'], stdout=f)
        except OSError as e:
            print(f'Hata: {e}', file=sys.stderr)
            return 1
    return _pip_calistir(['freeze'])


def paket_ice(dosya: str) -> bool:
    return paket_yukle(gereksinim=dosya)


def _paket_normal(ad: str) -> str:
    """PEP 503 paket adı normalizasyonu."""
    return re.sub(r'[-_.]+', '-', ad.strip().lower())


def _indekste_ara(terim: str, indeks: str) -> int:
    """PEP 503 indeks kökünde paket adı ara."""
    try:
        with urlopen(indeks, timeout=10) as yanit:
            html = yanit.read().decode('utf-8', 'replace')
    except (URLError, OSError) as e:
        print(f'Hata: indeks erişilemedi ({e}).', file=sys.stderr)
        return 1

    adlar = sorted({
        _paket_normal(m.group(1))
        for m in re.finditer(r'<a [^>]*>([^<]+)</a>', html)
    })
    terim = _paket_normal(terim)
    bulunan = [ad for ad in adlar if terim in ad]
    if bulunan:
        print(f'"{indeks}" içinde {len(bulunan)} paket bulundu:')
        for ad in bulunan:
            print(f'  {ad}')
    else:
        print(f'İndekste "{terim}" ile eşleşen paket yok.')
    return 0


def paket_ara(terim: str, indeks: Optional[str] = None) -> int:
    """Paket ara: önce ayarlı indekste, yoksa yüklü paketlerde."""
    indeks = indeks or os.environ.get(_INDEKS_ENV)
    if indeks:
        return _indekste_ara(terim, indeks)

    try:
        sonuc = subprocess.run(
            [sys.executable, '-m', 'pip', 'list'],
            capture_output=True, text=True, check=False)
    except OSError as e:
        print(f'Hata: {e}', file=sys.stderr)
        return 1

    terim = terim.lower()
    bulunan = [satir for satir in sonuc.stdout.splitlines()
               if terim in satir.lower()]
    if bulunan:
        print('\n'.join(bulunan))
    else:
        print(f'Yüklü paketler arasında "{terim}" bulunamadı.')
    return 0


def paket_yayinla(*dosyalar: str, indeks: Optional[str] = None) -> bool:
    """Paket dosyalarını (twine ile) PARS paket deposuna yükle."""
    indeks = indeks or os.environ.get(_INDEKS_ENV)
    if not indeks:
        print(f'Hata: depo adresi yok. --indeks veya {_INDEKS_ENV} kullanın.',
              file=sys.stderr)
        return False
    if not dosyalar:
        print('Hata: yayınlanacak dosya belirtilmedi (örn. dist/*.whl).',
              file=sys.stderr)
        return False

    depo = _depo_adresi(indeks)
    komut = [sys.executable, '-m', 'twine', 'upload',
             '--repository-url', depo]
    kullanici = os.environ.get('PARS_DEPO_KULLANICI')
    sifre = os.environ.get('PARS_DEPO_SIFRE')
    if kullanici:
        komut += ['--username', kullanici]
    if sifre:
        komut += ['--password', sifre]
    komut += list(dosyalar)

    print(f'▶  Paket yayınlanıyor: {depo}')
    try:
        kod = subprocess.call(komut)
    except FileNotFoundError:
        print('Hata: Python bulunamadı.', file=sys.stderr)
        return False
    if kod == 0:
        print('✓  Paket yayınlandı.')
        return True
    print('✗  Yayınlama başarısız (twine kurulu mu?).', file=sys.stderr)
    return False


def paket_indeks_bilgi() -> int:
    """Etkin paket indeksi ayarlarını göster ve erişimi dene."""
    indeks = os.environ.get(_INDEKS_ENV)
    ek = os.environ.get(_EK_INDEKS_ENV)
    print(f'PARS paket indeksi : {indeks or "(tanımlı değil)"}')
    print(f'Ek indeks          : {ek or "(tanımlı değil)"}')
    if not indeks:
        print(f'İpucu: {_INDEKS_ENV} ortam değişkenini ayarlayın.')
        return 0
    try:
        with urlopen(indeks, timeout=5) as yanit:
            print(f'Durum              : erişilebilir '
                  f'(HTTP {yanit.getcode()})')
    except (URLError, OSError) as e:
        print(f'Durum              : erişilemiyor ({e})', file=sys.stderr)
        return 1
    return 0


def _arguman_ayristirici() -> argparse.ArgumentParser:
    ay = argparse.ArgumentParser(
        prog=PROGRAM,
        description='PARS Paket Yöneticisi — pip yerine parskur',
    )
    ay.add_argument('--surum', '--sürüm', '--version', action='version',
                    version=f'{PROGRAM} (PARS {__version__})')
    ay.add_argument('--yardım', '--yardim', action='help', help='Yardımı göster')

    alt = ay.add_subparsers(dest='komut')

    p = alt.add_parser('yükle', aliases=['yukle', 'kur'])
    p.add_argument('paketler', nargs='*')
    p.add_argument('-r', '--gereksinim', default=None)
    p.add_argument('--sessiz', action='store_true')
    p.add_argument('--indeks', default=None,
                   help=f'Paket indeksi URL ({_INDEKS_ENV})')
    p.add_argument('--ek-indeks', default=None,
                   help=f'Ek paket indeksi URL ({_EK_INDEKS_ENV})')

    p = alt.add_parser('kaldır', aliases=['kaldir', 'sil'])
    p.add_argument('paketler', nargs='+')

    p = alt.add_parser('güncelle', aliases=['guncelle', 'yenile'])
    p.add_argument('paketler', nargs='*')
    p.add_argument('--indeks', default=None,
                   help=f'Paket indeksi URL ({_INDEKS_ENV})')
    p.add_argument('--ek-indeks', default=None,
                   help=f'Ek paket indeksi URL ({_EK_INDEKS_ENV})')

    p = alt.add_parser('yayınla', aliases=['yayinla', 'gonder'])
    p.add_argument('dosyalar', nargs='+')
    p.add_argument('--indeks', default=None,
                   help=f'Paket deposu URL ({_INDEKS_ENV})')

    alt.add_parser('indeks', aliases=['depo', 'indeks-bilgi'])

    p = alt.add_parser('listele', aliases=['liste'])
    p.add_argument('--eski', action='store_true')

    p = alt.add_parser('göster', aliases=['goster', 'bilgi'])
    p.add_argument('paket')

    p = alt.add_parser('dışa', aliases=['disa', 'dondur'])
    p.add_argument('dosya', nargs='?', default=None)

    p = alt.add_parser('içe', aliases=['ice'])
    p.add_argument('dosya')

    p = alt.add_parser('ara', aliases=['search'])
    p.add_argument('terim')
    p.add_argument('--indeks', default=None,
                   help=f'Paket indeksi URL ({_INDEKS_ENV})')

    return ay


def main(argv: Optional[Iterable[str]] = None) -> int:
    """parskur giriş noktası."""
    kodlama.ortami_utf8_yap()
    ay = _arguman_ayristirici()
    secenekler = ay.parse_args(list(argv) if argv is not None else None)

    if not secenekler.komut:
        ay.print_help()
        return 0

    komut = secenekler.komut
    if komut in ('yükle', 'yukle', 'kur'):
        basarili = paket_yukle(
            *secenekler.paketler,
            gereksinim=secenekler.gereksinim,
            sessiz=secenekler.sessiz,
            indeks=secenekler.indeks,
            ek_indeks=secenekler.ek_indeks,
        )
        return 0 if basarili else 1
    if komut in ('kaldır', 'kaldir', 'sil'):
        return 0 if paket_kaldir(*secenekler.paketler) else 1
    if komut in ('güncelle', 'guncelle', 'yenile'):
        return 0 if paket_guncelle(
            *secenekler.paketler,
            indeks=secenekler.indeks,
            ek_indeks=secenekler.ek_indeks,
        ) else 1
    if komut in ('yayınla', 'yayinla', 'gonder'):
        return 0 if paket_yayinla(
            *secenekler.dosyalar, indeks=secenekler.indeks) else 1
    if komut in ('indeks', 'depo', 'indeks-bilgi'):
        return paket_indeks_bilgi()
    if komut in ('listele', 'liste'):
        return paket_listele(eski=secenekler.eski)
    if komut in ('göster', 'goster', 'bilgi'):
        return paket_goster(secenekler.paket)
    if komut in ('dışa', 'disa', 'dondur'):
        return paket_disa(secenekler.dosya)
    if komut in ('içe', 'ice'):
        return 0 if paket_ice(secenekler.dosya) else 1
    if komut in ('ara', 'search'):
        return paket_ara(secenekler.terim, indeks=secenekler.indeks)

    ay.print_help()
    return 1


if __name__ == '__main__':
    sys.exit(main())
