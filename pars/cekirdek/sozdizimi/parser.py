"""PARS için gölge AST parser'ı.

Mevcut tokenizer üzerinde çalışır; mevcut çeviriciyi (`ceviri.py`)
değiştirmez ve hiçbir kod yürütmez. Yalnızca AST üretir.
"""

from __future__ import annotations

import ast as python_ast
from contextlib import contextmanager
from typing import Iterator, List, Optional

from . import fdize
from . import token as tk
from .ast_dugumleri import (
    Assignment,
    AnnotatedAssignment,
    Assert,
    AttributeAccess,
    AwaitExpression,
    BinaryOperation,
    Block,
    BooleanOperation,
    Break,
    ChainedAssignment,
    ClassDefinition,
    Comparison,
    ConditionalExpression,
    Continue,
    Delete,
    DictionaryLiteral,
    Decorator,
    DoubleStarred,
    Dugum,
    ExpressionStatement,
    ExceptHandler,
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
    Konum,
    Lambda,
    ListLiteral,
    Literal,
    # Kalıp (pattern) düğümleri
    AsPattern,
    CapturePattern,
    ClassPattern,
    LiteralPattern,
    MappingPattern,
    MatchCase,
    MatchStatement,
    OrPattern,
    SequencePattern,
    StarPattern,
    ValuePattern,
    WildcardPattern,
    NamedExpression,
    Nonlocal,
    Parameter,
    Pass,
    Program,
    RaiseStatement,
    Return,
    SetLiteral,
    Slice,
    Starred,
    TemplateString,
    TipParametresi,
    TryStatement,
    TupleLiteral,
    TypeAlias,
    UnaryOperation,
    While,
    WithItem,
    WithStatement,
    YieldExpression,
    YieldFromExpression,
)
from .hatalar import ParserHatasi

# Anahtar sözcük kümeleri (Türkçe ve ASCII yazımlar).
_EGER = {'eğer', 'eger'}
_DEGILSE = {'değilse', 'degilse'}
_YOKSA = {'yoksa'}
_IKEN = {'iken'}
_ICIN = {'için', 'icin'}
_ICINDE = {'içinde', 'icinde'}
_FONKSIYON = {'fonksiyon'}
_KIR = {'kır', 'kir', 'kes'}
_DEVAM = {'devam_et', 'devam'}
_DONDUR = {'döndür', 'dondur'}
_DEGIL = {'değil', 'degil'}
_VE = {'ve'}
_VEYA = {'veya'}
_DOGRU = {'doğru', 'dogru'}
_YANLIS = {'yanlış', 'yanlis'}
_YOK = {'yok'}
_ICINDEDIR = {'içindedir', 'icindedir'}
_DIR = {'dır', 'dir', 'özdeş', 'ozdes'}
_LAMBDA = {'lambda'}
_ILE = {'ile'}
_OLARAK = {'olarak'}
_VER = {'ver'}
_VERDEN = {'verden'}
_ICINDEN = {'içinden', 'icinden'}
_GEC = {'geç', 'gec'}
_IDDIA = {'iddia'}
_SIL = {'sil'}
_GLOBAL = {'global', 'genel'}
_NONLOCAL = {'yerel_değil', 'yerel_degil'}
_ICE_AKTAR = {'içe_aktar', 'ice_aktar'}
_DEN_AKTAR = {'den_aktar'}
_SINIF = {'sınıf', 'sinif'}
_ESLES = {'eşleş', 'esles'}
_KALIP = {'kalıp', 'kalip'}
_ESZAMANSIZ = {'eşzamansız', 'eszamansiz'}
_BEKLE = {'bekle'}
_DENE = {'dene'}
_HARIC = {'hariç', 'haric'}
_SONUNDA = {'sonunda'}
_YUKSELT = {'yükselt', 'yukselt'}

_KARSILASTIRMA_ISLECLERI = {'==', '!=', '<', '>', '<=', '>='}
_TOPLAMA_ISLECLERI = {'+', '-'}
_CARPMA_ISLECLERI = {'*', '/', '%'}


def _sayi_degeri(metin: str) -> int | float | complex:
    temiz = metin.replace('_', '')
    if temiz[-1:] in ('j', 'J'):
        return complex(temiz)
    if temiz[:2].lower() in ('0x', '0b', '0o'):
        return int(temiz, 0)
    if '.' in temiz or 'e' in temiz.lower():
        return float(temiz)
    return int(temiz)


def _metin_degeri(metin: str, token: tk.Token) -> object:
    onek = ''
    for karakter in metin:
        if karakter in 'rRbBuUfF':
            onek += karakter
        else:
            break
    if 'f' in onek.lower():
        raise ParserHatasi(
            'f-dizeleri bu dilimde henüz desteklenmiyor',
            token.satir, token.sutun)
    try:
        deger: object = python_ast.literal_eval(metin)
    except (ValueError, SyntaxError):
        raise ParserHatasi(
            f'geçersiz metin sabiti: {metin!r}', token.satir, token.sutun)
    return deger


