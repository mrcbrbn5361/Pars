"""Gölge AST düğümlerinin alan, konum ve eşitlik davranışları."""

from pars.cekirdek.sozdizimi.ast_dugumleri import (
    Assert,
    Assignment,
    Block,
    ChainedAssignment,
    ClassDefinition,
    Comparison,
    ConditionalExpression,
    Decorator,
    Delete,
    DictionaryLiteral,
    FString,
    FStringIfadesi,
    FunctionDefinition,
    Global,
    Identifier,
    If,
    Import,
    ImportFrom,
    KeywordArgument,
    Konum,
    Lambda,
    ListLiteral,
    Literal,
    NamedExpression,
    Nonlocal,
    Parameter,
    Pass,
    Program,
    SetLiteral,
    Slice,
    TupleLiteral,
    WithItem,
    WithStatement,
    YieldExpression,
    YieldFromExpression,
    Starred,
    DoubleStarred,
    TemplateString,
    CapturePattern,
    LiteralPattern,
    MappingPattern,
    MatchCase,
    MatchStatement,
    OrPattern,
    StarPattern,
    WildcardPattern,
    AwaitExpression,
    For,
    ExceptHandler,
    RaiseStatement,
    TryStatement,
    TipParametresi,
    TypeAlias,
)

KONUM = Konum(1, 1, 1, 5)


def test_konum_alanlari():
    konum = Konum(2, 3, 4, 5)
    assert (konum.satir, konum.sutun, konum.bitis_satiri, konum.bitis_sutun) == (2, 3, 4, 5)
    assert str(konum) == '2:3'


def test_konum_dondurulmus():
    konum = Konum(1, 1, 1, 2)
    try:
        konum.satir = 9  # type: ignore[misc]
    except AttributeError:
        pass
    else:
        raise AssertionError('Konum değiştirilebilir olmamalı')
    assert konum.satir == 1


def test_program_deyimleri():
    deyim = Identifier(KONUM, 'x')
    program = Program(KONUM, [deyim])
    assert program.deyimler == [deyim]


def test_program_varsayilan_listesi_bagimsiz():
    birinci = Program(KONUM)
    ikinci = Program(KONUM)
    birinci.deyimler.append(Identifier(KONUM, 'x'))
    assert ikinci.deyimler == []
    assert birinci.deyimler != ikinci.deyimler


def test_blok_varsayilan_listesi_bagimsiz():
    birinci = Block(KONUM)
    ikinci = Block(KONUM)
    birinci.deyimler.append(Literal(KONUM, 1))
    assert ikinci.deyimler == []


def test_atama_alanlari():
    hedef = Identifier(KONUM, 'x')
    deger = Literal(KONUM, 5)
    atama = Assignment(KONUM, hedef, deger)
    assert atama.hedef is hedef
    assert atama.deger is deger


def test_literal_farkli_degerler():
    assert Literal(KONUM, 1).deger == 1
    assert Literal(KONUM, 'a').deger == 'a'
    assert Literal(KONUM, True).deger is True
    assert Literal(KONUM, None).deger is None


def test_karsilastirma_operatoru():
    karsilastirma = Comparison(KONUM, Literal(KONUM, 1), '<', Literal(KONUM, 2))
    assert karsilastirma.operator == '<'


def test_if_degilse_varsayilani():
    dugum = If(KONUM, Literal(KONUM, 1), Block(KONUM))
    assert dugum.degilse_govde is None


def test_liste_literali_ogeleri():
    dugum = ListLiteral(KONUM, [Literal(KONUM, 1), Literal(KONUM, 2)])
    assert [oge.deger for oge in dugum.ogeler] == [1, 2]


def test_dugum_esitligi():
    assert Identifier(KONUM, 'x') == Identifier(KONUM, 'x')
    assert Identifier(KONUM, 'x') != Identifier(KONUM, 'y')


def test_sozluk_literali():
    dugum = DictionaryLiteral(
        KONUM, [Identifier(KONUM, 'a')], [Literal(KONUM, 1)])
    assert len(dugum.anahtarlar) == 1
    assert dugum.degerler[0].deger == 1


