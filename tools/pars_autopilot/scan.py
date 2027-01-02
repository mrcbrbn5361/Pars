"""Çalışan Python sürümünün API yüzeyini ve PARS özellik envanterini raporlar."""
from __future__ import annotations

import ast
import builtins
import inspect
import json
import keyword
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
# Otopilot taraması paket kurulmadan önce doğrudan çağrılabilir.
# Çalışma dizininden değil, betiğin bulunduğu yerden depo kökünü seç.
if __package__ in (None, ""):
    sys.path.insert(0, str(KOK))

from pars.cekirdek import esleme  # noqa: E402
from pars.cekirdek.esleme import (  # noqa: E402
    KELIME_ESLEME, METOT_ESLEME, PARS_BUILTINS, PARS_ISTISNALAR,
)
from pars.cekirdek.tokenizer import tokenize  # noqa: E402

DOKUMAN = KOK / "dokuman" / "PYTHON_SOZDIZIMI_KAPSAMI.md"


def python_ast_dugumleri() -> list[str]:
    sonuc = []
    for ad, nesne in vars(ast).items():
        if inspect.isclass(nesne) and issubclass(nesne, ast.AST):
            sonuc.append(ad)
    return sorted(set(sonuc))


def ozellik_satirlari() -> list[dict[str, str]]:
    if not DOKUMAN.exists():
        return []
    satirlar = []
    for satir in DOKUMAN.read_text(encoding="utf-8").splitlines():
        if not satir.startswith("|"):
            continue
        hucreler = [hucre.strip() for hucre in satir.strip("|").split("|")]
        if len(hucreler) < 4 or hucreler[0] in {"Python", "---"}:
            continue
        if not hucreler[0].startswith("3."):
            continue
        satirlar.append({
            "python": hucreler[0],
            "ozellik": hucreler[1],
            "pars_karsiligi": hucreler[2],
            "durum": hucreler[3],
        })
    return satirlar


def proje_kaynak_ozeti() -> dict[str, int]:
    py_dosyalar = sorted((KOK / "pars").rglob("*.py"))
    sinif = fonksiyon = async_fonksiyon = parse_hatasi = 0
    for yol in py_dosyalar:
        try:
            agac = ast.parse(yol.read_text(encoding="utf-8"), filename=str(yol))
        except (SyntaxError, UnicodeDecodeError):
            parse_hatasi += 1
            continue
        for dugum in ast.walk(agac):
            if isinstance(dugum, ast.ClassDef):
                sinif += 1
            elif isinstance(dugum, ast.FunctionDef):
                fonksiyon += 1
            elif isinstance(dugum, ast.AsyncFunctionDef):
                async_fonksiyon += 1
    return {
        "python_dosyasi": len(py_dosyalar),
        "sinif": sinif,
        "fonksiyon": fonksiyon,
        "async_fonksiyon": async_fonksiyon,
        "parse_hatasi": parse_hatasi,
    }


def turkce_dil_yuzeyi() -> dict:
    """Türkçe API envanterini ve Türk alfabesinin tokenizer desteğini ölç."""
    kucuk = "abcçdefgğhıijklmnoöprsştuüvyz"
    buyuk = "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ"
    harfler = kucuk + buyuk
    desteklenmeyen = []
    for harf in harfler:
        tokenlar = tokenize(harf)
        if tokenlar != [("ISIM", harf)]:
            desteklenmeyen.append(harf)
    return {
        "turk_alfabesi_kucuk_harf_sayisi": len(kucuk),
        "turk_alfabesi_buyuk_harf_sayisi": len(buyuk),
        "turk_alfabesi_toplam_bicim_sayisi": len(harfler),
        "tokenizer_tum_harfleri_taniyor": not desteklenmeyen,
        "desteklenmeyen_harfler": desteklenmeyen,
        "anahtar_sozcuk_esleme_sayisi": len(KELIME_ESLEME),
        "yerlesik_ad_sayisi": len(PARS_BUILTINS),
        "metot_esleme_sayisi": len(METOT_ESLEME),
        "istisna_esleme_sayisi": len(PARS_ISTISNALAR),
        "anahtar_sozcukler": sorted(KELIME_ESLEME),
        "yerlesik_adlar": sorted(PARS_BUILTINS),
        "metotlar": sorted(METOT_ESLEME),
        "istisnalar": sorted(PARS_ISTISNALAR),
        "sinir": (
            "Bu bölüm ad envanterini ve tek harf tokenizer desteğini ölçer; "
            "bütün API'lerin Türkçe ve işlevsel olduğunu tek başına kanıtlamaz."
        ),
    }


