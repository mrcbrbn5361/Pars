"""Gölge token katmanı ve AST parser testleri."""

from textwrap import dedent

import pytest

from pars.cekirdek.sozdizimi import ParserHatasi, parse_ast
from pars.cekirdek.sozdizimi import token as tk
from pars.cekirdek.sozdizimi.ast_dugumleri import (
    Assignment,
    Assert,
    AttributeAccess,
    AwaitExpression,
    BinaryOperation,
    BooleanOperation,
    Break,
    ChainedAssignment,
    ClassDefinition,
    Comparison,
    ConditionalExpression,
    Continue,
    Delete,
    DictionaryLiteral,
    ExpressionStatement,
    FString,
    FStringIfadesi,
    For,
    FunctionCall,
    FunctionDefinition,
    Global,
    Identifier,
    If,
    Import,
    ImportFrom,
    IndexExpression,
    KeywordArgument,
    Lambda,
    ListLiteral,
    Literal,
    MatchStatement,
    NamedExpression,
    Nonlocal,
    Pass,
    Return,
    SetLiteral,
    Slice,
    TupleLiteral,
    UnaryOperation,
    While,
    WithStatement,
    YieldExpression,
    YieldFromExpression,
    Starred,
    DoubleStarred,
    TemplateString,
    TryStatement,
    RaiseStatement,
    TypeAlias,
)


def ayristir(kod: str):
    return parse_ast(dedent(kod).strip('\n') + '\n')


# ── token katmanı ───────────────────────────────────────────────────────

def test_token_konumlari():
    tokenlar = tk.tokenlestir('x = 1\n')
    assert (tokenlar[0].tur, tokenlar[0].metin, tokenlar[0].satir, tokenlar[0].sutun) == (
        tk.ISIM, 'x', 1, 1)
    assert (tokenlar[1].tur, tokenlar[1].metin, tokenlar[1].sutun) == (tk.ISLEC, '=', 3)
    assert tokenlar[-1].tur == tk.DOSYA_SONU


def test_token_turkce_karakter_konumu():
    tokenlar = tk.tokenlestir('şeker = 1\n')
    assert tokenlar[0].metin == 'şeker'
    assert (tokenlar[0].satir, tokenlar[0].sutun, tokenlar[0].bitis_sutun) == (1, 1, 6)


def test_token_metin_icindeki_anahtar_kelime_tek_token():
    tokenlar = tk.tokenlestir('yaz("eğer döndür")\n')
    metinler = [t for t in tokenlar if t.tur == tk.METIN]
    assert len(metinler) == 1
    assert metinler[0].metin == '"eğer döndür"'


def test_token_cok_satirli_liste_yeni_satir_uretmez():
    tokenlar = tk.tokenlestir('x = [1,\n     2]\n')
    assert not any(t.tur == tk.YENI_SATIR and t.satir == 1 for t in tokenlar)
    assert any(t.tur == tk.YENI_SATIR and t.satir == 2 for t in tokenlar)


def test_girinti_tokenlari():
    turler = [t.tur for t in tk.tokenlestir('eğer x:\n    yaz(1)\n')]
    assert tk.GIRINTI in turler
    assert tk.GERI_GIRINTI in turler


def test_sekme_dort_bosluk_sayilir():
    turler = [t.tur for t in tk.tokenlestir('eğer x:\n\tyaz(1)\n')]
    assert tk.GIRINTI in turler


def test_tutarsiz_girinti_hatasi():
    with pytest.raises(ParserHatasi, match='tutarsız girinti'):
        tk.tokenlestir('eğer x:\n    yaz(1)\n  yaz(2)\n')


def test_islec_birlestirme():
    islecler = [t.metin for t in tk.tokenlestir('x == 1\n') if t.tur == tk.ISLEC]
    assert islecler == ['==']


# ── parser ──────────────────────────────────────────────────────────────

def test_bos_program():
    assert ayristir('').deyimler == []


def test_atama():
    deyim = ayristir('x = 1\n').deyimler[0]
    assert isinstance(deyim, Assignment)
    assert isinstance(deyim.hedef, Identifier) and deyim.hedef.ad == 'x'
    assert isinstance(deyim.deger, Literal) and deyim.deger.deger == 1


def test_sayisal_sabit_turleri():
    degerler = [d.deger.deger for d in ayristir('a = 10\nb = 2.5\nc = 0x1F\n').deyimler]
    assert degerler == [10, 2.5, 31]


def test_metin_sabiti():
    assert ayristir('ad = "PARS"\n').deyimler[0].deger.deger == 'PARS'


def test_aritmetik_oncelik():
    ifade = ayristir('x = 1 + 2 * 3\n').deyimler[0].deger
    assert isinstance(ifade, BinaryOperation) and ifade.operator == '+'
    assert isinstance(ifade.sag, BinaryOperation) and ifade.sag.operator == '*'


def test_parantez_onceligi():
    ifade = ayristir('x = (1 + 2) * 3\n').deyimler[0].deger
    assert isinstance(ifade, BinaryOperation) and ifade.operator == '*'
    assert isinstance(ifade.sol, BinaryOperation) and ifade.sol.operator == '+'


def test_karsilastirma():
    assert isinstance(ayristir('x = 1 < 3\n').deyimler[0].deger, Comparison)


