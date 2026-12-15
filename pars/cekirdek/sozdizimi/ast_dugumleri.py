"""PARS gölge AST düğümleri.

Düğüm sınıf adları 1.0.5 AST şartnamesindeki kanonik adlardır; alan
açıklamaları ve belgeler Türkçedir. Her düğüm kaynak konumunu taşır.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Optional, Tuple


@dataclass(frozen=True)
class Konum:
    """Kaynak aralığı; satır ve sütunlar 1 tabanlıdır."""

    satir: int
    sutun: int
    bitis_satiri: int
    bitis_sutun: int

    def __str__(self) -> str:
        return f'{self.satir}:{self.sutun}'


@dataclass
class Dugum:
    """Tüm AST düğümlerinin ortak tabanı."""

    konum: Konum


# ── Temel düğümler ───────────────────────────────────────────────────────

@dataclass
class Program(Dugum):
    """Bir kaynak dosyanın kök düğümü."""

    deyimler: List[Dugum] = field(default_factory=list)


@dataclass
class Block(Dugum):
    """Girintiyle belirlenmiş deyim bloğu."""

    deyimler: List[Dugum] = field(default_factory=list)


@dataclass
class ExpressionStatement(Dugum):
    """Değeri kullanılmayan ifade deyimi (ör. yaz(...))."""

    ifade: Dugum


@dataclass
class Assignment(Dugum):
    """`hedef = deger` ataması."""

    hedef: Dugum
    deger: Dugum


@dataclass
class AnnotatedAssignment(Dugum):
    """`hedef: anotasyon [= deger]` bildirimi."""

    hedef: Dugum
    anotasyon: Dugum
    deger: Optional[Dugum] = None


@dataclass
class Identifier(Dugum):
    """Değişken/fonksiyon adı."""

    ad: str


@dataclass
class Literal(Dugum):
    """Sabit değer: sayı, metin, doğru/yanlış, yok."""

    deger: Any


# ── Operatörler ──────────────────────────────────────────────────────────

@dataclass
class BinaryOperation(Dugum):
    """Aritmetik ikili işlem: + - * / %."""

    sol: Dugum
    operator: str
    sag: Dugum


@dataclass
class UnaryOperation(Dugum):
    """Tekli işlem: - veya değil."""

    operator: str
    operand: Dugum


@dataclass
class Comparison(Dugum):
    """Karşılaştırma: == != < > <= >= içindedir."""

    sol: Dugum
    operator: str
    sag: Dugum


@dataclass
class BooleanOperation(Dugum):
    """Mantıksal işlem: ve / veya."""

    sol: Dugum
    operator: str
    sag: Dugum


# ── Kontrol akışı ────────────────────────────────────────────────────────

@dataclass
class If(Dugum):
    """eğer / değilse."""

    kosul: Dugum
    govde: Block
    degilse_govde: Optional[Block] = None


@dataclass
class While(Dugum):
    """iken döngüsü."""

    kosul: Dugum
    govde: Block


@dataclass
class WithItem(Dugum):
    """`ile` içindeki tek bağlam yöneticisi: ifade [olarak hedef]."""

    ifade: Dugum
    hedef: Optional[Dugum] = None


@dataclass
class WithStatement(Dugum):
    """ile ...: bloğu."""

    ogeler: List[WithItem]
    govde: Block
    eszamansiz: bool = False


@dataclass
class AwaitExpression(Dugum):
    """bekle ifade: eşzamansız fonksiyonda bekleme."""

    deger: Dugum


@dataclass
class For(Dugum):
    """için ... içinde ... döngüsü."""

    degisken: Identifier
    yinelenebilir: Dugum
    govde: Block
    eszamansiz: bool = False


@dataclass
class Break(Dugum):
    """kır / kes."""


@dataclass
class Continue(Dugum):
    """devam_et / devam."""


@dataclass
class Return(Dugum):
    """döndür [ifade]."""

    deger: Optional[Dugum] = None


@dataclass
class Pass(Dugum):
    """geç: hiçbir şey yapmayan deyim."""


@dataclass
class Assert(Dugum):
    """iddia kosul[, mesaj]."""

    kosul: Dugum
    mesaj: Optional[Dugum] = None


@dataclass
class Delete(Dugum):
    """sil hedef[, hedef...]."""

    hedefler: List[Dugum] = field(default_factory=list)


@dataclass
class Global(Dugum):
    """genel ad[, ad...]: üst düzey değişkene bağlanma bildirimi."""

    adlar: List[str] = field(default_factory=list)


@dataclass
class Nonlocal(Dugum):
    """yerel_değil ad[, ad...]: üst fonksiyon değişkenine bağlanma bildirimi."""

    adlar: List[str] = field(default_factory=list)


@dataclass
class TryStatement(Dugum):
    """dene: gövde; hariç: işleyiciler; değilse: bloğu; sonunda: bloğu."""

    govde: Block
    isleyiciler: List['ExceptHandler'] = field(default_factory=list)
    degilse_govde: Optional[Block] = None
    sonunda_govde: Optional[Block] = None


@dataclass
class ExceptHandler(Dugum):
    """hariç [istisna] [olarak ad]: gövde. yildizli ise hariç*."""

    govde: Block
    istisna: Optional[Dugum] = None
    ad: Optional[str] = None
    yildizli: bool = False


@dataclass
class RaiseStatement(Dugum):
    """yükselt [istisna]."""

    istisna: Optional[Dugum] = None


@dataclass
class Import(Dugum):
    """içe_aktar modül [olarak takma]; adlar (modül, takma) çiftleridir."""

    adlar: List[Tuple[str, Optional[str]]] = field(default_factory=list)


@dataclass
class ImportFrom(Dugum):
    """den_aktar modül içe_aktar ad [olarak takma], ..."""

    modul: str = ''
    adlar: List[Tuple[str, Optional[str]]] = field(default_factory=list)


# ── Fonksiyonlar ─────────────────────────────────────────────────────────

@dataclass
class Parameter(Dugum):
    """Fonksiyon parametresi.

    tur: 'normal' | 'posonly' | 'kwonly' | 'varargs' (*args) | 'kwargs' (**kwargs)
    """

    ad: str
    tur: str = 'normal'
    varsayilan: Optional[Dugum] = None
    aciklama: Optional[Dugum] = None


@dataclass
class TipParametresi(Dugum):
    """Genel tip parametresi: [T], [T: Sınır], [T = Varsayılan], [*Ts], [**P]."""

    ad: str
    sinir: Optional[Dugum] = None
    varsayilan: Optional[Dugum] = None
    tur: str = 'normal'  # normal | varargs | kwargs
    varyans: str = 'değişmez'  # değişmez | kovaryant | kontravaryant


@dataclass
class TypeAlias(Dugum):
    """tip X[T] = ifade: tip takma adı bildirimi."""

    ad: str
    deger: Dugum
    tip_parametreleri: List[TipParametresi] = field(default_factory=list)


@dataclass
class Decorator(Dugum):
    """`@ifade` dekoratörü; ifade normal bir AST ifadesidir."""

    ifade: Dugum


@dataclass
class KeywordArgument(Dugum):
    """Çağrıda anahtar sözcüklü argüman: ad=deger."""

    ad: str
    deger: Dugum


@dataclass
class FunctionDefinition(Dugum):
    """fonksiyon ad(parametreler): gövde."""

    ad: str
    parametreler: List[Parameter]
    govde: Block
    dekoratorler: List[Decorator] = field(default_factory=list)
    donus_turu: Optional[Dugum] = None
    eszamansiz: bool = False
    tip_parametreleri: List[TipParametresi] = field(default_factory=list)


@dataclass
class ClassDefinition(Dugum):
    """sınıf Ad(Temel, ...): gövde."""

    ad: str
    temeller: List[Dugum]
    govde: Block
    dekoratorler: List[Decorator] = field(default_factory=list)
    anahtar_argumanlar: List[KeywordArgument] = field(default_factory=list)
    tip_parametreleri: List[TipParametresi] = field(default_factory=list)


@dataclass
class FunctionCall(Dugum):
    """Fonksiyon/metot çağrısı: ad(argümanlar) veya nesne.metot(...)."""

    fonksiyon: Dugum
    argumanlar: List[Dugum] = field(default_factory=list)


# ── Veri yapıları ────────────────────────────────────────────────────────

@dataclass
class ListLiteral(Dugum):
    """Liste sabiti: [1, 2, 3]."""

    ogeler: List[Dugum] = field(default_factory=list)


@dataclass
class DictionaryLiteral(Dugum):
    """Sözlük sabiti: {"a": 1}.

    `**a` açmaları anahtarlar listesinde `DoubleStarred`, degerler listesinde
    `None` olarak yer alır.
    """

    anahtarlar: List[Dugum] = field(default_factory=list)
    degerler: List[Optional[Dugum]] = field(default_factory=list)


@dataclass
class SetLiteral(Dugum):
    """Küme sabiti: {1, 2, 3} (boş küme için küme() çağrısı kullanılır)."""

    ogeler: List[Dugum] = field(default_factory=list)


@dataclass
class TupleLiteral(Dugum):
    """Demet sabiti: (), (1,), (1, 2)."""

    ogeler: List[Dugum] = field(default_factory=list)


@dataclass
class MatchStatement(Dugum):
    """eşleş konu: kalıp blokları."""

    konu: Dugum
    durumlar: List['MatchCase'] = field(default_factory=list)


@dataclass
class MatchCase(Dugum):
    """Tek bir `kalıp ... [eğer koruma]:` bloğu."""

    kalip: Dugum
    govde: Block
    koruma: Optional[Dugum] = None


@dataclass
class WildcardPattern(Dugum):
    """_ kalıbı: her şeyle eşleşir."""


@dataclass
class CapturePattern(Dugum):
    """Ad kalıbı: değeri ada bağlar."""

    ad: str


@dataclass
class LiteralPattern(Dugum):
    """Sabit kalıbı: 1, "a", doğru ..."""

    deger: Dugum


@dataclass
class ValuePattern(Dugum):
    """Değer kalıbı: noktalı ad (ör. Renk.KIRMIZI)."""

    ifade: Dugum


@dataclass
class SequencePattern(Dugum):
    """Dizi kalıbı: [a, b] veya (a, b)."""

    ogeler: List[Dugum] = field(default_factory=list)


@dataclass
class MappingPattern(Dugum):
    """Sözlük kalıbı: {"k": v, **kalan}."""

    anahtarlar: List[Dugum] = field(default_factory=list)
    degerler: List[Dugum] = field(default_factory=list)
    kalan: Optional[str] = None


@dataclass
class ClassPattern(Dugum):
    """Sınıf kalıbı: Sinif(x, y=kalip)."""

    sinif: Dugum
    pozisyonel: List[Dugum] = field(default_factory=list)
    anahtar_kelimeler: List['KeywordArgument'] = field(default_factory=list)


@dataclass
class OrPattern(Dugum):
    """Alternatif kalıp: a | b."""

    alternatifler: List[Dugum] = field(default_factory=list)


@dataclass
class AsPattern(Dugum):
    """Kalıb: kalıp olarak ad."""

    kalip: Dugum
    ad: str


@dataclass
class StarPattern(Dugum):
    """Dizi kalıbında *kalan (adsız * da olabilir)."""

    ad: Optional[str] = None


@dataclass
class ConditionalExpression(Dugum):
    """Koşullu ifade: `doğru eğer koşul değilse yanlış` (Python: A if C else B)."""

    kosul: Dugum
    eger_dogruysa: Dugum
    degilse: Dugum


@dataclass
class Lambda(Dugum):
    """Anonim fonksiyon: lambda x, y: ifade."""

    parametreler: List[Parameter] = field(default_factory=list)
    govde: Optional[Dugum] = None


@dataclass
class ChainedAssignment(Dugum):
    """Zincirleme atama: a = b = deger (hedefler soldan sağa)."""

    hedefler: List[Dugum] = field(default_factory=list)
    deger: Optional[Dugum] = None


@dataclass
class FString(Dugum):
    """F-dizesi: f"Merhaba {isim}". Parçalar Literal veya FStringIfadesi'dir."""

    parcalar: List[Dugum] = field(default_factory=list)