def rapor_olustur() -> dict:
    try:
        import pars
        pars_surum = pars.__version__
    except Exception:
        pars_surum = "bilinmiyor"

    yerlesikler = sorted(dir(builtins))
    # PARS'ın davranış eşdeğeri sarmalayıcıları, Python built-in'leriyle
    # açıkça eşleştir; yalnızca nesne kimliği karşılaştırması yeterli değildir.
    builtin_sarmalayicilari = {
        "print": "_yaz",
        "input": "_girdial",
        "open": "_utf8_acik",
        "range": "_aralik",
    }
    # builtins.__spec__ gibi nesneler hashlenebilir değildir; nesne
    # kimliğini karşılaştırarak hem hatayı hem eşitlik kaynaklı yanlış
    # eşleşmeleri önle. Sarmalayıcı gerçekten sunuluyorsa adı kapsanır.
    pars_esleme_kimlikleri = {id(nesne) for nesne in PARS_BUILTINS.values()}
    karsilanan_sarmalayicilar = {
        ad for ad, sarmalayici in builtin_sarmalayicilari.items()
        if id(getattr(esleme, sarmalayici, None)) in pars_esleme_kimlikleri
    }
    builtin_karsilananlar = sorted(
        ad for ad, nesne in vars(builtins).items()
        if id(nesne) in pars_esleme_kimlikleri
        or ad in karsilanan_sarmalayicilar
    )
    builtin_karsilanmayanlar = sorted(
        ad for ad in yerlesikler if ad not in builtin_karsilananlar
    )
    python_anahtar_sozcukleri = set(keyword.kwlist)
    pars_anahtar_sozcukleri = set(KELIME_ESLEME.values())
    eksik_anahtar_sozcukler = sorted(
        ad for ad in python_anahtar_sozcukleri
        if ad not in pars_anahtar_sozcukleri
    )
    yerlesik_fonksiyonlar = sorted(
        ad for ad, nesne in vars(builtins).items() if inspect.isbuiltin(nesne)
    )
    yerlesik_tipler = sorted(
        ad for ad, nesne in vars(builtins).items() if inspect.isclass(nesne)
    )
    istisnalar = sorted(
        ad for ad, nesne in vars(builtins).items()
        if inspect.isclass(nesne) and issubclass(nesne, BaseException)
    )
    ozellikler = ozellik_satirlari()
    return {
        "rapor_surumu": 1,
        "python_surumu": ".".join(map(str, sys.version_info[:3])),
        "python_ana_surumu": f"{sys.version_info.major}.{sys.version_info.minor}",
        "pars_surumu": pars_surum,
        "yerlesik_adlar": yerlesikler,
        "yerlesik_ad_sayisi": len(yerlesikler),
        "pars_builtin_ile_karsilanan_python_builtins": builtin_karsilananlar,
        "pars_builtin_ile_karsilanmayan_python_builtins": builtin_karsilanmayanlar,
        "pars_builtin_karsilanan_python_builtin_sayisi": len(builtin_karsilananlar),
        "pars_builtin_karsilanmayan_python_builtin_sayisi": len(builtin_karsilanmayanlar),
        "pars_eslemesi_olmayan_python_anahtar_sozcukleri": eksik_anahtar_sozcukler,
        "yerlesik_fonksiyonlar": yerlesik_fonksiyonlar,
        "yerlesik_tipler": yerlesik_tipler,
        "istisnalar": istisnalar,
        "anahtar_sozcukler": sorted(keyword.kwlist),
        "yumusak_anahtar_sozcukler": sorted(getattr(keyword, "softkwlist", [])),
        "ast_dugumleri": python_ast_dugumleri(),
        "standart_kutuphane_modulleri": sorted(getattr(sys, "stdlib_module_names", [])),
        "python_ozellik_matrisi": ozellikler,
        "acik_veya_test_bekleyen_ozellikler": [
            satir for satir in ozellikler if satir["durum"] in {"❓", "🔧", "⏳"}
        ],
        "pars_kaynak_ozeti": proje_kaynak_ozeti(),
        "turkce_dil_yuzeyi": turkce_dil_yuzeyi(),
        "kapsam_notu": (
            "Bu rapor çalışan Python yorumlayıcısının API yüzeyini ölçer. "
            "Python 3.0-3.9 tarihsel sürüm envanteri dokümantasyon matrisinden gelir; "
            "bu rapor tek başına bütün tarihsel API'lerin tarandığını iddia etmez."
        ),
    }


