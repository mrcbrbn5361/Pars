"""AST üzerinde kademeli tip denetleyicisi.

İlkeler:
- Açık anotasyon yoksa gereksiz hata üretilmez; türler çıkarılmaya çalışılır.
- `BilinmeyenTur` her türle uyumludur (hata üretmez), `HerhangiTur` bilinçli
  olarak her türü kabul eder.
- Denetim, mevcut gölge AST üzerinde çalışır; çalışma zamanına bağlanmaz.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..sozdizimi import (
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
    Decorator,
    Delete,
    DictionaryLiteral,
    Dugum,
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
    Program,
    RaiseStatement,
    Return,
    SetLiteral,
    Slice,
    Starred,
    DoubleStarred,
    TemplateString,
    TipParametresi,
    TryStatement,
    TupleLiteral,
    TypeAlias,
    UnaryOperation,
    While,
    WithStatement,
    YieldExpression,
    YieldFromExpression,
    parse_ast,
    # Kalıp düğümleri
    AsPattern,
    CapturePattern,
    ClassPattern,
    LiteralPattern,
    MappingPattern,
    OrPattern,
    SequencePattern,
    StarPattern,
    ValuePattern,
)
from .hatalar import TipHatasi, TipHatasiKategorisi
from .cikarim import birlesik_esle, genel_esle, imza_yerine_koy, yerine_koy
from .rapor import TipAnalizSonucu
from .turler import (
    BilinmeyenTur,
    BirlikTur,
    DemetTur,
    FonksiyonTur,
    GenelTur,
    HerhangiTur,
    KumeTur,
    ListeTur,
    MantiksalTur,
    MetinTur,
    NesneTur,
    OndalikTur,
    SinifTur,
    SozlukTur,
    SabitTur,
    TamSayiTur,
    Tur,
    YaziliSozlukTur,
    YokTur,
    birlik,
    sabit_turu,
    CagrilabilirTur,
    ParamSpecTur,
    TypeVarTupleTur,
)
from .uyumluluk import SinifHiyerarsisi, birlestir, uyumlu_mu


@dataclass
class _Kapsam:
    """Tek bir kapsamın tip bilgileri ve açık anotasyonları."""

    tipler: Dict[str, Tur] = field(default_factory=dict)
    anotasyonlar: Dict[str, Tur] = field(default_factory=dict)


@dataclass
class _FonksiyonBaglami:
    """Sürmekte olan fonksiyonun dönüş denetimi bilgileri."""

    ad: str
    donus_anotasyonu: Optional[Tur] = None
    donusler: List[Tur] = field(default_factory=list)


# Yerleşik çağrıların bilinen dönüş türleri (argüman denetimi yapılmaz).
_YERLESIK_DONUSLER: Dict[str, Tur] = {
    'yaz': YokTur(),
    'uzunluk': TamSayiTur(),
    'aralık': ListeTur(TamSayiTur()),
    'aralik': ListeTur(TamSayiTur()),
    'tip': BilinmeyenTur(),
    'girdial': MetinTur(),
    'oku': MetinTur(),
    'tam_sayı': TamSayiTur(),
    'tam_sayi': TamSayiTur(),
    'ondalıklı': OndalikTur(),
    'ondalikli': OndalikTur(),
    'yazıya_çevir': MetinTur(),
    'yaziya_cevir': MetinTur(),
    'mantıksal': MantiksalTur(),
    'mantiksal': MantiksalTur(),
    'liste': ListeTur(),
    'küme': KumeTur(),
    'kume': KumeTur(),
    'sözlük': SozlukTur(),
    'sozluk': SozlukTur(),
    'dondurulmuş_küme': KumeTur(),
}

_YERLESIK_ANOTASYONLAR: Dict[str, Tur] = {
    'tam_sayı': TamSayiTur(),
    'tam_sayi': TamSayiTur(),
    'int': TamSayiTur(),
    'ondalıklı': OndalikTur(),
    'ondalikli': OndalikTur(),
    'float': OndalikTur(),
    'metin': MetinTur(),
    'str': MetinTur(),
    'mantıksal': MantiksalTur(),
    'mantiksal': MantiksalTur(),
    'bool': MantiksalTur(),
    'yok': YokTur(),
    'None': YokTur(),
    'herhangi': HerhangiTur(),
    'Herhangi': HerhangiTur(),
    'Any': HerhangiTur(),
}


class TipDenetleyici:
    """AST üzerinde tip çıkarımı ve anotasyon denetimi yapan gezici."""

    def __init__(self) -> None:
        self.kapsamlar: List[_Kapsam] = [_Kapsam()]
        self.hatalar: List[TipHatasi] = []
        self.uyarilar: List[str] = []
        self.cikarilan: List[tuple[str, Tur]] = []
        self.istatistikler: Dict[str, int] = {
            'deyim': 0, 'ifade': 0, 'hata': 0, 'fonksiyon': 0, 'sinif': 0}
        self.siniflar: Dict[str, Dict[str, Tur]] = {}
        self.sinif_tip_parametreleri: Dict[str, tuple[str, ...]] = {}
        self.protokoller: set[str] = set()
        self.yazili_sozlukler: Dict[str, Dict[str, tuple[Tur, bool, bool]]] = {}
        self.asiri_yuklemeler: Dict[str, List[FonksiyonTur]] = {}
        self.hiyerarsi = SinifHiyerarsisi()
        self._sinif_yigini: List[str] = []
        self.fonksiyonlar: List[_FonksiyonBaglami] = []
        self._eszamansiz_yigini: List[bool] = []

    # ── kamu API'si ─────────────────────────────────────────────────────

    def denetle(self, program: Program) -> TipAnalizSonucu:
        self._deyimler(program.deyimler)
        self.istatistikler['hata'] = len(self.hatalar)
        return TipAnalizSonucu(
            hatalar=self.hatalar,
            uyarilar=self.uyarilar,
            cikarilan=self.cikarilan,
            son_tipler=dict(self.kapsamlar[0].tipler),
            istatistikler=self.istatistikler,
        )

    # ── kapsam yardımcıları ────────────────────────────────────────────

    def _kapsama_gir(self) -> None:
        self.kapsamlar.append(_Kapsam())

    def _kapsamdan_cik(self) -> None:
        assert len(self.kapsamlar) > 1
        self.kapsamlar.pop()

    def _coz(self, ad: str) -> Optional[Tur]:
        for kapsam in reversed(self.kapsamlar):
            if ad in kapsam.tipler:
                return kapsam.tipler[ad]
        return None

    def _kaydet(self, ad: str, tur: Tur) -> None:
        self.cikarilan.append((ad, tur))

    def _tanimla(self, ad: str, tur: Tur) -> None:
        self.kapsamlar[-1].tipler[ad] = tur
        self._kaydet(ad, tur)

    def _anotasyonlu_tanimla(self, ad: str, anotasyon: Tur, dugum: Dugum) -> None:
        self.kapsamlar[-1].anotasyonlar[ad] = anotasyon
        self.kapsamlar[-1].tipler[ad] = anotasyon
        self._kaydet(ad, anotasyon)

    def _hata(
        self,
        kategori: TipHatasiKategorisi,
        mesaj: str,
        dugum: Dugum,
        beklenen: Optional[Tur] = None,
        bulunan: Optional[Tur] = None,
    ) -> None:
        self.hatalar.append(TipHatasi(
            kategori, mesaj, getattr(dugum, 'konum', None), beklenen, bulunan))

    def _uyumlu(self, hedef: Tur, kaynak: Tur) -> bool:
        """Sınıf hiyerarşisini ve Protocol yapısını dikkate alan uyumluluk."""
        return uyumlu_mu(hedef, kaynak, self.hiyerarsi, self.yapisal_uyumlu)

    def _ata(self, hedef: Dugum, deger: Tur) -> None:
        """Atama hedefine türü işler (anotasyon varsa denetler)."""
        if isinstance(hedef, Identifier):
            kapsam = self.kapsamlar[-1]
            if hedef.ad in kapsam.anotasyonlar:
                beklenen = kapsam.anotasyonlar[hedef.ad]
                if not self._uyumlu(beklenen, deger):
                    self._hata(
                        TipHatasiKategorisi.UYUMSUZLUK,
                        f"'{hedef.ad}' değişkenine {deger} türünde değer atanıyor."
                        + self._protokol_ayrintisi(beklenen, deger),
                        hedef, beklenen, deger)
                return
            kapsam.tipler[hedef.ad] = deger
            self._kaydet(hedef.ad, deger)
            return
        if isinstance(hedef, (TupleLiteral, ListLiteral)):
            ogeler = hedef.ogeler
            if isinstance(deger, DemetTur):
                if len(deger.ogeler) != len(ogeler):
                    self._hata(
                        TipHatasiKategorisi.GECERSIZ_ATAMA,
                        f'{len(ogeler)} hedefe {len(deger.ogeler)} değer atanıyor.',
                        hedef, bulunan=deger)
                    return
                for oge, alt in zip(ogeler, deger.ogeler):
                    self._ata(oge, alt)
            else:
                for oge in ogeler:
                    self._ata(oge, BilinmeyenTur())
            return
        if isinstance(hedef, IndexExpression):
            self._ifade(hedef)
            if (isinstance(hedef.hedef, Identifier)
                    and isinstance(hedef.indeks, Literal)
                    and isinstance(hedef.indeks.deger, str)):
                kap_turu = self._coz(hedef.hedef.ad)
                if isinstance(kap_turu, YaziliSozlukTur):
                    alan = self.yazili_sozlukler.get(kap_turu.ad, {}).get(
                        hedef.indeks.deger)
                    if alan is not None and alan[2]:
                        self._hata(
                            TipHatasiKategorisi.GECERSIZ_ATAMA,
                            f"'{hedef.indeks.deger}' alanı salt okunur.", hedef)
            return
        if isinstance(hedef, AttributeAccess):
            self._ifade(hedef)
            return

    # ── deyimler ──────────────────────────────────────────────────────

    def _deyimler(self, deyimler: List[Dugum]) -> None:
        for deyim in deyimler:
            self._deyim(deyim)

    def _blok(self, blok: Block) -> None:
        self._deyimler(blok.deyimler)

    def _deyim(self, d: Dugum) -> None:
        self.istatistikler['deyim'] += 1
        if isinstance(d, Assignment):
            if isinstance(d.hedef, Identifier):
                ozel = self._tip_degiskeni_tanimi(d.deger)
                if ozel is not None:
                    self._tanimla(d.hedef.ad, ozel)
                    return
            self._ata(d.hedef, self._ifade(d.deger))
        elif isinstance(d, AnnotatedAssignment):
            anotasyon = self._anotasyon_turu(d.anotasyon)
            if d.deger is not None:
                deger: Tur
                if (isinstance(anotasyon, YaziliSozlukTur)
                        and isinstance(d.deger, DictionaryLiteral)):
                    self._yazili_sozluk_denetle(d.deger, anotasyon)
                    deger = anotasyon
                else:
                    deger = self._ifade(d.deger)
                    if isinstance(anotasyon, SabitTur) and isinstance(d.deger, Literal):
                        deger = SabitTur((d.deger.deger,))
                if not self._uyumlu(anotasyon, deger):
                    self._hata(
                        TipHatasiKategorisi.UYUMSUZLUK,
                        'anotasyona uymayan değer atanıyor.'
                        + self._protokol_ayrintisi(anotasyon, deger),
                        d, anotasyon, deger)
            if isinstance(d.hedef, Identifier):
                if d.deger is not None:
                    self._anotasyonlu_tanimla(d.hedef.ad, anotasyon, d.hedef)
                else:
                    self.kapsamlar[-1].anotasyonlar[d.hedef.ad] = anotasyon
            else:
                self._ata(d.hedef, anotasyon)
        elif isinstance(d, ChainedAssignment):
            deger = self._ifade(d.deger)
            for hedef in d.hedefler:
                self._ata(hedef, deger)
        elif isinstance(d, ExpressionStatement):
            self._ifade(d.ifade)
        elif isinstance(d, If):
            self._if_isle(d)
        elif isinstance(d, While):
            self._ifade(d.kosul)
            onceki = dict(self.kapsamlar[-1].tipler)
            self.kapsamlar[-1].tipler = self._uygula(
                onceki, self._daralt(d.kosul, True))
            self._blok(d.govde)
            self.kapsamlar[-1].tipler = self._dallari_birlestir(
                self.kapsamlar[-1].tipler, onceki)
        elif isinstance(d, For):
            yinelenen = self._ifade(d.yinelenebilir)
            self._tanimla(d.degisken.ad, self._yinelenebilir_ogesi(yinelenen))
            onceki = dict(self.kapsamlar[-1].tipler)
            self._blok(d.govde)
            self.kapsamlar[-1].tipler = self._dallari_birlestir(
                self.kapsamlar[-1].tipler, onceki)
            if d.eszamansiz:
                self._bekle(d)
        elif isinstance(d, FunctionDefinition):
            self._fonksiyon(d)
        elif isinstance(d, ClassDefinition):
            self._sinif(d)
        elif isinstance(d, Return):
            tur = self._ifade(d.deger) if d.deger is not None else YokTur()
            if self.fonksiyonlar:
                baglam = self.fonksiyonlar[-1]
                baglam.donusler.append(tur)
                if (baglam.donus_anotasyonu is not None
                        and not self._uyumlu(baglam.donus_anotasyonu, tur)):
                    self._hata(
                        TipHatasiKategorisi.GECERSIZ_DONUS,
                        f"'{baglam.ad}' fonksiyonunun dönüş türü uyuşmuyor.",
                        d, baglam.donus_anotasyonu, tur)
        elif isinstance(d, RaiseStatement):
            if d.istisna is not None:
                self._ifade(d.istisna)
        elif isinstance(d, TryStatement):
            self._dene(d)
        elif isinstance(d, MatchStatement):
            self._esles(d)
        elif isinstance(d, WithStatement):
            for oge in d.ogeler:
                tur = self._ifade(oge.ifade)
                if oge.hedef is not None:
                    self._ata(oge.hedef, BilinmeyenTur() if tur else tur)
            self._blok(d.govde)
            if d.eszamansiz:
                self._bekle(d)
        elif isinstance(d, Import):
            for modul, takma in d.adlar:
                self._tanimla(takma or modul.split('.')[0], BilinmeyenTur())
        elif isinstance(d, ImportFrom):
            for ad, takma in d.adlar:
                if ad != '*':
                    self._tanimla(takma or ad, BilinmeyenTur())
        elif isinstance(d, TypeAlias):
            for tip_parametresi in d.tip_parametreleri:
                self._tanimla(tip_parametresi.ad, self._tip_parametresi_turu(tip_parametresi))
            self._tanimla(d.ad, BilinmeyenTur())
        elif isinstance(d, Delete):
            for hedef in d.hedefler:
                if isinstance(hedef, Identifier):
                    self.kapsamlar[-1].tipler.pop(hedef.ad, None)
        elif isinstance(d, Assert):
            self._ifade(d.kosul)
            if d.mesaj is not None:
                self._ifade(d.mesaj)
        elif isinstance(d, (Global, Nonlocal, Pass, Break, Continue)):
            return
        elif isinstance(d, Block):
            self._blok(d)
        else:
            self._ifade(d)

    def _dallari_birlestir(
            self, ilk: Dict[str, Tur], ikinci: Dict[str, Tur]) -> Dict[str, Tur]:
        """İki yürütme dalının kapsam türlerini birleştirir (union)."""
        sonuc = dict(ikinci)
        for ad, tur in ilk.items():
            if ad in ikinci:
                sonuc[ad] = birlestir(tur, ikinci[ad])
            else:
                sonuc[ad] = tur
        return sonuc

    def _if_isle(self, d: If) -> None:
        self._ifade(d.kosul)
        daralt_dogru = self._daralt(d.kosul, True)
        daralt_yanlis = self._daralt(d.kosul, False)
        onceki = dict(self.kapsamlar[-1].tipler)

        self.kapsamlar[-1].tipler = self._uygula(onceki, daralt_dogru)
        self._blok(d.govde)
        sonra_eger = dict(self.kapsamlar[-1].tipler)
        eger_tam = self._donus_tam_mi(d.govde)

        self.kapsamlar[-1].tipler = self._uygula(onceki, daralt_yanlis)
        if d.degilse_govde is not None:
            self._blok(d.degilse_govde)
            sonra_degilse = dict(self.kapsamlar[-1].tipler)
            degilse_tam = self._donus_tam_mi(d.degilse_govde)
        else:
            sonra_degilse = self.kapsamlar[-1].tipler
            degilse_tam = False

        if eger_tam and not degilse_tam:
            self.kapsamlar[-1].tipler = sonra_degilse
        elif degilse_tam and not eger_tam:
            self.kapsamlar[-1].tipler = sonra_eger
        else:
            self.kapsamlar[-1].tipler = self._dallari_birlestir(
                sonra_eger, sonra_degilse)

    def _uygula(self, tipler: Dict[str, Tur], daraltma: Dict[str, Tur]) -> Dict[str, Tur]:
        """Daraltma haritasını kapsam türlerine uygular."""
        sonuc = dict(tipler)
        for ad, tur in daraltma.items():
            if ad in sonuc:
                sonuc[ad] = _kesisim(sonuc[ad], tur)
            else:
                sonuc[ad] = tur
        return sonuc

    def _daralt(self, kosul: Dugum, dogru: bool) -> Dict[str, Tur]:
        """Koşulun doğru/yanlış sonucuna göre daraltılacak ad→tür haritası."""
        if isinstance(kosul, Comparison):
            return self._daralt_karsilastirma(kosul, dogru)
        if isinstance(kosul, BooleanOperation):
            if ((kosul.operator == 've' and dogru)
                    or (kosul.operator == 'veya' and not dogru)):
                sonuc = self._daralt(kosul.sol, dogru)
                sonuc.update(self._daralt(kosul.sag, dogru))
                return sonuc
            return {}
        if isinstance(kosul, UnaryOperation) and kosul.operator == 'değil':
            return self._daralt(kosul.operand, not dogru)
        if isinstance(kosul, FunctionCall):
            return self._daralt_cagri(kosul, dogru)
        if isinstance(kosul, Identifier):
            tur = self._coz(kosul.ad)
            if dogru and isinstance(tur, BirlikTur):
                return {kosul.ad: _yoksuz(tur)}
            return {}
        return {}

    def _daralt_karsilastirma(self, k: Comparison, dogru: bool) -> Dict[str, Tur]:
        if isinstance(k.sol, Identifier) and _yok_mu(k.sag):
            ad = k.sol.ad
        elif isinstance(k.sag, Identifier) and _yok_mu(k.sol):
            ad = k.sag.ad
        else:
            return {}
        tur = self._coz(ad)
        if tur is None:
            return {}
        if k.operator in ('==', 'dır'):
            hedef_yok = dogru
        elif k.operator in ('!=', 'dır değil'):
            hedef_yok = not dogru
        else:
            return {}
        if hedef_yok:
            return {ad: YokTur()} if self._uyumlu(tur, YokTur()) else {}
        return {ad: _yoksuz(tur)}

    def _daralt_cagri(self, cagri: FunctionCall, dogru: bool) -> Dict[str, Tur]:
        if not isinstance(cagri.fonksiyon, Identifier):
            return {}
        if (cagri.fonksiyon.ad not in ('türünden_mi', 'turundan_mi')
                or len(cagri.argumanlar) != 2):
            return {}
        hedef = cagri.argumanlar[0]
        if not isinstance(hedef, Identifier):
            return {}
        tur = self._anotasyon_turu(cagri.argumanlar[1])
        mevcut = self._coz(hedef.ad)
        if mevcut is None:
            return {hedef.ad: tur} if dogru else {}
        if dogru:
            return {hedef.ad: _kesisim(mevcut, tur)}
        return {hedef.ad: _cikar(mevcut, tur)}

    def _dene(self, d: TryStatement) -> None:
        onceki = dict(self.kapsamlar[-1].tipler)
        self._blok(d.govde)
        dallar = [dict(self.kapsamlar[-1].tipler)]
        for isleyici in d.isleyiciler:
            self.kapsamlar[-1].tipler = dict(onceki)
            if isleyici.istisna is not None:
                self._ifade(isleyici.istisna)
            if isleyici.ad is not None:
                self._tanimla(isleyici.ad, BilinmeyenTur())
            self._blok(isleyici.govde)
            dallar.append(dict(self.kapsamlar[-1].tipler))
        if d.degilse_govde is not None:
            self._blok(d.degilse_govde)
            dallar.append(dict(self.kapsamlar[-1].tipler))
        sonuc = onceki
        for dal in dallar:
            sonuc = self._dallari_birlestir(sonuc, dal)
        self.kapsamlar[-1].tipler = sonuc
        if d.sonunda_govde is not None:
            self._blok(d.sonunda_govde)

    def _esles(self, d: MatchStatement) -> None:
        self._ifade(d.konu)
        onceki = dict(self.kapsamlar[-1].tipler)
        dallar: List[Dict[str, Tur]] = []
        for durum in d.durumlar:
            self.kapsamlar[-1].tipler = dict(onceki)
            self._kalip_bagla(durum.kalip)
            self.kapsamlar[-1].tipler = self._uygula(
                self.kapsamlar[-1].tipler,
                self._daralt_kalip(d.konu, durum.kalip))
            if durum.koruma is not None:
                self._ifade(durum.koruma)
            self._blok(durum.govde)
            dallar.append(dict(self.kapsamlar[-1].tipler))
        sonuc = onceki
        for dal in dallar:
            sonuc = self._dallari_birlestir(sonuc, dal)
        self.kapsamlar[-1].tipler = sonuc

    def _daralt_kalip(self, konu: Dugum, kalip: Dugum) -> Dict[str, Tur]:
        """Kalıp eşleşince konu ifadesinin daraltılacağı türler."""
        if not isinstance(konu, Identifier):
            return {}
        if isinstance(kalip, ClassPattern) and isinstance(kalip.sinif, Identifier):
            return {konu.ad: NesneTur(kalip.sinif.ad)}
        if isinstance(kalip, AsPattern):
            return self._daralt_kalip(konu, kalip.kalip)
        if isinstance(kalip, OrPattern) and kalip.alternatifler:
            return self._daralt_kalip(konu, kalip.alternatifler[0])
        return {}

    def _kalip_bagla(self, kalip: Dugum) -> None:
        """Kalıbın bağladığı adları BilinmeyenTur olarak kapsama yazar."""
        if isinstance(kalip, CapturePattern):
            self._tanimla(kalip.ad, BilinmeyenTur())
        elif isinstance(kalip, StarPattern):
            if kalip.ad is not None:
                self._tanimla(kalip.ad, BilinmeyenTur())
        elif isinstance(kalip, SequencePattern):
            for oge in kalip.ogeler:
                self._kalip_bagla(oge)
        elif isinstance(kalip, MappingPattern):
            for anahtar in kalip.anahtarlar:
                self._ifade(anahtar)
            for deger in kalip.degerler:
                self._kalip_bagla(deger)
            if kalip.kalan is not None:
                self._tanimla(kalip.kalan, BilinmeyenTur())
        elif isinstance(kalip, ClassPattern):
            self._ifade(kalip.sinif)
            for oge in kalip.pozisyonel:
                self._kalip_bagla(oge)
            for anahtar in kalip.anahtar_kelimeler:
                self._kalip_bagla(anahtar.deger)
        elif isinstance(kalip, OrPattern):
            for alternatif in kalip.alternatifler:
                self._kalip_bagla(alternatif)
        elif isinstance(kalip, AsPattern):
            self._kalip_bagla(kalip.kalip)
            self._tanimla(kalip.ad, BilinmeyenTur())
        elif isinstance(kalip, LiteralPattern):
            self._ifade(kalip.deger)
        elif isinstance(kalip, ValuePattern):
            self._ifade(kalip.ifade)

    # ── fonksiyon ve sınıf ────────────────────────────────────────────

    def _fonksiyon(self, d: FunctionDefinition) -> None:
        self.istatistikler['fonksiyon'] += 1
        for dekorator in d.dekoratorler:
            self._ifade(dekorator.ifade)

        # Parametre türleri: kapsam için hepsi, çağrı imzası için yalnızca
        # konumsal/anahtar parametreler (*args/**kwargs ayrı bayraklarla).
        tip_kapsami = bool(d.tip_parametreleri)
        if tip_kapsami:
            # Anotasyonlardaki T gibi tip parametreleri çözülebilsin diye
            # geçici bir tip kapsamı açılır; gövdede yeniden tanımlanır.
            self._kapsama_gir()
            for tip_parametresi in d.tip_parametreleri:
                self._tanimla(tip_parametresi.ad, self._tip_parametresi_turu(tip_parametresi))
        parametre_turleri: List[Tur] = []
        cagri_turleri: List[Tur] = []
        cagri_adlari: List[str] = []
        yildizli = False
        cift_yildizli = False
        yildiz_tur: Optional[Tur] = None
        cift_yildiz_tur: Optional[Tur] = None
        zorunlu = 0
        for parametre in d.parametreler:
            tur = (self._anotasyon_turu(parametre.aciklama)
                   if parametre.aciklama is not None else BilinmeyenTur())
            parametre_turleri.append(tur)
            if parametre.tur == 'varargs':
                yildizli = True
                yildiz_tur = tur
            elif parametre.tur == 'kwargs':
                cift_yildizli = True
                cift_yildiz_tur = tur
            else:
                cagri_turleri.append(tur)
                cagri_adlari.append(parametre.ad)
                if parametre.varsayilan is None and parametre.tur != 'kwonly':
                    zorunlu += 1

        donus: Optional[Tur] = None
        if d.donus_turu is not None:
            donus = self._anotasyon_turu(d.donus_turu)
        if tip_kapsami:
            self._kapsamdan_cik()
        imza = FonksiyonTur(
            tuple(cagri_turleri),
            donus if donus is not None else BilinmeyenTur(),
            tuple(cagri_adlari), zorunlu, yildizli, cift_yildizli,
            yildiz_tur, cift_yildiz_tur)
        self._tanimla(d.ad, imza)
        if any(isinstance(dekorator.ifade, Identifier)
               and dekorator.ifade.ad in ('overload', 'aşırı_yükle')
               for dekorator in d.dekoratorler):
            self.asiri_yuklemeler.setdefault(d.ad, []).append(imza)

        for parametre, beklenen in zip(d.parametreler, parametre_turleri):
            if parametre.varsayilan is not None:
                varsayilan = self._ifade(parametre.varsayilan)
                if (parametre.aciklama is not None
                        and not self._uyumlu(beklenen, varsayilan)):
                    self._hata(
                        TipHatasiKategorisi.GECERSIZ_ARGUMAN,
                        f"'{parametre.ad}' parametresinin varsayılan değeri uyuşmuyor.",
                        parametre, beklenen, varsayilan)
        baglam = _FonksiyonBaglami(d.ad, donus)
        self.fonksiyonlar.append(baglam)
        self._eszamansiz_yigini.append(d.eszamansiz)
        self._kapsama_gir()
        for parametre, tur in zip(d.parametreler, parametre_turleri):
            kapsam_turu = tur
            if parametre.tur == 'varargs' and isinstance(tur, TypeVarTupleTur):
                kapsam_turu = DemetTur((tur,))
            elif parametre.tur == 'kwargs' and isinstance(tur, ParamSpecTur):
                kapsam_turu = SozlukTur(MetinTur(), tur)
            if parametre.aciklama is not None:
                self._anotasyonlu_tanimla(parametre.ad, kapsam_turu, parametre)
            else:
                self._tanimla(parametre.ad, kapsam_turu)
        for tip_parametresi in d.tip_parametreleri:
            self._tanimla(tip_parametresi.ad, self._tip_parametresi_turu(tip_parametresi))
        self._blok(d.govde)
        self._kapsamdan_cik()
        if (donus is not None
                and not isinstance(donus, (YokTur, BilinmeyenTur))
                and not self._govde_yazbos_mu(d.govde)
                and not self._donus_tam_mi(d.govde)):
            self._hata(
                TipHatasiKategorisi.EKSIK_DONUS,
                f"'{d.ad}' fonksiyonunda her yolda dönüş yok.", d, donus)
        # Anotasyon yoksa dönüş türü, döndürülen değerlerden çıkarılır
        # (tek geçişli sabit nokta yaklaşımı).
        if donus is None and baglam.donusler:
            self.kapsamlar[-1].tipler[d.ad] = FonksiyonTur(
                tuple(cagri_turleri), _birlik_liste(baglam.donusler),
                tuple(cagri_adlari), zorunlu, yildizli, cift_yildizli)
        self._eszamansiz_yigini.pop()
        self.fonksiyonlar.pop()

    def _govde_yazbos_mu(self, blok: Block) -> bool:
        """Gövde yalnızca `...` veya `geç` ise (stub) dönüş aranmaz."""
        if len(blok.deyimler) != 1:
            return False
        tek = blok.deyimler[0]
        if isinstance(tek, Pass):
            return True
        return (isinstance(tek, ExpressionStatement)
                and isinstance(tek.ifade, Literal)
                and tek.ifade.deger is Ellipsis)

    def _donus_tam_mi(self, blok: Block) -> bool:
        """Basit tamlık sezgisi: son deyim her yolda dönüyor mu?"""
        if not blok.deyimler:
            return False
        son = blok.deyimler[-1]
        if isinstance(son, Return):
            return True
        if isinstance(son, RaiseStatement):
            return True
        if isinstance(son, If):
            return (son.degilse_govde is not None
                    and self._donus_tam_mi(son.govde)
                    and self._donus_tam_mi(son.degilse_govde))
        return False

    def _sinif(self, d: ClassDefinition) -> None:
        self.istatistikler['sinif'] += 1
        for dekorator in d.dekoratorler:
            self._ifade(dekorator.ifade)
        tip_kapsami = bool(d.tip_parametreleri)
        if tip_kapsami:
            # Temel sınıf ifadelerindeki T'ler (ör. Temel[T]) çözülebilsin diye
            # geçici bir kapsam açılır; sınıf kapsamı ayrıca kurulur.
            self._kapsama_gir()
            for tip_parametresi in d.tip_parametreleri:
                self._tanimla(
                    tip_parametresi.ad,
                    self._tip_parametresi_turu(tip_parametresi))
        for temel in d.temeller:
            self._ifade(temel)
        for anahtar in d.anahtar_argumanlar:
            self._ifade(anahtar.deger)
        if tip_kapsami:
            self._kapsamdan_cik()
        self._tanimla(d.ad, SinifTur(d.ad))
        self.siniflar.setdefault(d.ad, {})
        temel_adlari_listesi: List[str] = []
        for temel in d.temeller:
            if isinstance(temel, Identifier):
                temel_adlari_listesi.append(temel.ad)
            elif (isinstance(temel, IndexExpression)
                  and isinstance(temel.hedef, Identifier)):
                temel_adlari_listesi.append(temel.hedef.ad)
        temel_adlari = tuple(temel_adlari_listesi)
        if any(temel in ('Protocol', 'Protokol') for temel in temel_adlari):
            self.protokoller.add(d.ad)
        yazili_sozluk = any(
            temel in ('TypedDict', 'YazılıSözlük')
            or temel in self.yazili_sozlukler
            for temel in temel_adlari)
        if yazili_sozluk:
            self.yazili_sozlukler[d.ad] = {}
        self.hiyerarsi.temel_ekle(d.ad, temel_adlari)
        self.hiyerarsi.varyans_ekle(
            d.ad, tuple(p.varyans for p in d.tip_parametreleri))
        try:
            self.hiyerarsi.mro(d.ad)
        except ValueError as hata:
            self._hata(
                TipHatasiKategorisi.UYUMSUZLUK, f'kalıtım hatası: {hata}', d)
        self._sinif_yigini.append(d.ad)
        self._kapsama_gir()
        for tip_parametresi in d.tip_parametreleri:
            self._tanimla(tip_parametresi.ad, self._tip_parametresi_turu(tip_parametresi))
        self.sinif_tip_parametreleri[d.ad] = tuple(
            tip_parametresi.ad for tip_parametresi in d.tip_parametreleri)
        for deyim in d.govde.deyimler:
            self._deyim(deyim)
            if isinstance(deyim, Assignment) and isinstance(deyim.hedef, Identifier):
                tur = self.kapsamlar[-1].tipler.get(deyim.hedef.ad)
                if tur is not None:
                    self.siniflar[d.ad][deyim.hedef.ad] = tur
            elif isinstance(deyim, FunctionDefinition):
                imza = self.kapsamlar[-1].tipler.get(deyim.ad)
                if isinstance(imza, FonksiyonTur):
                    imza = imza.ilk_parametresiz()
                if imza is not None:
                    self.siniflar[d.ad][deyim.ad] = imza
        if yazili_sozluk:
            # Sınıf kapsamı açıkken toplanır: alan türlerindeki T çözülebilsin.
            self._yazili_sozluk_alanlarini_topla(d, temel_adlari)
        self._kapsamdan_cik()
        self._sinif_yigini.pop()
        self._ornek_niteliklerini_topla(d)

    def _yazili_sozluk_alanlarini_topla(self, d: ClassDefinition,
                                        temel_adlari: tuple[str, ...]) -> None:
        """TypedDict alanlarını (kalıtım + total + Required/ReadOnly) toplar.

        Sınıf kapsamı açıkken çağrılmalıdır; aksi halde T gibi tip parametreleri
        çözülemez.
        """
        alanlar = self.yazili_sozlukler[d.ad]
        for temel_adi in temel_adlari:
            if temel_adi in self.yazili_sozlukler:
                alanlar.update(self.yazili_sozlukler[temel_adi])
        varsayilan_zorunlu = True
        for anahtar in d.anahtar_argumanlar:
            if anahtar.ad == 'total' and _sabit_yanlis_mi(anahtar.deger):
                varsayilan_zorunlu = False
        for deyim in d.govde.deyimler:
            if (isinstance(deyim, AnnotatedAssignment)
                    and isinstance(deyim.hedef, Identifier)):
                gerekli = _gerekli_mi(deyim.anotasyon)
                alanlar[deyim.hedef.ad] = (
                    self._anotasyon_turu(deyim.anotasyon),
                    varsayilan_zorunlu if gerekli is None else gerekli,
                    _salt_okunur_mu(deyim.anotasyon))

    def _ornek_niteliklerini_topla(self, d: ClassDefinition) -> None:
        """Metot gövdelerinde `self.<ad>` olarak görülen adları sınıfa kaydeder.

        Böylece `self.x = ...` ile oluşturulan örnek nitelikleri yanlışlıkla
        "tanımsız nitelik" hatası üretmez (kademeli politika).
        """
        tablo = self.siniflar.setdefault(d.ad, {})

        def gez(dugum: Dugum) -> None:
            if isinstance(dugum, AttributeAccess):
                if (isinstance(dugum.hedef, Identifier)
                        and dugum.hedef.ad == 'self'
                        and dugum.nitelik not in tablo):
                    tablo[dugum.nitelik] = BilinmeyenTur()
                gez(dugum.hedef)
                return
            for alan in vars(dugum).values():
                if isinstance(alan, Dugum):
                    gez(alan)
                elif isinstance(alan, list):
                    for oge in alan:
                        if isinstance(oge, Dugum):
                            gez(oge)

        gez(d.govde)

    # ── ifadeler ─────────────────────────────────────────────────────

    def _ifade(self, d: Optional[Dugum]) -> Tur:
        if d is None:
            return BilinmeyenTur()
        self.istatistikler['ifade'] += 1
        if isinstance(d, Literal):
            return self._sabit_turu(d.deger)
        if isinstance(d, Identifier):
            return self._coz(d.ad) or BilinmeyenTur()
        if isinstance(d, BinaryOperation):
            return self._ikili_islem(d)
        if isinstance(d, Comparison):
            self._ifade(d.sol)
            self._ifade(d.sag)
            return MantiksalTur()
        if isinstance(d, BooleanOperation):
            return birlestir(self._ifade(d.sol), self._ifade(d.sag))
        if isinstance(d, UnaryOperation):
            if d.operator == 'değil':
                self._ifade(d.operand)
                return MantiksalTur()
            tur = self._ifade(d.operand)
            return tur if _sayisal_mi(tur) else BilinmeyenTur()
        if isinstance(d, ConditionalExpression):
            self._ifade(d.kosul)
            return birlestir(self._ifade(d.eger_dogruysa), self._ifade(d.degilse))
        if isinstance(d, ListLiteral):
            return ListeTur(self._ogeleri_birlestir(d.ogeler))
        if isinstance(d, SetLiteral):
            return KumeTur(self._ogeleri_birlestir(d.ogeler))
        if isinstance(d, TupleLiteral):
            return DemetTur(tuple(self._ifade(oge) for oge in d.ogeler))
        if isinstance(d, DictionaryLiteral):
            anahtarlar = [self._ifade(a) for a in d.anahtarlar]
            degerler = [self._ifade(v) for v in d.degerler if v is not None]
            return SozlukTur(
                _birlik_liste(anahtarlar), _birlik_liste(degerler))
        if isinstance(d, IndexExpression):
            return self._indeks(d)
        if isinstance(d, Slice):
            for parca in (d.alt, d.ust, d.adim):
                if parca is not None:
                    self._ifade(parca)
            return BilinmeyenTur()
        if isinstance(d, AttributeAccess):
            return self._nitelik(d)
        if isinstance(d, FunctionCall):
            return self._cagri(d)
        if isinstance(d, KeywordArgument):
            return self._ifade(d.deger)
        if isinstance(d, Lambda):
            return self._lambda(d)
        if isinstance(d, NamedExpression):
            tur = self._ifade(d.deger)
            if d.hedef is not None:
                self._ata(d.hedef, tur)
            return tur
        if isinstance(d, FString):
            for parca in d.parcalar:
                self._ifade(parca)
            return MetinTur()
        if isinstance(d, FStringIfadesi):
            if d.ifade is not None:
                self._ifade(d.ifade)
            return MetinTur()
        if isinstance(d, TemplateString):
            for parca in d.parcalar:
                self._ifade(parca)
            return MetinTur()
        if isinstance(d, YieldExpression):
            if d.deger is not None:
                self._ifade(d.deger)
            return BilinmeyenTur()
        if isinstance(d, YieldFromExpression):
            self._ifade(d.ifade)
            return BilinmeyenTur()
        if isinstance(d, AwaitExpression):
            self._ifade(d.deger)
            self._bekle(d)
            return BilinmeyenTur()
        if isinstance(d, Starred):
            return self._ifade(d.deger)
        if isinstance(d, DoubleStarred):
            return self._ifade(d.deger)
        if isinstance(d, Decorator):
            return self._ifade(d.ifade)
        return BilinmeyenTur()

    def _sabit_turu(self, deger: object) -> Tur:
        return sabit_turu(deger)

    def _ogeleri_birlestir(self, ogeler: List[Dugum]) -> Tur:
        return _birlik_liste([self._ifade(oge) for oge in ogeler])

    def _ikili_islem(self, d: BinaryOperation) -> Tur:
        sol = self._ifade(d.sol)
        sag = self._ifade(d.sag)
        if d.operator == '+':
            if isinstance(sol, MetinTur) and isinstance(sag, MetinTur):
                return MetinTur()
            if isinstance(sol, ListeTur) and isinstance(sag, ListeTur):
                return ListeTur(birlestir(sol.oge, sag.oge))
            if isinstance(sol, SozlukTur) and isinstance(sag, SozlukTur):
                return SozlukTur(
                    birlestir(sol.anahtar, sag.anahtar),
                    birlestir(sol.deger, sag.deger))
        if d.operator in ('+', '-', '*', '/', '%'):
            if _sayisal_mi(sol) and _sayisal_mi(sag):
                if d.operator == '/':
                    return OndalikTur()
                if isinstance(sol, OndalikTur) or isinstance(sag, OndalikTur):
                    return OndalikTur()
                if isinstance(sol, BilinmeyenTur) and isinstance(sag, BilinmeyenTur):
                    return BilinmeyenTur()
                return TamSayiTur()
            if (isinstance(sol, (BilinmeyenTur, HerhangiTur))
                    or isinstance(sag, (BilinmeyenTur, HerhangiTur))):
                return BilinmeyenTur()
            self._hata(
                TipHatasiKategorisi.GECERSIZ_ISLEM,
                f"'{d.operator}' işlemi {sol} ve {sag} türleriyle yapılamaz.",
                d, bulunan=birlestir(sol, sag))
            return BilinmeyenTur()
        if isinstance(sol, BilinmeyenTur) or isinstance(sag, BilinmeyenTur):
            return BilinmeyenTur()
        return BilinmeyenTur()

    def _tip_degiskeni_tanimi(self, dugum: Dugum) -> Optional[Tur]:
        """`T = TypeVar("T")`, `P = ParamSpec("P")`, `Ts = TypeVarTuple("Ts")`."""
        if not isinstance(dugum, FunctionCall):
            return None
        if not isinstance(dugum.fonksiyon, Identifier):
            return None
        ad = dugum.fonksiyon.ad
        if ad not in ('TypeVar', 'ParamSpec', 'TypeVarTuple',
                      'TipDegiskeni', 'ParametreBelirteci', 'TipDemeti'):
            return None
        if not (dugum.argumanlar
                and isinstance(dugum.argumanlar[0], Literal)
                and isinstance(dugum.argumanlar[0].deger, str)):
            return None
        isim = dugum.argumanlar[0].deger
        if ad in ('ParamSpec', 'ParametreBelirteci'):
            return ParamSpecTur(isim)
        if ad in ('TypeVarTuple', 'TipDemeti'):
            return TypeVarTupleTur(isim)
        return GenelTur(isim)

    def _indeks(self, d: IndexExpression) -> Tur:
        hedef = self._ifade(d.hedef)
        indeks = self._ifade(d.indeks)
        if isinstance(hedef, YaziliSozlukTur):
            alanlar = self.yazili_sozlukler.get(hedef.ad, {})
            if isinstance(d.indeks, Literal) and isinstance(d.indeks.deger, str):
                alan = alanlar.get(d.indeks.deger)
                if alan is None:
                    self._hata(
                        TipHatasiKategorisi.GECERSIZ_INDEKS,
                        f"'{hedef.ad}' sözlüğünde '{d.indeks.deger}' anahtarı yok.", d)
                    return BilinmeyenTur()
                return self._yazili_alan_turu(hedef, alan[0])
            return BilinmeyenTur()
        if isinstance(hedef, ListeTur):
            if not self._uyumlu(TamSayiTur(), indeks):
                self._hata(
                    TipHatasiKategorisi.GECERSIZ_INDEKS,
                    'liste indeksi tam sayı olmalı.', d, TamSayiTur(), indeks)
            return hedef.oge
        if isinstance(hedef, SozlukTur):
            if not self._uyumlu(hedef.anahtar, indeks):
                self._hata(
                    TipHatasiKategorisi.GECERSIZ_INDEKS,
                    'sözlük anahtarı türü uyuşmuyor.', d, hedef.anahtar, indeks)
            return hedef.deger
        if isinstance(hedef, DemetTur):
            if isinstance(d.indeks, Literal) and isinstance(d.indeks.deger, int):
                konum = d.indeks.deger
                if -len(hedef.ogeler) <= konum < len(hedef.ogeler):
                    return hedef.ogeler[konum]
            return _birlik_liste(list(hedef.ogeler))
        if isinstance(hedef, SinifTur):
            # Generic sınıf ifadesi: Kutu[tam_sayı] → NesneTur('Kutu', (…,))
            if isinstance(indeks, DemetTur):
                return NesneTur(hedef.ad, indeks.ogeler)
            return NesneTur(hedef.ad, (indeks,))
        if isinstance(hedef, MetinTur):
            return MetinTur()
        if isinstance(hedef, (BilinmeyenTur, HerhangiTur)):
            return BilinmeyenTur()
        self._hata(
            TipHatasiKategorisi.GECERSIZ_INDEKS,
            f'{hedef} türü indekslenemez.', d)
        return BilinmeyenTur()

    def _nitelik(self, d: AttributeAccess) -> Tur:
        hedef = self._ifade(d.hedef)
        if isinstance(hedef, NesneTur):
            tur = self._sinif_nitelik(hedef.ad, d.nitelik)
            if tur is not None:
                return self._ornek_yerine_koy(hedef, tur)
            if self._serbest_nitelik_mi(hedef.ad, d.nitelik):
                return BilinmeyenTur()
            self._hata(
                TipHatasiKategorisi.GECERSIZ_NITELIK,
                f"'{hedef.ad}' sınıfında '{d.nitelik}' niteliği tanımlı değil.", d)
            return BilinmeyenTur()
        if isinstance(hedef, SinifTur):
            if d.nitelik == '__name__':
                return MetinTur()
            tur = self._sinif_nitelik(hedef.ad, d.nitelik)
            if tur is not None:
                return tur
            if self._serbest_nitelik_mi(hedef.ad, d.nitelik):
                return BilinmeyenTur()
            self._hata(
                TipHatasiKategorisi.GECERSIZ_NITELIK,
                f"'{hedef.ad}' sınıfında '{d.nitelik}' niteliği tanımlı değil.", d)
            return BilinmeyenTur()
        return BilinmeyenTur()

    def _yazili_sozluk_denetle(
            self, dugum: DictionaryLiteral, yazili: YaziliSozlukTur) -> None:
        """TypedDict literalini anahtar zorunluluğu ve değer türleriyle denetler."""
        ad = yazili.ad
        alanlar = self.yazili_sozlukler.get(ad, {})
        gorulen: set[str] = set()
        for anahtar, deger in zip(dugum.anahtarlar, dugum.degerler):
            if isinstance(anahtar, DoubleStarred):
                self._ifade(anahtar.deger)
                continue
            anahtar_turu = self._ifade(anahtar)
            if not (isinstance(anahtar, Literal) and isinstance(anahtar.deger, str)):
                self._hata(
                    TipHatasiKategorisi.UYUMSUZLUK,
                    'yazılı sözlük anahtarı metin sabiti olmalı.', anahtar,
                    MetinTur(), anahtar_turu)
                if deger is not None:
                    self._ifade(deger)
                continue
            anahtar_adi = anahtar.deger
            if anahtar_adi not in alanlar:
                self._hata(
                    TipHatasiKategorisi.UYUMSUZLUK,
                    f"'{ad}' sözlüğünde '{anahtar_adi}' anahtarı tanımlı değil.",
                    anahtar)
            else:
                gorulen.add(anahtar_adi)
            if deger is not None:
                deger_turu = self._ifade(deger)
                if anahtar_adi in alanlar:
                    beklenen = self._yazili_alan_turu(
                        yazili, alanlar[anahtar_adi][0])
                    if not self._uyumlu(beklenen, deger_turu):
                        self._hata(
                            TipHatasiKategorisi.UYUMSUZLUK,
                            f"'{anahtar_adi}' anahtarının değer türü uyuşmuyor.",
                            deger, beklenen, deger_turu)
        for anahtar_adi, (_tur, zorunlu, _salt) in alanlar.items():
            if zorunlu and anahtar_adi not in gorulen:
                self._hata(
                    TipHatasiKategorisi.UYUMSUZLUK,
                    f"'{ad}' sözlüğünde zorunlu '{anahtar_adi}' anahtarı eksik.",
                    dugum)

    def _yazili_alan_turu(self, yazili: YaziliSozlukTur, tur: Tur) -> Tur:
        """Generic TypedDict alanındaki T'leri örnek argümanlarıyla değiştirir."""
        parametreler = self.sinif_tip_parametreleri.get(yazili.ad, ())
        if parametreler and yazili.argumanlar:
            return yerine_koy(tur, dict(zip(parametreler, yazili.argumanlar)))
        return tur

    def _ornek_yerine_koy(self, hedef: NesneTur, tur: Tur) -> Tur:
        """Generic örnekte sınıf tip parametrelerini argümanlarla değiştirir."""
        parametreler = self.sinif_tip_parametreleri.get(hedef.ad, ())
        if not parametreler or not hedef.argumanlar:
            return tur
        return yerine_koy(tur, dict(zip(parametreler, hedef.argumanlar)))

    def _sinif_nitelik(self, ad: str, nitelik: str) -> Optional[Tur]:
        """MRO boyunca nitelik arar."""
        try:
            zincir = self.hiyerarsi.mro(ad)
        except ValueError:
            zincir = (ad,)
        for sinif in zincir:
            tablo = self.siniflar.get(sinif)
            if tablo and nitelik in tablo:
                return tablo[nitelik]
        return None

    def _protokol_ayrintisi(self, beklenen: Tur, bulunan: Tur) -> str:
        """Protocol uyumsuzluğunda eksik üyeleri mesaja ekler."""
        if (isinstance(beklenen, NesneTur) and isinstance(bulunan, NesneTur)
                and beklenen.ad in self.protokoller):
            eksikler = self._protokol_eksikleri(beklenen, bulunan)
            if eksikler:
                return ' Eksik/uyumsuz üyeler: ' + ', '.join(eksikler) + '.'
        return ''

    def yapisal_uyumlu(self, hedef: NesneTur, kaynak: NesneTur) -> bool:
        """Hedef bir Protocol ise kaynak sınıfın yapısal uyumunu denetler."""
        if hedef.ad not in self.protokoller:
            return False
        return not self._protokol_eksikleri(hedef, kaynak)

    def _protokol_eksikleri(self, hedef: NesneTur, kaynak: NesneTur) -> List[str]:
        """Protocol'ün istediği ancak kaynakta eksik/uyumsuz üyeler."""
        hedef_uyeler = self._tum_nitelikler(hedef.ad)
        parametreler = self.sinif_tip_parametreleri.get(hedef.ad, ())
        if parametreler and hedef.argumanlar:
            esleme = dict(zip(parametreler, hedef.argumanlar))
            hedef_uyeler = {
                ad: yerine_koy(tur, esleme) for ad, tur in hedef_uyeler.items()}
        kaynak_uyeler = self._tum_nitelikler(kaynak.ad)
        eksikler: List[str] = []
        for ad, tur in hedef_uyeler.items():
            if ad.startswith('__') and ad.endswith('__'):
                continue
            kaynak_tur = kaynak_uyeler.get(ad)
            if kaynak_tur is None:
                eksikler.append(ad)
                continue
            if isinstance(tur, FonksiyonTur):
                if not _imza_uyumlu(tur, kaynak_tur, self.hiyerarsi):
                    eksikler.append(ad)
            elif not self._uyumlu(tur, kaynak_tur):
                eksikler.append(ad)
        return eksikler

    def _tum_nitelikler(self, ad: str) -> Dict[str, Tur]:
        """MRO boyunca tüm üyeleri (ilk tanım kazanır) toplar."""
        sonuc: Dict[str, Tur] = {}
        try:
            zincir = self.hiyerarsi.mro(ad)
        except ValueError:
            zincir = (ad,)
        for sinif in zincir:
            for nitelik, tur in (self.siniflar.get(sinif) or {}).items():
                sonuc.setdefault(nitelik, tur)
        return sonuc

    def _serbest_nitelik_mi(self, ad: str, nitelik: str) -> bool:
        """Dinamik erişime izin verilen nitelikler (dunder, __getattr__)."""
        if nitelik.startswith('__') and nitelik.endswith('__'):
            return True
        try:
            zincir = self.hiyerarsi.mro(ad)
        except ValueError:
            return True
        for sinif in zincir:
            tablo = self.siniflar.get(sinif) or {}
            if '__getattr__' in tablo or '__getattribute__' in tablo:
                return True
        return False

    def _cagri(self, d: FunctionCall) -> Tur:
        if isinstance(d.fonksiyon, Identifier) and d.fonksiyon.ad in _YERLESIK_DONUSLER:
            for arguman in d.argumanlar:
                self._ifade(arguman)
            return _YERLESIK_DONUSLER[d.fonksiyon.ad]
        kalip = self._ifade(d.fonksiyon)
        arguman_turleri = [self._ifade(arguman) for arguman in d.argumanlar]
        if (isinstance(d.fonksiyon, Identifier)
                and d.fonksiyon.ad in self.asiri_yuklemeler):
            return self._asiri_yukleme_cagri(d, d.fonksiyon.ad, arguman_turleri)
        if isinstance(kalip, FonksiyonTur):
            esleme = genel_esle(kalip, d.argumanlar, arguman_turleri)
            self._genel_sinir_denetle(d, kalip, esleme)
            self._cagri_denetle(d, imza_yerine_koy(kalip, esleme), arguman_turleri)
            return yerine_koy(kalip.donus, esleme)
        if isinstance(kalip, SinifTur):
            return self._sinif_ornegi(d, kalip, arguman_turleri)
        return BilinmeyenTur()

    def _asiri_yukleme_cagri(
            self, d: FunctionCall, ad: str, turler: List[Tur]) -> Tur:
        """Aşırı yüklenmiş bir ada çağrıda en uygun imzayı seçer.

        Her aday bağımsız değerlendirilir (tip değişkeni durumu paylaşılmaz);
        en yüksek eşleşme puanına sahip aday seçilir, eşitlikte belirsizlik
        uyarısı üretilir.
        """
        adaylar = []
        for imza in self.asiri_yuklemeler[ad]:
            esleme = _imza_esle(imza, turler)
            if esleme is None:
                continue
            adaylar.append((imza, _imza_puani(imza, turler), esleme))
        if not adaylar:
            self._hata(
                TipHatasiKategorisi.GECERSIZ_ARGUMAN,
                f"'{ad}' için argümanlarla uyumlu aşırı yükleme bulunamadı.", d)
            return BilinmeyenTur()
        en_iyi = max(puan for _imza, puan, _esleme in adaylar)
        secilenler = [aday for aday in adaylar if aday[1] == en_iyi]
        if len(secilenler) > 1:
            self.uyarilar.append(
                f"'{ad}' çağrısı için {len(secilenler)} eşdeğer aşırı yükleme var; "
                'belirsizlik, ilki seçildi.')
        imza, _puan, esleme = secilenler[0]
        return yerine_koy(imza.donus, esleme)

    def _genel_sinir_denetle(
            self, d: FunctionCall, imza: FonksiyonTur, esleme: Dict[str, Tur]) -> None:
        """Bağlanan tip değişkenlerinin sınır/kısıt ihlallerini raporlar."""
        for genel in _genel_turleri_topla(imza):
            bulunan = esleme.get(genel.ad)
            if bulunan is None:
                continue
            if genel.sinir is not None and not self._uyumlu(genel.sinir, bulunan):
                self._hata(
                    TipHatasiKategorisi.GECERSIZ_GENEL_ARGUMAN,
                    f"'{genel.ad}' tip parametresi sınırına uymuyor.", d,
                    genel.sinir, bulunan)
            elif (genel.kisitlar
                  and not any(self._uyumlu(kisit, bulunan)
                              for kisit in genel.kisitlar)):
                self._hata(
                    TipHatasiKategorisi.GECERSIZ_GENEL_ARGUMAN,
                    f"'{genel.ad}' tip parametresi kısıtlarına uymuyor.", d,
                    birlik(*genel.kisitlar), bulunan)

    def _sinif_ornegi(
            self, d: FunctionCall, sinif: SinifTur, turler: List[Tur]) -> Tur:
        """Sinif(...) çağrısı: tip argümanlarını __init__ imzasından çıkarır."""
        parametreler = self.sinif_tip_parametreleri.get(sinif.ad, ())
        if not parametreler:
            return NesneTur(sinif.ad)
        kurucu = self._sinif_nitelik(sinif.ad, '__init__')
        esleme: Dict[str, Tur] = {}
        if isinstance(kurucu, FonksiyonTur):
            esleme = genel_esle(kurucu, d.argumanlar, turler)
        return NesneTur(sinif.ad, tuple(
            esleme.get(ad, BilinmeyenTur()) for ad in parametreler))

    def _cagri_denetle(
            self, d: FunctionCall, imza: FonksiyonTur, turler: List[Tur]) -> None:
        """Argüman sayısı, adları ve türlerini imzayla karşılaştırır."""
        if any(isinstance(arguman, (Starred, DoubleStarred))
               for arguman in d.argumanlar):
            return  # açma varsa ayrıntılı denetim atlanır
        pozisyonel = [a for a in d.argumanlar if not isinstance(a, KeywordArgument)]
        anahtarlar = [a for a in d.argumanlar if isinstance(a, KeywordArgument)]
        turler_pozisyonel = [
            t for a, t in zip(d.argumanlar, turler)
            if not isinstance(a, KeywordArgument)]
        turler_anahtar = {
            a.ad: t for a, t in zip(d.argumanlar, turler)
            if isinstance(a, KeywordArgument)}

        zorunlu = imza.zorunlu if imza.zorunlu is not None else len(imza.parametreler)
        if not imza.yildizli and len(pozisyonel) > len(imza.parametreler):
            self._hata(
                TipHatasiKategorisi.GECERSIZ_ARGUMAN,
                f'fonksiyon en fazla {len(imza.parametreler)} konumsal argüman '
                f'bekliyor, {len(pozisyonel)} verildi.', d)
            return
        if len(pozisyonel) + len(anahtarlar) < zorunlu:
            self._hata(
                TipHatasiKategorisi.GECERSIZ_ARGUMAN,
                f'fonksiyon en az {zorunlu} argüman bekliyor, '
                f'{len(pozisyonel) + len(anahtarlar)} verildi.', d)
            return
        for beklenen, bulunan in zip(imza.parametreler, turler_pozisyonel):
            if not self._uyumlu(beklenen, bulunan):
                self._hata(
                    TipHatasiKategorisi.GECERSIZ_ARGUMAN,
                    'fonksiyon argümanının türü uyuşmuyor.', d, beklenen, bulunan)
        for anahtar in anahtarlar:
            bulunan = turler_anahtar.get(anahtar.ad, BilinmeyenTur())
            if imza.adlar and anahtar.ad in imza.adlar:
                konum = imza.adlar.index(anahtar.ad)
                if konum < len(imza.parametreler):
                    beklenen = imza.parametreler[konum]
                    if not self._uyumlu(beklenen, bulunan):
                        self._hata(
                            TipHatasiKategorisi.GECERSIZ_ARGUMAN,
                            'fonksiyon argümanının türü uyuşmuyor.', anahtar,
                            beklenen, bulunan)
            elif not imza.cift_yildizli:
                self._hata(
                    TipHatasiKategorisi.GECERSIZ_ARGUMAN,
                    f"fonksiyon '{anahtar.ad}' adlı parametre beklemiyor.", anahtar)

    def _lambda(self, d: Lambda) -> Tur:
        parametre_turleri = []
        self._kapsama_gir()
        self._eszamansiz_yigini.append(False)
        for parametre in d.parametreler:
            if parametre.aciklama is not None:
                tur = self._anotasyon_turu(parametre.aciklama)
            else:
                tur = BilinmeyenTur()
            parametre_turleri.append(tur)
            self._tanimla(parametre.ad, tur)
        govde = self._ifade(d.govde)
        self._eszamansiz_yigini.pop()
        self._kapsamdan_cik()
        return FonksiyonTur(tuple(parametre_turleri), govde)

    def _yinelenebilir_ogesi(self, tur: Tur) -> Tur:
        if isinstance(tur, (ListeTur, KumeTur)):
            return tur.oge
        if isinstance(tur, SozlukTur):
            return tur.anahtar
        if isinstance(tur, DemetTur):
            return _birlik_liste(list(tur.ogeler))
        if isinstance(tur, MetinTur):
            return MetinTur()
        return BilinmeyenTur()

    def _bekle(self, d: Dugum) -> None:
        """bekle/eşzamansız için/ile yalnızca async fonksiyon içinde."""
        if not (self._eszamansiz_yigini and self._eszamansiz_yigini[-1]):
            self._hata(
                TipHatasiKategorisi.GECERSIZ_ISLEM,
                "'bekle'/'eşzamansız' yalnızca eşzamansız fonksiyon içinde "
                'kullanılabilir.', d)

    def _tip_parametresi_turu(self, parametre: TipParametresi) -> Tur:
        """AST tip parametresini sınır/kısıt/varsayılan taşıyan GenelTur'e çevirir."""
        if parametre.tur == 'varargs':
            return TypeVarTupleTur(parametre.ad)
        if parametre.tur == 'kwargs':
            return ParamSpecTur(parametre.ad)
        sinir: Optional[Tur] = None
        kisitlar: tuple[Tur, ...] = ()
        varsayilan: Optional[Tur] = None
        if parametre.sinir is not None:
            if isinstance(parametre.sinir, TupleLiteral):
                kisitlar = tuple(
                    self._anotasyon_turu(oge) for oge in parametre.sinir.ogeler)
            else:
                sinir = self._anotasyon_turu(parametre.sinir)
        if parametre.varsayilan is not None:
            varsayilan = self._anotasyon_turu(parametre.varsayilan)
        return GenelTur(parametre.ad, sinir, kisitlar, varsayilan)

    def _sabit_anotasyonu(self, indeks: Dugum) -> Tur:
        """Literal[...] anotasyonundaki sabit değerleri toplar."""
        dugumler = indeks.ogeler if isinstance(indeks, TupleLiteral) else [indeks]
        degerler: List[object] = []
        for dugum in dugumler:
            if not isinstance(dugum, Literal):
                return BilinmeyenTur()
            degerler.append(dugum.deger)
        return SabitTur(tuple(degerler))

    def _anotasyon_turu(self, dugum: Dugum) -> Tur:
        """AST'deki anotasyon ifadesini türe çevirir."""
        if isinstance(dugum, Starred):
            return self._anotasyon_turu(dugum.deger)
        if isinstance(dugum, Identifier):
            return self._ad_turu(dugum.ad)
        if isinstance(dugum, Literal):
            return self._sabit_turu(dugum.deger)
        if isinstance(dugum, IndexExpression) and isinstance(dugum.hedef, Identifier):
            ad = dugum.hedef.ad
            indeks = dugum.indeks
            if ad in ('Callable', 'Çağrılabilir', 'Cagrilabilir'):
                if isinstance(indeks, TupleLiteral) and len(indeks.ogeler) == 2:
                    return CagrilabilirTur(
                        self._anotasyon_turu(indeks.ogeler[0]),
                        self._anotasyon_turu(indeks.ogeler[1]))
                return CagrilabilirTur()
            if ad in ('Unpack', 'Aç'):
                return self._anotasyon_turu(indeks)
            if ad in ('Literal', 'Sabit'):
                return self._sabit_anotasyonu(indeks)
            if ad in ('Final', 'ClassVar', 'SınıfDeğişkeni',
                      'Required', 'NotRequired', 'Zorunlu', 'İsteğeBağlı',
                      'ReadOnly', 'SaltOkunur'):
                return self._anotasyon_turu(indeks)
            if ad in self.yazili_sozlukler:
                if isinstance(indeks, TupleLiteral):
                    argumanlar = tuple(
                        self._anotasyon_turu(oge) for oge in indeks.ogeler)
                else:
                    argumanlar = (self._anotasyon_turu(indeks),)
                return YaziliSozlukTur(ad, argumanlar)
            if ad in self.sinif_tip_parametreleri:
                beklenen = self.sinif_tip_parametreleri[ad]
                if isinstance(indeks, TupleLiteral):
                    argumanlar = tuple(
                        self._anotasyon_turu(oge) for oge in indeks.ogeler)
                else:
                    argumanlar = (self._anotasyon_turu(indeks),)
                if len(argumanlar) != len(beklenen):
                    self._hata(
                        TipHatasiKategorisi.GECERSIZ_GENEL_ARGUMAN,
                        f"'{ad}' {len(beklenen)} tip parametresi bekliyor, "
                        f'{len(argumanlar)} verildi.', indeks)
                return NesneTur(ad, argumanlar)
            if ad in ('liste', 'list'):
                return ListeTur(self._anotasyon_turu(indeks))
            if ad in ('küme', 'kume', 'set'):
                return KumeTur(self._anotasyon_turu(indeks))
            if ad in ('sözlük', 'sozluk', 'dict'):
                if isinstance(indeks, TupleLiteral) and len(indeks.ogeler) == 2:
                    return SozlukTur(
                        self._anotasyon_turu(indeks.ogeler[0]),
                        self._anotasyon_turu(indeks.ogeler[1]))
                return SozlukTur(BilinmeyenTur(), self._anotasyon_turu(indeks))
            if ad in ('demet', 'tuple'):
                if isinstance(indeks, TupleLiteral):
                    parcalar: List[Tur] = []
                    for oge in indeks.ogeler:
                        tur = self._anotasyon_turu(oge)
                        if (isinstance(tur, DemetTur)
                                and any(isinstance(p, TypeVarTupleTur)
                                        for p in tur.ogeler)):
                            parcalar.extend(tur.ogeler)
                        else:
                            parcalar.append(tur)
                    return DemetTur(tuple(parcalar))
                tur = self._anotasyon_turu(indeks)
                if (isinstance(tur, DemetTur)
                        and any(isinstance(p, TypeVarTupleTur) for p in tur.ogeler)):
                    return tur
                return DemetTur((tur,))
            return BilinmeyenTur()
        if isinstance(dugum, BinaryOperation) and dugum.operator == '|':
            return birlik(
                self._anotasyon_turu(dugum.sol),
                self._anotasyon_turu(dugum.sag))
        return BilinmeyenTur()

    def _ad_turu(self, ad: str) -> Tur:
        if ad in self.yazili_sozlukler:
            return YaziliSozlukTur(ad)
        if ad in ('Self', 'Kendi', 'kendi') and self._sinif_yigini:
            return NesneTur(self._sinif_yigini[-1])
        if ad in _YERLESIK_ANOTASYONLAR:
            return _YERLESIK_ANOTASYONLAR[ad]
        tur = self._coz(ad)
        if isinstance(tur, SinifTur):
            return NesneTur(tur.ad)
        if isinstance(tur, GenelTur):
            return tur
        return BilinmeyenTur()