def test_mantiksal_oncelik():
    ifade = ayristir('x = a veya b ve c\n').deyimler[0].deger
    assert isinstance(ifade, BooleanOperation) and ifade.operator == 'veya'
    assert isinstance(ifade.sag, BooleanOperation) and ifade.sag.operator == 've'


def test_degil_onceligi():
    ifade = ayristir('x = değil a == 1\n').deyimler[0].deger
    assert isinstance(ifade, UnaryOperation) and ifade.operator == 'değil'
    assert isinstance(ifade.operand, Comparison)


def test_tekli_eksi():
    ifade = ayristir('x = -5\n').deyimler[0].deger
    assert isinstance(ifade, UnaryOperation) and ifade.operator == '-'
    assert ifade.operand.deger == 5


def test_liste_literali():
    ifade = ayristir('x = [1, "a", y]\n').deyimler[0].deger
    assert isinstance(ifade, ListLiteral)
    assert [type(oge).__name__ for oge in ifade.ogeler] == [
        'Literal', 'Literal', 'Identifier']


def test_sozluk_literali():
    ifade = ayristir('x = {"a": 1, "b": 2}\n').deyimler[0].deger
    assert isinstance(ifade, DictionaryLiteral)
    assert len(ifade.anahtarlar) == len(ifade.degerler) == 2


def test_bos_sozluk():
    ifade = ayristir('x = {}\n').deyimler[0].deger
    assert isinstance(ifade, DictionaryLiteral)
    assert ifade.anahtarlar == [] and ifade.degerler == []


def test_kume_literali():
    ifade = ayristir('x = {1, 2, 2}\n').deyimler[0].deger
    assert isinstance(ifade, SetLiteral)
    assert len(ifade.ogeler) == 3


def test_demet_literalleri():
    assert isinstance(ayristir('x = ()\n').deyimler[0].deger, TupleLiteral)
    tek = ayristir('x = (1,)\n').deyimler[0].deger
    assert isinstance(tek, TupleLiteral) and len(tek.ogeler) == 1
    cok = ayristir('x = (1, 2)\n').deyimler[0].deger
    assert isinstance(cok, TupleLiteral) and len(cok.ogeler) == 2


def test_parantezli_ifade_demet_degil():
    ifade = ayristir('x = (1 + 2)\n').deyimler[0].deger
    assert isinstance(ifade, BinaryOperation)


def test_ic_ice_veri_yapilari():
    ifade = ayristir('x = {"a": [1, {"b": 2}]}\n').deyimler[0].deger
    assert isinstance(ifade, DictionaryLiteral)
    liste = ifade.degerler[0]
    assert isinstance(liste, ListLiteral)
    assert isinstance(liste.ogeler[1], DictionaryLiteral)


def test_sozluk_konumu():
    ifade = ayristir('x = {"a": 1}\n').deyimler[0].deger
    assert (ifade.konum.satir, ifade.konum.sutun) == (1, 5)


@pytest.mark.parametrize(
    ('kod', 'beklenen'),
    [
        ('x = {"a" 1}\n', "'}' bekleniyordu"),
        ('x = {"a": 1\n', "'}' bekleniyordu"),
        ('x = {1, 2: 3}\n', "küme içinde ':'"),
        ('x = (1, 2\n', "')' bekleniyordu"),
    ],
)
def test_veri_yapisi_hatalari(kod, beklenen):
    with pytest.raises(ParserHatasi) as bilgi:
        parse_ast(kod)
    assert beklenen in str(bilgi.value)


# ── modern ifadeler ve atama ────────────────────────────────────────────

def test_kosullu_ifade():
    ifade = ayristir('y = "a" eğer x değilse "b"\n').deyimler[0].deger
    assert isinstance(ifade, ConditionalExpression)
    assert isinstance(ifade.kosul, Identifier)
    assert ifade.eger_dogruysa.deger == 'a'


def test_kosullu_ifade_sag_iliskili():
    ifade = ayristir('y = 1 eğer a değilse 2 eğer b değilse 3\n').deyimler[0].deger
    assert ifade.eger_dogruysa.deger == 1
    assert isinstance(ifade.degilse, ConditionalExpression)


def test_lambda_parametre_sayilari():
    durumlar = [
        ('f = lambda: 1\n', 0),
        ('f = lambda x: x\n', 1),
        ('f = lambda x, y: x + y\n', 2),
    ]
    for kaynak, adet in durumlar:
        ifade = ayristir(kaynak).deyimler[0].deger
        assert isinstance(ifade, Lambda)
        assert len(ifade.parametreler) == adet


def test_lambda_ic_ice():
    ifade = ayristir('f = lambda x: lambda y: x + y\n').deyimler[0].deger
    assert isinstance(ifade, Lambda)
    assert isinstance(ifade.govde, Lambda)


def test_zincirleme_atama():
    deyim = ayristir('a = b = 10\n').deyimler[0]
    assert isinstance(deyim, ChainedAssignment)
    assert [hedef.ad for hedef in deyim.hedefler] == ['a', 'b']
    assert deyim.deger.deger == 10


def test_demet_cozumleme():
    deyim = ayristir('x, y = 5, 8\n').deyimler[0]
    assert isinstance(deyim.hedef, TupleLiteral) and len(deyim.hedef.ogeler) == 2
    assert isinstance(deyim.deger, TupleLiteral) and len(deyim.deger.ogeler) == 2


