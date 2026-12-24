"""PARS otopilot komut satırı arayüzü.

Kullanım:
    python -m tools.pars_autopilot durum
    python -m tools.pars_autopilot sonraki [--sec]
    python -m tools.pars_autopilot gorev <gorev_id> <durum> [--not METIN]
    python -m tools.pars_autopilot envanter [--yaz]
    python -m tools.pars_autopilot katalog [--indir] [--tara] [--yaz] [--ozet]
    python -m tools.pars_autopilot surum [--sonraki] [--yaz]
    python -m tools.pars_autopilot ilerleme --calistirma-id ID --toplam N \
        --basarili N --basarisiz N [--lint METIN] [--mypy METIN] [--not METIN]
    python -m tools.pars_autopilot kontrol
    python -m tools.pars_autopilot kilidi-ac
    python -m tools.pars_autopilot --yardim
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

from . import cpython_tarayici, inventory, state, versioning

__all__ = ['main']

_KOK = Path(__file__).resolve().parents[2]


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


def _pars_surumu() -> str:
    """Tek kaynak olan ``pars/__init__.py`` içindeki sürümü okur."""
    baslangic = (_KOK / 'pars' / '__init__.py').read_text(encoding='utf-8')
    for satir in baslangic.splitlines():
        if satir.startswith('__version__'):
            parca = satir.split('=', 1)
            if len(parca) == 2:
                return parca[1].strip().strip('\'"')
    raise state.DurumHatasi('pars/__init__.py içinde __version__ bulunamadı.')


def _yaz(metin: str = '') -> None:
    sys.stdout.write(metin + '\n')


def _hata(metin: str) -> None:
    sys.stderr.write(metin + '\n')


def _durum_komutu(_args: argparse.Namespace) -> int:
    ozet = state.durum_ozeti()
    _yaz('PARS Otopilot Durumu')
    _yaz(f"  Proje           : {ozet['proje']}")
    _yaz(f"  Mevcut sürüm    : {ozet['mevcut_surum']}")
    _yaz(f"  Hedef sürüm     : {ozet['hedef_surum']}")
    _yaz(f"  Sürüm kaydı     : {ozet['version_mevcut']} → "
         f"{ozet['version_sonraki']} (hedef: {ozet['version_hedef']})")
    _yaz(f"  Aktif aşama     : {ozet['aktif_asama']}")
    _yaz(f"  Aktif görev     : {ozet['aktif_gorev'] or '-'}")
    _yaz(f"  Sıradaki görev  : {ozet['siradaki_gorev'] or '-'}")
    _yaz(f"  Genel durum     : {ozet['durum']}")
    _yaz(f"  Aşama / Görev   : {ozet['asama_sayisi']} / {ozet['gorev_sayisi']}")
    _yaz('  Görev durumları : ' + ', '.join(
        f'{durum}={sayi}' for durum, sayi in ozet['gorev_durum_sayilari'].items()
    ))
    _yaz(f"  Kilit           : {'dolu' if ozet['kilitli'] else 'serbest'}")
    _yaz(f"  Güncelleme      : {ozet['guncelleme_zamani'] or '-'}")
    progress_yolu = state._dizin_al() / state.DOSYA_ADLARI['PROGRESS']
    if progress_yolu.exists():
        progress = state.json_oku('PROGRESS')
        ozet_kayit = progress.get('ozet', {})
        _yaz(f"  Kayıt sayısı    : {ozet_kayit.get('kayit_sayisi', 0)}")
        son = ozet_kayit.get('son_calistirma')
        if isinstance(son, dict):
            _yaz(f"  Son çalıştırma  : {son.get('calistirma_id')} "
                 f"({son.get('basarili')}/{son.get('toplam')} başarılı)")
    return 0


def _sonraki_komutu(args: argparse.Namespace) -> int:
    gorev = state.siradaki_gorev_sec(kilitle=args.sec)
    if gorev is None:
        _yaz('Sırada bekleyen görev yok.')
        return 0
    roadmap = state.json_oku('ROADMAP')
    asama_adi = ''
    for asama in roadmap.get('asamalar', []):
        for kayit in asama.get('gorevler', []):
            if isinstance(kayit, dict) and kayit.get('id') == gorev.get('id'):
                asama_adi = str(asama.get('id', ''))
                break
        if asama_adi:
            break
    etiket = 'Seçildi' if args.sec else 'Sıradaki'
    _yaz(f'{etiket}: {gorev["id"]} [{asama_adi}] — {gorev.get("ad", "")}')
    if args.sec:
        _yaz(f'Durum: {gorev.get("durum")}')
    return 0


def _gorev_komutu(args: argparse.Namespace) -> int:
    with state.kilit():
        gorev = state.gorev_durumu_guncelle(
            args.gorev_id, args.durum, notlar=args.not_metni
        )
    _yaz(f'Görev güncellendi: {gorev["id"]} → {gorev["durum"]}')
    if args.not_metni is not None:
        _yaz(f'Not: {args.not_metni}')
    return 0


def _envanter_komutu(args: argparse.Namespace) -> int:
    if not args.yaz:
        envanter_verisi = inventory.envanter_uret()
        ozet = envanter_verisi['uyumluluk_ozeti']
        _yaz('PARS Çalışma Zamanı Envanteri (canlı)')
        _yaz(f"  Python sürümü       : {ozet['python_surumu']}")
        _yaz(f"  Python yerleşikleri : {ozet['python_yerlesik_sayisi']}")
        _yaz(f"  PARS yerleşikleri   : {ozet['pars_yerlesik_sayisi']} "
             f"({ozet['eslenen_pars_yerlesik_sayisi']} eşlenen)")
        _yaz(f"  Yerleşik kapsam     : {ozet['yerlesik_kapsam_orani']:.2%}")
        _yaz(f"  İstisnalar          : {ozet['istisna_sayisi']} "
             f"({ozet['benzersiz_python_istisna_sayisi']} Python sınıfı)")
        _yaz(f"  Anahtar kelimeler   : {ozet['anahtar_kelime_sayisi']}")
        _yaz(f"  Metot eşlemeleri    : {ozet['metot_esleme_sayisi']} "
             f"(ortalama kapsam {ozet['ortalama_metot_kapsam_orani']:.2%})")
        _yaz(f"  Standart modüller   : {ozet['standart_modul_sayisi']} "
             f"(dinamik köprü: {'açık' if ozet['dinamik_kopru'] else 'kapalı'})")
        _yaz(f"  Python sürüm kataloğu: {ozet['python_surum_sayisi']} sürüm, "
             f"{ozet['python_ozellik_sayisi']} özellik")
        _yaz(f"  PyPI kataloğu       : {ozet['pypi_kategori_sayisi']} kategori, "
             f"{ozet['pypi_paket_sayisi']} paket")
        return 0

    hedef = state._dizin_al() / state.DOSYA_ADLARI['INVENTORY']
    onceki = ''
    try:
        onceki = hedef.read_text(encoding='utf-8')
    except OSError:
        pass
    with state.kilit():
        envanter_yazilan = inventory.envanter_yaz()
    yeni = json.dumps(
        envanter_yazilan, ensure_ascii=False, indent=2, sort_keys=True
    ) + '\n'
    _yaz(f'Envanter dosyası: {hedef}')
    _yaz('İçerik değişmedi, yeniden yazılmadı.' if onceki == yeni else 'Envanter yazıldı.')
    return 0


def _katalog_komutu(args: argparse.Namespace) -> int:
    if args.indir:
        _yaz('CPython kaynak arşivleri hazırlanıyor...')
        kaynaklar = cpython_tarayici.kaynaklari_indir(yazdir=_yaz)
        _yaz(f'Kaynaklar hazır: {len(kaynaklar)} arşiv.')
        if not (args.tara or args.yaz or args.ozet):
            return 0

    if args.tara or args.yaz:
        if args.yaz:
            _yaz('CPython kaynakları taranıyor ve katalog yazılıyor...')
            veri, degisti, yol = cpython_tarayici.katalog_uret_ve_yaz(
                pypi_yenile=bool(args.pypi_yenile), yazdir=_yaz
            )
            _yaz(f'Katalog dosyası: {yol}')
            _yaz('İçerik değişmedi, yeniden yazılmadı.' if not degisti else 'Katalog yazıldı.')
            if args.ozet:
                _yaz(cpython_tarayici.katalog_ozet_metni(veri))
            return 0
        _yaz('CPython kaynakları taranıyor...')
        veri = cpython_tarayici.tarama_yap(yazdir=_yaz)
        if args.ozet:
            _yaz(cpython_tarayici.katalog_ozet_metni(veri))
        else:
            toplam = veri.get('hesaplanan_toplamlar', {})
            _yaz(
                'Tarama tamamlandı: {} benzersiz API (3.15 mevcut: {}, kaldırılmış: {}).'.format(
                    toplam.get('benzersiz_api_tarihsel_birlesim', 0),
                    toplam.get('bu_aralikta_hala_mevcut', 0),
                    toplam.get('bu_aralikta_kaldirilmis', 0),
                )
            )
        return 0

    try:
        veri = cpython_tarayici.katalog_oku()
    except cpython_tarayici.KatalogHatasi as hata:
        _hata(f'Hata: {hata}')
        return 1
    _yaz(cpython_tarayici.katalog_ozet_metni(veri))
    return 0


def _surum_komutu(args: argparse.Namespace) -> int:
    mevcut = _pars_surumu()
    try:
        sonraki = versioning.sonraki_surum_metni(mevcut)
    except ValueError as hata:
        _hata(f'Hata: {hata}')
        return 1

    if args.yaz:
        with state.kilit():
            yol = state._dizin_al() / state.DOSYA_ADLARI['VERSION']
            kayit: dict[str, Any] = {
                'mevcut': mevcut,
                'sonraki': sonraki,
                'hedef': sonraki,
                'kural': '9-devri',
            }
            if yol.exists():
                eski = state.json_oku('VERSION')
                if 'not' in eski:
                    kayit['not'] = eski['not']
            kayit['guncelleme_zamani'] = state._simdi_iso()
            state.json_yaz('VERSION', kayit)
        _yaz(f'VERSION.json güncellendi: {mevcut} → {sonraki}')
        return 0

    if args.sonraki:
        _yaz(sonraki)
        return 0

    _yaz(f'Mevcut sürüm : {mevcut}')
    _yaz(f'Sonraki sürüm: {sonraki}')
    _yaz('Kural        : 9-devri')
    return 0


def _ilerleme_komutu(args: argparse.Namespace) -> int:
    if min(args.toplam, args.basarili, args.basarisiz) < 0:
        _hata('Hata: Sayılar negatif olamaz.')
        return 1
    if args.basarili + args.basarisiz > args.toplam:
        _hata('Hata: başarılı + başarısız toplamı, toplamı aşamaz.')
        return 1
    kayit: dict[str, Any] = {
        'calistirma_id': args.calistirma_id,
        'toplam': args.toplam,
        'basarili': args.basarili,
        'basarisiz': args.basarisiz,
        'lint': args.lint,
        'mypy': args.mypy,
        'notlar': args.not_metni,
    }
    with state.kilit():
        progress = state.ilerleme_kaydet(kayit)
    ozet = progress['ozet']
    _yaz(f"İlerleme kaydedildi: {args.calistirma_id}")
    _yaz(f"  Başarılı: {args.basarili}/{args.toplam}, "
         f"başarısız: {args.basarisiz}")
    _yaz(f"  Görev özeti: {ozet['tamamlanan_gorev']}/{ozet['toplam_gorev']} "
         f"tamamlandı, {ozet['gecen_gorev']} geçti")
    return 0


def _kontrol_komutu(_args: argparse.Namespace) -> int:
    sorunlar: list[str] = []
    dizin = state._dizin_al()

    for anahtar, dosya_adi in state.DOSYA_ADLARI.items():
        yol = dizin / dosya_adi
        if not yol.is_file():
            sorunlar.append(f'Eksik durum dosyası: {dosya_adi}')
            continue
        try:
            state.json_oku(anahtar)
        except state.DurumHatasi as hata:
            sorunlar.append(str(hata))

    if sorunlar:
        for sorun in sorunlar:
            _hata(f'Hata: {sorun}')
        return 1

    state_verisi = state.json_oku('STATE')
    roadmap = state.json_oku('ROADMAP')
    version = state.json_oku('VERSION')
    progress = state.json_oku('PROGRESS')
    failures = state.json_oku('FAILURES')
    envanter_dosyasi = state.json_oku('INVENTORY')
    kilit = state.kilit_durumu()

    try:
        gercek_surum = _pars_surumu()
        versioning.ayristir(gercek_surum)
    except (OSError, ValueError, state.DurumHatasi) as hata:
        sorunlar.append(f'Geçerli PARS sürümü okunamadı: {hata}')
        gercek_surum = ''

    if gercek_surum:
        for ad, deger in (('STATE.mevcut_surum', state_verisi.get('mevcut_surum')),
                          ('VERSION.mevcut', version.get('mevcut'))):
            if deger != gercek_surum:
                sorunlar.append(f'{ad} ({deger}) pars/__init__.py ({gercek_surum}) ile uyuşmuyor.')
        try:
            beklenen = versioning.sonraki_surum_metni(gercek_surum)
        except ValueError:
            beklenen = ''
        for ad, deger in (('VERSION.sonraki', version.get('sonraki')),
                          ('VERSION.hedef', version.get('hedef')),
                          ('STATE.hedef_surum', state_verisi.get('hedef_surum'))):
            if deger != beklenen:
                sorunlar.append(f'{ad} ({deger}) beklenen {beklenen} değil.')
        if version.get('kural') != '9-devri':
            sorunlar.append("VERSION.kural '9-devri' olmalıdır.")

    asamalar = roadmap.get('asamalar')
    if not isinstance(asamalar, list) or not asamalar:
        sorunlar.append('ROADMAP.asamalar boş veya liste değil.')
        asamalar = []

    gorev_idleri: set[str] = set()
    ilk_pending: str | None = None
    for asama in asamalar:
        if not isinstance(asama, dict):
            sorunlar.append('ROADMAP içinde aşama nesnesi olmayan kayıt var.')
            continue
        gorevler = asama.get('gorevler', [])
        if not isinstance(gorevler, list):
            sorunlar.append(f"{asama.get('id')}: gorevler liste değil.")
            continue
        for gorev in gorevler:
            if not isinstance(gorev, dict):
                sorunlar.append(f"{asama.get('id')}: görev nesnesi olmayan kayıt var.")
                continue
            gid = str(gorev.get('id', ''))
            if not gid or gid in gorev_idleri:
                sorunlar.append(f'Yinelenen veya boş görev kimliği: {gid!r}')
            gorev_idleri.add(gid)
            durum = gorev.get('durum')
            if durum not in state.GOREV_DURUMLARI:
                sorunlar.append(f'{gid}: geçersiz görev durumu {durum!r}')
            if ilk_pending is None and durum == 'pending':
                ilk_pending = gid
        beklenen_asama = state._asama_durumu(gorevler)
        if asama.get('durum') != beklenen_asama:
            sorunlar.append(
                f"{asama.get('id')}: aşama durumu {asama.get('durum')!r}, "
                f"beklenen {beklenen_asama!r}"
            )

    if state_verisi.get('siradaki_gorev') != ilk_pending:
        sorunlar.append(
            f"STATE.siradaki_gorev ({state_verisi.get('siradaki_gorev')!r}) "
            f"ilk pending görev ({ilk_pending!r}) değil."
        )

    kayitlar = progress.get('kayitlar', [])
    hesaplanan = state._ozet_hesapla(roadmap, kayitlar if isinstance(kayitlar, list) else [])
    mevcut_ozet = progress.get('ozet', {})
    for anahtar in ('toplam_gorev', 'tamamlanan_gorev', 'gecen_gorev',
                    'basarisiz_gorev', 'engelli_gorev', 'kayit_sayisi'):
        if mevcut_ozet.get(anahtar) != hesaplanan[anahtar]:
            sorunlar.append(
                f"PROGRESS.ozet.{anahtar} ({mevcut_ozet.get(anahtar)!r}) "
                f"beklenen {hesaplanan[anahtar]!r} değil."
            )

    for kayit in failures.get('hatalar', []):
        if not isinstance(kayit, dict):
            sorunlar.append('FAILURES.hatalar içinde kayıt nesnesi olmayan öğe var.')
            continue
        if kayit.get('id') not in gorev_idleri:
            sorunlar.append(f"FAILURES bilinmeyen göreve işaret ediyor: {kayit.get('id')!r}")
        if kayit.get('durum') not in ('failed', 'blocked'):
            sorunlar.append(f"FAILURES geçersiz durum: {kayit.get('durum')!r}")

    if envanter_dosyasi.get('sema_surumu') != 1:
        sorunlar.append('INVENTORY.sema_surumu 1 olmalıdır.')
    elif envanter_dosyasi != inventory.envanter_uret():
        sorunlar.append('INVENTORY canlı çalışma zamanı envanteriyle uyuşmuyor; '
                        'envanter --yaz komutunu çalıştırın.')

    katalog_yolu = dizin / cpython_tarayici.KATALOG_DOSYA_ADI
    if katalog_yolu.exists():
        try:
            katalog_verisi = json.loads(katalog_yolu.read_text(encoding='utf-8'))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as hata:
            sorunlar.append(f'PYTHON_KATALOGU.json okunamadı: {hata}')
        else:
            sorunlar.extend(cpython_tarayici.katalog_dogrula(katalog_verisi))

    if not isinstance(kilit.get('kilitli'), bool):
        sorunlar.append('LOCK.kilitli alanı mantıksal değil.')
    elif kilit['kilitli'] and (not isinstance(kilit.get('pid'), int)
                               or not isinstance(kilit.get('zaman'), str)):
        sorunlar.append('LOCK dolu ama pid/zaman bilgisi eksik.')

    if sorunlar:
        for sorun in sorunlar:
            _hata(f'Hata: {sorun}')
        return 1
    _yaz('Kontrol başarılı: tüm durum dosyaları tutarlı.')
    return 0


def _kilidi_ac_komutu(_args: argparse.Namespace) -> int:
    state.kilit_birak()
    _yaz('Kilit açıldı.')
    return 0


def _parser_olustur() -> _TurkceArgumanParser:
    parser = _TurkceArgumanParser(
        prog='python -m tools.pars_autopilot',
        description='PARS otopilot durum, görev, envanter ve sürüm yönetimi.',
        add_help=False,
    )
    parser.add_argument('--yardim', '-h', action='help',
                        help='Bu yardım metnini gösterir ve çıkar.')
    alt = parser.add_subparsers(dest='komut', metavar='KOMUT')

    p_durum = alt.add_parser('durum', add_help=False,
                             help='Genel otopilot durumunu gösterir.')
    p_durum.add_argument('--yardim', '-h', action='help', help='Yardım.')
    p_durum.set_defaults(islev=_durum_komutu)

    p_sonraki = alt.add_parser('sonraki', add_help=False,
                               help='Sıradaki bekleyen görevi gösterir.')
    p_sonraki.add_argument('--yardim', '-h', action='help', help='Yardım.')
    p_sonraki.add_argument('--sec', action='store_true',
                           help='Görevi in_progress olarak seçer ve kaydeder.')
    p_sonraki.set_defaults(islev=_sonraki_komutu)

    p_gorev = alt.add_parser('gorev', add_help=False,
                             help='Bir görevin durumunu günceller.')
    p_gorev.add_argument('--yardim', '-h', action='help', help='Yardım.')
    p_gorev.add_argument('gorev_id', help='Görev kimliği (örn. 0.1).')
    p_gorev.add_argument('durum', help='Yeni görev durumu.')
    p_gorev.add_argument('--not', dest='not_metni', default=None,
                         help='Göreve eklenecek not.')
    p_gorev.set_defaults(islev=_gorev_komutu)

    p_envanter = alt.add_parser('envanter', add_help=False,
                                help='Çalışma zamanı envanterini gösterir/yazar.')
    p_envanter.add_argument('--yardim', '-h', action='help', help='Yardım.')
    p_envanter.add_argument('--yaz', action='store_true',
                            help='INVENTORY.json dosyasını günceller.')
    p_envanter.set_defaults(islev=_envanter_komutu)

    p_katalog = alt.add_parser('katalog', add_help=False,
                               help='CPython kaynak tabanlı API kataloğunu üretir.')
    p_katalog.add_argument('--yardim', '-h', action='help', help='Yardım.')
    p_katalog.add_argument('--indir', action='store_true',
                           help='CPython kaynak arşivlerini indirir/çıkarır.')
    p_katalog.add_argument('--tara', action='store_true',
                           help='CPython kaynaklarını tarar.')
    p_katalog.add_argument('--yaz', action='store_true',
                           help='.autopilot/PYTHON_KATALOGU.json dosyasını yazar.')
    p_katalog.add_argument('--ozet', action='store_true',
                           help='Kategori bazlı sayıları Türkçe yazdırır.')
    p_katalog.add_argument('--pypi-yenile', action='store_true',
                           help='PyPI canlı depo sayılarını yeniden çeker.')
    p_katalog.set_defaults(islev=_katalog_komutu)

    p_surum = alt.add_parser('surum', add_help=False,
                             help='Sürüm ve bir sonraki sürümü gösterir/yazar.')
    p_surum.add_argument('--yardim', '-h', action='help', help='Yardım.')
    p_surum.add_argument('--sonraki', action='store_true',
                         help='Yalnızca bir sonraki sürümü yazdırır.')
    p_surum.add_argument('--yaz', action='store_true',
                         help='VERSION.json dosyasını günceller.')
    p_surum.set_defaults(islev=_surum_komutu)

    p_ilerleme = alt.add_parser('ilerleme', add_help=False,
                                help='Bir çalıştırmanın sonucunu kaydeder.')
    p_ilerleme.add_argument('--yardim', '-h', action='help', help='Yardım.')
    p_ilerleme.add_argument('--calistirma-id', required=True, help='Çalıştırma kimliği.')
    p_ilerleme.add_argument('--toplam', required=True, type=int, help='Toplam test sayısı.')
    p_ilerleme.add_argument('--basarili', required=True, type=int, help='Başarılı test sayısı.')
    p_ilerleme.add_argument('--basarisiz', required=True, type=int, help='Başarısız test sayısı.')
    p_ilerleme.add_argument('--lint', default=None, help='Lint sonucu özeti.')
    p_ilerleme.add_argument('--mypy', default=None, help='Mypy sonucu özeti.')
    p_ilerleme.add_argument('--not', dest='not_metni', default=None, help='Ek not.')
    p_ilerleme.set_defaults(islev=_ilerleme_komutu)

    p_kontrol = alt.add_parser('kontrol', add_help=False,
                               help='Durum dosyalarının tutarlılığını denetler.')
    p_kontrol.add_argument('--yardim', '-h', action='help', help='Yardım.')
    p_kontrol.set_defaults(islev=_kontrol_komutu)

    p_kilit = alt.add_parser('kilidi-ac', add_help=False,
                             help='Kilit dosyasını serbest bırakır.')
    p_kilit.add_argument('--yardim', '-h', action='help', help='Yardım.')
    p_kilit.set_defaults(islev=_kilidi_ac_komutu)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Komut satırı giriş noktası; başarıda 0, hâlde 1 döndürür."""
    _akisi_koru()
    parser = _parser_olustur()
    args = parser.parse_args(argv)
    islev = getattr(args, 'islev', None)
    if islev is None:
        parser.print_help()
        return 0
    try:
        return int(islev(args))
    except (state.DurumHatasi, ValueError, OSError, UnicodeDecodeError) as hata:
        _hata(f'Hata: {hata}')
        return 1