# ── yardımcılar ─────────────────────────────────────────────────────────

def _imza_puani(imza: FonksiyonTur, turler: List[Tur]) -> int:
    """Aday imzanın eşleşme puanı: birebir tür eşleşmesi daha değerlidir."""
    puan = 0
    for beklenen, bulunan in zip(imza.parametreler, turler):
        if beklenen == bulunan:
            puan += 2
        elif uyumlu_mu(beklenen, bulunan):
            puan += 1
    return puan


def _imza_uyuyor(imza: FonksiyonTur, turler: List[Tur]) -> bool:
    """Argüman türleri imzayla uyumlu mu (basit arite + uyumluluk)?"""
    return _imza_esle(imza, turler) is not None


def _imza_esle(
        imza: FonksiyonTur, turler: List[Tur]) -> Optional[Dict[str, Tur]]:
    """Argümanları imzayla eşleştirir; uymuyorsa None döndürür.

    Her aday için tip değişkeni bağları ayrı sözlükte tutulur; adaylar
    arasında durum paylaşılmaz.
    """
    if len(turler) != len(imza.parametreler) and not imza.yildizli:
        return None
    esleme: Dict[str, Tur] = {}
    for beklenen, bulunan in zip(imza.parametreler, turler):
        birlesik_esle(beklenen, bulunan, esleme)
        if not uyumlu_mu(yerine_koy(beklenen, esleme), bulunan):
            return None
    return esleme
    if len(turler) != len(imza.parametreler) and not imza.yildizli:
        return False
    for beklenen, bulunan in zip(imza.parametreler, turler):
        if not uyumlu_mu(beklenen, bulunan):
            return False
    return True


