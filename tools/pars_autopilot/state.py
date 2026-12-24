"""PARS otopilot kalıcı durum, kilit ve ilerleme deposu.

Tüm durum dosyaları ``.autopilot/`` dizininde tutulur; dizin
``PARS_OTOPILOT_DIZINI`` ortam değişkeniyle veya fonksiyonların ``dizin``
parametresiyle geçersiz kılınabilir. JSON yazımları UTF-8, LF ve atomiktir
(aynı dizinde geçici dosya + ``os.replace``).
"""

from __future__ import annotations

import json
import os
import socket
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

__all__ = [
    'DurumHatasi',
    'KilitHatasi',
    'DOSYA_ADLARI',
    'GOREV_DURUMLARI',
    'varsayilan_dizin',
    'json_oku',
    'json_yaz',
    'kilit_durumu',
    'kilit_al',
    'kilit_birak',
    'kilit',
    'gorev_durumu_guncelle',
    'ilerleme_kaydet',
    'siradaki_gorev_sec',
    'durum_ozeti',
]

#: Kalıcı durum dosyalarının anahtarları ve dosya adları.
DOSYA_ADLARI: dict[str, str] = {
    'STATE': 'STATE.json',
    'ROADMAP': 'ROADMAP.json',
    'INVENTORY': 'INVENTORY.json',
    'PROGRESS': 'PROGRESS.json',
    'FAILURES': 'FAILURES.json',
    'VERSION': 'VERSION.json',
    'LOCK': 'LOCK.json',
}

#: Görevlerin alabileceği durumlar.
GOREV_DURUMLARI: frozenset[str] = frozenset({
    'pending',
    'in_progress',
    'implemented',
    'testing',
    'passed',
    'blocked',
    'failed',
})

#: Aşamayı "in_progress" sayan etkin görev durumları.
_ETKIN_DURUMLAR: frozenset[str] = frozenset({
    'in_progress', 'implemented', 'testing', 'passed',
})

#: Serbest kilit kaydı.
_SERBEST_KILIT: dict[str, Any] = {
    'kilitli': False,
    'pid': None,
    'zaman': None,
}

_VARSAYILAN_BAYAT_SANIYE = 1800


class DurumHatasi(Exception):
    """Durum dosyası okunamadığında veya veri tutarsız olduğunda yükselir."""


class KilitHatasi(DurumHatasi):
    """Kilit başka bir süreç tarafından tutulduğunda yükselir."""


def varsayilan_dizin() -> Path:
    """Kalıcı durum dizinini döndürür.

    ``PARS_OTOPILOT_DIZINI`` tanımlıysa o yol kullanılır; aksi hâlde depo
    kökündeki ``.autopilot/`` dizini (bu dosyadan iki üst) varsayılır.
    """
    ortam = os.environ.get('PARS_OTOPILOT_DIZINI', '').strip()
    if ortam:
        return Path(ortam).expanduser()
    return Path(__file__).resolve().parents[2] / '.autopilot'


def _dizin_al(dizin: Path | None = None) -> Path:
    return Path(dizin).expanduser() if dizin is not None else varsayilan_dizin()


def _simdi_iso() -> str:
    """UTC zaman damgasını ISO 8601 biçiminde döndürür."""
    return datetime.now(timezone.utc).isoformat(timespec='seconds').replace(
        '+00:00', 'Z'
    )


def _zaman_al(metin: str) -> datetime:
    """ISO 8601 UTC zaman damgasını ayrıştırır."""
    if metin.endswith('Z'):
        metin = metin[:-1] + '+00:00'
    try:
        zaman = datetime.fromisoformat(metin)
    except ValueError as hata:
        raise KilitHatasi(f'Kilit zamanı ayrıştırılamadı: {metin!r}') from hata
    if zaman.tzinfo is None:
        zaman = zaman.replace(tzinfo=timezone.utc)
    return zaman.astimezone(timezone.utc)


def _anahtar(ad: str) -> str:
    if ad not in DOSYA_ADLARI:
        raise DurumHatasi(f'Bilinmeyen durum dosyası anahtarı: {ad!r}')
    return DOSYA_ADLARI[ad]