@dataclass
class FStringIfadesi(Dugum):
    """F-dizesi içindeki {ifade!dönüşüm:biçim} parçası."""

    ifade: Optional[Dugum] = None
    donusum: str = ''
    bicim: str = ''


@dataclass
class TemplateString(Dugum):
    """Şablon dizesi: ş"Merhaba {isim}" (parçalar Literal veya FStringIfadesi)."""

    parcalar: List[Dugum] = field(default_factory=list)


@dataclass
class Starred(Dugum):
    """*ifade açma: çağrı argümanı ya da liste/demet/küme öğesi."""

    deger: Dugum


@dataclass
class DoubleStarred(Dugum):
    """**ifade açma: çağrı argümanı."""

    deger: Dugum


@dataclass
class NamedExpression(Dugum):
    """Walrus operatörü: `(hedef := deger)`."""

    hedef: Optional[Identifier] = None
    deger: Optional[Dugum] = None


@dataclass
class YieldExpression(Dugum):
    """ver [ifade]: üreteçte değer üretir."""

    deger: Optional[Dugum] = None


@dataclass
class YieldFromExpression(Dugum):
    """ver içinden ifade / verden ifade: alt yinelenebilirden üretir."""

    ifade: Dugum


@dataclass
class IndexExpression(Dugum):
    """İndeks erişimi: hedef[indeks]."""

    hedef: Dugum
    indeks: Dugum