def test_ic_ice_cozumleme():
    deyim = ayristir('(a, (b, c)) = (1, (2, 3))\n').deyimler[0]
    assert isinstance(deyim.hedef.ogeler[1], TupleLiteral)


def test_f_dizesi():
    ifade = ayristir('x = f"Merhaba {isim} {2 + 3}"\n').deyimler[0].deger
    assert isinstance(ifade, FString)
    ifadeler = [p for p in ifade.parcalar if isinstance(p, FStringIfadesi)]
    assert len(ifadeler) == 2
    assert isinstance(ifadeler[1].ifade, BinaryOperation)


def test_f_dizesi_bicim_ve_donusum():
    ifade = ayristir('x = f"{deger!r:>5}"\n').deyimler[0].deger
    parca = ifade.parcalar[0]
    assert isinstance(parca, FStringIfadesi)
    assert (parca.donusum, parca.bicim) == ('r', '>5')


def test_f_dizesi_kacis():
    ifade = ayristir('x = f"{{kacis}}"\n').deyimler[0].deger
    assert isinstance(ifade, FString)
    assert ifade.parcalar[0].deger == '{kacis}'


@pytest.mark.parametrize(
    ('kod', 'beklenen'),
    [
        ('x = "a" eğer 1\n', "koşullu ifadede 'değilse'"),
        ('yaz(f"{1 +}")\n', 'f-dizesi ifadesi geçersiz'),
        ('1 = x\n', 'geçersiz atama hedefi'),
    ],
)
def test_modern_sozdizimi_hatalari(kod, beklenen):
    with pytest.raises(ParserHatasi) as bilgi:
        parse_ast(kod)
    assert beklenen in str(bilgi.value)


# ── walrus operatörü ────────────────────────────────────────────────────

def test_walrus_parantez_icinde():
    ifade = ayristir('x = (y := 1)\n').deyimler[0].deger
    assert isinstance(ifade, NamedExpression)
    assert ifade.hedef.ad == 'y'


def test_walrus_kosulda():
    kosul = ayristir('eğer x := 5:\n    yaz(x)\n').deyimler[0].kosul
    assert isinstance(kosul, NamedExpression)


def test_walrus_iken_kosulunda():
    kosul = ayristir('iken (i := 3) > 0:\n    i = i - 1\n').deyimler[0].kosul
    assert isinstance(kosul, Comparison)
    assert isinstance(kosul.sol, NamedExpression)


def test_walrus_arguman_ve_listede():
    deyimler = ayristir('yaz(x := 1)\ny = [z := 2, z + 1]\n').deyimler
    assert isinstance(deyimler[0].ifade.argumanlar[0], NamedExpression)
    assert isinstance(deyimler[1].deger.ogeler[0], NamedExpression)


def test_walrus_ic_ice():
    ifade = ayristir('x = (a := (b := 1))\n').deyimler[0].deger
    assert isinstance(ifade, NamedExpression)
    assert isinstance(ifade.deger, NamedExpression)


def test_walrus_f_dizesinde():
    cagri = ayristir('yaz(f"{(x := 3)}")\n').deyimler[0].ifade
    parca = cagri.argumanlar[0].parcalar[0]
    assert isinstance(parca, FStringIfadesi)
    assert isinstance(parca.ifade, NamedExpression)


@pytest.mark.parametrize(
    ('kod', 'beklenen'),
    [
        ('x := 1\n', 'parantez içinde'),
        ('x = y := 1\n', 'parantez içinde'),
        ('(1 := 2)\n', 'yalnızca değişken adı'),
        ('(x := )\n', 'ifade bekleniyordu'),
    ],
)
def test_walrus_hatalari(kod, beklenen):
    with pytest.raises(ParserHatasi) as bilgi:
        parse_ast(kod)
    assert beklenen in str(bilgi.value)


# ── ile (with) bağlam yöneticisi ────────────────────────────────────────

def test_ile_tek():
    deyim = ayristir('ile iplik.Kilit():\n    yaz(1)\n').deyimler[0]
    assert isinstance(deyim, WithStatement)
    assert len(deyim.ogeler) == 1
    assert deyim.ogeler[0].hedef is None


def test_ile_olarak():
    deyim = ayristir('ile iplik.Kilit() olarak k:\n    yaz(1)\n').deyimler[0]
    hedef = deyim.ogeler[0].hedef
    assert isinstance(hedef, Identifier) and hedef.ad == 'k'


def test_ile_coklu():
    deyim = ayristir('ile a, b:\n    yaz(1)\n').deyimler[0]
    assert len(deyim.ogeler) == 2


def test_ile_parantezli():
    deyim = ayristir('ile (a, b):\n    yaz(1)\n').deyimler[0]
    assert len(deyim.ogeler) == 2


def test_ile_parantezli_olarak():
    deyim = ayristir('ile (a, b) olarak x:\n    yaz(1)\n').deyimler[0]
    assert len(deyim.ogeler) == 1
    assert isinstance(deyim.ogeler[0].ifade, TupleLiteral)


def test_ile_ic_ice():
    dis = ayristir('ile a:\n    ile b:\n        yaz(1)\n').deyimler[0]
    assert isinstance(dis, WithStatement)
    assert isinstance(dis.govde.deyimler[0], WithStatement)


def test_ile_cok_satirli():
    deyim = ayristir('ile (\n    a,\n    b,\n):\n    yaz(1)\n').deyimler[0]
    assert len(deyim.ogeler) == 2