def json_oku(ad: str, dizin: Path | None = None) -> dict[str, Any]:
    """Adlandırılmış durum dosyasını UTF-8 JSON olarak okur.

    Raises:
        DurumHatasi: Dosya yoksa, okunamazsa veya JSON nesnesi değilse.
    """
    yol = _dizin_al(dizin) / _anahtar(ad)
    try:
        metin = yol.read_text(encoding='utf-8')
        veri = json.loads(metin)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as hata:
        raise DurumHatasi(f'Durum dosyası okunamadı ({yol}): {hata}') from hata
    if not isinstance(veri, dict):
        raise DurumHatasi(f'Durum dosyası JSON nesnesi olmalıdır: {yol}')
    return veri


def json_yaz(ad: str, veri: dict[str, Any], dizin: Path | None = None) -> None:
    """Durum dosyasını atomik, UTF-8, LF ve sıralı anahtarlarla yazar.

    Geçici dosya hedefle aynı dizinde oluşturulur ve ``os.replace`` ile
    değiştirilir; yazım sırasında hata olursa geçici dosya silinir.
    """
    dizin_yolu = _dizin_al(dizin)
    dizin_yolu.mkdir(parents=True, exist_ok=True)
    yol = dizin_yolu / _anahtar(ad)
    icerik = json.dumps(veri, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
    gecici: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode='w',
            encoding='utf-8',
            newline='\n',
            dir=str(dizin_yolu),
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
        raise DurumHatasi(f'Durum dosyası yazılamadı ({yol}): {hata}') from hata
    finally:
        if gecici is not None:
            try:
                os.unlink(gecici)
            except OSError:
                pass


def kilit_durumu(dizin: Path | None = None) -> dict[str, Any]:
    """LOCK.json içeriğini döndürür; dosya yoksa serbest kilit döner."""
    yol = _dizin_al(dizin) / DOSYA_ADLARI['LOCK']
    if not yol.exists():
        return dict(_SERBEST_KILIT)
    try:
        veri = json_oku('LOCK', dizin)
    except DurumHatasi as hata:
        raise KilitHatasi(str(hata)) from hata
    return veri


def kilit_al(
    dizin: Path | None = None,
    bayat_saniye: int = _VARSAYILAN_BAYAT_SANIYE,
) -> dict[str, Any]:
    """Kilidi alır ve yeni kilit kaydını döndürür.

    Dolu ve ``bayat_saniye`` süresi geçmemiş kilitte ``KilitHatasi``
    yükselir; bayat kilit devralınabilir.
    """
    mevcut = kilit_durumu(dizin)
    if mevcut.get('kilitli') is True:
        zaman_metni = mevcut.get('zaman')
        zaman: datetime | None = None
        if isinstance(zaman_metni, str):
            try:
                zaman = _zaman_al(zaman_metni)
            except KilitHatasi:
                # Bozuk/geçersiz zaman damgası bayat kilit sayılır ve devralınır.
                zaman = None
        if zaman is not None:
            yas = (datetime.now(timezone.utc) - zaman).total_seconds()
            if 0 <= yas < bayat_saniye:
                raise KilitHatasi(
                    f'Kilit dolu (pid={mevcut.get("pid")}, zaman={zaman_metni}).'
                )
        # Zaman eksik/bozuksa veya bayatsa kilit devralınır.
    yeni: dict[str, Any] = {
        'kilitli': True,
        'pid': os.getpid(),
        'zaman': _simdi_iso(),
        'makine': socket.gethostname(),
    }
    json_yaz('LOCK', yeni, dizin)
    return yeni


def kilit_birak(dizin: Path | None = None) -> dict[str, Any]:
    """Kilidi serbest bırakır ve serbest kilit kaydını döndürür."""
    serbest = dict(_SERBEST_KILIT)
    json_yaz('LOCK', serbest, dizin)
    return serbest


@contextmanager
def kilit(
    dizin: Path | None = None,
    bayat_saniye: int = _VARSAYILAN_BAYAT_SANIYE,
) -> Iterator[dict[str, Any]]:
    """Kilit bağlam yöneticisi; çıkışta ``finally`` ile kilidi bırakır."""
    kayit = kilit_al(dizin, bayat_saniye=bayat_saniye)
    try:
        yield kayit
    finally:
        kilit_birak(dizin)


def _gorevler(roadmap: dict[str, Any]) -> Iterator[tuple[dict[str, Any], dict[str, Any]]]:
    """Yol haritasındaki tüm (aşama, görev) çiftlerini sırayla verir."""
    for asama in roadmap.get('asamalar', []):
        if not isinstance(asama, dict):
            continue
        for gorev in asama.get('gorevler', []):
            if isinstance(gorev, dict):
                yield asama, gorev


def _asama_durumu(gorevler: list[dict[str, Any]]) -> str:
    """Aşama durumunu görev durumlarından türetir."""
    if not gorevler:
        return 'pending'
    durumlar = [gorev.get('durum', 'pending') for gorev in gorevler]
    if all(durum == 'passed' for durum in durumlar):
        return 'passed'
    if any(durum == 'failed' for durum in durumlar):
        return 'failed'
    if any(durum in _ETKIN_DURUMLAR for durum in durumlar):
        return 'in_progress'
    if all(durum == 'pending' for durum in durumlar):
        return 'pending'
    if any(durum == 'blocked' for durum in durumlar):
        return 'blocked'
    return 'pending'


def _hata_kaydet(
    gorev_id: str,
    asama_id: str,
    durum: str,
    notlar: str,
    dizin: Path | None = None,
) -> None:
    """FAILURES.json içine aynı (görev, durum) çifti için tek kayıt ekler."""
    yol = _dizin_al(dizin) / DOSYA_ADLARI['FAILURES']
    if yol.exists():
        veri = json_oku('FAILURES', dizin)
    else:
        veri = {'sema_surumu': 1, 'hatalar': []}
    hatalar = veri.setdefault('hatalar', [])
    if any(
        isinstance(kayit, dict)
        and kayit.get('id') == gorev_id
        and kayit.get('durum') == durum
        for kayit in hatalar
    ):
        return
    hatalar.append({
        'id': gorev_id,
        'asama': asama_id,
        'durum': durum,
        'zaman': _simdi_iso(),
        'notlar': notlar,
    })
    veri['guncelleme_zamani'] = _simdi_iso()
    json_yaz('FAILURES', veri, dizin)


def _state_guncelle(roadmap: dict[str, Any], dizin: Path | None = None) -> None:
    """Yol haritasından STATE.json aktif alanlarını yeniler."""
    yol = _dizin_al(dizin) / DOSYA_ADLARI['STATE']
    if not yol.exists():
        return
    state = json_oku('STATE', dizin)
    asamalar = roadmap.get('asamalar', [])
    ilk_pending: str | None = None
    ilk_aktif: str | None = None
    aktif_asama: str | None = None
    for asama in asamalar:
        if not isinstance(asama, dict):
            continue
        durum = asama.get('durum', 'pending')
        if aktif_asama is None and durum in ('in_progress', 'pending'):
            aktif_asama = str(asama.get('id', 'ASAMA-0'))
        for gorev in asama.get('gorevler', []):
            if not isinstance(gorev, dict):
                continue
            gorev_durumu = gorev.get('durum', 'pending')
            if ilk_pending is None and gorev_durumu == 'pending':
                ilk_pending = str(gorev['id'])
            if ilk_aktif is None and gorev_durumu == 'in_progress':
                ilk_aktif = str(gorev['id'])
    state['aktif_asama'] = aktif_asama if aktif_asama is not None else 'ASAMA-0'
    state['aktif_gorev'] = ilk_aktif
    state['siradaki_gorev'] = ilk_pending
    state['guncelleme_zamani'] = _simdi_iso()
    json_yaz('STATE', state, dizin)


def gorev_durumu_guncelle(
    gorev_id: str,
    yeni_durum: str,
    notlar: str | None = None,
    dizin: Path | None = None,
) -> dict[str, Any]:
    """ROADMAP görevini günceller ve aşama/STATE/FAILURES kayıtlarını türetir.

    Durum değişmiyorsa ve yeni not verilmediyse hiçbir dosyaya dokunmaz
    (idempotent). Güncellenen görev sözlüğünü döndürür.
    """
    if yeni_durum not in GOREV_DURUMLARI:
        raise ValueError(
            f'Geçersiz görev durumu: {yeni_durum!r} '
            f'(geçerli: {", ".join(sorted(GOREV_DURUMLARI))})'
        )
    roadmap = json_oku('ROADMAP', dizin)
    bulunan: tuple[dict[str, Any], dict[str, Any]] | None = None
    for asama, gorev in _gorevler(roadmap):
        if gorev.get('id') == gorev_id:
            bulunan = (asama, gorev)
            break
    if bulunan is None:
        raise DurumHatasi(f'Görev bulunamadı: {gorev_id!r}')

    asama, gorev = bulunan
    eski_durum = gorev.get('durum')
    eski_notlar = gorev.get('notlar', '')
    durum_degisti = eski_durum != yeni_durum
    not_degisti = notlar is not None and notlar != eski_notlar
    if not durum_degisti and not not_degisti:
        return dict(gorev)

    gorev['durum'] = yeni_durum
    if notlar is not None:
        gorev['notlar'] = notlar

    for asama_kaydi in roadmap.get('asamalar', []):
        if isinstance(asama_kaydi, dict):
            asama_kaydi['durum'] = _asama_durumu(asama_kaydi.get('gorevler', []))
    roadmap['guncelleme_zamani'] = _simdi_iso()
    json_yaz('ROADMAP', roadmap, dizin)

    if yeni_durum in ('failed', 'blocked'):
        _hata_kaydet(
            gorev_id=gorev_id,
            asama_id=str(asama.get('id', '')),
            durum=yeni_durum,
            notlar=str(gorev.get('notlar', '')),
            dizin=dizin,
        )
    _state_guncelle(roadmap, dizin)
    return dict(gorev)


def _ozet_hesapla(
    roadmap: dict[str, Any],
    kayitlar: list[dict[str, Any]],
) -> dict[str, Any]:
    """PROGRESS.json özet alanlarını yol haritasından yeniden hesaplar."""
    sayimlar = {durum: 0 for durum in sorted(GOREV_DURUMLARI)}
    asama_durumlari: dict[str, str] = {}
    for asama in roadmap.get('asamalar', []):
        if not isinstance(asama, dict):
            continue
        gorevler = asama.get('gorevler', [])
        asama_durumlari[str(asama.get('id', ''))] = _asama_durumu(gorevler)
        for gorev in gorevler:
            if isinstance(gorev, dict):
                durum = str(gorev.get('durum', 'pending'))
                sayimlar[durum] = sayimlar.get(durum, 0) + 1
    toplam = sum(sayimlar.values())
    tamamlanan = sayimlar.get('passed', 0) + sayimlar.get('implemented', 0)
    son_kayit = kayitlar[-1] if kayitlar else {}
    return {
        'toplam_gorev': toplam,
        'tamamlanan_gorev': tamamlanan,
        'gecen_gorev': sayimlar.get('passed', 0),
        'basarisiz_gorev': sayimlar.get('failed', 0),
        'engelli_gorev': sayimlar.get('blocked', 0),
        'gorev_durum_sayilari': sayimlar,
        'asama_durumlari': asama_durumlari,
        'son_calistirma': dict(son_kayit) if son_kayit else None,
        'kayit_sayisi': len(kayitlar),
        'son_guncelleme': _simdi_iso(),
    }


def ilerleme_kaydet(kayit: dict[str, Any], dizin: Path | None = None) -> dict[str, Any]:
    """PROGRESS.json kayıtlar listesine kayıt ekler veya aynı kimliği günceller.

    Özet alanları ROADMAP ve kayıtlar üzerinden yeniden hesaplanır;
    STATE.json ``son_calistirma`` alanı güncellenir.
    """
    calistirma_id = kayit.get('calistirma_id')
    if not isinstance(calistirma_id, str) or not calistirma_id.strip():
        raise DurumHatasi("İlerleme kaydı 'calistirma_id' alanı içermelidir.")

    progress = json_oku('PROGRESS', dizin)
    kayitlar = progress.setdefault('kayitlar', [])
    if not isinstance(kayitlar, list):
        raise DurumHatasi("PROGRESS.json 'kayitlar' alanı liste olmalıdır.")

    yeni_kayit = dict(kayit)
    yeni_kayit.setdefault('zaman', _simdi_iso())
    for i, mevcut in enumerate(kayitlar):
        if isinstance(mevcut, dict) and mevcut.get('calistirma_id') == calistirma_id:
            guncellenmis = dict(mevcut)
            guncellenmis.update(yeni_kayit)
            kayitlar[i] = guncellenmis
            break
    else:
        kayitlar.append(yeni_kayit)

    roadmap = json_oku('ROADMAP', dizin)
    progress['ozet'] = _ozet_hesapla(roadmap, kayitlar)
    progress['guncelleme_zamani'] = progress['ozet']['son_guncelleme']
    json_yaz('PROGRESS', progress, dizin)

    state_yolu = _dizin_al(dizin) / DOSYA_ADLARI['STATE']
    if state_yolu.exists():
        state = json_oku('STATE', dizin)
        state['son_calistirma'] = dict(yeni_kayit)
        state['guncelleme_zamani'] = progress['ozet']['son_guncelleme']
        json_yaz('STATE', state, dizin)
    return progress


def siradaki_gorev_sec(
    dizin: Path | None = None,
    kilitle: bool = True,
) -> dict[str, Any] | None:
    """Yol haritası sırasına göre ilk ``pending`` görevi döndürür.

    ``kilitle=True`` ise görevi ``in_progress`` yapar ve STATE.json'ı günceller.
    Sırada görev yoksa ``None`` döner.
    """
    roadmap = json_oku('ROADMAP', dizin)
    for _asama, gorev in _gorevler(roadmap):
        if gorev.get('durum') == 'pending':
            if kilitle:
                return gorev_durumu_guncelle(
                    str(gorev['id']), 'in_progress', dizin=dizin
                )
            return dict(gorev)
    return None


def durum_ozeti(dizin: Path | None = None) -> dict[str, Any]:
    """STATE, ROADMAP, VERSION ve LOCK dosyalarından genel özet üretir."""
    state = json_oku('STATE', dizin)
    roadmap = json_oku('ROADMAP', dizin)
    version = json_oku('VERSION', dizin)
    sayimlar = {durum: 0 for durum in sorted(GOREV_DURUMLARI)}
    asama_durumlari: dict[str, str] = {}
    for asama in roadmap.get('asamalar', []):
        if not isinstance(asama, dict):
            continue
        gorevler = asama.get('gorevler', [])
        asama_durumlari[str(asama.get('id', ''))] = _asama_durumu(gorevler)
        for gorev in gorevler:
            if isinstance(gorev, dict):
                durum = str(gorev.get('durum', 'pending'))
                sayimlar[durum] = sayimlar.get(durum, 0) + 1
    return {
        'proje': state.get('proje'),
        'mevcut_surum': state.get('mevcut_surum'),
        'hedef_surum': state.get('hedef_surum'),
        'aktif_asama': state.get('aktif_asama'),
        'aktif_gorev': state.get('aktif_gorev'),
        'siradaki_gorev': state.get('siradaki_gorev'),
        'durum': state.get('durum'),
        'guncelleme_zamani': state.get('guncelleme_zamani'),
        'asama_sayisi': len(asama_durumlari),
        'gorev_sayisi': sum(sayimlar.values()),
        'gorev_durum_sayilari': sayimlar,
        'asama_durumlari': asama_durumlari,
        'version_mevcut': version.get('mevcut'),
        'version_sonraki': version.get('sonraki'),
        'version_hedef': version.get('hedef'),
        'kilitli': bool(kilit_durumu(dizin).get('kilitli')),
    }
