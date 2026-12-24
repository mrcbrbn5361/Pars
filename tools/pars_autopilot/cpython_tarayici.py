"""CPython 3.0–3.15 kaynak tabanlı API kataloğu tarayıcısı.

CPython'ın resmî final kaynak arşivlerini (``python.org/ftp/python``) indirir,
güvenli biçimde çıkarır ve her sürüm için şu kaynakları tarar:

* ``Doc/library/*.rst`` (+ 3.15'te ``Doc/builtins/*.rst``) RST yönergeleri:
  modül, fonksiyon, sınıf, istisna, metot, veri.
* ``Doc/library/functions.rst``, ``stdtypes.rst``, ``exceptions.rst``,
  ``constants.rst`` yerleşik API'leri.
* ``Grammar/Grammar`` (3.0–3.8) veya ``Grammar/python.gram`` (3.9–3.15):
  gramer kuralları, anahtar kelimeler, operatörler ve ayraçlar.
* ``Parser/Python.asdl``: AST düğüm adları.
* ``Lib/*.py``: belgelenmiş modüllerin Python kaynaklarını ``ast`` ile tarar;
  çalışan yorumlayıcı (3.12) ayrıştıramadığı sözdizimlerinde regex yedeği
  kullanır.

Yalnızca standart kütüphane kullanılır; Python 3.10+ uyumludur. İndirilen
arşivler ve çıkarılan ağaçlar depo dışında (varsayılan
``D:\\tmp\\cpython-kaynak``) tutulur.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import shutil
import tarfile
import tempfile
import tokenize
import urllib.error
import urllib.request
import warnings
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterator

from . import state

__all__ = [
    'KATALOG_DOSYA_ADI',
    'KatalogHatasi',
    'SURUMLER',
    'CPYTHON_DAGLARI',
    'kaynak_dizini',
    'kaynaklari_indir',
    'tarama_yap',
    'katalog_uret',
    'katalog_uret_ve_yaz',
    'katalog_oku',
    'katalog_yaz',
    'katalog_dogrula',
    'katalog_ozet_metni',
    'pypi_sayilari_getir',
]

KATALOG_DOSYA_ADI = 'PYTHON_KATALOGU.json'
SEMASI_SURUMU = 1

#: Taranan CPython dalları ve her dalın son final sürümü (dal, sürüm).
CPYTHON_DAGLARI: tuple[tuple[str, str], ...] = (
    ('3.0', '3.0.1'),
    ('3.1', '3.1.5'),
    ('3.2', '3.2.6'),
    ('3.3', '3.3.7'),
    ('3.4', '3.4.10'),
    ('3.5', '3.5.10'),
    ('3.6', '3.6.15'),
    ('3.7', '3.7.17'),
    ('3.8', '3.8.20'),
    ('3.9', '3.9.25'),
    ('3.10', '3.10.22'),
    ('3.11', '3.11.18'),
    ('3.12', '3.12.16'),
    ('3.13', '3.13.18'),
    ('3.14', '3.14.11'),
    ('3.15', '3.15.3'),
)

SURUMLER: tuple[str, ...] = tuple(dal for dal, _surum in CPYTHON_DAGLARI)

#: Katalogdaki kimlik kategorileri (sıralı).
KATEGORILER: tuple[str, ...] = (
    'ast:node',
    'builtins:constant',
    'builtins:exception',
    'builtins:function',
    'builtins:type',
    'module:class',
    'module:class.method',
    'module:data',
    'module:function',
    'syntax:grammar_rule',
    'syntax:keyword',
    'syntax:operator',
)

_URL_SABLONU = 'https://www.python.org/ftp/python/{surum}/Python-{surum}.tgz'
_PYPI_URL = 'https://pypi.org/'
_PYPI_NOT = (
    'PyPI depo geneli canlı sayılardır; 3.0–3.15 uyumlu paket sayısı DEĞİLDİR '
    've Python özellik toplamına eklenemez.'
)

_AYRACLAR = frozenset({'(', ')', '[', ']', '{', '}', ',', ':', ';', '.'})
_OPERATOR_KARAKTERLERI = r'[+\-*/%@&|^~<>=!:]'
_BUILTINS_DOSYALARI = frozenset({
    'functions.rst', 'stdtypes.rst', 'exceptions.rst', 'constants.rst', 'builtins.rst',
})
_LIB_ATLANAN_KLASORLER = frozenset({
    'test', 'tests', 'idle_test', 'turtledemo', 'site-packages', '__pycache__',
})

_YONERGE_RE = re.compile(
    r'^(?P<girinti>[ \t]*)\.\.\s+(?P<tur>[A-Za-z][A-Za-z ]*?)::\s*(?P<arg>.*)$',
    re.MULTILINE,
)
_AD_RE = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)')
_SATIR_ADI_RE = re.compile(r'^(?:async\s+)?def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(')
_SATIR_SINIF_RE = re.compile(r'^class\s+([A-Za-z_][A-Za-z0-9_]*)')
_ASDL_TANIM_RE = re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$')
_GERI_ANAHTAR_KELIMELER = {'function', 'async function'}
_GERI_SINIFLAR = {'class', 'exception'}
_GERI_METOTLAR = {'method', 'async method', 'classmethod', 'staticmethod', 'static method'}
_GERI_VERILER = {'data'}


class KatalogHatasi(state.DurumHatasi):
    """Katalog indirme, tarama veya doğrulama hatası."""


# ---------------------------------------------------------------------------
# Genel yardımcılar
# ---------------------------------------------------------------------------

def _simdi_iso() -> str:
    return state._simdi_iso()


def _sha256(dosya: Path) -> str:
    ozet = hashlib.sha256()
    with dosya.open('rb') as akis:
        while True:
            parca = akis.read(1024 * 1024)
            if not parca:
                break
            ozet.update(parca)
    return ozet.hexdigest()


def _atomik_yaz(yol: Path, icerik: str) -> None:
    """İçeriği UTF-8/LF olarak aynı dizinde geçici dosya + os.replace ile yazar."""
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode='w',
            encoding='utf-8',
            newline='\n',
            dir=str(yol.parent),
            prefix=f'.{yol.stem}.',
            suffix='.tmp',
            delete=False,
        ) as dosya:
            gecici = dosya.name
            dosya.write(icerik)
            dosya.flush()
            os.fsync(dosya.fileno())
        os.replace(gecici, yol)
        gecici = None
    except OSError as hata:
        raise KatalogHatasi(f'Dosya yazılamadı ({yol}): {hata}') from hata
    finally:
        if gecici is not None:
            try:
                os.unlink(gecici)
            except OSError:
                pass


def _json_metni(veri: Any) -> str:
    return json.dumps(veri, ensure_ascii=False, indent=2, sort_keys=True) + '\n'


def _kategori_bul(kimlik: str) -> str:
    for kategori in sorted(KATEGORILER, key=len, reverse=True):
        if kimlik.startswith(kategori + ':'):
            return kategori
    raise KatalogHatasi(f'Bilinmeyen API kimliği kategorisi: {kimlik!r}')


# ---------------------------------------------------------------------------
# Kaynak dizini, indirme, güvenli çıkarma
# ---------------------------------------------------------------------------

def kaynak_dizini() -> Path:
    """Kaynak arşivlerinin tutulduğu dizini döndürür.

    ``PARS_CPYTHON_KAYNAK`` ortam değişkeni tanımlıysa o yol kullanılır.
    Windows'ta açıkça ``D:\\tmp\\cpython-kaynak``; diğer platformlarda
    ``tempfile.gettempdir()/cpython-kaynak``.
    """
    ortam = os.environ.get('PARS_CPYTHON_KAYNAK', '').strip()
    if ortam:
        return Path(ortam).expanduser()
    if os.name == 'nt':
        return Path('D:/tmp/cpython-kaynak')
    return Path(tempfile.gettempdir()) / 'cpython-kaynak'


def _arsiv_yolu(surum: str, dizin: Path) -> Path:
    return dizin / 'arsivler' / f'Python-{surum}.tgz'


def _agac_yolu(surum: str, dizin: Path) -> Path:
    return dizin / 'agaclar' / f'Python-{surum}'


def _meta_yolu(dizin: Path) -> Path:
    return dizin / 'kaynak_meta.json'


def _meta_oku(dizin: Path) -> dict[str, Any]:
    yol = _meta_yolu(dizin)
    if not yol.is_file():
        return {}
    try:
        veri = json.loads(yol.read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {}
    return veri if isinstance(veri, dict) else {}


def _meta_yaz(dizin: Path, meta: dict[str, Any]) -> None:
    _atomik_yaz(_meta_yolu(dizin), _json_metni(meta))


def _url(surum: str) -> str:
    return _URL_SABLONU.format(surum=surum)


def _guvenli_cikar(arsiv: Path, hedef_dizin: Path) -> None:
    """Tar arşivini path traversal/symlink kontrolüyle güvenli biçimde çıkarır."""
    hedef_dizin.mkdir(parents=True, exist_ok=True)
    hedef_kok = hedef_dizin.resolve()
    try:
        with tarfile.open(arsiv, mode='r:gz') as tar:
            for uye in tar:
                ad = PurePosixPath(uye.name)
                if ad.is_absolute() or '..' in ad.parts:
                    raise KatalogHatasi(
                        f'Güvensiz arşiv yolu ({arsiv.name}): {uye.name!r}'
                    )
                if ad.parts and ':' in ad.parts[0]:
                    raise KatalogHatasi(
                        f'Güvensiz arşiv yolu ({arsiv.name}): {uye.name!r}'
                    )
                if not ad.parts:
                    continue
                hedef = hedef_kok.joinpath(*ad.parts).resolve()
                try:
                    ortak = os.path.commonpath([str(hedef_kok), str(hedef)])
                except ValueError as hata:
                    raise KatalogHatasi(
                        f'Arşiv yolu hedef dizin dışında ({arsiv.name}): {uye.name!r}'
                    ) from hata
                if ortak != str(hedef_kok):
                    raise KatalogHatasi(
                        f'Arşiv yolu hedef dizin dışında ({arsiv.name}): {uye.name!r}'
                    )
                if uye.isdir():
                    hedef.mkdir(parents=True, exist_ok=True)
                    continue
                if not uye.isfile():
                    # Bağlantı/aygıt öğeleri çıkarılmaz (CPython arşivlerinde yoktur).
                    continue
                hedef.parent.mkdir(parents=True, exist_ok=True)
                kaynak = tar.extractfile(uye)
                if kaynak is None:
                    continue
                try:
                    with kaynak, hedef.open('wb') as cikti:
                        while True:
                            parca = kaynak.read(1024 * 1024)
                            if not parca:
                                break
                            cikti.write(parca)
                finally:
                    kaynak.close()
    except tarfile.TarError as hata:
        raise KatalogHatasi(f'Arşiv açılamadı ({arsiv}): {hata}') from hata
    except OSError as hata:
        raise KatalogHatasi(f'Arşiv çıkarılamadı ({arsiv}): {hata}') from hata


def _arsiv_indir(url: str, hedef: Path, zaman_asimi: int = 120) -> None:
    hedef.parent.mkdir(parents=True, exist_ok=True)
    gecici = hedef.with_name(hedef.name + '.part')
    istek = urllib.request.Request(url, headers={'User-Agent': 'PARS-otopilot-katalog/1.0'})
    try:
        with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
            with gecici.open('wb') as cikti:
                while True:
                    parca = yanit.read(1024 * 1024)
                    if not parca:
                        break
                    cikti.write(parca)
        os.replace(gecici, hedef)
    except (urllib.error.URLError, OSError, ValueError) as hata:
        try:
            if gecici.exists():
                gecici.unlink()
        except OSError:
            pass
        raise KatalogHatasi(f'İndirme başarısız ({url}): {hata}') from hata


def kaynaklari_indir(
    dizin: Path | None = None,
    yazdir: Callable[[str], None] | None = None,
) -> list[dict[str, Any]]:
    """Tüm CPython arşivlerini indirir, doğrular ve güvenli biçimde çıkarır.

    Kayıtlı SHA256'sı tutan arşiv yeniden indirilmez. Başarısızlıkta
    ``KatalogHatasi`` yükselir; başka bir sürüme sessizce geçilmez.
    """
    kok = dizin if dizin is not None else kaynak_dizini()
    meta = _meta_oku(kok)
    meta_degisti = False
    sonuc: list[dict[str, Any]] = []

    for dal, surum in CPYTHON_DAGLARI:
        url = _url(surum)
        arsiv = _arsiv_yolu(surum, kok)
        agac = _agac_yolu(surum, kok)
        kayit = meta.get(surum)
        if not isinstance(kayit, dict):
            kayit = None

        if arsiv.is_file():
            boyut = arsiv.stat().st_size
            ozet = _sha256(arsiv)
            if kayit is not None and kayit.get('sha256') == ozet and kayit.get('boyut') == boyut:
                if yazdir is not None:
                    yazdir(f'  {surum}: arşiv mevcut, SHA256 aynı, indirilmedi.')
            elif kayit is not None:
                if yazdir is not None:
                    yazdir(f'  {surum}: kayıtlı SHA256 tutmadı, yeniden indiriliyor...')
                _arsiv_indir(url, arsiv)
                boyut = arsiv.stat().st_size
                ozet = _sha256(arsiv)
                kayit = {
                    'url': url,
                    'boyut': boyut,
                    'sha256': ozet,
                    'indirme_zamani': _simdi_iso(),
                }
                meta[surum] = kayit
                meta_degisti = True
            else:
                kayit = {'url': url, 'boyut': boyut, 'sha256': ozet}
                meta[surum] = kayit
                meta_degisti = True
                if yazdir is not None:
                    yazdir(f'  {surum}: mevcut arşivin SHA256 kaydedildi.')
        else:
            if yazdir is not None:
                yazdir(f'  {surum}: indiriliyor ({url})...')
            _arsiv_indir(url, arsiv)
            boyut = arsiv.stat().st_size
            ozet = _sha256(arsiv)
            kayit = {
                'url': url,
                'boyut': boyut,
                'sha256': ozet,
                'indirme_zamani': _simdi_iso(),
            }
            meta[surum] = kayit
            meta_degisti = True

        if not ((agac / 'Lib').is_dir() and (agac / 'Doc').is_dir()):
            if agac.exists():
                shutil.rmtree(agac)
            if yazdir is not None:
                yazdir(f'  {surum}: arşiv güvenli biçimde çıkarılıyor...')
            _guvenli_cikar(arsiv, kok / 'agaclar')
            if not (agac / 'Lib').is_dir() or not (agac / 'Doc').is_dir():
                raise KatalogHatasi(
                    f'Çıkarılan ağaç beklenen yapıda değil: {agac}'
                )

        sonuc.append({
            'dal': dal,
            'surum': surum,
            'url': url,
            'boyut': boyut,
            'sha256': ozet,
        })

    if meta_degisti:
        _meta_yaz(kok, meta)
    return sonuc


def _kaynak_listesi(dizin: Path) -> list[dict[str, Any]]:
    meta = _meta_oku(dizin)
    meta_degisti = False
    sonuc: list[dict[str, Any]] = []
    for dal, surum in CPYTHON_DAGLARI:
        url = _url(surum)
        arsiv = _arsiv_yolu(surum, dizin)
        kayit = meta.get(surum)
        if isinstance(kayit, dict):
            boyut = kayit.get('boyut')
            ozet = kayit.get('sha256')
            if isinstance(boyut, int) and boyut > 0 and isinstance(ozet, str):
                sonuc.append({
                    'dal': dal,
                    'surum': surum,
                    'url': str(kayit.get('url', url)),
                    'boyut': boyut,
                    'sha256': ozet,
                })
                continue
        if arsiv.is_file():
            boyut = arsiv.stat().st_size
            ozet = _sha256(arsiv)
            meta[surum] = {'url': url, 'boyut': boyut, 'sha256': ozet}
            meta_degisti = True
            sonuc.append({
                'dal': dal,
                'surum': surum,
                'url': url,
                'boyut': boyut,
                'sha256': ozet,
            })
            continue
        raise KatalogHatasi(
            f'{surum} kaynak kaydı yok ({arsiv}); önce "katalog --indir" çalıştırın.'
        )
    if meta_degisti:
        _meta_yaz(dizin, meta)
    return sonuc


# ---------------------------------------------------------------------------
# RST yardımcıları
# ---------------------------------------------------------------------------

def _rst_oku(dosya: Path) -> str:
    return dosya.read_text(encoding='utf-8', errors='replace')


def _yonergeler(metin: str) -> Iterator[tuple[int, str, str]]:
    for eslesme in _YONERGE_RE.finditer(metin):
        tur = ' '.join(eslesme.group('tur').split()).lower()
        arg = eslesme.group('arg').strip()
        girinti = len(eslesme.group('girinti').expandtabs(8))
        yield girinti, tur, arg


def _yonerge_adi(arg: str) -> str | None:
    eslesme = _AD_RE.match(arg)
    if eslesme is None:
        return None
    ad = eslesme.group(1)
    sonraki = arg[eslesme.end():eslesme.end() + 1]
    if sonraki and sonraki not in ' \t(,[':
        return None
    return ad


def _ad_gerekli(yonerge_turleri: set[str], metin: str) -> set[str]:
    adlar: set[str] = set()
    for _girinti, tur, arg in _yonergeler(metin):
        if tur not in yonerge_turleri:
            continue
        ad = _yonerge_adi(arg)
        if ad is not None:
            adlar.add(ad)
    return adlar


# ---------------------------------------------------------------------------
# Yerleşikler (builtins)
# ---------------------------------------------------------------------------

def _builtins_dosyasi(kok: Path, dosya_adi: str) -> Path | None:
    for alt in ('builtins', 'library'):
        aday = kok / 'Doc' / alt / dosya_adi
        if aday.is_file():
            return aday
    return None


def _ozet_tablo_adlari(metin: str) -> set[str]:
    """functions.rst başındaki özet tablodaki benzersiz API adlarını çıkarır."""
    satirlar = metin.splitlines()
    bas = None
    for i, satir in enumerate(satirlar):
        if satir.startswith('+---'):
            bas = i
            break
    if bas is None:
        return set()
    son = bas
    for i in range(bas, len(satirlar)):
        satir = satirlar[i]
        if satir.startswith('+') or satir.startswith('|'):
            son = i
        elif satir.strip() == '':
            continue
        else:
            break
    tablo = '\n'.join(satirlar[bas:son + 1])
    roller = set(re.findall(r':func:`([^`]+)`', tablo))
    yereller = set(re.findall(r'\|func-([A-Za-z_][A-Za-z0-9_]*)\|_', tablo))
    return roller | yereller


def _bltinmodule_c_adlari(kok: Path) -> set[str]:
    """Python/bltinmodule.c ve clinic başlığındaki sabit metot adlarını toplar."""
    adlar: set[str] = set()
    clinic = kok / 'Python' / 'clinic' / 'bltinmodule.c.h'
    if clinic.is_file():
        metin = clinic.read_text(encoding='utf-8', errors='replace')
        for eslesme in re.finditer(
            r'#define\s+BUILTIN_[A-Z0-9_]+_METHODDEF\s+\\\s*\n\s*\{'
            r'\s*"([^"]+)"',
            metin,
        ):
            adlar.add(eslesme.group(1))
    kaynak = kok / 'Python' / 'bltinmodule.c'
    if kaynak.is_file():
        metin = kaynak.read_text(encoding='utf-8', errors='replace')
        baslangic = metin.find('builtin_methods[]')
        if baslangic != -1:
            blok = metin[baslangic:]
            bitis = blok.find('};')
            if bitis != -1:
                blok = blok[:bitis]
                for eslesme in re.finditer(r'\{\s*"([^"]+)"\s*,', blok):
                    adlar.add(eslesme.group(1))
    adlar.discard('__build_class__')
    adlar.discard('__lazy_import__')
    return adlar


def _builtins_tara(kok: Path, taranamayan: list[dict[str, str]]) -> tuple[dict[str, set[str]], dict[str, Any]]:
    kategoriler: dict[str, set[str]] = {k: set() for k in KATEGORILER}
    bilgi: dict[str, Any] = {
        'functions_rst_yolu': None,
        'stdtypes_rst_yolu': None,
        'exceptions_rst_yolu': None,
        'constants_rst_yolu': None,
        'functions_rst_fonksiyon': set(),
        'functions_rst_sinif': set(),
        'stdtypes_rst_fonksiyon': set(),
        'stdtypes_rst_sinif': set(),
        'exceptions_rst_istisna': set(),
        'constants_rst_veri': set(),
        'ozet_tablo': set(),
        'bltinmodule_c': set(),
        'builtins_rst_yolu': None,
        'builtins_rst_api_yonergeleri': set(),
    }
    dosya_haritasi = (
        ('functions.rst', 'functions_rst', ('function', 'class')),
        ('stdtypes.rst', 'stdtypes_rst', ('function', 'class')),
        ('exceptions.rst', 'exceptions_rst', ('exception',)),
        ('constants.rst', 'constants_rst', ('data',)),
    )
    for dosya_adi, on_ek, turler in dosya_haritasi:
        yol = _builtins_dosyasi(kok, dosya_adi)
        if yol is None:
            taranamayan.append({
                'kaynak': f'Doc/(builtins|library)/{dosya_adi}',
                'neden': 'Yerleşik belge dosyası bulunamadı.',
            })
            continue
        bilgi[f'{on_ek}_yolu'] = str(yol.relative_to(kok)).replace('\\', '/')
        metin = _rst_oku(yol)
        for _girinti, tur, arg in _yonergeler(metin):
            if tur not in turler:
                continue
            ad = _yonerge_adi(arg)
            if ad is None:
                continue
            if dosya_adi == 'functions.rst':
                if tur == 'function':
                    bilgi['functions_rst_fonksiyon'].add(ad)
                elif tur == 'class':
                    bilgi['functions_rst_sinif'].add(ad)
            elif dosya_adi == 'stdtypes.rst':
                if tur == 'function':
                    bilgi['stdtypes_rst_fonksiyon'].add(ad)
                elif tur == 'class':
                    bilgi['stdtypes_rst_sinif'].add(ad)
            elif dosya_adi == 'exceptions.rst' and tur == 'exception':
                bilgi['exceptions_rst_istisna'].add(ad)
            elif dosya_adi == 'constants.rst' and tur == 'data':
                bilgi['constants_rst_veri'].add(ad)
        if dosya_adi == 'functions.rst':
            bilgi['ozet_tablo'] = _ozet_tablo_adlari(metin)
    builtins_rst = _builtins_dosyasi(kok, 'builtins.rst')
    if builtins_rst is not None:
        bilgi['builtins_rst_yolu'] = str(builtins_rst.relative_to(kok)).replace('\\', '/')
        for _girinti, tur, arg in _yonergeler(_rst_oku(builtins_rst)):
            if tur in (_GERI_ANAHTAR_KELIMELER | _GERI_SINIFLAR
                       | _GERI_METOTLAR | _GERI_VERILER):
                ad = _yonerge_adi(arg)
                if ad is not None:
                    bilgi['builtins_rst_api_yonergeleri'].add(f'{tur}:{ad}')
    bilgi['bltinmodule_c'] = _bltinmodule_c_adlari(kok)

    fonksiyonlar = bilgi['functions_rst_fonksiyon'] | bilgi['stdtypes_rst_fonksiyon']
    siniflar = bilgi['functions_rst_sinif'] | bilgi['stdtypes_rst_sinif']
    for ad in fonksiyonlar:
        kategoriler['builtins:function'].add(f'builtins:function:{ad}')
    for ad in siniflar:
        kategoriler['builtins:type'].add(f'builtins:type:{ad}')
    for ad in bilgi['exceptions_rst_istisna']:
        kategoriler['builtins:exception'].add(f'builtins:exception:{ad}')
    for ad in bilgi['constants_rst_veri']:
        kategoriler['builtins:constant'].add(f'builtins:constant:{ad}')
    return kategoriler, bilgi


def _builtins_73_karsilastirmasi(bilgi: dict[str, Any], kategoriler: dict[str, set[str]]) -> dict[str, Any]:
    """3.15 için farklı 'built-in API' sayım tanımlarını 73 iddiasıyla karşılaştırır."""
    fn = set(bilgi.get('functions_rst_fonksiyon', set()))
    fn_cls = set(bilgi.get('functions_rst_sinif', set()))
    st_fn = set(bilgi.get('stdtypes_rst_fonksiyon', set()))
    st_cls = set(bilgi.get('stdtypes_rst_sinif', set()))
    tablo = set(bilgi.get('ozet_tablo', set()))
    c_adlar = set(bilgi.get('bltinmodule_c', set()))
    builtins_rst_api = set(bilgi.get('builtins_rst_api_yonergeleri', set()))

    fn_birlesik = fn | st_fn
    cls_birlesik = fn_cls | st_cls
    tanimlar: list[tuple[str, int]] = [
        ('functions.rst özet tablosu (:func: rolleri + |func-X| yerel hedefleri)',
         len(tablo)),
        ('functions.rst .. function:: benzersiz adlar', len(fn)),
        ('functions.rst .. function:: + .. class:: benzersiz adlar',
         len(fn | fn_cls)),
        ('functions.rst + stdtypes.rst .. function::/.. class:: benzersiz adlar',
         len(fn_birlesik | cls_birlesik)),
        ('katalog builtins:function (3.15)', len(kategoriler.get('builtins:function', set()))),
        ('katalog builtins:type (3.15)', len(kategoriler.get('builtins:type', set()))),
        ('katalog builtins:function + builtins:type (3.15)',
         len(kategoriler.get('builtins:function', set()))
         + len(kategoriler.get('builtins:type', set()))),
        ('katalog builtins:function + builtins:type + builtins:exception (3.15)',
         len(kategoriler.get('builtins:function', set()))
         + len(kategoriler.get('builtins:type', set()))
         + len(kategoriler.get('builtins:exception', set()))),
        ('katalog tüm builtins (function + type + exception + constant, 3.15)',
         sum(len(kategoriler.get(k, set())) for k in (
             'builtins:function', 'builtins:type', 'builtins:exception', 'builtins:constant',
         ))),
        ('Python/bltinmodule.c + clinic sabit metot adları',
         len(c_adlar)),
        ('builtins.rst API yönergeleri (.. module:: dışı)',
         len(builtins_rst_api)),
    ]
    liste: list[dict[str, Any]] = [
        {'tanim': ad, 'sayi': sayi, 'esit_73': sayi == 73} for ad, sayi in tanimlar
    ]
    eslesenler: list[str] = [
        str(kayit['tanim']) for kayit in liste if kayit['esit_73']
    ]
    if eslesenler:
        sonuc = (
            '73 sayısı 3.15.3 kaynak ağacında yalnızca şu tanımla birebir doğrulanır: '
            + eslesenler[0]
            + '. Diğer tanımlar (functions.rst .. function:: = '
            + str(len(fn))
            + ', functions.rst function+class = '
            + str(len(fn | fn_cls))
            + ', tüm builtins kategorileri = '
            + str(sum(len(kategoriler.get(k, set())) for k in (
                'builtins:function', 'builtins:type', 'builtins:exception', 'builtins:constant',
            )))
            + ') 73 değildir; sayı 73\'e zorlanmamıştır.'
        )
    else:
        sonuc = (
            '3.15.3 kaynak ağacında denenen tanımların hiçbiri 73 vermedi; '
            'sayı 73\'e zorlanmamıştır.'
        )
    return {
        'surum': '3.15.3',
        'iddia': 73,
        'tanimlar': liste,
        'ozet_tablo_adlari': sorted(tablo),
        'bltinmodule_c_adlari': sorted(c_adlar),
        'builtins_rst_yolu': bilgi.get('builtins_rst_yolu'),
        'builtins_rst_api_yonergeleri': sorted(builtins_rst_api),
        'sonuc': sonuc,
        'not': (
            'builtins:function yalnızca .. function:: yönergelerinden, '
            'builtins:type yalnızca .. class:: yönergelerinden gelir; '
            'builtins:exception ve builtins:constant ayrı kategorilerdir. '
            'Python/bltinmodule.c tablosu clinic makrolarıyla genişletildiği '
            'için clinic başlığındaki sabit adlar da çapraz kontrol sayımına '
            'dâhil edilmiştir; builtins.rst yalnızca .. module:: builtins içerir.'
        ),
    }


# ---------------------------------------------------------------------------
# Standart kütüphane RST taraması
# ---------------------------------------------------------------------------

def _metot_anahtari(modul: str, yigin: list[tuple[int, str]], ad: str) -> str:
    cls_rel = yigin[-1][1]
    adi = ad
    if adi.startswith(cls_rel + '.'):
        adi = adi[len(cls_rel) + 1:]
    else:
        basit = cls_rel.split('.')[-1]
        if adi.startswith(basit + '.'):
            adi = adi[len(basit) + 1:]
    if adi.startswith(modul + '.'):
        adi = adi[len(modul) + 1:]
    return f'{modul}.{cls_rel}.{adi}'


def _kutuphane_rst_tara(
    kok: Path,
    dal: str,
) -> tuple[dict[str, set[str]], set[str], set[str], list[dict[str, str]]]:
    kategoriler: dict[str, set[str]] = {k: set() for k in KATEGORILER}
    belgelenen_moduller: set[str] = set()
    haric_moduller: set[str] = set()
    taranamayan: list[dict[str, str]] = []
    kutuphane = kok / 'Doc' / 'library'
    if not kutuphane.is_dir():
        taranamayan.append({
            'surum': dal,
            'kaynak': 'Doc/library',
            'neden': 'Kütüphane belge dizini bulunamadı.',
        })
        return kategoriler, belgelenen_moduller, haric_moduller, taranamayan

    for dosya in sorted(kutuphane.rglob('*.rst')):
        if dosya.parent == kutuphane and dosya.name in _BUILTINS_DOSYALARI:
            continue
        goreli = str(dosya.relative_to(kok)).replace('\\', '/')
        try:
            metin = _rst_oku(dosya)
        except OSError as hata:
            taranamayan.append({'surum': dal, 'kaynak': goreli, 'neden': str(hata)})
            continue
        modul: str | None = None
        modul_gizli = False
        sinif_yigini: list[tuple[int, str]] = []
        for girinti, tur, arg in _yonergeler(metin):
            if tur in ('module', 'currentmodule'):
                ad = _yonerge_adi(arg)
                if ad is None:
                    continue
                sinif_yigini = []
                if ad == 'None':
                    modul = None
                    modul_gizli = False
                    continue
                if ad == 'builtins':
                    modul = ad
                    modul_gizli = True
                    continue
                if ad.split('.')[0].startswith('_'):
                    haric_moduller.add(ad)
                    modul = ad
                    modul_gizli = True
                    continue
                modul = ad
                modul_gizli = False
                belgelenen_moduller.add(ad)
                continue
            if tur not in (_GERI_ANAHTAR_KELIMELER | _GERI_SINIFLAR
                           | _GERI_METOTLAR | _GERI_VERILER):
                continue
            while sinif_yigini and sinif_yigini[-1][0] >= girinti:
                sinif_yigini.pop()
            ad = _yonerge_adi(arg)
            if ad is None:
                continue
            if modul is None or modul_gizli:
                continue
            if tur in _GERI_SINIFLAR:
                rel = ad[len(modul) + 1:] if ad.startswith(modul + '.') else ad
                if sinif_yigini:
                    ust = sinif_yigini[-1][1]
                    if not rel.startswith(ust + '.'):
                        rel = ust + '.' + rel
                kategoriler['module:class'].add(f'module:class:{modul}.{rel}')
                sinif_yigini.append((girinti, rel))
            elif tur in _GERI_ANAHTAR_KELIMELER:
                adi = ad[len(modul) + 1:] if ad.startswith(modul + '.') else ad
                if not adi:
                    continue
                if sinif_yigini:
                    kategoriler['module:class.method'].add(
                        f'module:class.method:{_metot_anahtari(modul, sinif_yigini, adi)}'
                    )
                else:
                    kategoriler['module:function'].add(f'module:function:{modul}.{adi}')
            elif tur in _GERI_METOTLAR:
                if sinif_yigini:
                    kategoriler['module:class.method'].add(
                        f'module:class.method:{_metot_anahtari(modul, sinif_yigini, ad)}'
                    )
                else:
                    adi = ad
                    if adi.startswith(modul + '.') and '.' in adi[len(modul) + 1:]:
                        adi = adi[len(modul) + 1:]
                    if '.' in adi:
                        kategoriler['module:class.method'].add(
                            f'module:class.method:{modul}.{adi}'
                        )
                    else:
                        taranamayan.append({
                            'surum': dal,
                            'kaynak': goreli,
                            'neden': f'Sınıf bağlamı olmayan çıplak metot atlandı: {ad}',
                        })
            elif tur in _GERI_VERILER:
                adi = ad[len(modul) + 1:] if ad.startswith(modul + '.') else ad
                if not adi:
                    continue
                if sinif_yigini:
                    tam = f'{modul}.{sinif_yigini[-1][1]}.{adi}'
                else:
                    tam = f'{modul}.{adi}'
                kategoriler['module:data'].add(f'module:data:{tam}')
    return kategoriler, belgelenen_moduller, haric_moduller, taranamayan


# ---------------------------------------------------------------------------
# Lib/*.py AST taraması (regex yedeğiyle)
# ---------------------------------------------------------------------------

def _govde_tanimlari(govde: list[ast.stmt]) -> Iterator[ast.stmt]:
    """Kontrol akışı bloklarının içindeki üst düzey tanımları da verir."""
    for dugum in govde:
        if isinstance(dugum, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            yield dugum
        elif isinstance(dugum, ast.If):
            yield from _govde_tanimlari(dugum.body)
            yield from _govde_tanimlari(dugum.orelse)
        elif isinstance(dugum, (ast.With, ast.AsyncWith)):
            yield from _govde_tanimlari(dugum.body)
        elif isinstance(dugum, ast.Try):
            yield from _govde_tanimlari(dugum.body)
            for isleyici in dugum.handlers:
                yield from _govde_tanimlari(isleyici.body)
            yield from _govde_tanimlari(dugum.orelse)
            yield from _govde_tanimlari(dugum.finalbody)
        else:
            try_star = getattr(ast, 'TryStar', None)
            if try_star is not None and isinstance(dugum, try_star):
                yield from _govde_tanimlari(dugum.body)
                for isleyici in dugum.handlers:
                    yield from _govde_tanimlari(isleyici.body)
                yield from _govde_tanimlari(dugum.orelse)
                yield from _govde_tanimlari(dugum.finalbody)
            elif isinstance(dugum, ast.Match):
                for durum in dugum.cases:
                    yield from _govde_tanimlari(durum.body)


def _ast_tanimlarini_topa(
    dugumler: Iterator[ast.stmt],
    modul: str,
    onek: str,
    fonksiyonlar: set[str],
    siniflar: set[str],
    metotlar: set[str],
) -> None:
    for dugum in dugumler:
        if isinstance(dugum, (ast.FunctionDef, ast.AsyncFunctionDef)):
            ad = dugum.name
            if ad.startswith('_'):
                continue
            if onek:
                metotlar.add(f'{modul}.{onek}.{ad}')
            else:
                fonksiyonlar.add(f'{modul}.{ad}')
        elif isinstance(dugum, ast.ClassDef):
            ad = dugum.name
            if ad.startswith('_'):
                continue
            tam = f'{onek}.{ad}' if onek else ad
            siniflar.add(f'{modul}.{tam}')
            ic_dugumler = list(_govde_tanimlari(dugum.body))
            _ast_tanimlarini_topa(
                iter(ic_dugumler), modul, tam, fonksiyonlar, siniflar, metotlar
            )


def _regex_tanimlari(metin: str) -> tuple[set[str], set[str], set[str]]:
    """Eski/yeni sözdizimi ayrıştırılamayan kaynaklar için satır tabanlı yedek."""
    fonksiyonlar: set[str] = set()
    siniflar: set[str] = set()
    metotlar: set[str] = set()
    yigin: list[tuple[int, str, str]] = []  # (girinti, 'sinif'|'fonksiyon', sinif yolu)
    for satir in metin.splitlines():
        if not satir.strip() or satir.lstrip().startswith('#'):
            continue
        kirpilmis = satir.lstrip(' \t')
        girinti = len(satir) - len(kirpilmis)
        while yigin and girinti <= yigin[-1][0]:
            yigin.pop()
        sinif_eslesme = _SATIR_SINIF_RE.match(kirpilmis)
        if sinif_eslesme is not None:
            ad = sinif_eslesme.group(1)
            if ad.startswith('_'):
                yigin.append((girinti, 'fonksiyon', ''))
                continue
            if yigin and yigin[-1][1] == 'sinif':
                tam = f'{yigin[-1][2]}.{ad}'
                siniflar.add(tam)
            else:
                tam = ad
                siniflar.add(tam)
            yigin.append((girinti, 'sinif', tam))
            continue
        fonk_eslesme = _SATIR_ADI_RE.match(kirpilmis)
        if fonk_eslesme is not None:
            ad = fonk_eslesme.group(1)
            if yigin and yigin[-1][1] == 'sinif':
                if not ad.startswith('_'):
                    metotlar.add(f'{yigin[-1][2]}.{ad}')
                yigin.append((girinti, 'fonksiyon', ''))
            elif not yigin:
                if not ad.startswith('_'):
                    fonksiyonlar.add(ad)
                yigin.append((girinti, 'fonksiyon', ''))
            else:
                yigin.append((girinti, 'fonksiyon', ''))
    return fonksiyonlar, siniflar, metotlar


def _lib_ast_tara(
    kok: Path,
    dal: str,
    belgelenen_moduller: set[str],
    taranamayan: list[dict[str, str]],
) -> tuple[dict[str, set[str]], dict[str, Any]]:
    kategoriler: dict[str, set[str]] = {k: set() for k in KATEGORILER}
    lib_dizini = kok / 'Lib'
    istatistik: dict[str, Any] = {
        'belgelenen_modul_sayisi': len(belgelenen_moduller),
        'taranan_dosya_sayisi': 0,
        'ast_basarili': 0,
        'regex_yedek': 0,
        'regex_yedek_dosyalar': [],
        'belgesiz_atlanan_dosya_sayisi': 0,
        'ozel_atlanan_dosya_sayisi': 0,
    }
    if not lib_dizini.is_dir():
        taranamayan.append({
            'surum': dal,
            'kaynak': 'Lib',
            'neden': 'Lib dizini bulunamadı.',
        })
        return kategoriler, istatistik

    for dosya in sorted(lib_dizini.rglob('*.py')):
        goreli_yol = dosya.relative_to(lib_dizini)
        parcalar = list(goreli_yol.parts)
        if any(parca in _LIB_ATLANAN_KLASORLER for parca in parcalar):
            istatistik['ozel_atlanan_dosya_sayisi'] += 1
            continue
        if any(parca.startswith('_') for parca in parcalar):
            istatistik['ozel_atlanan_dosya_sayisi'] += 1
            continue
        if parcalar[-1] == '__init__.py':
            modul = '.'.join(parcalar[:-1])
        else:
            modul = '.'.join(parcalar)[:-3]
        if modul not in belgelenen_moduller:
            istatistik['belgesiz_atlanan_dosya_sayisi'] += 1
            continue
        istatistik['taranan_dosya_sayisi'] += 1
        goreli_kaynak = 'Lib/' + str(goreli_yol).replace('\\', '/')
        try:
            with tokenize.open(str(dosya)) as akis:
                metin = akis.read()
        except (OSError, SyntaxError, UnicodeDecodeError):
            try:
                metin = dosya.read_text(encoding='utf-8', errors='replace')
            except OSError as hata:
                taranamayan.append({
                    'surum': dal,
                    'kaynak': goreli_kaynak,
                    'neden': str(hata),
                })
                continue

        fonksiyonlar: set[str] = set()
        siniflar: set[str] = set()
        metotlar: set[str] = set()
        ast_basarili = False
        try:
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', SyntaxWarning)
                agac = ast.parse(metin, filename=str(dosya))
            ast_basarili = True
            _ast_tanimlarini_topa(
                _govde_tanimlari(agac.body), modul, '',
                fonksiyonlar, siniflar, metotlar,
            )
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            ast_basarili = False
        if not ast_basarili:
            ham_fonksiyonlar, ham_siniflar, ham_metotlar = _regex_tanimlari(metin)
            fonksiyonlar = {f'{modul}.{ad}' for ad in ham_fonksiyonlar}
            siniflar = {f'{modul}.{ad}' for ad in ham_siniflar}
            metotlar = {f'{modul}.{ad}' for ad in ham_metotlar}
            istatistik['regex_yedek'] += 1
            istatistik['regex_yedek_dosyalar'].append(goreli_kaynak)
        else:
            istatistik['ast_basarili'] += 1

        for tam in fonksiyonlar:
            kategoriler['module:function'].add(f'module:function:{tam}')
        for tam in siniflar:
            kategoriler['module:class'].add(f'module:class:{tam}')
        for tam in metotlar:
            kategoriler['module:class.method'].add(f'module:class.method:{tam}')

    istatistik['regex_yedek_dosyalar'] = sorted(istatistik['regex_yedek_dosyalar'])
    return kategoriler, istatistik


# ---------------------------------------------------------------------------
# Gramer, anahtar kelimeler, operatörler
# ---------------------------------------------------------------------------

def _peg_eylem_ve_yorum_temizle(metin: str) -> tuple[str, list[tuple[str, str]]]:
    """PEG gramerinde yorum ve ``{...}`` eylemlerini atar; sabitleri toplar.

    Dönen ikinci liste ``(tırnak_türü, sabit)`` çiftleridir; tırnak türü
    ``'`` (sert anahtar kelime/operatör) veya ``"`` (yumuşak anahtar kelime).
    """
    # @trailer / @header gibi üç tırnaklı blokları kaldır.
    metin = re.sub(r"(?s)^@(?:trailer|header|subheader|subtrailer)\b[^\n]*'''.*?'''", '', metin)
    metin = re.sub(r'(?s)^@(?:trailer|header|subheader|subtrailer)\b[^\n]*""".*?"""', '', metin)
    cikti: list[str] = []
    sabitler: list[tuple[str, str]] = []
    i = 0
    n = len(metin)
    derinlik = 0
    while i < n:
        karakter = metin[i]
        if derinlik == 0:
            if karakter == '#':
                while i < n and metin[i] != '\n':
                    i += 1
                continue
            if karakter == '{':
                derinlik = 1
                cikti.append(' ')
                i += 1
                continue
            if karakter in ('\'', '"'):
                tirnak = karakter
                j = i + 1
                parca: list[str] = []
                while j < n:
                    if metin[j] == '\\' and j + 1 < n:
                        parca.append(metin[j:j + 2])
                        j += 2
                        continue
                    if metin[j] == tirnak:
                        break
                    parca.append(metin[j])
                    j += 1
                if j < n:
                    sabitler.append((tirnak, ''.join(parca)))
                    cikti.append(metin[i:j + 1])
                    i = j + 1
                    continue
                cikti.append(karakter)
                i += 1
                continue
            if karakter == '\n':
                cikti.append('\n')
                i += 1
                continue
            cikti.append(karakter)
            i += 1
            continue
        # Eylem bloğu içi: süslü parantez derinliği ve dizgeleri izle.
        if karakter == '#':
            while i < n and metin[i] != '\n':
                i += 1
            continue
        if karakter in ('\'', '"'):
            # Üç tırnaklı olabilir.
            if metin[i:i + 3] in ("'''", '"""'):
                uc = metin[i:i + 3]
                j = metin.find(uc, i + 3)
                i = n if j == -1 else j + 3
                continue
            tirnak = karakter
            j = i + 1
            while j < n:
                if metin[j] == '\\' and j + 1 < n:
                    j += 2
                    continue
                if metin[j] == tirnak:
                    j += 1
                    break
                j += 1
            i = j
            continue
        if karakter == '{':
            derinlik += 1
            i += 1
            continue
        if karakter == '}':
            derinlik -= 1
            i += 1
            continue
        if karakter == '\n':
            cikti.append('\n')
        i += 1
    return ''.join(cikti), sabitler


