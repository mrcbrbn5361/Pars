"""Otopilot araçlarını yerel, çevrimdışı ve model çağrısız doğrular."""

import builtins
import importlib.machinery
import json
import subprocess
import sys
from pathlib import Path

from tools.pars_autopilot import scan


def test_envanter_hashlenemeyen_builtin_nesnelerini_atlamadan_raporlar(monkeypatch):
    monkeypatch.setattr(builtins, 'pars_test_spec', importlib.machinery.ModuleSpec('fixture', None),
                        raising=False)
    monkeypatch.setattr(builtins, 'pars_test_list', [], raising=False)
    rapor = scan.rapor_olustur()
    karsilanan = set(rapor['pars_builtin_ile_karsilanan_python_builtins'])
    karsilanmayan = set(rapor['pars_builtin_ile_karsilanmayan_python_builtins'])
    assert {'pars_test_spec', 'pars_test_list'} <= karsilanmayan
    assert {'print', 'input', 'open', 'range', 'len'} <= karsilanan
    assert not karsilanan & karsilanmayan
    assert karsilanan | karsilanmayan == set(rapor['yerlesik_adlar'])
    assert rapor['pars_builtin_karsilanan_python_builtin_sayisi'] == len(karsilanan)


def test_sarmalayici_yalnizca_pars_eslemesinde_varsa_sayilir(monkeypatch):
    monkeypatch.setattr(scan, 'PARS_BUILTINS', {'uzunluk': len})
    rapor = scan.rapor_olustur()
    karsilanan = rapor['pars_builtin_ile_karsilanan_python_builtins']
    assert 'len' in karsilanan
    assert not {'print', 'input', 'open', 'range'} & set(karsilanan)


def test_tarama_dogrudan_bagimsiz_klasorden_calistirilabilir(tmp_path):
    proje = Path(__file__).resolve().parents[1]
    hedef = tmp_path / 'rapor'
    sonuc = subprocess.run(
        [sys.executable, '-I', str(proje / 'tools/pars_autopilot/scan.py'), str(hedef)],
        cwd=tmp_path, text=True, encoding='utf-8', capture_output=True, check=False,
    )
    assert sonuc.returncode == 0, sonuc.stderr
    dosya = hedef / f'python-{sys.version_info.major}.{sys.version_info.minor}.json'
    rapor = json.loads(dosya.read_text(encoding='utf-8'))
    assert rapor['turkce_dil_yuzeyi']['tokenizer_tum_harfleri_taniyor']
    assert dosya.with_suffix('.md').is_file()


def _ornek_yama() -> str:
    return (
        'diff --git a/pars/cekirdek/tokenizer.py b/pars/cekirdek/tokenizer.py\n'
        '--- a/pars/cekirdek/tokenizer.py\n'
        '+++ b/pars/cekirdek/tokenizer.py\n'
        '@@ -1,3 +1,3 @@\n'
        ' """\n'
        '-PARS Tokenizer\n'
        '+PARS Tokenizer Fixture\n'
        ' --------------\n'
        'diff --git a/testler/test_turkce_alfabe.py b/testler/test_turkce_alfabe.py\n'
        '--- a/testler/test_turkce_alfabe.py\n'
        '+++ b/testler/test_turkce_alfabe.py\n'
        '@@ -1,3 +1,3 @@\n'
        '-"""Türk alfabesinin tokenizer ve çevirici boyunca korunma testleri."""\n'
        '+"""Türk alfabesi için çevrimdışı fixture."""\n'
        ' \n'
        ' from pars import cevir\n'
    )


def test_yama_gercek_git_yollariyla_sinirlanir():
    import pytest
    from tools.pars_autopilot.propose import yama_yollarini_dogrula

    yama = _ornek_yama()
    yama_yollarini_dogrula(yama)
    gizli = yama.replace('--- a/pars/cekirdek/tokenizer.py', '--- a/README.md').replace(
        '+++ b/pars/cekirdek/tokenizer.py', '+++ b/README.md'
    )
    with pytest.raises(ValueError):
        yama_yollarini_dogrula(gizli)


def test_yama_sembolik_bag_ve_gizli_yapilandirma_ekleyemez():
    import pytest
    from tools.pars_autopilot.propose import yama_yollarini_dogrula

    ek = (
        'diff --git a/pars/fixture.py b/pars/fixture.py\n'
        'new file mode 120000\n'
        '--- /dev/null\n'
        '+++ b/pars/fixture.py\n'
        '@@ -0,0 +1 @@\n'
        '+fixture\n'
    )
    with pytest.raises(ValueError):
        yama_yollarini_dogrula(_ornek_yama() + ek)
    ek = ek.replace('fixture.py', '.gitattributes').replace('120000', '100644')
    with pytest.raises(ValueError):
        yama_yollarini_dogrula(_ornek_yama() + ek)


def test_yama_cli_model_cagrisi_olmadan_dogrular(tmp_path, monkeypatch):
    from tools.pars_autopilot import propose

    dosya = tmp_path / "aday.patch"
    dosya.write_text(_ornek_yama(), encoding="utf-8")
    monkeypatch.setattr(sys, 'argv', ['propose.py', '--validate-patch', str(dosya)])

    def yasak(*args, **kwargs):
        raise AssertionError('Yerel yama doğrulaması modeli çağıramaz.')

    monkeypatch.setattr(propose, 'modelden_yama_al', yasak)
    assert propose.main() == 0