def test_ile_demet_hedefi():
    deyim = ayristir('ile a olarak (x, y):\n    yaz(1)\n').deyimler[0]
    assert isinstance(deyim.ogeler[0].hedef, TupleLiteral)


def test_ile_konumu():
    deyim = ayristir('ile a:\n    yaz(1)\n').deyimler[0]
    assert (deyim.konum.satir, deyim.konum.sutun) == (1, 1)


@pytest.mark.parametrize(
    ('kod', 'beklenen'),
    [
        ('ile a\n    yaz(1)\n', "':' bekleniyordu"),
        ('ile :\n    yaz(1)\n', 'ifade bekleniyordu'),
        ('ile a olarak 1:\n    yaz(1)\n', 'geçersiz atama hedefi'),
        ('ile (a, b:\n    yaz(1)\n', "')' bekleniyordu"),
        ('ile a olarak:\n    yaz(1)\n', 'ifade bekleniyordu'),
    ],
)
def test_ile_hatalari(kod, beklenen):
    with pytest.raises(ParserHatasi) as bilgi:
        parse_ast(kod)
    assert beklenen in str(bilgi.value)


# ── ver / ver içinden (yield) ──────────────────────────────────────────

def test_ver_tek():
    deyim = ayristir('fonksiyon g():\n    ver 1\n').deyimler[0].govde.deyimler[0]
    assert isinstance(deyim, ExpressionStatement)
    assert isinstance(deyim.ifade, YieldExpression)
    assert deyim.ifade.deger.deger == 1


def test_ver_degersiz():
    deyim = ayristir('fonksiyon g():\n    ver\n').deyimler[0].govde.deyimler[0]
    assert isinstance(deyim.ifade, YieldExpression)
    assert deyim.ifade.deger is None


def test_ver_icinden():
    deyim = ayristir('fonksiyon g():\n    ver içinden [1]\n').deyimler[0].govde.deyimler[0]
    assert isinstance(deyim.ifade, YieldFromExpression)


def test_verden():
    deyim = ayristir('fonksiyon g():\n    verden [1]\n').deyimler[0].govde.deyimler[0]
    assert isinstance(deyim.ifade, YieldFromExpression)


def test_ver_atama_icinde():
    deyim = ayristir('fonksiyon g():\n    x = ver 5\n').deyimler[0].govde.deyimler[0]
    assert isinstance(deyim, Assignment)
    assert isinstance(deyim.deger, YieldExpression)


def test_ver_parantezli():
    deyim = ayristir('fonksiyon g():\n    yaz((ver 5))\n').deyimler[0].govde.deyimler[0]
    assert isinstance(deyim.ifade.argumanlar[0], YieldExpression)


def test_ver_ic_ice():
    deyim = ayristir('fonksiyon g():\n    ver 1 + (ver 2)\n').deyimler[0].govde.deyimler[0]
    assert isinstance(deyim.ifade, YieldExpression)
    assert isinstance(deyim.ifade.deger, BinaryOperation)


def test_ver_kosullu_ifadede():
    deyim = ayristir(
        'fonksiyon g():\n    x = 1 eğer (ver 2) değilse 3\n').deyimler[0].govde.deyimler[0]
    assert isinstance(deyim.deger, ConditionalExpression)


@pytest.mark.parametrize('kod', [
    'fonksiyon g():\n    yaz(ver 5)\n',
    'fonksiyon g():\n    [ver 5]\n',
    'fonksiyon g():\n    x = 1 + ver 5\n',
    'f = lambda: ver 1\n',
])
def test_ver_parantezsiz_reddedilir(kod):
    with pytest.raises(ParserHatasi, match='ver'):
        parse_ast(kod)


def test_ver_icinden_eksik_ifade():
    with pytest.raises(ParserHatasi):
        parse_ast('fonksiyon g():\n    ver içinden\n')


# ── dekoratörler ────────────────────────────────────────────────────────

def test_dekorator_tek():
    deyim = ayristir('@susle\nfonksiyon f():\n    döndür 1\n').deyimler[0]
    assert isinstance(deyim, FunctionDefinition)
    assert len(deyim.dekoratorler) == 1
    assert isinstance(deyim.dekoratorler[0].ifade, Identifier)


def test_dekorator_coklu_sira():
    deyim = ayristir('@a\n@b\nfonksiyon f():\n    döndür 1\n').deyimler[0]
    assert [d.ifade.ad for d in deyim.dekoratorler] == ['a', 'b']


def test_dekorator_nitelikli():
    deyim = ayristir('@uygulama.rotalar\nfonksiyon f():\n    döndür 1\n').deyimler[0]
    assert isinstance(deyim.dekoratorler[0].ifade, AttributeAccess)


def test_dekorator_cagri_ve_anahtar_arguman():
    deyim = ayristir(
        '@kayit(tur="kullanici", x=1)\nfonksiyon f():\n    döndür 1\n').deyimler[0]
    cagri = deyim.dekoratorler[0].ifade
    assert isinstance(cagri, FunctionCall)
    assert [type(a).__name__ for a in cagri.argumanlar] == [
        'KeywordArgument', 'KeywordArgument']
    assert cagri.argumanlar[0].ad == 'tur'


def test_dekorator_ifade():
    deyim = ayristir('@(a + b)\nfonksiyon f():\n    döndür 1\n').deyimler[0]
    assert isinstance(deyim.dekoratorler[0].ifade, BinaryOperation)


