"""AST üzerinde anlamsal çözümleme: kapsam, sembol tablosu ve ad çözümleme.

Kod yürütmez, `exec()` çağırmaz, mevcut çeviriciyi kullanmaz; yalnızca
`pars/cekirdek/sozdizimi` AST'si üzerinde salt analiz yapar.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator, List, Optional

from ..sozdizimi.ast_dugumleri import (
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
    DoubleStarred,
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
    # Kalıp (pattern) düğümleri
    AsPattern,
    CapturePattern,
    ClassPattern,
    LiteralPattern,
    MappingPattern,
    MatchStatement,
    OrPattern,
    SequencePattern,
    StarPattern,
    ValuePattern,
    WildcardPattern,
    NamedExpression,
    Nonlocal,
    Pass,
    Program,
    RaiseStatement,
    Return,
    SetLiteral,
    Slice,
    Starred,
    TemplateString,
    TipParametresi,
    TupleLiteral,
    TryStatement,
    TypeAlias,
    UnaryOperation,
    While,
    WithStatement,
    YieldExpression,
    YieldFromExpression,
)
from .hatalar import AnlambilimHatasi
from .kapsam import Kapsam
from .semboller import Sembol, SembolTuru, yerlesik_adlari

# Aynı kapsamda art arda gelince hata sayılmayan (yeniden atama) çiftler.
_ATAMA_UYUMLU = {
    (SembolTuru.PARAMETRE, SembolTuru.DEGISKEN),
    (SembolTuru.PARAMETRE, SembolTuru.DONGU_DEGISKENI),
    (SembolTuru.DEGISKEN, SembolTuru.DEGISKEN),
    (SembolTuru.DONGU_DEGISKENI, SembolTuru.DEGISKEN),
    (SembolTuru.DEGISKEN, SembolTuru.DONGU_DEGISKENI),
    (SembolTuru.DONGU_DEGISKENI, SembolTuru.DONGU_DEGISKENI),
}


@dataclass
class AnalizSonucu:
    """Anlamsal analiz çıktısı: kapsam ağacı ve toplanan hatalar."""

    kok_kapsam: Kapsam
    hatalar: List[AnlambilimHatasi] = field(default_factory=list)

    @property
    def basarili(self) -> bool:
        return not self.hatalar

    def hata_mesajlari(self) -> List[str]:
        return [str(hata) for hata in self.hatalar]

    def kapsamlar(self) -> Iterator[Kapsam]:
        """Kapsam ağacındaki tüm kapsamları gezer."""
        yigin = [self.kok_kapsam]
        while yigin:
            kapsam = yigin.pop()
            yield kapsam
            yigin.extend(kapsam.cocuklar)


class Cozumleyici:
    """AST'yi gezerek sembol tablosunu ve kapsam ağacını oluşturur."""

    def __init__(self, yerlesikler: frozenset[str] | None = None) -> None:
        self.yerlesikler = yerlesikler if yerlesikler is not None else yerlesik_adlari()
        self.hatalar: List[AnlambilimHatasi] = []
        self.kok_kapsam = Kapsam('modül', '<program>')
        self.kapsam = self.kok_kapsam
        self.dongu_derinligi = 0
        self.fonksiyon_derinligi = 0
        self._fonksiyon_yigini: List[Sembol] = []
        self._eszamansiz_yigini: List[bool] = []
        self._istisna_derinligi = 0

    # ── yardımcılar ──────────────────────────────────────────────────────

    def _hata(self, mesaj: str, dugum: Dugum) -> None:
        self.hatalar.append(AnlambilimHatasi(mesaj, dugum.konum))

    def _kapsama_gir(self, ad: str, tur: str = 'fonksiyon') -> None:
        self.kapsam = Kapsam(tur, ad, ust=self.kapsam)

    def _kapsamdan_cik(self) -> None:
        assert self.kapsam.ust is not None, 'kök kapsamdan çıkılamaz'
        self.kapsam = self.kapsam.ust

    def _ust_fonksiyon_kapsami(self, ad: str) -> Optional[Kapsam]:
        """`yerel_değil` için adı bağlayan en yakın üst fonksiyon kapsamı."""
        kapsam = self.kapsam.ust
        while kapsam is not None and kapsam.ust is not None:
            if kapsam.ara(ad) is not None:
                return kapsam
            kapsam = kapsam.ust
        return None

    def _coz(self, ad: str, dugum: Dugum) -> Optional[Sembol]:
        for kapsam in self.kapsam.zincir():
            # Python davranışı: sınıf kapsamı, içindeki fonksiyonlardan görünmez.
            if kapsam.tur == 'sınıf' and kapsam is not self.kapsam:
                continue
            sembol = kapsam.ara(ad)
            if sembol is not None:
                return sembol
        if ad in self.yerlesikler:
            return Sembol(ad, SembolTuru.YERLESIK)
        self._hata(f"'{ad}' adı tanımlanmamış.", dugum)
        return None

    def _tanimla(
        self,
        ad: str,
        tur: SembolTuru,
        dugum: Dugum,
        parametreler: tuple[str, ...] = (),
    ) -> None:
        if tur in (SembolTuru.DEGISKEN, SembolTuru.DONGU_DEGISKENI):
            if ad in self.kapsam.genel_adlar:
                kok = self.kapsam.kok
                if kok.ara(ad) is None:
                    kok.tanimla(Sembol(ad, tur, dugum.konum))
                return
            if ad in self.kapsam.yerel_degil_adlar:
                ust = self._ust_fonksiyon_kapsami(ad)
                if ust is not None:
                    if ust.ara(ad) is None:
                        ust.tanimla(Sembol(ad, tur, dugum.konum))
                    return
        mevcut = self.kapsam.ara(ad)
        if mevcut is not None:
            if (mevcut.tur, tur) in _ATAMA_UYUMLU:
                return
            self._hata(
                f"'{ad}' bu kapsamda zaten {mevcut.tur.value} olarak tanımlı.",
                dugum)
            return
        self.kapsam.tanimla(Sembol(ad, tur, dugum.konum, parametreler=parametreler))

    # ── giriş noktası ────────────────────────────────────────────────────

    def analiz_et(self, program: Program) -> AnalizSonucu:
        self._deyimler(program.deyimler)
        return AnalizSonucu(self.kok_kapsam, self.hatalar)

    # ── deyimler ─────────────────────────────────────────────────────────

    def _deyimler(self, deyimler: List[Dugum]) -> None:
        for deyim in deyimler:
            self._deyim(deyim)

    def _blok(self, blok: Block) -> None:
        # Bloklar yeni kapsam açmaz (Python davranışı).
        self._deyimler(blok.deyimler)

    def _deyim(self, d: Dugum) -> None:
        if isinstance(d, Assignment):
            self._ifade(d.deger)
            self._hedef_isle(d.hedef)
        elif isinstance(d, AnnotatedAssignment):
            self._ifade(d.anotasyon)
            if d.deger is not None:
                self._ifade(d.deger)
            self._hedef_isle(d.hedef)
        elif isinstance(d, ChainedAssignment):
            if d.deger is not None:
                self._ifade(d.deger)
            for hedef in d.hedefler:
                self._hedef_isle(hedef)
        elif isinstance(d, ExpressionStatement):
            self._ifade(d.ifade)
        elif isinstance(d, If):
            self._ifade(d.kosul)
            self._blok(d.govde)
            if d.degilse_govde is not None:
                self._blok(d.degilse_govde)
        elif isinstance(d, While):
            self._ifade(d.kosul)
            self.dongu_derinligi += 1
            self._blok(d.govde)
            self.dongu_derinligi -= 1
        elif isinstance(d, WithStatement):
            if d.eszamansiz and not self._eszamansiz_baglam_mi():
                self._hata(
                    "'eşzamansız ile' yalnızca eşzamansız fonksiyon içinde "
                    'kullanılabilir.', d)
            for oge in d.ogeler:
                self._ifade(oge.ifade)
                if oge.hedef is not None:
                    self._hedef_isle(oge.hedef)
            self._blok(d.govde)
        elif isinstance(d, For):
            if d.eszamansiz and not self._eszamansiz_baglam_mi():
                self._hata(
                    "'eşzamansız için' yalnızca eşzamansız fonksiyon içinde "
                    'kullanılabilir.', d)
            self._ifade(d.yinelenebilir)
            self._tanimla(d.degisken.ad, SembolTuru.DONGU_DEGISKENI, d.degisken)
            self.dongu_derinligi += 1
            self._blok(d.govde)
            self.dongu_derinligi -= 1
        elif isinstance(d, Break):
            if self.dongu_derinligi == 0:
                self._hata("'kes' yalnızca döngü içinde kullanılabilir.", d)
        elif isinstance(d, Continue):
            if self.dongu_derinligi == 0:
                self._hata("'devam' yalnızca döngü içinde kullanılabilir.", d)
        elif isinstance(d, Return):
            if self.fonksiyon_derinligi == 0:
                self._hata("'döndür' yalnızca fonksiyon içinde kullanılabilir.", d)
            if d.deger is not None:
                self._ifade(d.deger)
        elif isinstance(d, Pass):
            return
        elif isinstance(d, Assert):
            self._ifade(d.kosul)
            if d.mesaj is not None:
                self._ifade(d.mesaj)
        elif isinstance(d, Delete):
            for hedef in d.hedefler:
                self._ifade(hedef)
        elif isinstance(d, Global):
            if self.kapsam.ust is not None:
                self.kapsam.genel_adlar.update(d.adlar)
        elif isinstance(d, Nonlocal):
            if self.kapsam.ust is None:
                self._hata(
                    "'yerel_değil' yalnızca fonksiyon içinde kullanılabilir.", d)
            else:
                for ad in d.adlar:
                    if self._ust_fonksiyon_kapsami(ad) is None:
                        self._hata(
                            f"'yerel_değil {ad}': bağlayıcı bir üst fonksiyon "
                            'değişkeni yok.', d)
                    else:
                        self.kapsam.yerel_degil_adlar.add(ad)
        elif isinstance(d, Import):
            for modul, takma in d.adlar:
                baglanan = takma or modul.split('.')[0]
                if self.kapsam.ara(baglanan) is None:
                    self.kapsam.tanimla(
                        Sembol(baglanan, SembolTuru.MODUL, d.konum))
        elif isinstance(d, ImportFrom):
            for ad, takma in d.adlar:
                if ad == '*':
                    continue
                baglanan = takma or ad
                if self.kapsam.ara(baglanan) is None:
                    self.kapsam.tanimla(
                        Sembol(baglanan, SembolTuru.DEGISKEN, d.konum))
        elif isinstance(d, FunctionDefinition):
            for dekorator in d.dekoratorler:
                self._ifade(dekorator.ifade)
            self._fonksiyon(d)
        elif isinstance(d, ClassDefinition):
            self._sinif(d)
        elif isinstance(d, MatchStatement):
            self._esles(d)
        elif isinstance(d, TypeAlias):
            tip_kapsami = bool(d.tip_parametreleri)
            if tip_kapsami:
                self._kapsama_gir('<tip parametreleri>', 'tip')
                self._tip_parametreleri_tanimla(d.tip_parametreleri)
            self._ifade(d.deger)
            if tip_kapsami:
                self._kapsamdan_cik()
            self._tanimla(d.ad, SembolTuru.TIP, d)
        elif isinstance(d, TryStatement):
            self._dene(d)
        elif isinstance(d, RaiseStatement):
            if d.istisna is not None:
                self._ifade(d.istisna)
            elif self._istisna_derinligi == 0:
                self._hata(
                    "çıplak 'yükselt' yalnızca 'hariç' bloğunda kullanılabilir.", d)
        elif isinstance(d, Block):
            self._blok(d)
        else:
            self._hata(f"bilinmeyen deyim türü: {type(d).__name__}", d)

    def _sinif(self, d: ClassDefinition) -> None:
        """Sınıf tanımı: dış kapsam çözümlemesi, sınıf kapsamı ve gövde."""
        for dekorator in d.dekoratorler:
            self._ifade(dekorator.ifade)
        for temel in d.temeller:
            self._ifade(temel)
        for anahtar in d.anahtar_argumanlar:
            self._ifade(anahtar)
        self._tanimla(d.ad, SembolTuru.SINIF, d)
        tip_kapsami = bool(d.tip_parametreleri)
        if tip_kapsami:
            self._kapsama_gir('<tip parametreleri>', 'tip')
            self._tip_parametreleri_tanimla(d.tip_parametreleri)
        self._kapsama_gir(d.ad, 'sınıf')
        self._blok(d.govde)
        self._kapsamdan_cik()
        if tip_kapsami:
            self._kapsamdan_cik()

    def _dene(self, d: TryStatement) -> None:
        """dene/hariç/değilse/sonunda: istisna işleyicileri ve kapsamları."""
        self._blok(d.govde)
        if len({isleyici.yildizli for isleyici in d.isleyiciler}) > 1:
            self._hata(
                "'hariç' ve 'hariç*' aynı 'dene' bloğunda karıştırılamaz.", d)
        for isleyici in d.isleyiciler:
            if isleyici.istisna is not None:
                self._ifade(isleyici.istisna)
            elif isleyici.yildizli:
                self._hata("'hariç*' bir istisna türü gerektirir.", isleyici)
            if isleyici.ad is not None:
                self._tanimla(isleyici.ad, SembolTuru.DEGISKEN, isleyici)
            self._istisna_derinligi += 1
            self._blok(isleyici.govde)
            self._istisna_derinligi -= 1
        if d.degilse_govde is not None:
            self._blok(d.degilse_govde)
        if d.sonunda_govde is not None:
            self._blok(d.sonunda_govde)

    def _esles(self, d: MatchStatement) -> None:
        """eşleş: konu çözümlenir; her kalıbın bağladığı adlar kapsama yazılır."""
        self._ifade(d.konu)
        for durum in d.durumlar:
            adlar: set[str] = set()
            self._kalip_isle(durum.kalip, adlar)
            if durum.koruma is not None:
                self._ifade(durum.koruma)
            self._blok(durum.govde)

    def _bagla(self, ad: str, dugum: Dugum, adlar: set[str]) -> None:
        if ad in adlar:
            self._hata(f"kalıpta yinelenen bağlama: '{ad}'.", dugum)
            return
        adlar.add(ad)
        self._tanimla(ad, SembolTuru.DEGISKEN, dugum)

    def _kalip_isle(self, kalip: Dugum, adlar: set[str]) -> None:
        """Kalıbı çözümler ve bağladığı adları `adlar` kümesinde toplar."""
        if isinstance(kalip, WildcardPattern):
            return
        if isinstance(kalip, CapturePattern):
            self._bagla(kalip.ad, kalip, adlar)
        elif isinstance(kalip, StarPattern):
            if kalip.ad is not None:
                self._bagla(kalip.ad, kalip, adlar)
        elif isinstance(kalip, LiteralPattern):
            self._ifade(kalip.deger)
        elif isinstance(kalip, ValuePattern):
            self._ifade(kalip.ifade)
        elif isinstance(kalip, SequencePattern):
            for oge in kalip.ogeler:
                self._kalip_isle(oge, adlar)
        elif isinstance(kalip, MappingPattern):
            for anahtar in kalip.anahtarlar:
                self._ifade(anahtar)
            for deger in kalip.degerler:
                self._kalip_isle(deger, adlar)
            if kalip.kalan is not None:
                self._bagla(kalip.kalan, kalip, adlar)
        elif isinstance(kalip, ClassPattern):
            self._ifade(kalip.sinif)
            for oge in kalip.pozisyonel:
                self._kalip_isle(oge, adlar)
            for anahtar in kalip.anahtar_kelimeler:
                self._kalip_isle(anahtar.deger, adlar)
        elif isinstance(kalip, AsPattern):
            self._kalip_isle(kalip.kalip, adlar)
            self._bagla(kalip.ad, kalip, adlar)
        elif isinstance(kalip, OrPattern):
            kumeler: List[set[str]] = []
            for alternatif in kalip.alternatifler:
                alt: set[str] = set()
                self._kalip_isle(alternatif, alt)
                kumeler.append(alt)
            if kumeler and any(k != kumeler[0] for k in kumeler[1:]):
                self._hata('alternatif kalıplar aynı adları bağlamalı.', kalip)
            for kume in kumeler:
                adlar.update(kume)
        else:
            self._hata(f'bilinmeyen kalıp türü: {type(kalip).__name__}', kalip)

    def _tip_parametreleri_tanimla(
            self, parametreler: List[TipParametresi]) -> None:
        """Tip parametrelerini kapsama yazar; sınır/varsayılanları çözümler."""
        for parametre in parametreler:
            self._tanimla(parametre.ad, SembolTuru.TIP, parametre)
            if parametre.sinir is not None:
                self._ifade(parametre.sinir)
            if parametre.varsayilan is not None:
                self._ifade(parametre.varsayilan)

    def _fonksiyon(self, d: FunctionDefinition) -> None:
        asiri = self._asiri_yukleme_mi(d)
        mevcut = self.kapsam.ara(d.ad)
        if (asiri and mevcut is not None
                and mevcut.tur == SembolTuru.FONKSIYON):
            mevcut.asiri_yukleme = True
        elif (not asiri and mevcut is not None
              and mevcut.tur == SembolTuru.FONKSIYON
              and mevcut.asiri_yukleme):
            # uygulama gövdesi: aşırı yükleme bildirimlerini tamamlar
            mevcut.asiri_yukleme = False
        else:
            self._tanimla(
                d.ad, SembolTuru.FONKSIYON, d,
                tuple(parametre.ad for parametre in d.parametreler))
        if asiri:
            yeni = self.kapsam.ara(d.ad)
            if yeni is not None:
                yeni.asiri_yukleme = True
        sembol = self.kapsam.ara(d.ad)
        if sembol is None:
            sembol = Sembol(d.ad, SembolTuru.FONKSIYON, d.konum)
        tip_kapsami = bool(d.tip_parametreleri)
        if tip_kapsami:
            self._kapsama_gir('<tip parametreleri>', 'tip')
            self._tip_parametreleri_tanimla(d.tip_parametreleri)
        # Varsayılan değerler ve tip açıklamaları tanım anında çözümlenir
        # (Python davranışı).
        for parametre in d.parametreler:
            if parametre.aciklama is not None:
                self._ifade(parametre.aciklama)
            if parametre.varsayilan is not None:
                self._ifade(parametre.varsayilan)
        if d.donus_turu is not None:
            self._ifade(d.donus_turu)
        self._fonksiyon_yigini.append(sembol)
        sembol.eszamansiz = d.eszamansiz
        self._eszamansiz_yigini.append(d.eszamansiz)
        self._kapsama_gir(d.ad)
        self.fonksiyon_derinligi += 1
        gorulen: set[str] = set()
        for parametre in d.parametreler:
            if parametre.ad in gorulen:
                self._hata(
                    f"parametre adı yinelenmiş: '{parametre.ad}'.", parametre)
                continue
            gorulen.add(parametre.ad)
            self.kapsam.tanimla(
                Sembol(parametre.ad, SembolTuru.PARAMETRE, parametre.konum))
        self._blok(d.govde)
        self.fonksiyon_derinligi -= 1
        self._kapsamdan_cik()
        self._eszamansiz_yigini.pop()
        self._fonksiyon_yigini.pop()
        if tip_kapsami:
            self._kapsamdan_cik()

    # ── ifadeler ────────────────────────────────────────────────────────

    def _hedef_isle(self, hedef: Dugum) -> None:
        """Atama hedefini işler: değişkeni tanımlar, diğer hedefleri çözümler."""
        if isinstance(hedef, Identifier):
            self._tanimla(hedef.ad, SembolTuru.DEGISKEN, hedef)
        elif isinstance(hedef, (TupleLiteral, ListLiteral)):
            for oge in hedef.ogeler:
                self._hedef_isle(oge)
        else:
            self._ifade(hedef)

    def _lambda(self, d: Lambda) -> None:
        """Lambda parametreleri için yeni kapsam açar ve gövdeyi çözümler."""
        self._fonksiyon_yigini.append(
            Sembol('<lambda>', SembolTuru.FONKSIYON, d.konum))
        self._eszamansiz_yigini.append(False)
        self._kapsama_gir('<lambda>')
        self.fonksiyon_derinligi += 1
        gorulen: set[str] = set()
        for parametre in d.parametreler:
            if parametre.ad in gorulen:
                self._hata(
                    f"parametre adı yinelenmiş: '{parametre.ad}'.", parametre)
                continue
            gorulen.add(parametre.ad)
            self.kapsam.tanimla(
                Sembol(parametre.ad, SembolTuru.PARAMETRE, parametre.konum))
        if d.govde is not None:
            self._ifade(d.govde)
        self.fonksiyon_derinligi -= 1
        self._kapsamdan_cik()
        self._eszamansiz_yigini.pop()
        self._fonksiyon_yigini.pop()

    def _asiri_yukleme_mi(self, d: FunctionDefinition) -> bool:
        """@overload / @aşırı_yükle dekoratörü var mı?"""
        return any(
            isinstance(dekorator.ifade, Identifier)
            and dekorator.ifade.ad in ('overload', 'aşırı_yükle')
            for dekorator in d.dekoratorler)

    def _uretec_isle(self, d: Dugum, deger: Optional[Dugum]) -> None:
        """ver / ver içinden: fonksiyon bağlamı ve üreteç sınıflandırması."""
        if self.fonksiyon_derinligi == 0:
            self._hata("'ver' yalnızca fonksiyon içinde kullanılabilir.", d)
        if deger is not None:
            self._ifade(deger)
        if self._fonksiyon_yigini:
            self._fonksiyon_yigini[-1].uretec = True

    def _eszamansiz_baglam_mi(self) -> bool:
        """Şu an eşzamansız bir fonksiyon gövdesinde miyiz?"""
        return bool(self._eszamansiz_yigini) and self._eszamansiz_yigini[-1]

    def _ifade(self, d: Dugum) -> None:
        if isinstance(d, Identifier):
            self._coz(d.ad, d)
        elif isinstance(d, Literal):
            return
        elif isinstance(d, (BinaryOperation, BooleanOperation, Comparison)):
            self._ifade(d.sol)
            self._ifade(d.sag)
        elif isinstance(d, UnaryOperation):
            self._ifade(d.operand)
        elif isinstance(d, AwaitExpression):
            if not self._eszamansiz_baglam_mi():
                self._hata(
                    "'bekle' yalnızca eşzamansız fonksiyon içinde "
                    'kullanılabilir.', d)
            self._ifade(d.deger)
        elif isinstance(d, ListLiteral):
            for oge in d.ogeler:
                self._ifade(oge)
        elif isinstance(d, (SetLiteral, TupleLiteral)):
            for oge in d.ogeler:
                self._ifade(oge)
        elif isinstance(d, DictionaryLiteral):
            for anahtar in d.anahtarlar:
                self._ifade(anahtar)
            for deger in d.degerler:
                if deger is not None:
                    self._ifade(deger)
        elif isinstance(d, ConditionalExpression):
            self._ifade(d.kosul)
            self._ifade(d.eger_dogruysa)
            self._ifade(d.degilse)
        elif isinstance(d, Lambda):
            self._lambda(d)
        elif isinstance(d, FString):
            for parca in d.parcalar:
                self._ifade(parca)
        elif isinstance(d, FStringIfadesi):
            if d.ifade is not None:
                self._ifade(d.ifade)
        elif isinstance(d, TemplateString):
            for parca in d.parcalar:
                self._ifade(parca)
        elif isinstance(d, (Starred, DoubleStarred)):
            self._ifade(d.deger)
        elif isinstance(d, NamedExpression):
            if d.deger is not None:
                self._ifade(d.deger)
            if d.hedef is not None:
                self._tanimla(d.hedef.ad, SembolTuru.DEGISKEN, d.hedef)
        elif isinstance(d, YieldExpression):
            self._uretec_isle(d, d.deger)
        elif isinstance(d, YieldFromExpression):
            self._uretec_isle(d, d.ifade)
        elif isinstance(d, IndexExpression):
            self._ifade(d.hedef)
            self._ifade(d.indeks)
        elif isinstance(d, Slice):
            for bolum in (d.alt, d.ust, d.adim):
                if bolum is not None:
                    self._ifade(bolum)
        elif isinstance(d, AttributeAccess):
            # Nitelik çözümlemesi çalışma zamanına bırakılır (dinamik köprü).
            self._ifade(d.hedef)
        elif isinstance(d, FunctionCall):
            self._ifade(d.fonksiyon)
            for arguman in d.argumanlar:
                self._ifade(arguman)
        elif isinstance(d, KeywordArgument):
            self._ifade(d.deger)
        elif isinstance(d, Decorator):
            self._ifade(d.ifade)
        else:
            self._hata(f"bilinmeyen ifade türü: {type(d).__name__}", d)


def analiz_et(program: Program) -> AnalizSonucu:
    """AST üzerinde anlamsal analiz yapar; kod yürütmez."""
    return Cozumleyici().analiz_et(program)


__all__ = ['AnalizSonucu', 'Cozumleyici', 'analiz_et']