def _sabit_siniflandir(
    sabitler: list[tuple[str, str]],
) -> tuple[set[str], set[str], set[str], set[str]]:
    sert_kelimeler: set[str] = set()
    yumusak_kelimeler: set[str] = set()
    operatorler: set[str] = set()
    ayraclar: set[str] = set()
    for tirnak, sabit in sabitler:
        if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', sabit):
            if tirnak == '"':
                yumusak_kelimeler.add(sabit)
            else:
                sert_kelimeler.add(sabit)
        elif sabit in _AYRACLAR:
            ayraclar.add(sabit)
        elif sabit != '!' and re.fullmatch(_OPERATOR_KARAKTERLERI + r'+', sabit):
            # '!' Python'da operatör değildir; python.gram'da f-string dönüşüm
            # karakteri olarak tek tırnakla geçer.
            operatorler.add(sabit)
    return sert_kelimeler, yumusak_kelimeler, operatorler, ayraclar


def _keyword_py_oku(dosya: Path) -> tuple[set[str], set[str]]:
    if not dosya.is_file():
        return set(), set()
    metin = dosya.read_text(encoding='utf-8', errors='replace')
    kwlist: set[str] = set()
    softkwlist: set[str] = set()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', SyntaxWarning)
            agac = ast.parse(metin, filename=str(dosya))
        for dugum in agac.body:
            if isinstance(dugum, ast.Assign):
                for hedef in dugum.targets:
                    if isinstance(hedef, ast.Name) and hedef.id in ('kwlist', 'softkwlist'):
                        try:
                            deger = ast.literal_eval(dugum.value)
                        except (ValueError, SyntaxError):
                            continue
                        if isinstance(deger, (list, tuple)):
                            kume = kwlist if hedef.id == 'kwlist' else softkwlist
                            for oge in deger:
                                if isinstance(oge, str):
                                    kume.add(oge)
    except (SyntaxError, ValueError):
        pass
    if not kwlist:
        for degisken, kume in (('kwlist', kwlist), ('softkwlist', softkwlist)):
            eslesme = re.search(degisken + r'\s*=\s*\[(.*?)\]', metin, re.S)
            if eslesme:
                for oge in re.findall(r'["\']([^"\']+)["\']', eslesme.group(1)):
                    kume.add(oge)
    return kwlist, softkwlist


