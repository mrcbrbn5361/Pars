"""PARS ve Python çalışma zamanı envanteri üretimi.

Tüm bölümler gerçek çalışma zamanı nesnelerinden (``pars.cekirdek.esleme``,
``pars.cekirdek.yurutucu``, ``pars.cekirdek.dinamik_kopru``,
``pars.standart``, ``builtins``) ve ``veriler/`` kataloglarından okunur;
sabit sayı veya uydurma eşleme içermez.

Anahtarlar ASCII snake_case'tir, tüm listeler ve sözlükler kararlı biçimde
sıralanır; aynı çalışma zamanında üretilen envanter birebir aynıdır.
"""

from __future__ import annotations

import builtins
import importlib
import json
import platform
from pathlib import Path
from typing import Any

from . import state

__all__ = ['envanter_uret', 'envanter_yaz']

_VERILER_DIZINI = Path(__file__).resolve().parent / 'veriler'

#: Envantere dâhil edilen 14 gerçek Python tipi (metot kapsamı için).
_METOT_TIPLERI: tuple[str, ...] = (
    'bool',
    'bytearray',
    'bytes',
    'complex',
    'dict',
    'float',
    'frozenset',
    'int',
    'io.TextIOWrapper',
    'list',
    'range',
    'set',
    'str',
    'tuple',
)

#: Belgelenmiş PARS sarmalayıcılarının Python hedefleri.
#: Nesne kimliği (``is``) ile doğrulanır; dışa aktarılmayan PARS paket
#: yöneticisi işlevleri (``_paket_yukle``, ``_paket_listele``) hariç tutulur.
_SARMALEYICI_TABLOSU: tuple[tuple[str, str, str], ...] = (
    ('_yaz', 'print', 'print'),
    ('_girdial', 'input', 'input'),
    ('_utf8_acik', 'open', 'open'),
    ('_aralik', 'range', 'range'),
    ('_modul_al', 'importlib.import_module', 'importlib.import_module'),
)

#: ``_sitebuiltins`` yardımcı nesnelerinin Python karşılıkları.
_SITEBUILTIN_ESLEMES: dict[str, str] = {
    '_Helper': 'help',
    'Quitter': 'quit',
}

#: Türkçe dizide bulunmayan karakter (ASCII) ayrımı için eşik.
_ASCII_ESIK = 128