@dataclass
class Slice(Dugum):
    """Dilim ifadesi: alt[:ust[:adım]] (her parça isteğe bağlı)."""

    alt: Optional[Dugum] = None
    ust: Optional[Dugum] = None
    adim: Optional[Dugum] = None


@dataclass
class AttributeAccess(Dugum):
    """Nitelik erişimi: hedef.nitelik."""

    hedef: Dugum
    nitelik: str


__all__ = [
    'Konum',
    'Dugum',
    'Program',
    'Block',
    'ExpressionStatement',
    'Assignment',
    'AnnotatedAssignment',
    'Identifier',
    'Literal',
    'BinaryOperation',
    'UnaryOperation',
    'Comparison',
    'BooleanOperation',
    'If',
    'While',
    'WithItem',
    'WithStatement',
    'AwaitExpression',
    'For',
    'Break',
    'Continue',
    'Return',
    'Pass',
    'Assert',
    'Delete',
    'Global',
    'Nonlocal',
    'TryStatement',
    'ExceptHandler',
    'RaiseStatement',
    'Import',
    'ImportFrom',
    'Parameter',
    'TipParametresi',
    'TypeAlias',
    'Decorator',
    'KeywordArgument',
    'FunctionDefinition',
    'ClassDefinition',
    'FunctionCall',
    'ListLiteral',
    'DictionaryLiteral',
    'SetLiteral',
    'TupleLiteral',
    'MatchStatement',
    'MatchCase',
    'WildcardPattern',
    'CapturePattern',
    'LiteralPattern',
    'ValuePattern',
    'SequencePattern',
    'MappingPattern',
    'ClassPattern',
    'OrPattern',
    'AsPattern',
    'StarPattern',
    'ConditionalExpression',
    'Lambda',
    'ChainedAssignment',
    'FString',
    'FStringIfadesi',
    'TemplateString',
    'Starred',
    'DoubleStarred',
    'NamedExpression',
    'YieldExpression',
    'YieldFromExpression',
    'IndexExpression',
    'Slice',
    'AttributeAccess',
]