def _gramer_dosyasi(kok: Path, dal: str) -> tuple[Path | None, str]:
    if tuple(int(x) for x in dal.split('.')) >= (3, 9):
        adaylar = (('python.gram', kok / 'Grammar' / 'python.gram'),
                   ('grammar', kok / 'Grammar' / 'Grammar'))
    else:
        adaylar = (('grammar', kok / 'Grammar' / 'Grammar'),
                   ('python.gram', kok / 'Grammar' / 'python.gram'))
    for tur, yol in adaylar:
        if yol.is_file():
            return yol, tur
    return None, ''


def _gramer_tara(
    kok: Path,
    dal: str,
    taranamayan: list[dict[str, str]],
) -> tuple[set[str], set[str], set[str], set[str], set[str]]:
    kurallar: set[str] = set()
    sert_kelimeler: set[str] = set()
    yumusak_kelimeler: set[str] = set()
    operatorler: set[str] = set()
    ayraclar: set[str] = set()
    yol, tur = _gramer_dosyasi(kok, dal)
    if yol is None:
        taranamayan.append({
            'surum': dal,
            'kaynak': 'Grammar/Grammar|Grammar/python.gram',
            'neden': 'Gramer dosyası bulunamadı.',
        })
    else:
        metin = yol.read_text(encoding='utf-8', errors='replace')
        if tur == 'grammar':
            temiz = re.sub(r'#.*', '', metin)
            for satir in temiz.splitlines():
                eslesme = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\s*:', satir)
                if eslesme is not None:
                    kurallar.add(eslesme.group(1))
            sabitler = re.findall(
                r"'([^'\\]*(?:\\.[^'\\]*)*)'" + r'|"([^"\\]*(?:\\.[^"\\]*)*)"',
                temiz,
            )
            duz: list[tuple[str, str]] = []
            for tek, cift in sabitler:
                duz.append(("'", tek) if tek else ('"', cift))
        else:
            temiz, duz = _peg_eylem_ve_yorum_temizle(metin)
            for satir in temiz.splitlines():
                eslesme = re.match(
                    r'^([A-Za-z_][A-Za-z0-9_]*)\s*(?:\[[^\]]*\])?\s*:', satir
                )
                if eslesme is not None:
                    kurallar.add(eslesme.group(1))
        s_kelime, y_kelime, islem, ayrac = _sabit_siniflandir(duz)
        sert_kelimeler |= s_kelime
        yumusak_kelimeler |= y_kelime
        operatorler |= islem
        ayraclar |= ayrac

    kwlist, softkwlist = _keyword_py_oku(kok / 'Lib' / 'keyword.py')
    if not kwlist:
        taranamayan.append({
            'surum': dal,
            'kaynak': 'Lib/keyword.py',
            'neden': 'keyword.py okunamadı veya kwlist bulunamadı.',
        })
    sert_kelimeler |= kwlist
    # ``_`` yumuşak anahtar listesinde yer alan joker karakterdir; yine de
    # keyword.py listesine sadık kalınarak tüm softkwlist dâhil edilir.
    yumusak_kelimeler |= softkwlist

    # Sert anahtar kelime listesine giren yumuşak anahtar kelimeleri ayır.
    yumusak_kelimeler -= sert_kelimeler
    return kurallar, sert_kelimeler, yumusak_kelimeler, operatorler, ayraclar