class Ayristirici:
    """Token listesini PARS AST'sine dönüştüren özyinelemeli iniş parser'ı."""

    def __init__(self, tokenlar: List[tk.Token]) -> None:
        if not tokenlar:
            tokenlar = [tk.Token(tk.DOSYA_SONU, '', 1, 1, 1, 1)]
        self.tokenlar = tokenlar
        self.sira = 0
        self.onceki = tokenlar[0]
        # Walrus (:=) yalnızca parantez, koşul, argüman gibi bağlamlarda serbest.
        self.walrus_serbest = False
        # ver (yield) yalnızca deyim, atama sağ tarafı ve parantez bağlamlarında.
        self.ver_serbest = False

    # ── token yardımcıları ───────────────────────────────────────────────

    def simdiki(self) -> tk.Token:
        return self.tokenlar[self.sira]

    def ilerle(self) -> tk.Token:
        t = self.tokenlar[self.sira]
        self.onceki = t
        if self.sira + 1 < len(self.tokenlar):
            self.sira += 1
        return t

    def kontrol(self, tur: str, metin: str | None = None) -> bool:
        t = self.simdiki()
        return t.tur == tur and (metin is None or t.metin == metin)

    def _anahtar_mi(self, kumeler: set[str]) -> bool:
        t = self.simdiki()
        return t.tur == tk.ISIM and t.metin in kumeler

    def bekle(
        self,
        tur: str,
        metin: str | None = None,
        aciklama: str | None = None,
    ) -> tk.Token:
        if self.kontrol(tur, metin):
            return self.ilerle()
        t = self.simdiki()
        if aciklama is not None:
            beklenen = aciklama
        elif metin is not None:
            beklenen = repr(metin)
        else:
            beklenen = tur
        raise ParserHatasi(
            f'{beklenen} bekleniyordu, {tk.token_aciklamasi(t)} bulundu',
            t.satir, t.sutun)

    def _anahtar_arguman_mi(self) -> bool:
        """Sıradaki tokenlar 'ad =' (anahtar sözcüklü argüman) biçiminde mi?"""
        if self.simdiki().tur != tk.ISIM:
            return False
        if self.sira + 1 >= len(self.tokenlar):
            return False
        sonraki = self.tokenlar[self.sira + 1]
        return sonraki.tur == tk.ISLEC and sonraki.metin == '='

    def _argumanlari_ayristir(self, kapanis: str) -> List[Dugum]:
        """Çağrı/sınıf argüman listesi: ifade, ad=deger, *a ve **k."""
        argumanlar: List[Dugum] = []
        with self._walrus(True), self._ver(False):
            if not self.kontrol(tk.NOKTALAMA, kapanis):
                while True:
                    if self.kontrol(tk.ISLEC, '**'):
                        islec = self.ilerle()
                        deger = self.ifade()
                        argumanlar.append(
                            DoubleStarred(self._konum(islec), deger))
                    elif self.kontrol(tk.ISLEC, '*'):
                        islec = self.ilerle()
                        deger = self.ifade()
                        argumanlar.append(Starred(self._konum(islec), deger))
                    elif self._anahtar_arguman_mi():
                        ad = self.ilerle()
                        self.ilerle()  # '='
                        deger = self.ifade()
                        argumanlar.append(
                            KeywordArgument(self._konum(ad), ad.metin, deger))
                    else:
                        argumanlar.append(self.ifade())
                    if self.kontrol(tk.NOKTALAMA, ','):
                        self.ilerle()
                        continue
                    break
        return argumanlar

    def _konum(self, bas: tk.Token, son: tk.Token | None = None) -> Konum:
        bitis = son if son is not None else self.onceki
        return Konum(bas.satir, bas.sutun, bitis.bitis_satiri, bitis.bitis_sutun)

    @contextmanager
    def _walrus(self, serbest: bool) -> Iterator[None]:
        """Walrus iznini geçici olarak ayarlar (iç içe bağlamlar için)."""
        eski = self.walrus_serbest
        self.walrus_serbest = serbest
        try:
            yield
        finally:
            self.walrus_serbest = eski

    @contextmanager
    def _ver(self, serbest: bool) -> Iterator[None]:
        """ver (yield) iznini geçici olarak ayarlar."""
        eski = self.ver_serbest
        self.ver_serbest = serbest
        try:
            yield
        finally:
            self.ver_serbest = eski

    def _satir_sonu(self) -> tk.Token:
        if self.kontrol(tk.YENI_SATIR):
            return self.ilerle()
        if self.kontrol(tk.GERI_GIRINTI) or self.kontrol(tk.DOSYA_SONU):
            return self.onceki
        t = self.simdiki()
        raise ParserHatasi(
            f'satır sonu bekleniyordu, {tk.token_aciklamasi(t)} bulundu',
            t.satir, t.sutun)

    # ── program ve deyimler ─────────────────────────────────────────────

    def program(self) -> Program:
        bas = self.simdiki()
        deyimler: List[Dugum] = []
        while not self.kontrol(tk.DOSYA_SONU):
            if self.kontrol(tk.YENI_SATIR):
                self.ilerle()
                continue
            deyimler.append(self.deyim())
        son = self.bekle(tk.DOSYA_SONU)
        return Program(self._konum(bas, son), deyimler)

    def deyim(self) -> Dugum:
        t = self.simdiki()
        if self.kontrol(tk.ISLEC, '@'):
            return self.dekoratorlu_tanim()
        if t.tur == tk.ISIM:
            metin = t.metin
            if metin in _EGER:
                return self.eger_deyimi()
            if metin in _IKEN:
                return self.iken_deyimi()
            if metin in _ICIN:
                return self.icin_deyimi()
            if metin in _ILE:
                return self.ile_deyimi()
            if metin in _FONKSIYON:
                return self.fonksiyon_tanimi()
            if metin in _YOKSA:
                raise ParserHatasi(
                    "'yoksa' bu dilimde henüz desteklenmiyor", t.satir, t.sutun)
            if metin in _KIR:
                self.ilerle()
                son = self._satir_sonu()
                return Break(self._konum(t, son))
            if metin in _DEVAM:
                self.ilerle()
                son = self._satir_sonu()
                return Continue(self._konum(t, son))
            if metin in _DONDUR:
                self.ilerle()
                deger: Optional[Dugum] = None
                if not (self.kontrol(tk.YENI_SATIR)
                        or self.kontrol(tk.GERI_GIRINTI)
                        or self.kontrol(tk.DOSYA_SONU)):
                    deger = self.ifade()
                son = self._satir_sonu()
                return Return(self._konum(t, son), deger)
            if metin in _GEC:
                self.ilerle()
                son = self._satir_sonu()
                return Pass(self._konum(t, son))
            if metin in _IDDIA:
                self.ilerle()
                kosul = self.ifade()
                mesaj: Optional[Dugum] = None
                if self.kontrol(tk.NOKTALAMA, ','):
                    self.ilerle()
                    mesaj = self.ifade()
                son = self._satir_sonu()
                return Assert(self._konum(t, son), kosul, mesaj)
            if metin in _SIL:
                self.ilerle()
                hedefler = [self.ifade()]
                while self.kontrol(tk.NOKTALAMA, ','):
                    self.ilerle()
                    hedefler.append(self.ifade())
                son = self._satir_sonu()
                return Delete(self._konum(t, son), hedefler)
            if metin in _GLOBAL or metin in _NONLOCAL:
                tur = Global if metin in _GLOBAL else Nonlocal
                self.ilerle()
                adlar = [self.bekle(tk.ISIM, aciklama='değişken adı').metin]
                while self.kontrol(tk.NOKTALAMA, ','):
                    self.ilerle()
                    adlar.append(self.bekle(tk.ISIM, aciklama='değişken adı').metin)
                son = self._satir_sonu()
                return tur(self._konum(t, son), adlar)
            if metin in _ICE_AKTAR:
                return self.ice_aktar_deyimi()
            if metin in _DEN_AKTAR:
                return self.den_aktar_deyimi()
            if metin == 'tip' and self._tip_takma_adi_mi():
                return self.tip_takma_adi()
            if metin in _SINIF:
                return self.sinif_tanimi()
            if metin in _ESLES:
                return self.esles_deyimi()
            if metin in _ESZAMANSIZ:
                return self.eszamansiz_deyimi()
            if metin in _DENE:
                return self.dene_deyimi()
            if metin in _YUKSELT:
                return self.yukselt_deyimi()
            if metin in _HARIC or metin in _SONUNDA:
                raise ParserHatasi(
                    f"'{metin}' yalnızca 'dene' bloğunda kullanılabilir",
                    t.satir, t.sutun)

        with self._ver(self._anahtar_mi(_VER) or self._anahtar_mi(_VERDEN)):
            ilk = self._ifade_listesi()
        if self.kontrol(tk.NOKTALAMA, ':'):
            self.ilerle()
            anotasyon = self.ifade()
            atanan: Optional[Dugum] = None
            if self.kontrol(tk.ISLEC, '='):
                self.ilerle()
                with self._ver(True):
                    atanan = self._ifade_listesi()
            son = self._satir_sonu()
            self._hedef_dogrula(ilk)
            return AnnotatedAssignment(self._konum(t, son), ilk, anotasyon, atanan)
        if self.kontrol(tk.ISLEC, '='):
            hedefler = [ilk]
            while self.kontrol(tk.ISLEC, '='):
                self.ilerle()
                with self._ver(True):
                    hedefler.append(self._ifade_listesi())
            deger = hedefler.pop()
            for hedef in hedefler:
                self._hedef_dogrula(hedef)
            son = self._satir_sonu()
            if len(hedefler) == 1:
                return Assignment(self._konum(t, son), hedefler[0], deger)
            return ChainedAssignment(self._konum(t, son), hedefler, deger)
        son = self._satir_sonu()
        return ExpressionStatement(self._konum(t, son), ilk)

    def _ifade_listesi(self) -> Dugum:
        """Virgülle ayrılmış ifadeler: tek ifade ya da demet."""
        bas = self.simdiki()
        ilk = self.ifade()
        if not self.kontrol(tk.NOKTALAMA, ','):
            return ilk
        ogeler = [ilk]
        while self.kontrol(tk.NOKTALAMA, ','):
            self.ilerle()
            if self.kontrol(tk.ISLEC, '=') or self.kontrol(tk.YENI_SATIR):
                break
            ogeler.append(self.ifade())
        return TupleLiteral(self._konum(bas), ogeler)

    def _hedef_dogrula(self, hedef: Dugum) -> None:
        """Atama hedefinin geçerli olup olmadığını denetler."""
        if isinstance(hedef, (Identifier, IndexExpression, AttributeAccess)):
            return
        if isinstance(hedef, (TupleLiteral, ListLiteral)):
            if not hedef.ogeler:
                raise ParserHatasi(
                    'atanacak hedef boş olamaz',
                    hedef.konum.satir, hedef.konum.sutun)
            for oge in hedef.ogeler:
                self._hedef_dogrula(oge)
            return
        raise ParserHatasi(
            'geçersiz atama hedefi',
            hedef.konum.satir, hedef.konum.sutun)

    def blok(self) -> Block:
        bas = self.bekle(tk.NOKTALAMA, ':', "':'")
        self.bekle(tk.YENI_SATIR, aciklama='satır sonu')
        self.bekle(tk.GIRINTI, aciklama='girinti')
        deyimler: List[Dugum] = []
        while not self.kontrol(tk.GERI_GIRINTI) and not self.kontrol(tk.DOSYA_SONU):
            if self.kontrol(tk.YENI_SATIR) or self.kontrol(tk.YORUM):
                self.ilerle()
                continue
            deyimler.append(self.deyim())
        son = self.bekle(tk.GERI_GIRINTI, aciklama='geri girinti')
        return Block(self._konum(bas, son), deyimler)

    def eger_deyimi(self) -> If:
        bas = self.ilerle()
        return self._eger_zinciri(bas)

    def _eger_zinciri(self, bas: tk.Token) -> If:
        with self._walrus(True):
            kosul = self.ifade()
        govde = self.blok()
        degilse_govde: Optional[Block] = None
        if self._anahtar_mi(_DEGILSE):
            self.ilerle()
            degilse_govde = self.blok()
        elif self._anahtar_mi(_YOKSA):
            yoksa = self.ilerle()
            alt = self._eger_zinciri(yoksa)
            degilse_govde = Block(alt.konum, [alt])
        return If(self._konum(bas), kosul, govde, degilse_govde)

    def eszamansiz_deyimi(self) -> Dugum:
        """eşzamansız fonksiyon / için / ile."""
        self.ilerle()  # eşzamansız
        if self._anahtar_mi(_FONKSIYON):
            return self.fonksiyon_tanimi(eszamansiz=True)
        if self._anahtar_mi(_ICIN):
            return self.icin_deyimi(eszamansiz=True)
        if self._anahtar_mi(_ILE):
            return self.ile_deyimi(eszamansiz=True)
        t = self.simdiki()
        raise ParserHatasi(
            "'eşzamansız' yalnızca fonksiyon, için veya ile ile kullanılabilir, "
            f'{tk.token_aciklamasi(t)} bulundu', t.satir, t.sutun)

    def iken_deyimi(self) -> While:
        bas = self.ilerle()
        with self._walrus(True):
            kosul = self.ifade()
        govde = self.blok()
        return While(self._konum(bas), kosul, govde)

    def ile_deyimi(self, eszamansiz: bool = False) -> WithStatement:
        bas = self.ilerle()  # ile
        ogeler: List[WithItem] = []
        if self.kontrol(tk.NOKTALAMA, '('):
            kayit = self.sira
            ogeler = self._parantezli_ogeler()
            if not ogeler or self._anahtar_mi(_OLARAK):
                # `(a, b) olarak x` gibi: parantez normal ifade/demet sayılır.
                self.sira = kayit
                ogeler = [self._ile_ogesi()]
        else:
            ogeler = [self._ile_ogesi()]
            while self.kontrol(tk.NOKTALAMA, ','):
                self.ilerle()
                if self.kontrol(tk.NOKTALAMA, ':'):
                    break
                ogeler.append(self._ile_ogesi())
        govde = self.blok()
        return WithStatement(self._konum(bas), ogeler, govde, eszamansiz)

    def _ile_ogesi(self) -> WithItem:
        bas = self.simdiki()
        ifade = self.ifade()
        hedef: Optional[Dugum] = None
        if self._anahtar_mi(_OLARAK):
            self.ilerle()
            hedef = self.ifade()
            self._hedef_dogrula(hedef)
        return WithItem(self._konum(bas), ifade, hedef)

    def _parantezli_ogeler(self) -> List[WithItem]:
        self.bekle(tk.NOKTALAMA, '(')
        ogeler: List[WithItem] = []
        if not self.kontrol(tk.NOKTALAMA, ')'):
            while True:
                ogeler.append(self._ile_ogesi())
                if self.kontrol(tk.NOKTALAMA, ','):
                    self.ilerle()
                    if self.kontrol(tk.NOKTALAMA, ')'):
                        break
                    continue
                break
        self.bekle(tk.NOKTALAMA, ')', "')'")
        return ogeler

    def icin_deyimi(self, eszamansiz: bool = False) -> For:
        bas = self.ilerle()
        ad = self.bekle(tk.ISIM, aciklama='döngü değişkeni')
        degisken = Identifier(self._konum(ad), ad.metin)
        if not self._anahtar_mi(_ICINDE):
            t = self.simdiki()
            raise ParserHatasi(
                f"'içinde' bekleniyordu, {tk.token_aciklamasi(t)} bulundu",
                t.satir, t.sutun)
        self.ilerle()
        yinelenebilir = self.ifade()
        govde = self.blok()
        return For(self._konum(bas), degisken, yinelenebilir, govde, eszamansiz)

    def fonksiyon_tanimi(
            self,
            dekoratorler: Optional[List[Decorator]] = None,
            eszamansiz: bool = False) -> FunctionDefinition:
        bas = self.ilerle()
        ad = self.bekle(tk.ISIM, aciklama='fonksiyon adı')
        tip_parametreleri = (
            self._tip_parametreleri() if self.kontrol(tk.NOKTALAMA, '[') else [])
        self.bekle(tk.NOKTALAMA, '(', "'('")
        parametreler: List[Parameter] = []
        if not self.kontrol(tk.NOKTALAMA, ')'):
            parametreler = self._parametreleri_ayristir()
        self.bekle(tk.NOKTALAMA, ')', "')'")
        donus_turu: Optional[Dugum] = None
        if self.kontrol(tk.ISLEC, '->'):
            self.ilerle()
            donus_turu = self.ifade()
        govde = self.blok()
        return FunctionDefinition(
            self._konum(bas), ad.metin, parametreler, govde,
            dekoratorler or [], donus_turu, eszamansiz, tip_parametreleri)

    def _anotasyon_ifadesi(self) -> Dugum:
        """Parametre anotasyonu: `*Ts` gibi yıldızlı biçimleri de kabul eder."""
        if self.kontrol(tk.ISLEC, '*'):
            bas = self.ilerle()
            return Starred(self._konum(bas), self.ifade())
        return self.ifade()

    def _parametreleri_ayristir(self) -> List[Parameter]:
        """Parametre listesi: ad, varsayılan, *args, **kwargs, /, *."""
        parametreler: List[Parameter] = []
        anahtar_modu = False
        while True:
            if self.kontrol(tk.ISLEC, '*'):
                self.ilerle()
                if self.kontrol(tk.ISIM):
                    p = self.ilerle()
                    ek_aciklama: Optional[Dugum] = None
                    if self.kontrol(tk.NOKTALAMA, ':'):
                        self.ilerle()
                        ek_aciklama = self._anotasyon_ifadesi()
                    parametreler.append(
                        Parameter(self._konum(p), p.metin, 'varargs',
                                  None, ek_aciklama))
                    anahtar_modu = True
                else:
                    anahtar_modu = True
            elif self.kontrol(tk.ISLEC, '/'):
                self.ilerle()
                for parametre in parametreler:
                    if parametre.tur == 'normal':
                        parametre.tur = 'posonly'
            elif self.kontrol(tk.ISLEC, '**'):
                self.ilerle()
                p = self.bekle(tk.ISIM, aciklama='parametre adı')
                kwargs_aciklama: Optional[Dugum] = None
                if self.kontrol(tk.NOKTALAMA, ':'):
                    self.ilerle()
                    kwargs_aciklama = self._anotasyon_ifadesi()
                parametreler.append(Parameter(
                    self._konum(p), p.metin, 'kwargs', None, kwargs_aciklama))
            else:
                p = self.bekle(tk.ISIM, aciklama='parametre adı')
                aciklama: Optional[Dugum] = None
                varsayilan: Optional[Dugum] = None
                if self.kontrol(tk.NOKTALAMA, ':'):
                    self.ilerle()
                    aciklama = self._anotasyon_ifadesi()
                if self.kontrol(tk.ISLEC, '='):
                    self.ilerle()
                    varsayilan = self.ifade()
                tur = 'kwonly' if anahtar_modu else 'normal'
                parametreler.append(Parameter(
                    self._konum(p), p.metin, tur, varsayilan, aciklama))
            if self.kontrol(tk.NOKTALAMA, ','):
                self.ilerle()
                if self.kontrol(tk.NOKTALAMA, ')'):
                    break
                continue
            break
        return parametreler

    def dekoratorlu_tanim(self) -> Dugum:
        """Bir veya daha fazla @dekoratör satırını izleyen fonksiyon tanımı."""
        dekoratorler: List[Decorator] = []
        while self.kontrol(tk.ISLEC, '@'):
            bas = self.ilerle()
            ifade = self.ifade()
            son = self._satir_sonu()
            dekoratorler.append(Decorator(self._konum(bas, son), ifade))
        if self._anahtar_mi(_SINIF):
            return self.sinif_tanimi(dekoratorler)
        eszamansiz = False
        if self._anahtar_mi(_ESZAMANSIZ):
            self.ilerle()
            eszamansiz = True
        if not self._anahtar_mi(_FONKSIYON):
            t = self.simdiki()
            raise ParserHatasi(
                'dekoratör yalnızca fonksiyon veya sınıf tanımından önce '
                f'kullanılabilir, {tk.token_aciklamasi(t)} bulundu',
                t.satir, t.sutun)
        return self.fonksiyon_tanimi(dekoratorler, eszamansiz)

    def sinif_tanimi(
            self, dekoratorler: Optional[List[Decorator]] = None) -> ClassDefinition:
        bas = self.ilerle()
        ad = self.bekle(tk.ISIM, aciklama='sınıf adı')
        tip_parametreleri = (
            self._tip_parametreleri() if self.kontrol(tk.NOKTALAMA, '[') else [])
        temeller: List[Dugum] = []
        anahtar_argumanlar: List[KeywordArgument] = []
        if self.kontrol(tk.NOKTALAMA, '('):
            self.ilerle()
            argumanlar = self._argumanlari_ayristir(')')
            self.bekle(tk.NOKTALAMA, ')', "')'")
            for arguman in argumanlar:
                if isinstance(arguman, KeywordArgument):
                    anahtar_argumanlar.append(arguman)
                else:
                    temeller.append(arguman)
        govde = self.blok()
        return ClassDefinition(
            self._konum(bas), ad.metin, temeller, govde,
            dekoratorler or [], anahtar_argumanlar, tip_parametreleri)

    def dene_deyimi(self) -> TryStatement:
        bas = self.ilerle()
        govde = self.blok()
        isleyiciler: List[ExceptHandler] = []
        while self._anahtar_mi(_HARIC):
            isleyiciler.append(self._haric_durumu())
        degilse_govde: Optional[Block] = None
        if self._anahtar_mi(_DEGILSE):
            self.ilerle()
            degilse_govde = self.blok()
        sonunda_govde: Optional[Block] = None
        if self._anahtar_mi(_SONUNDA):
            self.ilerle()
            sonunda_govde = self.blok()
        if not isleyiciler and sonunda_govde is None:
            raise ParserHatasi(
                "'dene' en az bir 'hariç' veya 'sonunda' bekliyor",
                bas.satir, bas.sutun)
        return TryStatement(
            self._konum(bas), govde, isleyiciler, degilse_govde, sonunda_govde)

    def _haric_durumu(self) -> ExceptHandler:
        bas = self.ilerle()  # hariç
        yildizli = False
        if self.kontrol(tk.ISLEC, '*'):
            self.ilerle()
            yildizli = True
        istisna: Optional[Dugum] = None
        ad: Optional[str] = None
        if not self.kontrol(tk.NOKTALAMA, ':'):
            istisna = self.ifade()
            if self._anahtar_mi(_OLARAK):
                self.ilerle()
                ad = self.bekle(tk.ISIM, aciklama='istisna adı').metin
        govde = self.blok()
        return ExceptHandler(self._konum(bas), govde, istisna, ad, yildizli)

    def yukselt_deyimi(self) -> RaiseStatement:
        bas = self.ilerle()
        istisna: Optional[Dugum] = None
        if not (self.kontrol(tk.YENI_SATIR)
                or self.kontrol(tk.GERI_GIRINTI)
                or self.kontrol(tk.DOSYA_SONU)):
            istisna = self.ifade()
        son = self._satir_sonu()
        return RaiseStatement(self._konum(bas, son), istisna)

    def esles_deyimi(self) -> MatchStatement:
        bas = self.ilerle()
        konu = self._ifade_listesi()
        self.bekle(tk.NOKTALAMA, ':', "':'")
        self.bekle(tk.YENI_SATIR, aciklama='satır sonu')
        self.bekle(tk.GIRINTI, aciklama='girinti')
        durumlar: List[MatchCase] = []
        while not self.kontrol(tk.GERI_GIRINTI) and not self.kontrol(tk.DOSYA_SONU):
            if self.kontrol(tk.YENI_SATIR) or self.kontrol(tk.YORUM):
                self.ilerle()
                continue
            durumlar.append(self._kalip_durumu())
        son = self.bekle(tk.GERI_GIRINTI, aciklama='geri girinti')
        if not durumlar:
            raise ParserHatasi(
                'eşleş en az bir kalıp bekliyor', bas.satir, bas.sutun)
        return MatchStatement(self._konum(bas, son), konu, durumlar)

    def _kalip_durumu(self) -> MatchCase:
        bas = self.simdiki()
        if not self._anahtar_mi(_KALIP):
            raise ParserHatasi(
                f"'kalıp' bekleniyordu, {tk.token_aciklamasi(bas)} bulundu",
                bas.satir, bas.sutun)
        self.ilerle()
        kalip = self.kalip_ayristir()
        koruma: Optional[Dugum] = None
        if self._anahtar_mi(_EGER):
            self.ilerle()
            koruma = self.ifade()
        govde = self.blok()
        return MatchCase(self._konum(bas), kalip, govde, koruma)

    def kalip_ayristir(self) -> Dugum:
        """Tam kalıp: üst düzey virgül demet kalıbı oluşturur."""
        bas = self.simdiki()
        ilk = self._kalip_ogesi()
        if not self.kontrol(tk.NOKTALAMA, ','):
            return ilk
        ogeler = [ilk]
        while self.kontrol(tk.NOKTALAMA, ','):
            self.ilerle()
            if self.kontrol(tk.NOKTALAMA, ':') or self._anahtar_mi(_EGER):
                break
            ogeler.append(self._kalip_ogesi())
        return SequencePattern(self._konum(bas), ogeler)

    def _kalip_ogesi(self) -> Dugum:
        bas = self.simdiki()
        kalip = self._veya_kalip()
        if self._anahtar_mi(_OLARAK):
            self.ilerle()
            ad = self.bekle(tk.ISIM, aciklama='bağlama adı')
            return AsPattern(self._konum(bas), kalip, ad.metin)
        return kalip

    def _veya_kalip(self) -> Dugum:
        bas = self.simdiki()
        alternatifler = [self._tek_kalip()]
        while self.kontrol(tk.ISLEC, '|'):
            self.ilerle()
            alternatifler.append(self._tek_kalip())
        if len(alternatifler) == 1:
            return alternatifler[0]
        return OrPattern(self._konum(bas), alternatifler)

    def _tek_kalip(self) -> Dugum:
        t = self.simdiki()
        if t.tur == tk.ISLEC and t.metin == '*':
            self.ilerle()
            ad: Optional[str] = None
            if self.simdiki().tur == tk.ISIM:
                ad = self.ilerle().metin
            return StarPattern(self._konum(t), ad)
        if t.tur == tk.SAYI:
            self.ilerle()
            return LiteralPattern(
                self._konum(t), Literal(self._konum(t), _sayi_degeri(t.metin)))
        if t.tur == tk.METIN:
            self.ilerle()
            return LiteralPattern(
                self._konum(t), Literal(self._konum(t), _metin_degeri(t.metin, t)))
        if t.tur == tk.ISIM:
            if t.metin == '_':
                self.ilerle()
                return WildcardPattern(self._konum(t))
            if t.metin in _DOGRU or t.metin in _YANLIS or t.metin in _YOK:
                self.ilerle()
                if t.metin in _DOGRU:
                    deger: object = True
                elif t.metin in _YANLIS:
                    deger = False
                else:
                    deger = None
                return LiteralPattern(self._konum(t), Literal(self._konum(t), deger))
            self.ilerle()
            ifade: Dugum = Identifier(self._konum(t), t.metin)
            while self.kontrol(tk.NOKTALAMA, '.'):
                self.ilerle()
                nitelik = self.bekle(tk.ISIM, aciklama='nitelik adı')
                ifade = AttributeAccess(self._konum(t), ifade, nitelik.metin)
            if self.kontrol(tk.NOKTALAMA, '('):
                return self._sinif_kalibi(ifade, t)
            if isinstance(ifade, AttributeAccess):
                return ValuePattern(self._konum(t), ifade)
            return CapturePattern(self._konum(t), t.metin)
        if t.tur == tk.NOKTALAMA and t.metin == '[':
            return self._dizi_kalibi(']')
        if t.tur == tk.NOKTALAMA and t.metin == '(':
            return self._dizi_kalibi(')')
        if t.tur == tk.NOKTALAMA and t.metin == '{':
            return self._sozluk_kalibi()
        raise ParserHatasi(
            f'kalıp bekleniyordu, {tk.token_aciklamasi(t)} bulundu',
            t.satir, t.sutun)

    def _dizi_kalibi(self, kapanis: str) -> Dugum:
        bas = self.ilerle()  # '[' veya '('
        ogeler: List[Dugum] = []
        virgul = False
        if not self.kontrol(tk.NOKTALAMA, kapanis):
            while True:
                ogeler.append(self._kalip_ogesi())
                if self.kontrol(tk.NOKTALAMA, ','):
                    virgul = True
                    self.ilerle()
                    if self.kontrol(tk.NOKTALAMA, kapanis):
                        break
                    continue
                break
        son = self.bekle(tk.NOKTALAMA, kapanis, repr(kapanis))
        if kapanis == ')' and len(ogeler) == 1 and not virgul:
            return ogeler[0]  # parantezli kalıp
        return SequencePattern(self._konum(bas, son), ogeler)

    def _sozluk_kalibi(self) -> MappingPattern:
        bas = self.ilerle()  # '{'
        anahtarlar: List[Dugum] = []
        degerler: List[Dugum] = []
        kalan: Optional[str] = None
        if not self.kontrol(tk.NOKTALAMA, '}'):
            while True:
                if self.kontrol(tk.ISLEC, '**'):
                    self.ilerle()
                    kalan = self.bekle(tk.ISIM, aciklama='kalan adı').metin
                else:
                    anahtarlar.append(self.ifade())
                    self.bekle(tk.NOKTALAMA, ':', "':'")
                    degerler.append(self._kalip_ogesi())
                if self.kontrol(tk.NOKTALAMA, ','):
                    self.ilerle()
                    if self.kontrol(tk.NOKTALAMA, '}'):
                        break
                    continue
                break
        son = self.bekle(tk.NOKTALAMA, '}', "'}'")
        return MappingPattern(self._konum(bas, son), anahtarlar, degerler, kalan)

    def _sinif_kalibi(self, sinif: Dugum, bas: tk.Token) -> ClassPattern:
        self.bekle(tk.NOKTALAMA, '(')
        pozisyonel: List[Dugum] = []
        anahtar_kelimeler: List[KeywordArgument] = []
        if not self.kontrol(tk.NOKTALAMA, ')'):
            while True:
                if self._anahtar_arguman_mi():
                    ad = self.ilerle()
                    self.ilerle()  # '='
                    anahtar_kelimeler.append(KeywordArgument(
                        self._konum(ad), ad.metin, self._kalip_ogesi()))
                else:
                    pozisyonel.append(self._kalip_ogesi())
                if self.kontrol(tk.NOKTALAMA, ','):
                    self.ilerle()
                    if self.kontrol(tk.NOKTALAMA, ')'):
                        break
                    continue
                break
        son = self.bekle(tk.NOKTALAMA, ')', "')'")
        return ClassPattern(
            self._konum(bas, son), sinif, pozisyonel, anahtar_kelimeler)

    def ice_aktar_deyimi(self) -> Import:
        bas = self.ilerle()
        adlar = [self._ice_aktar_adi()]
        while self.kontrol(tk.NOKTALAMA, ','):
            self.ilerle()
            adlar.append(self._ice_aktar_adi())
        son = self._satir_sonu()
        return Import(self._konum(bas, son), adlar)

    def _ice_aktar_adi(self) -> tuple[str, Optional[str]]:
        parcalar = [self.bekle(tk.ISIM, aciklama='modül adı').metin]
        while self.kontrol(tk.NOKTALAMA, '.'):
            self.ilerle()
            parcalar.append(self.bekle(tk.ISIM, aciklama='modül adı').metin)
        takma: Optional[str] = None
        if self._anahtar_mi(_OLARAK):
            self.ilerle()
            takma = self.bekle(tk.ISIM, aciklama='takma ad').metin
        return '.'.join(parcalar), takma

    def den_aktar_deyimi(self) -> ImportFrom:
        bas = self.ilerle()
        parcalar = [self.bekle(tk.ISIM, aciklama='modül adı').metin]
        while self.kontrol(tk.NOKTALAMA, '.'):
            self.ilerle()
            parcalar.append(self.bekle(tk.ISIM, aciklama='modül adı').metin)
        if not self._anahtar_mi(_ICE_AKTAR):
            t = self.simdiki()
            raise ParserHatasi(
                f"'içe_aktar' bekleniyordu, {tk.token_aciklamasi(t)} bulundu",
                t.satir, t.sutun)
        self.ilerle()
        adlar: List[tuple[str, Optional[str]]] = []
        if self.kontrol(tk.ISLEC, '*'):
            self.ilerle()
            adlar.append(('*', None))
        else:
            adlar.append(self._den_aktar_adi())
            while self.kontrol(tk.NOKTALAMA, ','):
                self.ilerle()
                adlar.append(self._den_aktar_adi())
        son = self._satir_sonu()
        return ImportFrom(self._konum(bas, son), '.'.join(parcalar), adlar)

    def _den_aktar_adi(self) -> tuple[str, Optional[str]]:
        ad = self.bekle(tk.ISIM, aciklama='içe aktarılacak ad').metin
        takma: Optional[str] = None
        if self._anahtar_mi(_OLARAK):
            self.ilerle()
            takma = self.bekle(tk.ISIM, aciklama='takma ad').metin
        return ad, takma

    def _tip_takma_adi_mi(self) -> bool:
        """`tip X = ...` / `tip X[T] = ...` biçiminde mi (yerleşik tip() değil)?"""
        if self.sira + 2 >= len(self.tokenlar):
            return False
        ad = self.tokenlar[self.sira + 1]
        sonraki = self.tokenlar[self.sira + 2]
        return ad.tur == tk.ISIM and sonraki.metin in ('=', '[')

    def tip_takma_adi(self) -> TypeAlias:
        bas = self.ilerle()  # tip
        ad = self.bekle(tk.ISIM, aciklama='tip adı')
        tip_parametreleri = (
            self._tip_parametreleri() if self.kontrol(tk.NOKTALAMA, '[') else [])
        self.bekle(tk.ISLEC, '=')
        deger = self.ifade()
        son = self._satir_sonu()
        return TypeAlias(self._konum(bas, son), ad.metin, deger, tip_parametreleri)

    def _tip_parametreleri(self) -> List[TipParametresi]:
        """[T], [T: Sınır], [T = Varsayılan], [*Ts], [**P] listesi."""
        self.bekle(tk.NOKTALAMA, '[')
        parametreler: List[TipParametresi] = []
        if not self.kontrol(tk.NOKTALAMA, ']'):
            while True:
                t = self.simdiki()
                if self.kontrol(tk.ISLEC, '*'):
                    self.ilerle()
                    ad = self.bekle(tk.ISIM, aciklama='tip parametresi adı')
                    parametreler.append(
                        TipParametresi(self._konum(t), ad.metin, tur='varargs'))
                elif self.kontrol(tk.ISLEC, '**'):
                    self.ilerle()
                    ad = self.bekle(tk.ISIM, aciklama='tip parametresi adı')
                    parametreler.append(
                        TipParametresi(self._konum(t), ad.metin, tur='kwargs'))
                else:
                    varyans = 'değişmez'
                    if self.kontrol(tk.ISLEC, '+'):
                        self.ilerle()
                        varyans = 'kovaryant'
                    elif self.kontrol(tk.ISLEC, '-'):
                        self.ilerle()
                        varyans = 'kontravaryant'
                    ad = self.bekle(tk.ISIM, aciklama='tip parametresi adı')
                    sinir: Optional[Dugum] = None
                    varsayilan: Optional[Dugum] = None
                    if self.kontrol(tk.NOKTALAMA, ':'):
                        self.ilerle()
                        sinir = self.ifade()
                    if self.kontrol(tk.ISLEC, '='):
                        self.ilerle()
                        varsayilan = self.ifade()
                    parametreler.append(TipParametresi(
                        self._konum(ad), ad.metin, sinir, varsayilan,
                        varyans=varyans))
                if self.kontrol(tk.NOKTALAMA, ','):
                    self.ilerle()
                    if self.kontrol(tk.NOKTALAMA, ']'):
                        break
                    continue
                break
        self.bekle(tk.NOKTALAMA, ']')
        return parametreler

    # ── ifadeler (öncelik sırası) ────────────────────────────────────────

    def ifade(self) -> Dugum:
        if self._anahtar_mi(_LAMBDA):
            return self.lambda_ayristir()
        if self._anahtar_mi(_VER) or self._anahtar_mi(_VERDEN):
            if not self.ver_serbest:
                t = self.simdiki()
                raise ParserHatasi(
                    "'ver' bu bağlamda parantez içinde kullanılmalı",
                    t.satir, t.sutun)
            return self.ver_ayristir()
        bas = self.simdiki()
        govde = self.veya()
        if self.kontrol(tk.ISLEC, ':='):
            t = self.simdiki()
            if not self.walrus_serbest:
                raise ParserHatasi(
                    "walrus (':=') bu bağlamda parantez içinde kullanılmalı",
                    t.satir, t.sutun)
            if not isinstance(govde, Identifier):
                raise ParserHatasi(
                    'walrus hedefi yalnızca değişken adı olabilir',
                    govde.konum.satir, govde.konum.sutun)
            self.ilerle()
            with self._walrus(False):
                deger = self.ifade()
            govde = NamedExpression(self._konum(bas), govde, deger)
        if self._anahtar_mi(_EGER):
            self.ilerle()
            kosul = self.veya()
            if not self._anahtar_mi(_DEGILSE):
                t = self.simdiki()
                raise ParserHatasi(
                    "koşullu ifadede 'değilse' bekleniyordu, "
                    f'{tk.token_aciklamasi(t)} bulundu',
                    t.satir, t.sutun)
            self.ilerle()
            yanlis = self.ifade()  # sağ ilişkili
            return ConditionalExpression(self._konum(bas), kosul, govde, yanlis)
        return govde

    def veya(self) -> Dugum:
        bas = self.simdiki()
        sol = self.ve()
        while self._anahtar_mi(_VEYA):
            operator = self.ilerle().metin
            sag = self.ve()
            sol = BooleanOperation(self._konum(bas), sol, operator, sag)
        return sol

    def ve(self) -> Dugum:
        bas = self.simdiki()
        sol = self.degil()
        while self._anahtar_mi(_VE):
            operator = self.ilerle().metin
            sag = self.degil()
            sol = BooleanOperation(self._konum(bas), sol, operator, sag)
        return sol

    def degil(self) -> Dugum:
        if self._anahtar_mi(_DEGIL):
            t = self.ilerle()
            operand = self.degil()
            return UnaryOperation(self._konum(t), 'değil', operand)
        return self.karsilastirma()

    def karsilastirma(self) -> Dugum:
        bas = self.simdiki()
        sol = self.birlesim()
        while True:
            t = self.simdiki()
            operator: Optional[str] = None
            if t.tur == tk.ISLEC and t.metin in _KARSILASTIRMA_ISLECLERI:
                operator = t.metin
                self.ilerle()
            elif t.tur == tk.ISIM and t.metin in _ICINDEDIR:
                operator = t.metin
                self.ilerle()
            elif t.tur == tk.ISIM and t.metin in _DIR:
                self.ilerle()
                operator = 'dır'
                if self._anahtar_mi(_DEGIL):
                    self.ilerle()
                    operator = 'dır değil'
            if operator is None:
                break
            sag = self.toplama()
            sol = Comparison(self._konum(bas), sol, operator, sag)
        return sol

    def birlesim(self) -> Dugum:
        """Bit düzeyinde veya: tip birliklerinde `A | B` için gerekli."""
        bas = self.simdiki()
        sol = self.toplama()
        while self.kontrol(tk.ISLEC, '|'):
            self.ilerle()
            sag = self.toplama()
            sol = BinaryOperation(self._konum(bas), sol, '|', sag)
        return sol

    def toplama(self) -> Dugum:
        bas = self.simdiki()
        sol = self.carpma()
        while self.simdiki().tur == tk.ISLEC and self.simdiki().metin in _TOPLAMA_ISLECLERI:
            operator = self.ilerle().metin
            sag = self.carpma()
            sol = BinaryOperation(self._konum(bas), sol, operator, sag)
        return sol

    def carpma(self) -> Dugum:
        bas = self.simdiki()
        sol = self.tekli()
        while self.simdiki().tur == tk.ISLEC and self.simdiki().metin in _CARPMA_ISLECLERI:
            operator = self.ilerle().metin
            sag = self.tekli()
            sol = BinaryOperation(self._konum(bas), sol, operator, sag)
        return sol

    def tekli(self) -> Dugum:
        t = self.simdiki()
        if self._anahtar_mi(_BEKLE):
            self.ilerle()
            operand = self.son_ek()
            return AwaitExpression(self._konum(t), operand)
        if t.tur == tk.ISLEC and t.metin == '-':
            self.ilerle()
            operand = self.tekli()
            return UnaryOperation(self._konum(t), '-', operand)
        if t.tur == tk.ISLEC and t.metin == '+':
            self.ilerle()
            return self.tekli()
        return self.son_ek()

    def son_ek(self) -> Dugum:
        bas = self.simdiki()
        ifade = self.temel()
        while True:
            if self.kontrol(tk.NOKTALAMA, '('):
                self.ilerle()
                argumanlar = self._argumanlari_ayristir(')')
                son = self.bekle(tk.NOKTALAMA, ')', "')'")
                ifade = FunctionCall(self._konum(bas, son), ifade, argumanlar)
            elif self.kontrol(tk.NOKTALAMA, '['):
                self.ilerle()
                with self._walrus(True), self._ver(False):
                    indeks = self._indeks_ayristir()
                son = self.bekle(tk.NOKTALAMA, ']', "']'")
                ifade = IndexExpression(self._konum(bas, son), ifade, indeks)
            elif self.kontrol(tk.NOKTALAMA, '.'):
                self.ilerle()
                ad = self.bekle(tk.ISIM, aciklama='nitelik adı')
                ifade = AttributeAccess(self._konum(bas), ifade, ad.metin)
            else:
                break
        return ifade

    def temel(self) -> Dugum:
        t = self.simdiki()
        if t.tur == tk.SAYI:
            self.ilerle()
            return Literal(self._konum(t), _sayi_degeri(t.metin))
        if t.tur == tk.METIN:
            self.ilerle()
            fcoz = fdize.coz(t.metin)
            if fcoz is not None:
                return self._fdize_olustur(t, fcoz)
            return Literal(self._konum(t), _metin_degeri(t.metin, t))
        if t.tur == tk.ISIM:
            if (t.metin in ('ş', 'Ş')
                    and self.sira + 1 < len(self.tokenlar)
                    and self.tokenlar[self.sira + 1].tur == tk.METIN):
                self.ilerle()  # ş
                metin_token = self.ilerle()
                return self._sablon_dizesi_olustur(metin_token)
            self.ilerle()
            if t.metin in _VER or t.metin in _VERDEN:
                raise ParserHatasi(
                    f"'{t.metin}' bu konumda kullanılamaz; parantez içinde deneyin",
                    t.satir, t.sutun)
            if t.metin in _DOGRU:
                return Literal(self._konum(t), True)
            if t.metin in _YANLIS:
                return Literal(self._konum(t), False)
            if t.metin in _YOK:
                return Literal(self._konum(t), None)
            return Identifier(self._konum(t), t.metin)
        if t.tur == tk.NOKTALAMA and t.metin == '.':
            # '...' (ellipsis) tek ifade olarak desteklenir.
            if (self.sira + 2 < len(self.tokenlar)
                    and self.tokenlar[self.sira + 1].metin == '.'
                    and self.tokenlar[self.sira + 2].metin == '.'
                    and self.tokenlar[self.sira + 1].sutun == t.bitis_sutun
                    and self.tokenlar[self.sira + 2].sutun
                    == self.tokenlar[self.sira + 1].bitis_sutun):
                self.ilerle()
                self.ilerle()
                son = self.ilerle()
                return Literal(self._konum(t, son), Ellipsis)
        if t.tur == tk.NOKTALAMA and t.metin == '[':
            return self.liste()
        if t.tur == tk.NOKTALAMA and t.metin == '(':
            return self.parantez_ayristir()
        if t.tur == tk.NOKTALAMA and t.metin == '{':
            return self.kivrikli_ayristir()
        raise ParserHatasi(
            f'ifade bekleniyordu, {tk.token_aciklamasi(t)} bulundu',
            t.satir, t.sutun)

    def liste(self) -> ListLiteral:
        bas = self.bekle(tk.NOKTALAMA, '[')
        ogeler: List[Dugum] = []
        with self._walrus(True), self._ver(False):
            if not self.kontrol(tk.NOKTALAMA, ']'):
                while True:
                    ogeler.append(self._oge_ayristir())
                    if self.kontrol(tk.NOKTALAMA, ','):
                        self.ilerle()
                        if self.kontrol(tk.NOKTALAMA, ']'):
                            break
                        continue
                    break
        son = self.bekle(tk.NOKTALAMA, ']', "']'")
        return ListLiteral(self._konum(bas, son), ogeler)

    def _oge_ayristir(self) -> Dugum:
        """Liste/demet/küme öğesi: normal ifade ya da *ifade açma."""
        if self.kontrol(tk.ISLEC, '*'):
            bas = self.ilerle()
            deger = self.ifade()
            return Starred(self._konum(bas), deger)
        return self.ifade()

    def _indeks_ayristir(self) -> Dugum:
        """Köşeli parantez içi: ifade, dilim veya virgüllü demet."""
        bas = self.simdiki()
        ogeler = [self._dilim_veya_ifade()]
        while self.kontrol(tk.NOKTALAMA, ','):
            self.ilerle()
            if self.kontrol(tk.NOKTALAMA, ']'):
                break
            ogeler.append(self._dilim_veya_ifade())
        if len(ogeler) == 1:
            return ogeler[0]
        return TupleLiteral(self._konum(bas), ogeler)

    def _dilim_veya_ifade(self) -> Dugum:
        """`ifade`, `alt:ust`, `alt:ust:adım` gibi biçimleri ayrıştırır."""
        bas = self.simdiki()
        if self.kontrol(tk.ISLEC, '*'):
            # tuple[*Ts] gibi yıldızlı tip ifadeleri
            self.ilerle()
            return Starred(self._konum(bas), self.ifade())
        alt: Optional[Dugum] = None
        if not self.kontrol(tk.NOKTALAMA, ':'):
            alt = self.ifade()
            if not self.kontrol(tk.NOKTALAMA, ':'):
                return alt
        self.bekle(tk.NOKTALAMA, ':')
        ust: Optional[Dugum] = None
        adim: Optional[Dugum] = None
        if not (self.kontrol(tk.NOKTALAMA, ':')
                or self.kontrol(tk.NOKTALAMA, ',')
                or self.kontrol(tk.NOKTALAMA, ']')):
            ust = self.ifade()
        if self.kontrol(tk.NOKTALAMA, ':'):
            self.ilerle()
            if not (self.kontrol(tk.NOKTALAMA, ',')
                    or self.kontrol(tk.NOKTALAMA, ']')):
                adim = self.ifade()
        return Slice(self._konum(bas), alt, ust, adim)

    def parantez_ayristir(self) -> Dugum:
        """`(...)`: parantezli ifade, demet, boş demet veya tek elemanlı demet."""
        bas = self.bekle(tk.NOKTALAMA, '(')
        with self._walrus(True), self._ver(True):
            if self.kontrol(tk.NOKTALAMA, ')'):
                son = self.ilerle()
                return TupleLiteral(self._konum(bas, son), [])
            ilk = self._oge_ayristir()
            if not self.kontrol(tk.NOKTALAMA, ','):
                if isinstance(ilk, Starred):
                    raise ParserHatasi(
                        "'*' yalnızca demet içinde kullanılabilir",
                        ilk.konum.satir, ilk.konum.sutun)
                self.bekle(tk.NOKTALAMA, ')', "')'")
                return ilk  # parantezli ifade; konum iç ifadenin
            ogeler = [ilk]
            while self.kontrol(tk.NOKTALAMA, ','):
                self.ilerle()
                if self.kontrol(tk.NOKTALAMA, ')'):
                    break
                ogeler.append(self._oge_ayristir())
        son = self.bekle(tk.NOKTALAMA, ')', "')'")
        return TupleLiteral(self._konum(bas, son), ogeler)

    def kivrikli_ayristir(self) -> Dugum:
        """`{...}`: boş sözlük, sözlük ya da küme sabiti."""
        bas = self.bekle(tk.NOKTALAMA, '{')
        with self._walrus(True), self._ver(False):
            if self.kontrol(tk.NOKTALAMA, '}'):
                son = self.ilerle()
                return DictionaryLiteral(self._konum(bas, son), [], [])
            anahtarlar: List[Dugum] = []
            degerler: List[Optional[Dugum]] = []
            if self.kontrol(tk.ISLEC, '**'):
                anahtarlar.append(self._cift_yildizli())
                degerler.append(None)
            else:
                ilk = self._oge_ayristir()
                if self.kontrol(tk.NOKTALAMA, ':'):
                    if isinstance(ilk, Starred):
                        raise ParserHatasi(
                            "sözlük anahtarı '*' ile açılamaz",
                            ilk.konum.satir, ilk.konum.sutun)
                    self.ilerle()
                    anahtarlar.append(ilk)
                    degerler.append(self.ifade())
                else:
                    ogeler = [ilk]
                    while self.kontrol(tk.NOKTALAMA, ','):
                        self.ilerle()
                        if self.kontrol(tk.NOKTALAMA, '}'):
                            break
                        oge = self._oge_ayristir()
                        if self.kontrol(tk.NOKTALAMA, ':'):
                            t = self.simdiki()
                            raise ParserHatasi(
                                "küme içinde ':' kullanılamaz; sözlük için ilk öğe "
                                "'anahtar: değer' olmalı", t.satir, t.sutun)
                        ogeler.append(oge)
                    son = self.bekle(tk.NOKTALAMA, '}', "'}'")
                    return SetLiteral(self._konum(bas, son), ogeler)
            while self.kontrol(tk.NOKTALAMA, ','):
                self.ilerle()
                if self.kontrol(tk.NOKTALAMA, '}'):
                    break
                if self.kontrol(tk.ISLEC, '**'):
                    anahtarlar.append(self._cift_yildizli())
                    degerler.append(None)
                    continue
                anahtarlar.append(self.ifade())
                self.bekle(tk.NOKTALAMA, ':', "':'")
                degerler.append(self.ifade())
            son = self.bekle(tk.NOKTALAMA, '}', "'}'")
            return DictionaryLiteral(self._konum(bas, son), anahtarlar, degerler)

    def _cift_yildizli(self) -> DoubleStarred:
        bas = self.ilerle()  # '**'
        deger = self.ifade()
        return DoubleStarred(self._konum(bas), deger)

    def lambda_ayristir(self) -> Lambda:
        bas = self.ilerle()  # lambda
        parametreler: List[Parameter] = []
        if not self.kontrol(tk.NOKTALAMA, ':'):
            while True:
                p = self.bekle(tk.ISIM, aciklama='parametre adı')
                parametreler.append(Parameter(self._konum(p), p.metin))
                if self.kontrol(tk.NOKTALAMA, ','):
                    self.ilerle()
                    continue
                break
        self.bekle(tk.NOKTALAMA, ':', "':'")
        with self._ver(False):
            govde = self.ifade()
        return Lambda(self._konum(bas), parametreler, govde)

    def ver_ayristir(self) -> Dugum:
        """ver [ifade] ya da ver içinden/verden ifade."""
        if self._anahtar_mi(_VERDEN):
            bas = self.ilerle()
            with self._ver(False):
                ifade = self.ifade()
            return YieldFromExpression(self._konum(bas), ifade)
        bas = self.ilerle()  # ver
        if self._anahtar_mi(_ICINDEN):
            self.ilerle()
            with self._ver(False):
                ifade = self.ifade()
            return YieldFromExpression(self._konum(bas), ifade)
        t = self.simdiki()
        if (t.tur in (tk.YENI_SATIR, tk.GERI_GIRINTI, tk.DOSYA_SONU)
                or (t.tur == tk.NOKTALAMA and t.metin in (')', ']', '}', ',', ':'))):
            return YieldExpression(self._konum(bas), None)
        with self._ver(False):
            deger = self._ifade_listesi()
        return YieldExpression(self._konum(bas), deger)

    def _fdize_olustur(self, token: tk.Token, fcoz: fdize.FOnek) -> FString:
        return FString(self._konum(token), self._dize_parcalari(token, fcoz))

    def _sablon_dizesi_olustur(self, token: tk.Token) -> TemplateString:
        # Düz METIN tokenını f-dizesi gibi çözümlemek için başına 'f' eklenir.
        fcoz = fdize.coz('f' + token.metin)
        if fcoz is None:
            raise ParserHatasi(
                'geçersiz şablon dizesi', token.satir, token.sutun)
        return TemplateString(
            self._konum(token), self._dize_parcalari(token, fcoz))

    def _dize_parcalari(self, token: tk.Token, fcoz: fdize.FOnek) -> List[Dugum]:
        try:
            ham_parcalar = fdize.parcala(fcoz.icerik)
        except ValueError as hata:
            raise ParserHatasi(str(hata), token.satir, token.sutun) from hata
        parcalar: List[Dugum] = []
        for parca in ham_parcalar:
            if isinstance(parca, fdize.MetinParcasi):
                metin = fdize.metin_coz(parca.metin, fcoz.onek, fcoz.tirnak)
                parcalar.append(Literal(self._konum(token), metin))
            else:
                try:
                    gomulu = ifade_ayristir(parca.ifade)
                except ParserHatasi as hata:
                    raise ParserHatasi(
                        f'f-dizesi ifadesi geçersiz: {hata.mesaj}',
                        token.satir, token.sutun) from hata
                parcalar.append(FStringIfadesi(
                    self._konum(token), gomulu, parca.donusum, parca.bicim))
        return parcalar


def ifade_ayristir(kaynak: str) -> Dugum:
    """Tek bir ifade metnini AST'ye çözer (f-dizesi gömülü ifadeleri için)."""
    tokenlar = tk.tokenlestir('(' + kaynak + ')')
    tokenlar = [t for t in tokenlar if t.tur != tk.YORUM]
    ayristirici = Ayristirici(tokenlar)
    sonuc = ayristirici.ifade()
    ayristirici._satir_sonu()
    return sonuc


def parse_ast(kaynak: str) -> Program:
    """PARS kaynağını AST'ye çözer.

    Hatalı sözdiziminde Türkçe mesajlı `ParserHatasi` fırlatır. Kodu
    yürütmez ve dosya/sistem üzerinde yan etki oluşturmaz.
    """
    tokenlar = tk.tokenlestir(kaynak)
    # Yorumlar AST'yi etkilemez; parser yalnızca anlamlı tokenları işler.
    tokenlar = [t for t in tokenlar if t.tur != tk.YORUM]
    return Ayristirici(tokenlar).program()


__all__ = ['Ayristirici', 'ifade_ayristir', 'parse_ast']