def _gerekli_mi(anotasyon: Dugum) -> Optional[bool]:
    """TypedDict alanı zorunlu mu? NotRequired → False, Required → True, yoksa None."""
    if (isinstance(anotasyon, IndexExpression)
            and isinstance(anotasyon.hedef, Identifier)):
        if anotasyon.hedef.ad in ('NotRequired', 'İsteğeBağlı', 'IstegeBagli'):
            return False
        if anotasyon.hedef.ad in ('Required', 'Zorunlu'):
            return True
    return None


def _salt_okunur_mu(anotasyon: Dugum) -> bool:
    """TypedDict alanı ReadOnly mi?"""
    return (isinstance(anotasyon, IndexExpression)
            and isinstance(anotasyon.hedef, Identifier)
            and anotasyon.hedef.ad in ('ReadOnly', 'SaltOkunur'))


def _sabit_yanlis_mi(dugum: Dugum) -> bool:
    """İfade yanlış sabitine mi karşılık geliyor (False/yanlış)?"""
    if isinstance(dugum, Literal):
        return dugum.deger is False
    return isinstance(dugum, Identifier) and dugum.ad in ('False', 'yanlış', 'yanlis')


def _imza_uyumlu(
        hedef: FonksiyonTur,
        kaynak: Tur,
        hiyerarsi: Optional[SinifHiyerarsisi] = None) -> bool:
    """Protocol metot imzası karşılaştırması.

    Parametreler kontravaryant (uygulayıcı en az Protocol kadar geniş kabul
    etmeli), dönüş kovaryanttır.
    """
    if not isinstance(kaynak, FonksiyonTur):
        return False
    if len(hedef.parametreler) != len(kaynak.parametreler):
        return False
    for hedef_p, kaynak_p in zip(hedef.parametreler, kaynak.parametreler):
        if not uyumlu_mu(kaynak_p, hedef_p, hiyerarsi):
            return False
    return uyumlu_mu(hedef.donus, kaynak.donus, hiyerarsi)