# ---------------------------------------------------------------------------
# AST düğümleri (Parser/Python.asdl)
# ---------------------------------------------------------------------------

def _asdl_dugumleri(metin: str) -> set[str]:
    temiz = re.sub(r'--[^\n]*', '', metin)
    bloklar: list[tuple[str, str]] = []
    aktif_ad: str | None = None
    aktif_satirlar: list[str] = []

    def _bitir() -> None:
        nonlocal aktif_ad, aktif_satirlar
        if aktif_ad is not None:
            bloklar.append((aktif_ad, '\n'.join(aktif_satirlar)))
        aktif_ad = None
        aktif_satirlar = []

    for satir in temiz.splitlines():
        eslesme = _ASDL_TANIM_RE.match(satir)
        if eslesme is not None:
            _bitir()
            ad = eslesme.group(1)
            if ad == 'module':
                continue
            aktif_ad = ad
            aktif_satirlar = [eslesme.group(2)]
            continue
        if aktif_ad is not None:
            if re.match(r'^\s*(?:attributes\s*\(|\}|\{|module\b)', satir):
                _bitir()
                continue
            aktif_satirlar.append(satir)
    _bitir()

    dugumler: set[str] = set()
    for ad, sag in bloklar:
        dugumler.add(ad)
        if sag.lstrip().startswith('('):
            # Ürün türü: yalnızca tür adı düğüm adıdır; alanlar düğüm değildir.
            continue
        parcalar: list[str] = []
        parca: list[str] = []
        derinlik = 0
        for karakter in sag:
            if karakter == '(':
                derinlik += 1
            elif karakter == ')':
                derinlik = max(0, derinlik - 1)
            if karakter == '|' and derinlik == 0:
                parcalar.append(''.join(parca))
                parca = []
            else:
                parca.append(karakter)
        parcalar.append(''.join(parca))
        for alternatif in parcalar:
            eslesme = re.match(r'^\s*([A-Za-z_][A-Za-z0-9_]*)', alternatif)
            if eslesme is not None:
                dugumler.add(eslesme.group(1))
    return dugumler