def test_kume_ve_demet_literalleri():
    kume = SetLiteral(KONUM)
    demet = TupleLiteral(KONUM, [Literal(KONUM, 1)])
    kume.ogeler.append(Literal(KONUM, 2))
    assert len(kume.ogeler) == 1
    assert len(demet.ogeler) == 1
    assert SetLiteral(KONUM).ogeler == []


def test_kosullu_ifade():
    dugum = ConditionalExpression(
        KONUM, Literal(KONUM, 1), Literal(KONUM, 2), Literal(KONUM, 3))
    assert isinstance(dugum.kosul, Literal)
    assert dugum.eger_dogruysa.deger == 2
    assert dugum.degilse.deger == 3


def test_lambda_dugumu():
    dugum = Lambda(KONUM, [Parameter(KONUM, 'x')], Identifier(KONUM, 'x'))
    assert dugum.parametreler[0].ad == 'x'
    assert Lambda(KONUM).govde is None


def test_zincirleme_atama():
    dugum = ChainedAssignment(
        KONUM, [Identifier(KONUM, 'a'), Identifier(KONUM, 'b')], Literal(KONUM, 1))
    assert len(dugum.hedefler) == 2
    assert dugum.deger.deger == 1


def test_f_dizesi():
    dugum = FString(KONUM, [
        Literal(KONUM, 'a'),
        FStringIfadesi(KONUM, Identifier(KONUM, 'x'), 'r', '>5'),
    ])
    assert dugum.parcalar[0].deger == 'a'
    assert dugum.parcalar[1].donusum == 'r'
    assert dugum.parcalar[1].bicim == '>5'


def test_walrus_ifadesi():
    hedef = Identifier(KONUM, 'x')
    dugum = NamedExpression(KONUM, hedef, Literal(KONUM, 1))
    assert dugum.hedef is hedef
    assert dugum.deger.deger == 1
    assert NamedExpression(KONUM).hedef is None


def test_ile_dugumleri():
    hedef = Identifier(KONUM, 'x')
    oge = WithItem(KONUM, Literal(KONUM, 1), hedef)
    deyim = WithStatement(KONUM, [oge], Block(KONUM))
    assert deyim.ogeler[0].hedef is hedef
    assert WithItem(KONUM, Literal(KONUM, 1)).hedef is None
    assert deyim.govde.deyimler == []


def test_uretec_dugumleri():
    uret = YieldExpression(KONUM, Literal(KONUM, 1))
    icinden = YieldFromExpression(KONUM, Identifier(KONUM, 'k'))
    assert uret.deger.deger == 1
    assert YieldExpression(KONUM).deger is None
    assert icinden.ifade.ad == 'k'


def test_dekorator_dugumu():
    dugum = Decorator(KONUM, Identifier(KONUM, 'susle'))
    assert isinstance(dugum.ifade, Identifier)


def test_anahtar_arguman():
    dugum = KeywordArgument(KONUM, 'tur', Literal(KONUM, 'k'))
    assert (dugum.ad, dugum.deger.deger) == ('tur', 'k')


def test_fonksiyon_dekorator_varsayilani():
    fonksiyon = FunctionDefinition(KONUM, 'f', [], Block(KONUM))
    assert fonksiyon.dekoratorler == []
    assert fonksiyon.donus_turu is None


def test_slice_dugumu():
    dilim = Slice(KONUM, Literal(KONUM, 1), None, Literal(KONUM, 2))
    assert dilim.alt.deger == 1
    assert dilim.ust is None
    assert dilim.adim.deger == 2
    assert Slice(KONUM).alt is None


def test_parametre_alanlari():
    parametre = Parameter(
        KONUM, 'a', 'normal', Literal(KONUM, 1), Identifier(KONUM, 'tam_sayı'))
    assert (parametre.ad, parametre.tur) == ('a', 'normal')
    assert parametre.varsayilan.deger == 1
    assert parametre.aciklama.ad == 'tam_sayı'
    assert Parameter(KONUM, 'b').tur == 'normal'