def _json_yuku(ad: str) -> dict[str, Any]:
    """Paket ``veriler/`` dizinindeki JSON kataloğunu UTF-8 olarak okur."""
    yol = _VERILER_DIZINI / ad
    try:
        veri = json.loads(yol.read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as hata:
        raise state.DurumHatasi(f'Katalog okunamadı ({yol}): {hata}') from hata
    if not isinstance(veri, dict):
        raise state.DurumHatasi(f'Katalog JSON nesnesi olmalıdır: {yol}')
    return veri


def _orani(bolunen: int, bolen: int) -> float:
    if bolen == 0:
        return 0.0
    return round(bolunen / bolen, 4)


def _python_katalogu_ozeti(dizin: Path | None = None) -> dict[str, Any]:
    """``PYTHON_KATALOGU.json`` varsa özet pointer'ını, yoksa durum bilgisini döndürür."""
    hedef = state._dizin_al(dizin) / 'PYTHON_KATALOGU.json'
    if not hedef.is_file():
        return {
            'dosya': 'PYTHON_KATALOGU.json',
            'mevcut': False,
            'not': 'Kaynak tabanlı katalog henüz üretilmedi; '
                   'python -m tools.pars_autopilot katalog --tara --yaz ile oluşturulur.',
        }
    try:
        veri = json.loads(hedef.read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as hata:
        return {
            'dosya': 'PYTHON_KATALOGU.json',
            'mevcut': False,
            'hata': str(hata),
        }
    if not isinstance(veri, dict):
        return {
            'dosya': 'PYTHON_KATALOGU.json',
            'mevcut': False,
            'hata': 'Katalog kökü JSON nesnesi değil.',
        }
    toplam = veri.get('hesaplanan_toplamlar', {})
    if not isinstance(toplam, dict):
        toplam = {}
    kategori_bazinda = toplam.get('kategori_bazinda', {})
    if not isinstance(kategori_bazinda, dict):
        kategori_bazinda = {}
    return {
        'dosya': 'PYTHON_KATALOGU.json',
        'mevcut': True,
        'sema_surumu': veri.get('sema_surumu'),
        'olusturma_zamani': veri.get('olusturma_zamani'),
        'benzersiz_api_tarihsel_birlesim': toplam.get('benzersiz_api_tarihsel_birlesim'),
        'bu_aralikta_hala_mevcut': toplam.get('bu_aralikta_hala_mevcut'),
        'bu_aralikta_kaldirilmis': toplam.get('bu_aralikta_kaldirilmis'),
        'kategori_bazinda': kategori_bazinda,
        'not': 'Kaynak tabanlı otoriter katalog .autopilot/PYTHON_KATALOGU.json; '
               'python_surumleri özeti geriye uyumluluk için korunur.',
    }


def _tip_al(ad: str) -> Any:
    """Noktalı veya yerleşik tip adını gerçek çalışma zamanı nesnesine çevirir."""
    if '.' in ad:
        modul_adi, nitelik = ad.rsplit('.', 1)
        return getattr(importlib.import_module(modul_adi), nitelik)
    return getattr(builtins, ad)


def _yerlesik_eslesmesi_uret(
    pars_builtins: dict[str, Any],
) -> tuple[dict[str, str], list[str], dict[str, list[str]]]:
    """PARS yerleşiklerinin gerçek Python karşılıklarını türetir.

    Önce sarmalayıcı kimlikleri, ardından ``__name__``/modül, tekil değerler
    ve ``_sitebuiltins`` sınıfları kontrol edilir. PARS'a özgü yardımcılar
    (``pars.cekirdek.turkce.*``) ve paket yöneticisi işlevleri Python
    yerleşiği eşlemesine dâhil edilmez.
    """
    sarmalayicilar: dict[str, Any] = {}
    for kaynak_ad, _hedef, _gorunen in _SARMALEYICI_TABLOSU:
        sarmalayicilar[kaynak_ad] = getattr(
            importlib.import_module('pars.cekirdek.esleme'), kaynak_ad
        )

    eslesme: dict[str, str] = {}
    harici_pars_yerlesikleri: list[str] = []
    kullanilan_sarmalayicilar: dict[str, list[str]] = {}

    for ad in sorted(pars_builtins):
        deger = pars_builtins[ad]

        if deger is True:
            eslesme[ad] = 'True'
            continue
        if deger is False:
            eslesme[ad] = 'False'
            continue
        if deger is None:
            eslesme[ad] = 'None'
            continue

        for kaynak_ad, hedef, gorunen in _SARMALEYICI_TABLOSU:
            if deger is sarmalayicilar[kaynak_ad]:
                eslesme[ad] = hedef
                kullanilan_sarmalayicilar.setdefault(gorunen, []).append(ad)
                break
        if ad in eslesme:
            continue

        tip = type(deger)
        modul = getattr(tip, '__module__', None)
        sinif = getattr(tip, '__name__', None)
        if modul == '_sitebuiltins' and sinif in _SITEBUILTIN_ESLEMES:
            eslesme[ad] = _SITEBUILTIN_ESLEMES[sinif]
            continue
        ad_modul = getattr(deger, '__module__', None)
        ad_adi = getattr(deger, '__name__', None)
        if ad_modul == 'builtins' and isinstance(ad_adi, str):
            eslesme[ad] = ad_adi
            continue
        # PARS'a özgü yardımcılar ve paket yöneticisi işlevlerinin Python
        # yerleşiği karşılığı yoktur; eşlemeye dâhil edilmezler.
        harici_pars_yerlesikleri.append(ad)

    return (
        dict(sorted(eslesme.items())),
        sorted(harici_pars_yerlesikleri),
        {ad: sorted(kullanan) for ad, kullanan in sorted(kullanilan_sarmalayicilar.items())},
    )


def envanter_uret(dizin: Path | None = None) -> dict[str, Any]:
    """Çalışma zamanından ve kataloglardan tam envanter sözlüğü üretir.

    Args:
        dizin: Yalnızca ``state`` ile uyumlu imza için isteğe bağlı durum
            dizini; envanter içeriği durum dosyalarından bağımsızdır.

    Returns:
        Kararlı sıralı, UTF-8/JSON serileştirilebilir envanter sözlüğü.
    """
    esleme = importlib.import_module('pars.cekirdek.esleme')
    yurutucu = importlib.import_module('pars.cekirdek.yurutucu')
    dinamik = importlib.import_module('pars.cekirdek.dinamik_kopru')
    standart = importlib.import_module('pars.standart')

    kelime_esleme: dict[str, str] = dict(esleme.KELIME_ESLEME)
    pars_builtins: dict[str, Any] = dict(esleme.PARS_BUILTINS)
    pars_istisnalar: dict[str, Any] = dict(esleme.PARS_ISTISNALAR)
    metot_esleme: dict[str, str] = dict(esleme.METOT_ESLEME)
    standart_moduller: list[tuple[str, str, str]] = list(yurutucu.STANDART_MODULLER)
    standart_all: list[str] = list(standart.__all__)
    dinamik_esleme: dict[str, str] = dict(dinamik.KELIME_ESLEME)

    python_yerlesikleri = sorted(
        ad for ad in dir(builtins) if not ad.startswith('_')
    )
    eslesme, eslenmeyen_pars, sarmalayicilar = _yerlesik_eslesmesi_uret(
        pars_builtins
    )
    eslenen_python = sorted(set(eslesme.values()))
    eslenmeyen_python = sorted(set(python_yerlesikleri) - set(eslenen_python))

    python_metotlari: dict[str, list[str]] = {}
    metot_kapsami: dict[str, dict[str, Any]] = {}
    eslenen_metot_degerleri = sorted(set(metot_esleme.values()))
    for tip_adi in sorted(_METOT_TIPLERI):
        tip = _tip_al(tip_adi)
        metotlar = sorted(
            ad for ad in dir(tip)
            if not ad.startswith('_') and callable(getattr(tip, ad, None))
        )
        python_metotlari[tip_adi] = metotlar
        eslenen = sorted(set(metotlar) & set(eslenen_metot_degerleri))
        metot_kapsami[tip_adi] = {
            'python_metot_sayisi': len(metotlar),
            'eslenen_sayisi': len(eslenen),
            'eslenen_metotlar': eslenen,
            'eslenmeyen_metotlar': sorted(set(metotlar) - set(eslenen)),
            'kapsam_orani': _orani(len(eslenen), len(metotlar)),
        }

    turkce_eslemeler = {
        'anahtar_kelimeler': dict(sorted(kelime_esleme.items())),
        'sayisi': len(kelime_esleme),
        'benzersiz_python_anahtar_kelimeleri': sorted(set(kelime_esleme.values())),
        'benzersiz_sayisi': len(set(kelime_esleme.values())),
        'turkce_karakterli_sayisi': sum(
            1 for ad in kelime_esleme if any(ord(c) >= _ASCII_ESIK for c in ad)
        ),
        'ascii_sayisi': sum(
            1 for ad in kelime_esleme if all(ord(c) < _ASCII_ESIK for c in ad)
        ),
        'dinamik_kopru_eslemeleri': dict(sorted(dinamik_esleme.items())),
        'dinamik_kopru_esleme_sayisi': len(dinamik_esleme),
        'kategori_sayilari': {
            'anahtar_kelime': len(kelime_esleme),
            'yerlesik': len(pars_builtins),
            'istisna': len(pars_istisnalar),
            'metot': len(metot_esleme),
            'dinamik_kopru': len(dinamik_esleme),
        },
    }

    surum_katalogu = _json_yuku('python_surumleri.json')
    pypi_katalogu = _json_yuku('pypi_kategorileri.json')
    surumler = surum_katalogu.get('surumler', [])
    pypi_kategoriler = pypi_katalogu.get('kategoriler', [])
    pars_durum_sayilari: dict[str, int] = {}
    for surum in surumler:
        for ozellik in surum.get('ozellikler', []):
            durum = str(ozellik.get('pars_durumu', 'planlandi'))
            pars_durum_sayilari[durum] = pars_durum_sayilari.get(durum, 0) + 1

    ortalama_metot_kapsami = _orani(
        sum(bilgi['eslenen_sayisi'] for bilgi in metot_kapsami.values()),
        sum(bilgi['python_metot_sayisi'] for bilgi in metot_kapsami.values()),
    )

    envanter: dict[str, Any] = {
        'sema_surumu': 1,
        'tarayici': {
            'ad': 'tools.pars_autopilot.inventory',
            'python_surumu': platform.python_version(),
            'platform': platform.system(),
            'kaynaklar': [
                'pars.cekirdek.esleme',
                'pars.cekirdek.yurutucu',
                'pars.cekirdek.dinamik_kopru',
                'pars.standart',
                'builtins',
                'veriler/python_surumleri.json',
                'veriler/pypi_kategorileri.json',
            ],
        },
        'python_yerlesikleri': python_yerlesikleri,
        'pars_yerlesikleri': sorted(pars_builtins),
        'pars_istisnalari': [
            {'ad': ad, 'python': getattr(pars_istisnalar[ad], '__name__', str(pars_istisnalar[ad]))}
            for ad in sorted(pars_istisnalar)
        ],
        'yerlesik_eslesmesi': eslesme,
        'yerlesik_kapsami': {
            'python_yerlesik_sayisi': len(python_yerlesikleri),
            'eslenen_python_yerlesik_sayisi': len(eslenen_python),
            'eslenmeyen_python_yerlesikler': eslenmeyen_python,
            'pars_yerlesik_sayisi': len(pars_builtins),
            'eslenen_pars_yerlesik_sayisi': len(eslesme),
            'eslenmeyen_pars_yerlesikler': eslenmeyen_pars,
            'sarmalayicilar': sarmalayicilar,
            'python_kapsam_orani': _orani(len(eslenen_python), len(python_yerlesikleri)),
            'pars_kapsam_orani': _orani(len(eslesme), len(pars_builtins)),
        },
        'python_metotlari': python_metotlari,
        'metot_eslesmesi': dict(sorted(metot_esleme.items())),
        'metot_kapsami': metot_kapsami,
        'standart_kutuphane': {
            'moduller': [
                {'ad': ad, 'gorunen_ad': gorunen, 'yol': yol}
                for ad, gorunen, yol in sorted(standart_moduller, key=lambda kayit: kayit[0])
            ],
            'modul_sayisi': len(standart_moduller),
            'pars_standart_all': sorted(standart_all),
            'all_sayisi': len(standart_all),
            'tanimli_adlar': sorted({kayit[0] for kayit in standart_moduller}),
            'dinamik_kopru': True,
            'dinamik_kopru_modulu': dinamik.__name__,
            'not': 'Elle yazılmış Türkçe modüller ve dinamik vekil köprüsü birlikte kullanılır.',
        },
        'turkce_eslemeler': turkce_eslemeler,
        'python_surumleri': surumler,
        'python_katalogu': _python_katalogu_ozeti(dizin),
        'pypi_kategorileri': pypi_kategoriler,
        'uyumluluk_ozeti': {
            'python_surumu': platform.python_version(),
            'python_yerlesik_sayisi': len(python_yerlesikleri),
            'pars_yerlesik_sayisi': len(pars_builtins),
            'eslenen_pars_yerlesik_sayisi': len(eslesme),
            'eslenen_python_yerlesik_sayisi': len(eslenen_python),
            'yerlesik_kapsam_orani': _orani(len(eslenen_python), len(python_yerlesikleri)),
            'istisna_sayisi': len(pars_istisnalar),
            'benzersiz_python_istisna_sayisi': len(
                {bilgi['python'] for bilgi in [
                    {'python': getattr(pars_istisnalar[ad], '__name__', str(pars_istisnalar[ad]))}
                    for ad in sorted(pars_istisnalar)
                ]}
            ),
            'anahtar_kelime_sayisi': len(kelime_esleme),
            'metot_esleme_sayisi': len(metot_esleme),
            'eslenen_python_metot_sayisi': len(eslenen_metot_degerleri),
            'ortalama_metot_kapsam_orani': ortalama_metot_kapsami,
            'standart_modul_sayisi': len(standart_moduller),
            'pars_standart_all_sayisi': len(standart_all),
            'dinamik_kopru': True,
            'python_surum_sayisi': len(surumler),
            'python_ozellik_sayisi': sum(len(s.get('ozellikler', [])) for s in surumler),
            'pars_durum_sayilari': dict(sorted(pars_durum_sayilari.items())),
            'pypi_kategori_sayisi': len(pypi_kategoriler),
            'pypi_paket_sayisi': sum(
                len(kategori.get('paketler', [])) for kategori in pypi_kategoriler
            ),
        },
    }
    return envanter


def envanter_yaz(dizin: Path | None = None) -> dict[str, Any]:
    """Envanteri ``INVENTORY.json`` dosyasına yazar; aynıysa yeniden yazmaz.

    Returns:
        Üretilen (veya mevcutla aynı olan) envanter sözlüğü.
    """
    envanter = envanter_uret(dizin)
    hedef = state._dizin_al(dizin) / state.DOSYA_ADLARI['INVENTORY']
    icerik = json.dumps(envanter, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
    try:
        if hedef.read_text(encoding='utf-8') == icerik:
            return envanter
    except OSError:
        pass
    state.json_yaz('INVENTORY', envanter, dizin)
    return envanter