def test_dekorator_ic_ice_fonksiyon():
    dis = ayristir(
        'fonksiyon dis():\n    @susle\n    fonksiyon ic():\n        döndür 1\n').deyimler[0]
    ic = dis.govde.deyimler[0]
    assert isinstance(ic, FunctionDefinition)
    assert len(ic.dekoratorler) == 1


def test_dekorator_konumu():
    deyim = ayristir('@susle\nfonksiyon f():\n    döndür 1\n').deyimler[0]
    assert deyim.dekoratorler[0].konum.satir == 1
    assert deyim.konum.satir == 2


def test_anahtar_arguman_normal_cagri():
    deyim = ayristir('yaz(x=1)\n').deyimler[0]
    assert isinstance(deyim.ifade.argumanlar[0], KeywordArgument)


@pytest.mark.parametrize(
    ('kod', 'beklenen'),
    [
        ('@foo\nx = 1\n', 'yalnızca fonksiyon'),
        ('@\nfonksiyon f():\n    döndür 1\n', 'ifade bekleniyordu'),
        ('@foo fonksiyon f():\n    döndür 1\n', 'satır sonu bekleniyordu'),
    ],
)
def test_dekorator_hatalari(kod, beklenen):
    with pytest.raises(ParserHatasi) as bilgi:
        parse_ast(kod)
    assert beklenen in str(bilgi.value)


def test_dekorator_sinif():
    deyim = ayristir('@foo\nsınıf A:\n    geç\n').deyimler[0]
    assert isinstance(deyim, ClassDefinition)
    assert len(deyim.dekoratorler) == 1


# ── dilimleme ───────────────────────────────────────────────────────────

def test_dilim_ifadesi():
    dilim = ayristir('x = a[1:2]\n').deyimler[0].deger.indeks
    assert isinstance(dilim, Slice)
    assert dilim.alt.deger == 1
    assert dilim.ust.deger == 2
    assert dilim.adim is None


def test_dilim_taraflari_istege_bagli():
    dilim = ayristir('x = a[:]\n').deyimler[0].deger.indeks
    assert (dilim.alt, dilim.ust, dilim.adim) == (None, None, None)
    assert ayristir('x = a[::2]\n').deyimler[0].deger.indeks.adim.deger == 2


def test_dilim_ve_demet_indeksi():
    indeks = ayristir('x = a[1:2, 0]\n').deyimler[0].deger.indeks
    assert isinstance(indeks, TupleLiteral)
    assert isinstance(indeks.ogeler[0], Slice)
    assert indeks.ogeler[1].deger == 0


def test_indeks_demeti():
    indeks = ayristir('x = a[1, 2]\n').deyimler[0].deger.indeks
    assert isinstance(indeks, TupleLiteral)
    assert len(indeks.ogeler) == 2


# ── temel deyimler ─────────────────────────────────────────────────────

def test_gec_deyimi():
    assert isinstance(ayristir('geç\n').deyimler[0], Pass)


def test_iddia_deyimi():
    deyim = ayristir('iddia x > 0, "pozitif"\n').deyimler[0]
    assert isinstance(deyim, Assert)
    assert deyim.mesaj.deger == 'pozitif'


def test_sil_deyimi():
    deyim = ayristir('sil x, y[0]\n').deyimler[0]
    assert isinstance(deyim, Delete)
    assert len(deyim.hedefler) == 2


def test_genel_ve_yerel_degil():
    deyimler = ayristir(
        'fonksiyon f():\n    genel x, y\n    yerel_değil z\n').deyimler[0].govde.deyimler
    assert isinstance(deyimler[0], Global) and deyimler[0].adlar == ['x', 'y']
    assert isinstance(deyimler[1], Nonlocal) and deyimler[1].adlar == ['z']


# ── parametreler ───────────────────────────────────────────────────────

def test_parametre_turleri():
    f = ayristir(
        'fonksiyon f(a, b=1, *args, c, **kwargs) -> tam_sayı:\n    döndür a\n').deyimler[0]
    assert [(p.ad, p.tur) for p in f.parametreler] == [
        ('a', 'normal'), ('b', 'normal'), ('args', 'varargs'),
        ('c', 'kwonly'), ('kwargs', 'kwargs')]
    assert f.parametreler[1].varsayilan.deger == 1
    assert f.donus_turu.ad == 'tam_sayı'


def test_parametre_posonly():
    f = ayristir('fonksiyon f(a, /, b):\n    döndür a + b\n').deyimler[0]
    assert [(p.ad, p.tur) for p in f.parametreler] == [
        ('a', 'posonly'), ('b', 'normal')]


def test_parametre_aciklamasi():
    f = ayristir('fonksiyon f(a: tam_sayı = 1):\n    döndür a\n').deyimler[0]
    assert f.parametreler[0].aciklama.ad == 'tam_sayı'
    assert f.parametreler[0].varsayilan.deger == 1


# ── içe aktarma ────────────────────────────────────────────────────────

def test_ice_aktar_deyimi():
    deyim = ayristir('içe_aktar os, matematik\n').deyimler[0]
    assert isinstance(deyim, Import)
    assert deyim.adlar == [('os', None), ('matematik', None)]


def test_ice_aktar_takma_ve_noktali():
    deyim = ayristir('içe_aktar os.yol olarak p\n').deyimler[0]
    assert deyim.adlar == [('os.yol', 'p')]