def _asdl_tara(kok: Path, dal: str, taranamayan: list[dict[str, str]]) -> set[str]:
    aday = kok / 'Parser' / 'Python.asdl'
    if not aday.is_file():
        bulunanlar = sorted(kok.rglob('Python.asdl'))
        if bulunanlar:
            aday = bulunanlar[0]
            taranamayan.append({
                'surum': dal,
                'kaynak': 'Parser/Python.asdl',
                'neden': f'Beklenen yolda yok; gerçek yer: '
                         f'{str(aday.relative_to(kok)).replace(chr(92), "/")}',
            })
        else:
            taranamayan.append({
                'surum': dal,
                'kaynak': 'Parser/Python.asdl',
                'neden': 'ASDL dosyası bulunamadı.',
            })
            return set()
    try:
        metin = aday.read_text(encoding='utf-8', errors='replace')
    except OSError as hata:
        taranamayan.append({'surum': dal, 'kaynak': 'Parser/Python.asdl', 'neden': str(hata)})
        return set()
    return _asdl_dugumleri(metin)


# ---------------------------------------------------------------------------
# Sürüm taraması
# ---------------------------------------------------------------------------

def _surum_tara(kok: Path, dal: str) -> dict[str, Any]:
    kategoriler: dict[str, set[str]] = {k: set() for k in KATEGORILER}
    taranamayan: list[dict[str, str]] = []

    # 1) Yerleşikler
    builtins_kat, builtins_bilgi = _builtins_tara(kok, taranamayan)
    for kategori, kimlikler in builtins_kat.items():
        if kategori.startswith('builtins:'):
            kategoriler[kategori] |= kimlikler

    # 2) Kütüphane RST belgeleri
    rst_kat, belgelenen_moduller, haric_moduller, rst_taranamayan = _kutuphane_rst_tara(kok, dal)
    taranamayan.extend(rst_taranamayan)
    for kategori, kimlikler in rst_kat.items():
        kategoriler[kategori] |= kimlikler

    # 3) Lib/*.py AST (belgelenmiş modüller)
    ast_kat, ast_istatistik = _lib_ast_tara(kok, dal, belgelenen_moduller, taranamayan)
    for kategori, kimlikler in ast_kat.items():
        if kategori.startswith('module:'):
            kategoriler[kategori] |= kimlikler

    # 4) Gramer / anahtar kelime / operatör / ayraç
    kurallar, sert_kelimeler, yumusak_kelimeler, operatorler, ayraclar = _gramer_tara(
        kok, dal, taranamayan
    )
    for kural in kurallar:
        kategoriler['syntax:grammar_rule'].add(f'syntax:grammar_rule:{kural}')
    for kelime in sert_kelimeler | yumusak_kelimeler:
        kategoriler['syntax:keyword'].add(f'syntax:keyword:{kelime}')
    for islem in operatorler:
        kategoriler['syntax:operator'].add(f'syntax:operator:{islem}')

    # 5) AST düğümleri
    for dugum in _asdl_tara(kok, dal, taranamayan):
        kategoriler['ast:node'].add(f'ast:node:{dugum}')

    return {
        'kategoriler': kategoriler,
        'ayraclar': ayraclar,
        'belgelenen_moduller': belgelenen_moduller,
        'haric_moduller': haric_moduller,
        'taranamayan': taranamayan,
        'builtins_bilgi': builtins_bilgi,
        'ast_istatistik': ast_istatistik,
        'yumusak_kelimeler': yumusak_kelimeler,
    }