def test_ice_aktarma_dugumleri():
    ice = Import(KONUM, [('os', None), ('os.yol', 'p')])
    den = ImportFrom(KONUM, 'os', [('path', None)])
    assert ice.adlar[1] == ('os.yol', 'p')
    assert den.modul == 'os'
    assert Import(KONUM).adlar == []


def test_deyim_dugumleri():
    assert Assert(KONUM, Literal(KONUM, 1)).mesaj is None
    assert Delete(KONUM, [Identifier(KONUM, 'x')]).hedefler[0].ad == 'x'
    assert Global(KONUM, ['x']).adlar == ['x']
    assert Nonlocal(KONUM, ['y']).adlar == ['y']
    assert Pass(KONUM).konum == KONUM


def test_yildiz_ve_sablon_dugumleri():
    yildiz = Starred(KONUM, Identifier(KONUM, 'a'))
    cift = DoubleStarred(KONUM, Identifier(KONUM, 'k'))
    sablon = TemplateString(KONUM, [
        Literal(KONUM, 'a'),
        FStringIfadesi(KONUM, Identifier(KONUM, 'x')),
    ])
    assert yildiz.deger.ad == 'a'
    assert cift.deger.ad == 'k'
    assert isinstance(sablon.parcalar[1], FStringIfadesi)


def test_sinif_dugumu():
    sinif = ClassDefinition(KONUM, 'A', [Identifier(KONUM, 'B')], Block(KONUM))
    assert sinif.ad == 'A'
    assert sinif.temeller[0].ad == 'B'
    assert sinif.dekoratorler == []
    assert sinif.anahtar_argumanlar == []


def test_esles_dugumleri():
    durum = MatchCase(KONUM, WildcardPattern(KONUM), Block(KONUM))
    esles = MatchStatement(KONUM, Identifier(KONUM, 'x'), [durum])
    assert esles.konu.ad == 'x'
    assert isinstance(esles.durumlar[0].kalip, WildcardPattern)
    assert durum.koruma is None


def test_kalip_dugumleri():
    assert CapturePattern(KONUM, 'x').ad == 'x'
    assert StarPattern(KONUM).ad is None
    assert MappingPattern(KONUM, kalan='kalan').kalan == 'kalan'
    alternatif = LiteralPattern(KONUM, Literal(KONUM, 1))
    assert OrPattern(KONUM, [alternatif]).alternatifler == [alternatif]


def test_await_dugumu():
    dugum = AwaitExpression(KONUM, Identifier(KONUM, 'g'))
    assert dugum.deger.ad == 'g'


def test_eszamansiz_varsayilanlari():
    fonksiyon = FunctionDefinition(KONUM, 'f', [], Block(KONUM))
    assert fonksiyon.eszamansiz is False
    dongu = For(KONUM, Identifier(KONUM, 'i'), Literal(KONUM, 1), Block(KONUM))
    assert dongu.eszamansiz is False
    assert WithStatement(KONUM, [], Block(KONUM)).eszamansiz is False


def test_istisna_dugumleri():
    isleyici = ExceptHandler(
        KONUM, Block(KONUM), Identifier(KONUM, 'Hata'), 'h', True)
    dene = TryStatement(KONUM, Block(KONUM), [isleyici], None, Block(KONUM))
    assert isleyici.yildizli is True
    assert isleyici.ad == 'h'
    assert dene.isleyiciler[0] is isleyici
    assert dene.sonunda_govde is not None
    assert RaiseStatement(KONUM).istisna is None


def test_tip_parametresi_ve_takma_adi():
    parametre = TipParametresi(KONUM, 'T', Identifier(KONUM, 'tam_sayı'))
    takma = TypeAlias(KONUM, 'Liste', ListLiteral(KONUM), [parametre])
    assert parametre.tur == 'normal'
    assert parametre.sinir.ad == 'tam_sayı'
    assert takma.tip_parametreleri[0].ad == 'T'
    assert FunctionDefinition(KONUM, 'f', [], Block(KONUM)).tip_parametreleri == []