def test_den_aktar_deyimi():
    deyim = ayristir('den_aktar os içe_aktar path olarak p, sep\n').deyimler[0]
    assert isinstance(deyim, ImportFrom)
    assert deyim.modul == 'os'
    assert deyim.adlar == [('path', 'p'), ('sep', None)]


def test_den_aktar_yildiz():
    assert ayristir('den_aktar os içe_aktar *\n').deyimler[0].adlar == [('*', None)]


@pytest.mark.parametrize('kod', ['içe_aktar\n', 'den_aktar os\n'])
def test_ice_aktar_hatalari(kod):
    with pytest.raises(ParserHatasi):
        parse_ast(kod)


# ── f-string hata ayıklama ──────────────────────────────────────────────

def test_f_dize_hata_ayiklama():
    f = ayristir('x = 1\nyaz(f"{x=}")\n').deyimler[1].ifade.argumanlar[0]
    assert isinstance(f.parcalar[0], Literal) and f.parcalar[0].deger == 'x='
    assert isinstance(f.parcalar[1], FStringIfadesi)
    assert f.parcalar[1].donusum == 'r'


def test_f_dize_ic_ice():
    dis = ayristir('x = 1\nyaz(f"{f\'{x}\'}")\n').deyimler[1].ifade.argumanlar[0]
    assert isinstance(dis.parcalar[0].ifade, FString)


def test_f_dize_cok_satirli_ifade():
    ifade = ayristir('x = f"""{1 +\n 2}"""\n').deyimler[0].deger
    parca = ifade.parcalar[0]
    assert isinstance(parca, FStringIfadesi)
    assert isinstance(parca.ifade, BinaryOperation)


def test_f_dize_yorumlu_ifade():
    ifade = ayristir('x = f"""{1 +  # yorum\n 2}"""\n').deyimler[0].deger
    assert isinstance(ifade.parcalar[0].ifade, BinaryOperation)


def test_f_dize_ic_ice_bicim_korunur():
    ifade = ayristir('x = f"{deger:{genislik}}"\n').deyimler[0].deger
    parca = ifade.parcalar[0]
    assert parca.bicim == '{genislik}'


def test_f_dize_ters_bolu_ifadesi():
    ifade = ayristir('x = f"{\'a\' + \'\\n\'}"\n').deyimler[0].deger
    assert isinstance(ifade.parcalar[0].ifade, BinaryOperation)


def test_f_dize_tirnak_yeniden_kullanim_desteklenmiyor():
    # 3.12 tırnak yeniden kullanımı mevcut tokenizer'ın sınırıdır.
    with pytest.raises(ParserHatasi):
        parse_ast('x = f"{"a"}"\n')


# ── yıldız açma ve şablon dizesi ─────────────────────────────────────────

def test_cagri_yildiz_acma():
    cagri = ayristir('f(*a, **k)\n').deyimler[0].ifade
    assert isinstance(cagri.argumanlar[0], Starred)
    assert isinstance(cagri.argumanlar[1], DoubleStarred)


def test_liste_demet_kume_yildiz_acma():
    liste = ayristir('x = [1, *a]\n').deyimler[0].deger
    assert isinstance(liste.ogeler[1], Starred)
    demet = ayristir('x = (1, *a)\n').deyimler[0].deger
    assert isinstance(demet.ogeler[1], Starred)
    kume = ayristir('x = {1, *a}\n').deyimler[0].deger
    assert isinstance(kume.ogeler[1], Starred)


def test_parantezli_cikplak_yildiz_hatasi():
    with pytest.raises(ParserHatasi, match='demet'):
        parse_ast('x = (*a)\n')


def test_sozluk_cift_yildiz_acma():
    deyim = ayristir('x = {**a, "b": 2}\n').deyimler[0].deger
    assert isinstance(deyim.anahtarlar[0], DoubleStarred)
    assert deyim.degerler[0] is None
    assert deyim.degerler[1].deger == 2


def test_sablon_dizesi():
    ifade = ayristir('x = ş"Merhaba {isim}"\n').deyimler[0].deger
    assert isinstance(ifade, TemplateString)
    assert isinstance(ifade.parcalar[0], Literal)
    assert isinstance(ifade.parcalar[1], FStringIfadesi)


# ── sınıf tanımı ───────────────────────────────────────────────────────

def test_sinif_tanimi():
    deyim = ayristir('sınıf A:\n    geç\n').deyimler[0]
    assert isinstance(deyim, ClassDefinition)
    assert deyim.ad == 'A'
    assert deyim.temeller == []


def test_sinif_kalitim():
    deyim = ayristir('sınıf C(A, B):\n    geç\n').deyimler[0]
    assert [temel.ad for temel in deyim.temeller] == ['A', 'B']


def test_sinif_metot_ve_dekorator():
    deyim = ayristir(
        '@susle\nsınıf A:\n    fonksiyon f(self):\n        döndür 1\n').deyimler[0]
    assert len(deyim.dekoratorler) == 1
    assert isinstance(deyim.govde.deyimler[0], FunctionDefinition)


def test_sinif_anahtar_arguman():
    deyim = ayristir('sınıf A(metaclass=Tip):\n    geç\n').deyimler[0]
    assert deyim.anahtar_argumanlar[0].ad == 'metaclass'


def test_sinif_ic_ice():
    deyim = ayristir('sınıf A:\n    sınıf B:\n        geç\n').deyimler[0]
    assert isinstance(deyim.govde.deyimler[0], ClassDefinition)