def tarama_yap(
    kaynak_kok: Path | None = None,
    yazdir: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Tüm sürümleri tarar ve zaman damgası/PyPI içermeyen çekirdek kataloğu döndürür."""
    kok = kaynak_kok if kaynak_kok is not None else kaynak_dizini()
    kaynaklar = _kaynak_listesi(kok)
    api_durumlari: dict[str, set[int]] = {}
    ayraclar_surum: dict[str, list[str]] = {}
    tum_taranamayan: list[dict[str, str]] = []
    haric_moduller: set[str] = set()
    bonus: dict[str, Any] = {'3.15': {}}
    builtins_73: dict[str, Any] | None = None

    for indeks, (dal, surum) in enumerate(CPYTHON_DAGLARI):
        agac = _agac_yolu(surum, kok)
        if not (agac / 'Lib').is_dir() or not (agac / 'Doc').is_dir():
            raise KatalogHatasi(
                f'{surum} kaynak ağacı yok veya eksik ({agac}); '
                'önce "katalog --indir" çalıştırın.'
            )
        if yazdir is not None:
            yazdir(f'  {dal} ({surum}) taranıyor...')
        sonuc = _surum_tara(agac, dal)
        for kategori, kimlikler in sonuc['kategoriler'].items():
            for kimlik in kimlikler:
                api_durumlari.setdefault(kimlik, set()).add(indeks)
        ayraclar_surum[dal] = sorted(sonuc['ayraclar'])
        for kayit in sonuc['taranamayan']:
            kayit.setdefault('surum', dal)
            tum_taranamayan.append(kayit)
        haric_moduller |= set(sonuc['haric_moduller'])
        if dal == '3.15':
            builtins_73 = _builtins_73_karsilastirmasi(
                sonuc['builtins_bilgi'], sonuc['kategoriler']
            )
            bonus['3.15'] = {
                'lib_ast_istatistik': sonuc['ast_istatistik'],
                'yumusak_kelimeler': sorted(sonuc['yumusak_kelimeler']),
                'belgelenen_modul_sayisi': len(sonuc['belgelenen_moduller']),
            }

    # API girişleri
    api: dict[str, dict[str, Any]] = {}
    for kimlik in sorted(api_durumlari):
        indeksler = sorted(api_durumlari[kimlik])
        maske = 0
        for i in indeksler:
            maske |= 1 << i
        api[kimlik] = {
            'ilk': SURUMLER[indeksler[0]],
            'son': SURUMLER[indeksler[-1]],
            'kaldirildi': not bool(maske & (1 << (len(SURUMLER) - 1))),
            'maske': maske,
        }

    # Kategori özetleri
    kategoriler_ozet: dict[str, dict[str, Any]] = {}
    for kategori in KATEGORILER:
        kimlikler = sorted(k for k in api if _kategori_bul(k) == kategori)
        sayimlar: dict[str, Any] = {}
        for i, dal in enumerate(SURUMLER):
            sayimlar[dal] = sum(1 for k in kimlikler if api[k]['maske'] & (1 << i))
        kaldirilan = sum(1 for k in kimlikler if api[k]['kaldirildi'])
        sayimlar['benzersiz_tarihsel'] = len(kimlikler)
        sayimlar['kaldirilan'] = kaldirilan
        kategoriler_ozet[kategori] = sayimlar

    kaldirilanlar = sorted(k for k in api if api[k]['kaldirildi'])
    yeni: dict[str, list[str]] = {}
    for i in range(1, len(SURUMLER)):
        yeni[SURUMLER[i]] = sorted(
            k for k in api if min(
                j for j in range(len(SURUMLER)) if api[k]['maske'] & (1 << j)
            ) == i
        )

    kategori_bazinda: dict[str, dict[str, int]] = {}
    for kategori in KATEGORILER:
        ozet = kategoriler_ozet[kategori]
        benzersiz = int(ozet['benzersiz_tarihsel'])
        kaldi = int(ozet['kaldirilan'])
        kategori_bazinda[kategori] = {
            'benzersiz': benzersiz,
            '3.15_mevcut': benzersiz - kaldi,
            'kaldirilmis': kaldi,
        }

    toplam = len(api)
    kaldirilmis = len(kaldirilanlar)
    hesaplanan = {
        'benzersiz_api_tarihsel_birlesim': toplam,
        'bu_aralikta_hala_mevcut': toplam - kaldirilmis,
        'bu_aralikta_kaldirilmis': kaldirilmis,
        'kategori_bazinda': kategori_bazinda,
        'yontem_notu': (
            'Bu sayılar yalnızca taranan kaynaklardan çıkarılabilenlerdir; '
            'CPython C-API, operator düzeyindeki tüm özel metotlar, PyPI projeleri '
            'bu toplama DAHİL DEĞİLDİR. API başına varlık bilgisi maske alanındadır: '
            'bit i (1<<i), surum_sirasi dizisindeki i. sürümde bulunmayı gösterir.'
        ),
    }

    ayr = sorted({a for liste in ayraclar_surum.values() for a in liste})
    ayraclar_blok: dict[str, Any] = {}
    for dal in SURUMLER:
        ayraclar_blok[dal] = ayraclar_surum.get(dal, [])
    ayraclar_blok['benzersiz_tarihsel'] = ayr

    tum_taranamayan_sirali = sorted(
        tum_taranamayan,
        key=lambda kayit: (
            str(kayit.get('surum', '')),
            str(kayit.get('kaynak', '')),
            str(kayit.get('neden', '')),
        ),
    )

    return {
        'sema_surumu': SEMASI_SURUMU,
        'surum_sirasi': list(SURUMLER),
        'maske_aciklamasi': (
            'maske: surum_sirasi dizisindeki her sürüm için bit (1<<i); '
            'ilk/son: API kimliğinin bulunduğu ilk ve son taranan dal.'
        ),
        'yontem': {
            'kaynak': 'CPython resmi kaynak arşivleri (https://www.python.org/ftp/python/)',
            'surum_secimi': 'her 3.x dalının son final sürümü (16 dal: 3.0–3.15)',
            'surumler': list(SURUMLER),
            'surum_eslemesi': {dal: surum for dal, surum in CPYTHON_DAGLARI},
            'araclar': [
                'Doc RST yönergeleri (.. module::, .. currentmodule::, .. function::, '
                '.. async function::, .. class::, .. exception::, .. method::, '
                '.. async method::, .. classmethod::, .. staticmethod::, .. data::)',
                'Grammar/Grammar + Grammar/python.gram + Lib/keyword.py',
                'Parser/Python.asdl',
                'Lib/*.py AST (Python 3.12 ast; SyntaxError durumunda regex yedeği)',
                'Doc/builtins/*.rst (3.15 belge düzeni) + Doc/library/*.rst',
            ],
            'bilinen_sinirlar': [
                'Doc RST tüm C API’sini kapsamaz; C eklenti modüllerinin yalnızca '
                'belgelenmiş kullanıcı API’leri alınır.',
                'Alt çizgiyle başlayan özel/özel amaçlı modüller (ör. _thread, _tkinter) '
                'dışarıda bırakılır; hariç tutulanlar haric_tutulan_moduller alanındadır.',
                'Lib/*.py AST taraması yalnızca RST belgelerinde adı geçen modüllerle '
                'sınırlıdır; belgesiz iç modüller ve test paketleri taranmaz.',
                'Yorumlayıcı 3.12 olduğundan 3.13–3.15 kaynaklarındaki yeni sözdizimi '
                '(t-string, lazy import vb.) veya eski sözdizimi ast.parse ile '
                'çözülemezse regex yedeği kullanılır; bu dosyalar '
                'lib_ast_istatistik.regex_yedek_dosyalar alanında listelenir.',
                'syntax:keyword hem sert anahtar kelimeleri (kwlist + tek tırnaklı '
                'gramer sabitleri) hem de yumuşak anahtar kelimeleri (softkwlist + '
                'çift tırnaklı PEG sabitleri; 3.10+ match/case/type, 3.15 lazy, _ '
                'dâhil) içerir.',
                'Sınıf bağlamı olmadan belgelenen noktalı metot yönergeleri '
                '(ör. .. method:: ArgumentParser.add_argument) modül.Ad.metot '
                'biçiminde eklendi; sınıf bağlamı olmayan çıplak metotlar atlanıp '
                'taranamayan_kaynaklar alanına yazıldı.',
                'Sınıf içi .. data:: yönergeleri module:data kategorisinde '
                'modül.Sınıf.ad biçiminde nitelikli adla tutulur.',
                'Kimlik anahtarları belge yönergelerindeki adlara birebir bağlıdır; '
                'belge düzenlemeleriyle ad değişirse (ör. 3.12 curses.panel.Panel.above '
                '→ 3.13 curses.panel.panel.above) bu, katalogda kaldırılan + yeni '
                'eklenen olarak görünür. 3.13’teki yeni eklenen sayısındaki artış '
                'büyük ölçüde bu tür belge düzenlemelerinden gelir.',
                'Yerleşik tür/fonksiyon ayrımı belge yönergesine göredir; ör. 3.0 '
                'belgeleri str için .. function:: kullanırken sonraki sürümler '
                '.. class:: kullanır. Bu yüzden builtins:function tarihsel birleşimi '
                'bugün tür olan adları da içerir.',
                'Lib/*.py taramasında yalnızca üst düzey fonksiyon/sınıf/metot '
                'tanımları alınır; modül düzeyi atamalar (veriler) RST belgelerinden '
                'gelir.',
                'PyPI sayıları depo geneli canlı anlık görüntüdür; sürüm uyumluluğu '
                'veya Python özellik toplamı değildir.',
            ],
        },
        'kaynaklar': kaynaklar,
        'kategoriler': kategoriler_ozet,
        'api': api,
        'kaldirilanlar': kaldirilanlar,
        'yeni_eklenenler_surume_gore': yeni,
        'hesaplanan_toplamlar': hesaplanan,
        'ayraclar': ayraclar_blok,
        'taranamayan_kaynaklar': tum_taranamayan_sirali,
        'haric_tutulan_moduller': sorted(haric_moduller),
        'builtins_73_karsilastirmasi': builtins_73 or {},
        'ek_bilgiler': bonus,
    }


# ---------------------------------------------------------------------------
# PyPI, zaman damgası, yazma, doğrulama
# ---------------------------------------------------------------------------

def pypi_sayilari_getir(zaman_asimi: int = 30) -> dict[str, int] | None:
    """https://pypi.org/ ana sayfasındaki canlı proje/release/dosya sayılarını okur."""
    istek = urllib.request.Request(_PYPI_URL, headers={'User-Agent': 'PARS-otopilot-katalog/1.0'})
    try:
        with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
            icerik = yanit.read(500_000).decode('utf-8', errors='replace')
    except (urllib.error.URLError, OSError, ValueError):
        return None
    sonuc: dict[str, int] = {}
    for ingilizce, turkce in (
        ('projects', 'projeler'),
        ('releases', 'release_kayitlari'),
        ('files', 'dosyalar'),
    ):
        eslesme = re.search(r'([\d,]+)\s+' + ingilizce + r'\b', icerik, re.IGNORECASE)
        if eslesme is None:
            return None
        try:
            sonuc[turkce] = int(eslesme.group(1).replace(',', ''))
        except ValueError:
            return None
    if not all(sonuc.get(k, 0) > 0 for k in ('projeler', 'release_kayitlari', 'dosyalar')):
        return None
    return sonuc


def _pypi_durumu_uret(
    mevcut: dict[str, Any] | None,
    yenile: bool,
    simdi: str,
) -> dict[str, Any]:
    onceki = None
    if isinstance(mevcut, dict) and isinstance(mevcut.get('pypi_durumu'), dict):
        aday = mevcut['pypi_durumu']
        if (isinstance(aday.get('projeler'), int) and aday.get('projeler', 0) > 0
                and isinstance(aday.get('release_kayitlari'), int)
                and isinstance(aday.get('dosyalar'), int)
                and isinstance(aday.get('dogrulama_zamani'), str)):
            onceki = dict(aday)
    if onceki is not None and not yenile:
        onceki.setdefault('kaynak', _PYPI_URL)
        onceki.setdefault('not', _PYPI_NOT)
        return onceki
    canli = pypi_sayilari_getir()
    if canli is not None:
        if (onceki is not None
                and all(onceki.get(k) == canli[k]
                        for k in ('projeler', 'release_kayitlari', 'dosyalar'))):
            dogrulama = str(onceki['dogrulama_zamani'])
        else:
            dogrulama = simdi
        return {
            'dogrulama_zamani': dogrulama,
            'kaynak': _PYPI_URL,
            'projeler': canli['projeler'],
            'release_kayitlari': canli['release_kayitlari'],
            'dosyalar': canli['dosyalar'],
            'not': _PYPI_NOT,
        }
    if onceki is not None:
        return onceki
    return {
        'dogrulama_zamani': None,
        'kaynak': _PYPI_URL,
        'projeler': None,
        'release_kayitlari': None,
        'dosyalar': None,
        'not': _PYPI_NOT + ' Canlı PyPI sayfası bu çalıştırmada okunamadı.',
    }


def katalog_uret(
    kaynak_kok: Path | None = None,
    mevcut: dict[str, Any] | None = None,
    pypi_yenile: bool = False,
    yazdir: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Çekirdek taramayı zaman damgası ve PyPI anlık görüntüsüyle birleştirir."""
    cekirdek = tarama_yap(kaynak_kok=kaynak_kok, yazdir=yazdir)
    simdi = _simdi_iso()
    pypi = _pypi_durumu_uret(mevcut, pypi_yenile, simdi)
    veri = dict(cekirdek)
    veri['pypi_durumu'] = pypi

    onceki_zaman = None
    if isinstance(mevcut, dict) and isinstance(mevcut.get('olusturma_zamani'), str):
        onceki_zaman = mevcut['olusturma_zamani']
        onceki_karsilastir = {k: v for k, v in mevcut.items() if k != 'olusturma_zamani'}
        if onceki_karsilastir == veri:
            veri['olusturma_zamani'] = onceki_zaman
            return veri
    veri['olusturma_zamani'] = simdi
    return veri


def katalog_oku(dizin: Path | None = None) -> dict[str, Any]:
    """``.autopilot/PYTHON_KATALOGU.json`` dosyasını okur."""
    yol = state._dizin_al(dizin) / KATALOG_DOSYA_ADI
    try:
        veri = json.loads(yol.read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as hata:
        raise KatalogHatasi(
            f'Katalog okunamadı ({yol}); önce "katalog --tara --yaz" çalıştırın: {hata}'
        ) from hata
    if not isinstance(veri, dict):
        raise KatalogHatasi(f'Katalog JSON nesnesi olmalıdır: {yol}')
    return veri


def katalog_yaz(veri: dict[str, Any], dizin: Path | None = None) -> tuple[bool, Path]:
    """Kataloğu yazar; içerik aynıysa dosyaya dokunmaz."""
    hedef = state._dizin_al(dizin) / KATALOG_DOSYA_ADI
    icerik = _json_metni(veri)
    try:
        if hedef.read_text(encoding='utf-8') == icerik:
            return False, hedef
    except (OSError, UnicodeDecodeError):
        pass
    _atomik_yaz(hedef, icerik)
    return True, hedef


def katalog_uret_ve_yaz(
    kaynak_kok: Path | None = None,
    dizin: Path | None = None,
    pypi_yenile: bool = False,
    yazdir: Callable[[str], None] | None = None,
) -> tuple[dict[str, Any], bool, Path]:
    """Kataloğu üretir, önceki zaman damgalarını korur ve idempotent yazar."""
    onceki: dict[str, Any] | None = None
    try:
        onceki = katalog_oku(dizin)
    except KatalogHatasi:
        onceki = None
    veri = katalog_uret(
        kaynak_kok=kaynak_kok,
        mevcut=onceki,
        pypi_yenile=pypi_yenile,
        yazdir=yazdir,
    )
    degisti, yol = katalog_yaz(veri, dizin)
    return veri, degisti, yol


def katalog_dogrula(veri: Any) -> list[str]:
    """Katalog sözlüğünün iç tutarlılığını denetler; sorun listesi döndürür."""
    sorunlar: list[str] = []
    if not isinstance(veri, dict):
        return ['Katalog kökü JSON nesnesi değil.']
    if veri.get('sema_surumu') != SEMASI_SURUMU:
        sorunlar.append(f'Katalog sema_surumu {SEMASI_SURUMU} olmalıdır.')
    if veri.get('surum_sirasi') != list(SURUMLER):
        sorunlar.append('Katalog surum_sirasi beklenen 3.0–3.15 listesi değil.')
    if not isinstance(veri.get('olusturma_zamani'), str) or not veri.get('olusturma_zamani'):
        sorunlar.append('Katalog olusturma_zamani eksik.')

    api = veri.get('api')
    if not isinstance(api, dict) or not api:
        sorunlar.append('Katalog api bölümü boş veya nesne değil.')
        api = {}
    hesaplanan_kategori: dict[str, dict[str, int]] = {
        k: {'benzersiz': 0, '3.15_mevcut': 0, 'kaldirilmis': 0} for k in KATEGORILER
    }
    hesaplanan_kaldirilan: list[str] = []
    hesaplanan_yeni: dict[str, list[str]] = {dal: [] for dal in SURUMLER[1:]}
    gecerli_sayisi = 0
    for kimlik, kayit in api.items():
        if not isinstance(kimlik, str) or not isinstance(kayit, dict):
            sorunlar.append(f'Geçersiz api girdisi: {kimlik!r}')
            continue
        try:
            kategori = _kategori_bul(kimlik)
        except KatalogHatasi:
            sorunlar.append(f'Bilinmeyen kategori: {kimlik!r}')
            continue
        maske = kayit.get('maske')
        if not isinstance(maske, int) or isinstance(maske, bool) or not (0 < maske < (1 << len(SURUMLER))):
            sorunlar.append(f'{kimlik}: maske geçersiz ({maske!r}).')
            continue
        gecerli_sayisi += 1
        indeksler = [i for i in range(len(SURUMLER)) if maske & (1 << i)]
        ilk, son = SURUMLER[indeksler[0]], SURUMLER[indeksler[-1]]
        kaldirildi = not bool(maske & (1 << (len(SURUMLER) - 1)))
        if kayit.get('ilk') != ilk or kayit.get('son') != son:
            sorunlar.append(f'{kimlik}: ilk/son alanları maskeyle uyuşmuyor.')
        if kayit.get('kaldirildi') is not kaldirildi:
            sorunlar.append(f'{kimlik}: kaldirildi alanı maskeyle uyuşmuyor.')
        hesaplanan_kategori[kategori]['benzersiz'] += 1
        if kaldirildi:
            hesaplanan_kategori[kategori]['kaldirilmis'] += 1
            hesaplanan_kaldirilan.append(kimlik)
        else:
            hesaplanan_kategori[kategori]['3.15_mevcut'] += 1
        if indeksler[0] > 0:
            hesaplanan_yeni[SURUMLER[indeksler[0]]].append(kimlik)

    if gecerli_sayisi != len(api):
        sorunlar.append('Katalog api içinde geçersiz girdiler var.')

    # Kategoriler
    kategoriler = veri.get('kategoriler')
    if not isinstance(kategoriler, dict):
        sorunlar.append('Katalog kategoriler bölümü eksik.')
        kategoriler = {}
    for kategori in KATEGORILER:
        ozet = kategoriler.get(kategori)
        if not isinstance(ozet, dict):
            sorunlar.append(f'Kategori eksik: {kategori}')
            continue
        for i, dal in enumerate(SURUMLER):
            beklenen = sum(
                1 for k, kayit in api.items()
                if isinstance(kayit, dict) and isinstance(kayit.get('maske'), int)
                and not isinstance(kayit.get('maske'), bool)
                and _kategori_esit(k, kategori)
                and kayit['maske'] & (1 << i)
            )
            if ozet.get(dal) != beklenen:
                sorunlar.append(
                    f'{kategori}.{dal}: sayı {ozet.get(dal)!r}, beklenen {beklenen} değil.'
                )
        beklenen_benzersiz = sum(
            1 for k, kayit in api.items()
            if isinstance(kayit, dict) and _kategori_esit(k, kategori)
        )
        beklenen_kaldi = sum(
            1 for k, kayit in api.items()
            if isinstance(kayit, dict) and _kategori_esit(k, kategori)
            and isinstance(kayit.get('maske'), int)
            and not (kayit['maske'] & (1 << (len(SURUMLER) - 1)))
        )
        if ozet.get('benzersiz_tarihsel') != beklenen_benzersiz:
            sorunlar.append(f'{kategori}.benzersiz_tarihsel tutarsız.')
        if ozet.get('kaldirilan') != beklenen_kaldi:
            sorunlar.append(f'{kategori}.kaldirilan tutarsız.')
    if set(kategoriler) != set(KATEGORILER):
        sorunlar.append('Katalog kategoriler kümesi beklenen 12 kategori değil.')

    if veri.get('kaldirilanlar') != sorted(hesaplanan_kaldirilan):
        sorunlar.append('Katalog kaldirilanlar listesi tutarsız.')
    yeni = veri.get('yeni_eklenenler_surume_gore')
    if not isinstance(yeni, dict):
        sorunlar.append('Katalog yeni_eklenenler_surume_gore eksik.')
    else:
        if set(yeni) != set(SURUMLER[1:]):
            sorunlar.append('yeni_eklenenler_surume_gore sürüm anahtarları 3.1–3.15 değil.')
        for dal in SURUMLER[1:]:
            if yeni.get(dal) != sorted(hesaplanan_yeni[dal]):
                sorunlar.append(f'yeni_eklenenler_surume_gore.{dal} tutarsız.')

    toplam = veri.get('hesaplanan_toplamlar')
    if not isinstance(toplam, dict):
        sorunlar.append('Katalog hesaplanan_toplamlar eksik.')
    else:
        beklenen_kaldirilmis = len(hesaplanan_kaldirilan)
        if toplam.get('benzersiz_api_tarihsel_birlesim') != len(api):
            sorunlar.append('hesaplanan_toplamlar.benzersiz_api_tarihsel_birlesim tutarsız.')
        if toplam.get('bu_aralikta_hala_mevcut') != len(api) - beklenen_kaldirilmis:
            sorunlar.append('hesaplanan_toplamlar.bu_aralikta_hala_mevcut tutarsız.')
        if toplam.get('bu_aralikta_kaldirilmis') != beklenen_kaldirilmis:
            sorunlar.append('hesaplanan_toplamlar.bu_aralikta_kaldirilmis tutarsız.')
        if toplam.get('kategori_bazinda') != hesaplanan_kategori:
            sorunlar.append('hesaplanan_toplamlar.kategori_bazinda tutarsız.')
        if not isinstance(toplam.get('yontem_notu'), str) or not toplam['yontem_notu'].strip():
            sorunlar.append('hesaplanan_toplamlar.yontem_notu eksik.')

    kaynaklar = veri.get('kaynaklar')
    if not isinstance(kaynaklar, list) or len(kaynaklar) != len(CPYTHON_DAGLARI):
        sorunlar.append('Katalog kaynaklar listesi 16 arşiv içermiyor.')
    else:
        for kayit, (dal, surum) in zip(kaynaklar, CPYTHON_DAGLARI):
            if not isinstance(kayit, dict):
                sorunlar.append('Kaynak kaydı nesne değil.')
                continue
            if kayit.get('dal') != dal or kayit.get('surum') != surum:
                sorunlar.append(f'Kaynak sırası/etiketi beklenen {dal}/{surum} değil.')
            if not isinstance(kayit.get('url'), str) or not kayit['url'].startswith('https://'):
                sorunlar.append(f'{surum}: kaynak URL geçersiz.')
            if not isinstance(kayit.get('boyut'), int) or kayit['boyut'] <= 0:
                sorunlar.append(f'{surum}: kaynak boyutu geçersiz.')
            ozet = kayit.get('sha256')
            if not isinstance(ozet, str) or len(ozet) != 64 or not all(
                c in '0123456789abcdef' for c in ozet
            ):
                sorunlar.append(f'{surum}: kaynak sha256 geçersiz.')

    yontem = veri.get('yontem')
    if not isinstance(yontem, dict):
        sorunlar.append('Katalog yontem bölümü eksik.')
    else:
        if yontem.get('surumler') != list(SURUMLER):
            sorunlar.append('yontem.surumler beklenen 3.0–3.15 listesi değil.')
        if not isinstance(yontem.get('bilinen_sinirlar'), list) or not yontem['bilinen_sinirlar']:
            sorunlar.append('yontem.bilinen_sinirlar eksik.')

    pypi = veri.get('pypi_durumu')
    if not isinstance(pypi, dict):
        sorunlar.append('Katalog pypi_durumu eksik.')
    else:
        if pypi.get('kaynak') != _PYPI_URL:
            sorunlar.append('pypi_durumu.kaynak https://pypi.org/ olmalıdır.')
        for alan in ('projeler', 'release_kayitlari', 'dosyalar'):
            deger = pypi.get(alan)
            if not isinstance(deger, int) or isinstance(deger, bool) or deger <= 0:
                sorunlar.append(f'pypi_durumu.{alan} pozitif tam sayı değil.')
        if not isinstance(pypi.get('dogrulama_zamani'), str) or not pypi.get('dogrulama_zamani'):
            sorunlar.append('pypi_durumu.dogrulama_zamani eksik.')
        if not isinstance(pypi.get('not'), str) or not pypi['not'].strip():
            sorunlar.append('pypi_durumu.not eksik.')

    if not isinstance(veri.get('taranamayan_kaynaklar'), list):
        sorunlar.append('Katalog taranamayan_kaynaklar liste değil.')
    if not isinstance(veri.get('haric_tutulan_moduller'), list):
        sorunlar.append('Katalog haric_tutulan_moduller liste değil.')
    if not isinstance(veri.get('ayraclar'), dict):
        sorunlar.append('Katalog ayraclar bölümü eksik.')
    return sorunlar


def _kategori_esit(kimlik: str, kategori: str) -> bool:
    return isinstance(kimlik, str) and kimlik.startswith(kategori + ':')


def katalog_ozet_metni(veri: dict[str, Any]) -> str:
    """Katalog veya tarama çekirdeğinden Türkçe özet metni üretir."""
    satirlar: list[str] = ['Python 3.0–3.15 kaynak tabanlı API kataloğu']
    satirlar.append(f"  Şema sürümü      : {veri.get('sema_surumu', '-')}")
    if veri.get('olusturma_zamani'):
        satirlar.append(f"  Oluşturma zamanı : {veri.get('olusturma_zamani')}")
    kaynaklar = veri.get('kaynaklar', [])
    if isinstance(kaynaklar, list):
        satirlar.append(f'  Kaynak arşivleri : {len(kaynaklar)} CPython .tgz')
    toplam = veri.get('hesaplanan_toplamlar', {})
    if isinstance(toplam, dict):
        satirlar.append(
            '  Toplam API       : {} benzersiz (3.15’te mevcut: {}, kaldırılmış: {})'.format(
                toplam.get('benzersiz_api_tarihsel_birlesim', 0),
                toplam.get('bu_aralikta_hala_mevcut', 0),
                toplam.get('bu_aralikta_kaldirilmis', 0),
            )
        )
    kategoriler = veri.get('kategoriler', {})
    satirlar.append('  Kategori bazında (benzersiz / 3.15 mevcut / kaldırılan):')
    if isinstance(kategoriler, dict):
        for kategori in KATEGORILER:
            ozet = kategoriler.get(kategori)
            if not isinstance(ozet, dict):
                continue
            benzersiz = int(ozet.get('benzersiz_tarihsel', 0))
            kaldi = int(ozet.get('kaldirilan', 0))
            satirlar.append(
                f'    {kategori:<22}: {benzersiz:>5} / {benzersiz - kaldi:>5} / {kaldi:>4}'
            )
    b73 = veri.get('builtins_73_karsilastirmasi')
    if isinstance(b73, dict) and b73.get('tanimlar'):
        satirlar.append('  3.15 builtins 73 doğrulaması:')
        for kayit in b73['tanimlar']:
            if isinstance(kayit, dict):
                isaret = ' = 73' if kayit.get('esit_73') else ''
                satirlar.append(f"    - {kayit.get('tanim')}: {kayit.get('sayi')}{isaret}")
    pypi = veri.get('pypi_durumu')
    if isinstance(pypi, dict) and pypi.get('projeler'):
        satirlar.append(
            '  PyPI canlı deposu (uyumluluk değil): {} proje, {} release, {} dosya '
            '(zaman: {})'.format(
                pypi.get('projeler'), pypi.get('release_kayitlari'),
                pypi.get('dosyalar'), pypi.get('dogrulama_zamani'),
            )
        )
    taranamayan = veri.get('taranamayan_kaynaklar', [])
    if isinstance(taranamayan, list) and taranamayan:
        satirlar.append(f'  Atlanan/uyarı kaydı: {len(taranamayan)}')
    return '\n'.join(satirlar)