def _genel_turleri_topla(tur: Tur) -> List[GenelTur]:
    """Bir türdeki tüm GenelTur'leri (ada göre tekil) toplar."""
    sonuc: Dict[str, GenelTur] = {}

    def gez(t: Tur) -> None:
        if isinstance(t, GenelTur):
            sonuc.setdefault(t.ad, t)
            if t.sinir is not None:
                gez(t.sinir)
            for kisit in t.kisitlar:
                gez(kisit)
            if t.varsayilan is not None:
                gez(t.varsayilan)
        elif isinstance(t, (ListeTur, KumeTur)):
            gez(t.oge)
        elif isinstance(t, SozlukTur):
            gez(t.anahtar)
            gez(t.deger)
        elif isinstance(t, DemetTur):
            for oge in t.ogeler:
                gez(oge)
        elif isinstance(t, FonksiyonTur):
            for parametre in t.parametreler:
                gez(parametre)
            gez(t.donus)
        elif isinstance(t, BirlikTur):
            for alternatif in t.alternatifler:
                gez(alternatif)
        elif isinstance(t, NesneTur):
            for arguman in t.argumanlar:
                gez(arguman)

    gez(tur)
    return list(sonuc.values())


def _sayisal_mi(tur: Tur) -> bool:
    return isinstance(tur, (TamSayiTur, OndalikTur, MantiksalTur))