def main() -> int:
    hedef = Path(sys.argv[1]) if len(sys.argv) > 1 else KOK / "pars-python-compat-report"
    hedef.mkdir(parents=True, exist_ok=True)
    veri = rapor_olustur()
    json_yolu = hedef / f"python-{veri['python_ana_surumu']}.json"
    json_yolu.write_text(
        json.dumps(veri, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    bekleyen = veri["acik_veya_test_bekleyen_ozellikler"]
    md = [
        "# PARS Python Uyumluluk Tarama Raporu",
        "",
        f"- Python: {veri['python_surumu']}",
        f"- PARS: {veri['pars_surumu']}",
        f"- Yerleşik ad: {veri['yerlesik_ad_sayisi']}",
        f"- AST düğümü: {len(veri['ast_dugumleri'])}",
        f"- Standart kütüphane modülü: {len(veri['standart_kutuphane_modulleri'])}",
        f"- Açık/test bekleyen dokümante özellik: {len(bekleyen)}",
        "",
        "## Açık veya test bekleyen özellikler",
        "",
    ]
    md.extend(
        f"- Python {satir['python']}: {satir['ozellik']} — {satir['durum']}"
        for satir in bekleyen
    )
    turkce = veri["turkce_dil_yuzeyi"]
    taninan_harfler = (turkce["turk_alfabesi_toplam_bicim_sayisi"]
                       - len(turkce["desteklenmeyen_harfler"]))
    md.extend([
        "",
        "## Türkçe dil yüzeyi",
        "",
        f"- Türk alfabesi: {taninan_harfler}/58 harf biçimi tokenizer tarafından tanınıyor.",
        f"- Anahtar sözcük eşlemesi: {turkce['anahtar_sozcuk_esleme_sayisi']}",
        f"- Yerleşik ad: {turkce['yerlesik_ad_sayisi']}",
        f"- Metot eşlemesi: {turkce['metot_esleme_sayisi']}",
        f"- İstisna eşlemesi: {turkce['istisna_esleme_sayisi']}",
        f"- Desteklenmeyen harfler: {', '.join(turkce['desteklenmeyen_harfler']) or 'yok'}",
        "",
        turkce["sinir"],
        "",
        "## Kapsam notu",
        "",
        veri["kapsam_notu"],
        "",
    ])
    (hedef / f"python-{veri['python_ana_surumu']}.md").write_text(
        "\n".join(md), encoding="utf-8"
    )
    print(json.dumps({
        "python": veri["python_surumu"],
        "pars": veri["pars_surumu"],
        "json": str(json_yolu),
        "bekleyen_ozellik": len(bekleyen),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