@pytest.mark.parametrize('kod', ['sınıf:\n    geç\n', 'sınıf A\n    geç\n'])
def test_sinif_hatalari(kod):
    with pytest.raises(ParserHatasi):
        parse_ast(kod)


# ── eşleş / kalıp ───────────────────────────────────────────────────────

def test_esles_basit():
    deyim = ayristir(
        'eşleş x:\n    kalıp 1:\n        yaz(1)\n    kalıp _:\n        yaz(2)\n').deyimler[0]
    assert isinstance(deyim, MatchStatement)
    assert len(deyim.durumlar) == 2


def test_esles_kalip_turleri():
    kod = (
        'eşleş x:\n'
        '    kalıp [a, b]:\n        geç\n'
        '    kalıp {"k": v}:\n        geç\n'
        '    kalıp A(p, q=w):\n        geç\n'
        '    kalıp 1 | 2:\n        geç\n'
        '    kalıp 5 olarak d:\n        geç\n'
        '    kalıp [ilk, *kalan]:\n        geç\n'
    )
    kalıplar = [type(d.kalip).__name__ for d in ayristir(kod).deyimler[0].durumlar]
    assert kalıplar == [
        'SequencePattern', 'MappingPattern', 'ClassPattern',
        'OrPattern', 'AsPattern', 'SequencePattern']


def test_esles_guard():
    deyim = ayristir('eşleş x:\n    kalıp n eğer n > 0:\n        geç\n').deyimler[0]
    assert isinstance(deyim.durumlar[0].koruma, Comparison)


def test_esles_demet_konu():
    deyim = ayristir('eşleş a, b:\n    kalıp _:\n        geç\n').deyimler[0]
    assert isinstance(deyim.konu, TupleLiteral)


@pytest.mark.parametrize('kod', [
    'eşleş x:\n    yaz(1)\n',
    'eşleş x:\n',
    'eşleş:\n    kalıp _:\n        geç\n',
])
def test_esles_hatalari(kod):
    with pytest.raises(ParserHatasi):
        parse_ast(kod)


# ── eşzamansız / bekle ─────────────────────────────────────────────────

def test_eszamansiz_fonksiyon():
    deyim = ayristir('eşzamansız fonksiyon f():\n    döndür 1\n').deyimler[0]
    assert isinstance(deyim, FunctionDefinition)
    assert deyim.eszamansiz is True


def test_bekle_ifadesi():
    deyim = ayristir('eşzamansız fonksiyon f():\n    x = bekle g()\n').deyimler[0]
    bekle = deyim.govde.deyimler[0].deger
    assert isinstance(bekle, AwaitExpression)
    assert isinstance(bekle.deger, FunctionCall)


def test_eszamansiz_icin_ve_ile():
    deyim = ayristir(
        'eşzamansız fonksiyon f():\n'
        '    eşzamansız için x içinde [1]:\n        geç\n'
        '    eşzamansız ile a:\n        geç\n').deyimler[0]
    assert deyim.govde.deyimler[0].eszamansiz is True
    assert deyim.govde.deyimler[1].eszamansiz is True


def test_dekoratorlu_eszamansiz_fonksiyon():
    deyim = ayristir('@susle\neşzamansız fonksiyon f():\n    döndür 1\n').deyimler[0]
    assert deyim.eszamansiz is True
    assert len(deyim.dekoratorler) == 1


@pytest.mark.parametrize('kod', ['eşzamansız yaz(1)\n', 'eşzamansız\n'])
def test_eszamansiz_hatalari(kod):
    with pytest.raises(ParserHatasi):
        parse_ast(kod)


# ── istisna yönetimi ───────────────────────────────────────────────────

def test_dene_haric_sonunda():
    deyim = ayristir(
        'dene:\n    yaz(1)\nhariç Hata olarak h:\n    yaz(2)\nsonunda:\n    yaz(3)\n'
    ).deyimler[0]
    assert isinstance(deyim, TryStatement)
    assert len(deyim.isleyiciler) == 1
    assert deyim.isleyiciler[0].ad == 'h'
    assert deyim.isleyiciler[0].yildizli is False
    assert deyim.sonunda_govde is not None


def test_dene_haric_yildiz():
    deyim = ayristir('dene:\n    yaz(1)\nhariç* Hata:\n    yaz(2)\n').deyimler[0]
    assert deyim.isleyiciler[0].yildizli is True


def test_dene_degilse():
    deyim = ayristir(
        'dene:\n    yaz(1)\nhariç Hata:\n    yaz(2)\ndeğilse:\n    yaz(3)\n'
    ).deyimler[0]
    assert deyim.degilse_govde is not None


def test_yukselt():
    deyim = ayristir('yükselt DeğerHatası("x")\n').deyimler[0]
    assert isinstance(deyim, RaiseStatement)
    assert isinstance(deyim.istisna, FunctionCall)
    assert isinstance(ayristir('yükselt\n').deyimler[0], RaiseStatement)


@pytest.mark.parametrize('kod', [
    'dene:\n    yaz(1)\n',
    'hariç Hata:\n    yaz(1)\n',
    'sonunda:\n    yaz(1)\n',
])
def test_dene_hatalari(kod):
    with pytest.raises(ParserHatasi):
        parse_ast(kod)


# ── genel tip parametreleri ────────────────────────────────────────────