def _yok_mu(dugum: Dugum) -> bool:
    return isinstance(dugum, Literal) and dugum.deger is None


def _yoksuz(tur: Tur) -> Tur:
    """Birlikten `yok` alternatifini çıkarır."""
    if isinstance(tur, BirlikTur):
        kalan = [alt for alt in tur.alternatifler if not isinstance(alt, YokTur)]
        return birlik(*kalan) if kalan else tur
    return tur


def _kesisim(ilk: Tur, ikinci: Tur) -> Tur:
    """İki türün olası kesişimi (kademeli sezgi)."""
    if isinstance(ilk, BirlikTur):
        kalan = [alt for alt in ilk.alternatifler
                 if uyumlu_mu(ikinci, alt) or uyumlu_mu(alt, ikinci)]
        if kalan:
            return birlik(*kalan)
        return ikinci
    if uyumlu_mu(ikinci, ilk) or uyumlu_mu(ilk, ikinci):
        return ikinci
    return ilk


def _cikar(tur: Tur, cikarilacak: Tur) -> Tur:
    """Birlikten belirli bir türü çıkarır."""
    if isinstance(tur, BirlikTur):
        kalan = [alt for alt in tur.alternatifler
                 if not uyumlu_mu(cikarilacak, alt)]
        if kalan:
            return birlik(*kalan)
        return tur
    if uyumlu_mu(cikarilacak, tur):
        return BilinmeyenTur()
    return tur


def _birlik_liste(turler: List[Tur]) -> Tur:
    sonuc: Tur = BilinmeyenTur()
    for tur in turler:
        sonuc = birlestir(sonuc, tur)
    return sonuc


def tip_analiz_et(kaynak: str) -> TipAnalizSonucu:
    """PARS kaynağını ayrıştırıp tip denetiminden geçirir."""
    agac = parse_ast(kaynak)
    return TipDenetleyici().denetle(agac)


def tip_analiz_et_dugum(agac: Program) -> TipAnalizSonucu:
    """Hazır AST üzerinde tip denetimi yapar."""
    return TipDenetleyici().denetle(agac)


__all__ = ['TipDenetleyici', 'tip_analiz_et', 'tip_analiz_et_dugum']