def test_fonksiyon_tip_parametresi():
    f = ayristir('fonksiyon kimlik[T](x: T) -> T:\n    döndür x\n').deyimler[0]
    assert [p.ad for p in f.tip_parametreleri] == ['T']
    assert f.parametreler[0].aciklama.ad == 'T'
    assert f.donus_turu.ad == 'T'


def test_sinif_tip_parametresi():
    s = ayristir('sınıf Kutu[T, U]:\n    geç\n').deyimler[0]
    assert [p.ad for p in s.tip_parametreleri] == ['T', 'U']


def test_tip_takma_adi():
    d = ayristir('tip Cift[T] = liste[T]\n').deyimler[0]
    assert isinstance(d, TypeAlias)
    assert d.ad == 'Cift'
    assert d.tip_parametreleri[0].ad == 'T'


def test_tip_yerlesik_cagri_korunur():
    d = ayristir('yaz(tip(1))\n').deyimler[0]
    assert isinstance(d.ifade.argumanlar[0], FunctionCall)


def test_indeks_nitelik_ve_cagri():
    deyimler = ayristir('x = a[0]\ny = nesne.metot(1, 2)\n').deyimler
    assert isinstance(deyimler[0].deger, IndexExpression)
    cagri = deyimler[1].deger
    assert isinstance(cagri, FunctionCall)
    assert isinstance(cagri.fonksiyon, AttributeAccess)
    assert cagri.fonksiyon.nitelik == 'metot'
    assert len(cagri.argumanlar) == 2


def test_yaz_ifadesi():
    deyim = ayristir('yaz("Merhaba")\n').deyimler[0]
    assert isinstance(deyim, ExpressionStatement)
    assert isinstance(deyim.ifade, FunctionCall)


def test_eger_degilse():
    deyim = ayristir('eğer x > 1:\n    yaz(1)\ndeğilse:\n    yaz(2)\n').deyimler[0]
    assert isinstance(deyim, If)
    assert len(deyim.govde.deyimler) == 1
    assert deyim.degilse_govde is not None
    assert len(deyim.degilse_govde.deyimler) == 1


def test_iken():
    assert isinstance(ayristir('iken x < 5:\n    x = x + 1\n').deyimler[0], While)


def test_icin():
    deyim = ayristir('için i içinde aralık(5):\n    yaz(i)\n').deyimler[0]
    assert isinstance(deyim, For)
    assert deyim.degisken.ad == 'i'
    assert isinstance(deyim.yinelenebilir, FunctionCall)


def test_fonksiyon_tanimi_ve_dondur():
    fonksiyon = ayristir('fonksiyon topla(a, b):\n    döndür a + b\n').deyimler[0]
    assert isinstance(fonksiyon, FunctionDefinition)
    assert fonksiyon.ad == 'topla'
    assert [p.ad for p in fonksiyon.parametreler] == ['a', 'b']
    assert isinstance(fonksiyon.govde.deyimler[0], Return)


def test_kir_ve_devam():
    govde = ayristir('için i içinde [1]:\n    kes\n    devam\n').deyimler[0].govde.deyimler
    assert isinstance(govde[0], Break)
    assert isinstance(govde[1], Continue)


def test_ic_ice_bloklar():
    dis = ayristir('eğer a:\n    eğer b:\n        yaz(1)\n').deyimler[0]
    assert isinstance(dis, If)
    assert isinstance(dis.govde.deyimler[0], If)


def test_yorumlar_ve_bos_satirlar_yok_sayilir():
    deyimler = ayristir('# yorum\n\nx = 1  # satir sonu\n').deyimler
    assert len(deyimler) == 1


def test_konum_bilgisi():
    deyimler = ayristir('x = 1\nyaz(x)\n').deyimler
    assert deyimler[0].konum.satir == 1
    assert (deyimler[1].konum.satir, deyimler[1].konum.sutun) == (2, 1)


def test_ayni_kaynak_ayni_ast():
    kaynak = 'x = [1, 2]\nyaz(x[0])\n'
    assert parse_ast(kaynak) == parse_ast(kaynak)


def test_yan_etki_yok(capsys):
    parse_ast('yaz("GORUNMEZ")\n')
    assert capsys.readouterr().out == ''


def test_mevcut_cevirici_etkilenmez():
    from pars.cekirdek.ceviri import cevir
    assert 'if x:' in cevir('eğer x:\n    yaz(1)\n')


@pytest.mark.parametrize(
    ('kod', 'beklenen'),
    [
        ('x = \n', 'ifade bekleniyordu'),
        ('x = 1 +\n', 'ifade bekleniyordu'),
        ('eğer x\n    yaz(1)\n', "':' bekleniyordu"),
        ('x = (1 + 2\n', "')' bekleniyordu"),
        ('1 = x\n', 'geçersiz atama hedefi'),
        ('fonksiyon f(,):\n    döndür 1\n', 'parametre adı'),
        ('eğer x:\n', 'girinti bekleniyordu'),
        ('yoksa x:\n    yaz(1)\n', 'henüz desteklenmiyor'),
        ('x = `\n', 'tanınmayan karakter'),
    ],
)
def test_sozdizimi_hatalari(kod, beklenen):
    with pytest.raises(ParserHatasi) as bilgi:
        parse_ast(kod)
    assert beklenen in str(bilgi.value)
    assert bilgi.value.satir is not None
