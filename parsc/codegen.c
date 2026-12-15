/*
 * parsc codegen: AST'yi temiz bir C11 programina cevirir.
 *
 * Degerler tek bir yardimci tiple temsil edilir (tam / ondalik / metin / liste).
 * Boylece yaz(42) "42" basar, yaz(42.0) ise "42.0" basar.
 * Turkce tanimlayicilar ASCII guvenli adlara eslenir; cakisma olursa
 * son ek eklenir (or. v_x, v_x_2).
 *
 * Kullanicinin fonksiyonlari main() ustunde uretilir; ozyineleme icin
 * once ileri bildirimler (prototype) yazilir.
 */
#include "codegen.h"

#include <stdlib.h>
#include <string.h>

#define EN_FAZLA_DEGISKEN 4096
#define EN_FAZLA_FONKSIYON 1024
#define HAM_AD_UZUNLUGU 96
#define ASCII_AD_UZUNLUGU 128
/* AST ozyineleme siniri: cok derin ifadelerde yigin tasmasini onler. */
#define EN_FAZLA_URETIM_DERINLIGI 4096

static void *bellek_ayir(size_t boyut)
{
    void *alan = calloc(1, boyut);

    if (alan == NULL) {
        fprintf(stderr, "parsc: bellek yetersiz\n");
        exit(1);
    }
    return alan;
}

typedef struct {
    const char *turkce;
    char ascii[ASCII_AD_UZUNLUGU];
} Degisken;

typedef struct {
    Degisken ogeler[EN_FAZLA_DEGISKEN];
    size_t adet;
} DegiskenTablosu;

typedef struct {
    const char *turkce;
    char ascii[ASCII_AD_UZUNLUGU];
    size_t parametre_sayisi;
    const Dugum *tanim;
} Fonksiyon;

typedef struct {
    Fonksiyon ogeler[EN_FAZLA_FONKSIYON];
    size_t adet;
} FonksiyonTablosu;

/* Uretim sirasinda tasinan baglam: kapsamlar, cikti akimi ve hata. */
typedef struct {
    DegiskenTablosu *genel;      /* en ust duzey degiskenler */
    DegiskenTablosu *yerel;      /* fonksiyon ici degiskenler (main'de NULL) */
    FonksiyonTablosu *fonksiyonlar;
    int fonksiyon_icinde;
    int dongu_derinligi;   /* ic ice dongu sayisi: kir/devam icin */
    int sayac;             /* dongu ic degiskenlerine benzersiz ad */
    int derinlik;          /* AST ozyineleme derinligi */
    FILE *cikti;
    Hata *hata;
} Uretim;
static const char *const ON_BOLUM =
    "#include <stdio.h>\n"
    "#include <stdlib.h>\n"
    "#include <string.h>\n"
    "\n"
    "/* parsc tarafindan uretilen yardimci deger turu. */\n"
    "typedef struct Liste Liste;\n"
    "\n"
    "typedef struct {\n"
    "    int tur; /* 0: tam, 1: ondalik, 2: metin, 3: liste, 4: sozluk, 5: kume */\n"
    "    long long tam_deger;\n"
    "    double ondalik_deger;\n"
    "    const char *metin_deger;\n"
    "    Liste *liste_deger;\n"
    "} Deger;\n"
    "\n"
    "struct Liste {\n"
    "    Deger *ogeler;\n"
    "    size_t adet;\n"
    "    size_t kapasite;\n"
    "};\n"
    "\n"
    "static Liste **AyrilanListeler = NULL;\n"
    "static size_t AyrilanListeSayisi = 0;\n"
    "static size_t AyrilanListeKapasitesi = 0;\n"
    "static char **AyrilanMetinler = NULL;\n"
    "static size_t AyrilanMetinSayisi = 0;\n"
    "static size_t AyrilanMetinKapasitesi = 0;\n"
    "\n"
    "static inline Deger Tam(long long v)\n"
    "{\n"
    "    Deger d;\n"
    "    d.tur = 0;\n"
    "    d.tam_deger = v;\n"
    "    d.ondalik_deger = (double)v;\n"
    "    d.metin_deger = NULL;\n"
    "    d.liste_deger = NULL;\n"
    "    return d;\n"
    "}\n"
    "\n"
    "static inline Deger Ondalik(double v)\n"
    "{\n"
    "    Deger d;\n"
    "    d.tur = 1;\n"
    "    d.tam_deger = (long long)v;\n"
    "    d.ondalik_deger = v;\n"
    "    d.metin_deger = NULL;\n"
    "    d.liste_deger = NULL;\n"
    "    return d;\n"
    "}\n"
    "\n"
    "static inline Deger Metin(const char *v)\n"
    "{\n"
    "    Deger d;\n"
    "    d.tur = 2;\n"
    "    d.tam_deger = 0;\n"
    "    d.ondalik_deger = 0.0;\n"
    "    d.metin_deger = v;\n"
    "    d.liste_deger = NULL;\n"
    "    return d;\n"
    "}\n"
    "\n"
    "static inline Deger ListeDeger(Liste *l)\n"
    "{\n"
    "    Deger d;\n"
    "    d.tur = 3;\n"
    "    d.tam_deger = (long long)l->adet;\n"
    "    d.ondalik_deger = 0.0;\n"
    "    d.metin_deger = NULL;\n"
    "    d.liste_deger = l;\n"
    "    return d;\n"
    "}\n"
    "\n"
    "static inline int Dogru(Deger d)\n"
    "{\n"
    "    if (d.tur == 2)\n"
    "        return d.metin_deger != NULL && d.metin_deger[0] != '\\0';\n"
    "    if (d.tur == 3)\n"
    "        return d.liste_deger != NULL && d.liste_deger->adet > 0;\n"
    "    if (d.tur == 4 || d.tur == 5)\n"
    "        return d.liste_deger != NULL && d.liste_deger->adet > 0;\n"
    "    if (d.tur == 0)\n"
    "        return d.tam_deger != 0;\n"
    "    return d.ondalik_deger != 0.0;\n"
    "}\n"
    "\n"
    "static inline void YazDerinlik(Deger d, int derinlik)\n"
    "{\n"
    "    if (derinlik > 256) {\n"
    "        fprintf(stderr, \"parsc hatası: iç içe liste çok derin (en fazla 256 düzey)\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    if (d.tur == 2) {\n"
    "        printf(\"%s\", d.metin_deger);\n"
    "    } else if (d.tur == 3) {\n"
    "        size_t i;\n"
    "        printf(\"[\");\n"
    "        for (i = 0; i < d.liste_deger->adet; i++) {\n"
    "            if (i > 0)\n"
    "                printf(\", \");\n"
    "            YazDerinlik(d.liste_deger->ogeler[i], derinlik + 1);\n"
    "        }\n"
    "        printf(\"]\");\n"
    "    } else if (d.tur == 4) {\n"
    "        size_t i;\n"
    "        printf(\"{\");\n"
    "        for (i = 0; i < d.liste_deger->adet; i++) {\n"
    "            Liste *cift = d.liste_deger->ogeler[i].liste_deger;\n"
    "            if (i > 0)\n"
    "                printf(\", \");\n"
    "            YazDerinlik(cift->ogeler[0], derinlik + 1);\n"
    "            printf(\": \");\n"
    "            YazDerinlik(cift->ogeler[1], derinlik + 1);\n"
    "        }\n"
    "        printf(\"}\");\n"
    "    } else if (d.tur == 5) {\n"
    "        size_t i;\n"
    "        printf(\"{\");\n"
    "        for (i = 0; i < d.liste_deger->adet; i++) {\n"
    "            if (i > 0)\n"
    "                printf(\", \");\n"
    "            YazDerinlik(d.liste_deger->ogeler[i], derinlik + 1);\n"
    "        }\n"
    "        printf(\"}\");\n"
    "    } else if (d.tur == 0) {\n"
    "        printf(\"%lld\", d.tam_deger);\n"
    "    } else {\n"
    "        char tampon[128];\n"
    "        int uzunluk = snprintf(tampon, sizeof tampon, \"%g\", d.ondalik_deger);\n"
    "        if (uzunluk < 0)\n"
    "            return;\n"
    "        if (strchr(tampon, '.') == NULL && strchr(tampon, 'e') == NULL &&\n"
    "            strchr(tampon, 'E') == NULL)\n"
    "            printf(\"%s.0\", tampon);\n"
    "        else\n"
    "            printf(\"%s\", tampon);\n"
    "    }\n"
    "}\n"
    "\n"
    "static inline void Yaz(Deger d)\n"
    "{\n"
    "    YazDerinlik(d, 0);\n"
    "}\n"
    "\n"
    "static inline void SayiBekle(Deger d)\n"
    "{\n"
    "    if (d.tur == 2) {\n"
    "        fprintf(stderr, \"parsc hatası: metin ile aritmetik işlem yapılamaz\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    if (d.tur == 3) {\n"
    "        fprintf(stderr, \"parsc hatası: liste ile aritmetik işlem yapılamaz\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    if (d.tur == 4 || d.tur == 5) {\n"
    "        fprintf(stderr, \"parsc hatası: sözlük/küme ile aritmetik işlem yapılamaz\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "}\n"
    "\n"
    "static inline const char *MetinSahiplen(char *m);\n"
    "\n"
    "static inline Deger Ekle(Deger a, Deger b)\n"
    "{\n"
    "    if (a.tur == 2 && b.tur == 2) {\n"
    "        size_t uzunluk = strlen(a.metin_deger) + strlen(b.metin_deger) + 1;\n"
    "        char *sonuc = (char *)malloc(uzunluk);\n"
    "        if (sonuc == NULL) {\n"
    "            fprintf(stderr, \"parsc hatası: bellek yetersiz\\n\");\n"
    "            exit(1);\n"
    "        }\n"
    "        strcpy(sonuc, a.metin_deger);\n"
    "        strcat(sonuc, b.metin_deger);\n"
    "        return Metin(MetinSahiplen(sonuc));\n"
    "    }\n"
    "    SayiBekle(a);\n"
    "    SayiBekle(b);\n"
    "    if (a.tur == 0 && b.tur == 0)\n"
    "        return Tam(a.tam_deger + b.tam_deger);\n"
    "    return Ondalik(a.ondalik_deger + b.ondalik_deger);\n"
    "}\n"
    "\n"
    "static inline Deger Cikar(Deger a, Deger b)\n"
    "{\n"
    "    SayiBekle(a);\n"
    "    SayiBekle(b);\n"
    "    if (a.tur == 0 && b.tur == 0)\n"
    "        return Tam(a.tam_deger - b.tam_deger);\n"
    "    return Ondalik(a.ondalik_deger - b.ondalik_deger);\n"
    "}\n"
    "\n"
    "static inline Deger Carp(Deger a, Deger b)\n"
    "{\n"
    "    SayiBekle(a);\n"
    "    SayiBekle(b);\n"
    "    if (a.tur == 0 && b.tur == 0)\n"
    "        return Tam(a.tam_deger * b.tam_deger);\n"
    "    return Ondalik(a.ondalik_deger * b.ondalik_deger);\n"
    "}\n"
    "\n"
    "static inline Deger Bol(Deger a, Deger b)\n"
    "{\n"
    "    SayiBekle(a);\n"
    "    SayiBekle(b);\n"
    "    if ((b.tur == 0 && b.tam_deger == 0) || (b.tur == 1 && b.ondalik_deger == 0.0)) {\n"
    "        fprintf(stderr, \"parsc hatası: sıfıra bölme\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    return Ondalik(a.ondalik_deger / b.ondalik_deger);\n"
    "}\n"
    "\n"
    "/* Python uyumlu ondalik kalan; libm (fmod) gerektirmez. */\n"
    "static inline double OndalikKalan(double a, double b)\n"
    "{\n"
    "    double m, k, sonuc;\n"
    "    if (a != a)\n"
    "        return a;\n"
    "    if (b != b)\n"
    "        return b;\n"
    "    m = b < 0.0 ? -b : b;\n"
    "    k = a < 0.0 ? -a : a;\n"
    "    if (m == 0.0)\n"
    "        return 0.0;\n"
    "    if (k - k != 0.0)\n"
    "        return a - a; /* sonsuz girdi: NaN */\n"
    "    if (k >= m) {\n"
    "        double d = m;\n"
    "        while (d <= k / 2.0)\n"
    "            d *= 2.0;\n"
    "        while (d >= m) {\n"
    "            if (k >= d)\n"
    "                k -= d;\n"
    "            d /= 2.0;\n"
    "        }\n"
    "    }\n"
    "    sonuc = a < 0.0 ? -k : k;\n"
    "    if (sonuc != 0.0 && ((sonuc < 0.0) != (b < 0.0)))\n"
    "        sonuc += b;\n"
    "    if (sonuc == 0.0)\n"
    "        sonuc = b < 0.0 ? -0.0 : 0.0; /* Python: sifir kalanin isareti bolenden */\n"
    "    return sonuc;\n"
    "}\n"
    "\n"
    "static inline Deger Mod(Deger a, Deger b)\n"
    "{\n"
    "    SayiBekle(a);\n"
    "    SayiBekle(b);\n"
    "    if ((b.tur == 0 && b.tam_deger == 0) || (b.tur == 1 && b.ondalik_deger == 0.0)) {\n"
    "        fprintf(stderr, \"parsc hatası: sıfıra bölme\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    if (a.tur == 0 && b.tur == 0) {\n"
    "        long long kalan;\n"
    "        if (b.tam_deger == -1)\n"
    "            return Tam(0); /* LLONG_MIN % -1 tanimsiz davranis olurdu */\n"
    "        kalan = a.tam_deger % b.tam_deger;\n"
    "        if (kalan != 0 && ((kalan < 0) != (b.tam_deger < 0)))\n"
    "            kalan += b.tam_deger; /* Python: sonuc bolenin isaretini alir */\n"
    "        return Tam(kalan);\n"
    "    }\n"
    "    return Ondalik(OndalikKalan(a.tur == 0 ? (double)a.tam_deger : a.ondalik_deger,\n"
    "                                b.tur == 0 ? (double)b.tam_deger : b.ondalik_deger));\n"
    "}\n"
    "\n"
    "static inline Deger Eksi(Deger a)\n"
    "{\n"
    "    SayiBekle(a);\n"
    "    if (a.tur == 0)\n"
    "        return Tam(-a.tam_deger);\n"
    "    return Ondalik(-a.ondalik_deger);\n"
    "}\n"
    "\n"
    "static inline int Karsilastir(Deger a, Deger b)\n"
    "{\n"
    "    if (a.tur == 3 || b.tur == 3) {\n"
    "        fprintf(stderr, \"parsc hatası: listeler karşılaştırılamaz\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    if (a.tur == 2 || b.tur == 2) {\n"
    "        if (a.tur != 2 || b.tur != 2) {\n"
    "            fprintf(stderr, \"parsc hatası: metin ve sayı karşılaştırılamaz\\n\");\n"
    "            exit(1);\n"
    "        }\n"
    "        return strcmp(a.metin_deger, b.metin_deger);\n"
    "    }\n"
    "    if (a.tur == 0 && b.tur == 0) {\n"
    "        if (a.tam_deger < b.tam_deger)\n"
    "            return -1;\n"
    "        if (a.tam_deger > b.tam_deger)\n"
    "            return 1;\n"
    "        return 0;\n"
    "    }\n"
    "    if (a.ondalik_deger < b.ondalik_deger)\n"
    "        return -1;\n"
    "    if (a.ondalik_deger > b.ondalik_deger)\n"
    "        return 1;\n"
    "    return 0;\n"
    "}\n"
    "\n"
    "static inline Deger Esit(Deger a, Deger b) { return Tam(Karsilastir(a, b) == 0); }\n"
    "static inline Deger EsitDegil(Deger a, Deger b) { return Tam(Karsilastir(a, b) != 0); }\n"
    "static inline Deger Kucuk(Deger a, Deger b) { return Tam(Karsilastir(a, b) < 0); }\n"
    "static inline Deger Buyuk(Deger a, Deger b) { return Tam(Karsilastir(a, b) > 0); }\n"
    "static inline Deger KucukEsit(Deger a, Deger b) { return Tam(Karsilastir(a, b) <= 0); }\n"
    "static inline Deger BuyukEsit(Deger a, Deger b) { return Tam(Karsilastir(a, b) >= 0); }\n"
    "\n"
    "static inline Liste *ListeOlustur(void)\n"
    "{\n"
    "    Liste *l = (Liste *)malloc(sizeof *l);\n"
    "    if (l == NULL) {\n"
    "        fprintf(stderr, \"parsc hatası: bellek yetersiz\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    l->ogeler = NULL;\n"
    "    l->adet = 0;\n"
    "    l->kapasite = 0;\n"
    "    if (AyrilanListeSayisi == AyrilanListeKapasitesi) {\n"
    "        size_t yeni = AyrilanListeKapasitesi == 0 ? 16 : AyrilanListeKapasitesi * 2;\n"
    "        Liste **yeni_listeler = (Liste **)realloc(AyrilanListeler, yeni * sizeof *yeni_listeler);\n"
    "        if (yeni_listeler == NULL) {\n"
    "            fprintf(stderr, \"parsc hatası: bellek yetersiz\\n\");\n"
    "            exit(1);\n"
    "        }\n"
    "        AyrilanListeler = yeni_listeler;\n"
    "        AyrilanListeKapasitesi = yeni;\n"
    "    }\n"
    "    AyrilanListeler[AyrilanListeSayisi++] = l;\n"
    "    return l;\n"
    "}\n"
    "\n"
    "static inline void ListeEkle(Liste *l, Deger d)\n"
    "{\n"
    "    if (l->adet == l->kapasite) {\n"
    "        size_t yeni = l->kapasite == 0 ? 8 : l->kapasite * 2;\n"
    "        Deger *yeni_ogeler = (Deger *)realloc(l->ogeler, yeni * sizeof *yeni_ogeler);\n"
    "        if (yeni_ogeler == NULL) {\n"
    "            fprintf(stderr, \"parsc hatası: bellek yetersiz\\n\");\n"
    "            exit(1);\n"
    "        }\n"
    "        l->ogeler = yeni_ogeler;\n"
    "        l->kapasite = yeni;\n"
    "    }\n"
    "    l->ogeler[l->adet++] = d;\n"
    "}\n"
    "\n"
    "static inline Deger ListeYap(int adet, const Deger *ogeler)\n"
    "{\n"
    "    Liste *l = ListeOlustur();\n"
    "    int i;\n"
    "    for (i = 0; i < adet; i++)\n"
    "        ListeEkle(l, ogeler[i]);\n"
    "    return ListeDeger(l);\n"
    "}\n"
    "\n"
    "/* aralık(n), aralık(başlangıç, bitiş) ya da aralık(başlangıç, bitiş, adım):\n"
    "   Python range gibi; bitiş hariç. Adım tam sayı olmalıdır. */\n"
    "static inline long long AralikTam(Deger d, const char *ad)\n"
    "{\n"
    "    double v;\n"
    "    if (d.tur == 0)\n"
    "        return d.tam_deger;\n"
    "    v = d.ondalik_deger;\n"
    "    if (v != v || v < -9223372036854775808.0 || v >= 9223372036854775808.0 ||\n"
    "        v != (double)(long long)v) {\n"
    "        fprintf(stderr, \"parsc hatası: aralık() tam sayı parametre bekliyor (%s = %g)\\n\", ad, v);\n"
    "        exit(1);\n"
    "    }\n"
    "    return (long long)v;\n"
    "}\n"
    "\n"
    "static inline Deger Aralik(Deger baslangic, Deger bitis, Deger adim)\n"
    "{\n"
    "    long long ilk, son, artim, i;\n"
    "    Liste *l;\n"
    "    SayiBekle(baslangic);\n"
    "    SayiBekle(bitis);\n"
    "    SayiBekle(adim);\n"
    "    ilk = AralikTam(baslangic, \"başlangıç\");\n"
    "    son = AralikTam(bitis, \"bitiş\");\n"
    "    artim = AralikTam(adim, \"adım\");\n"
    "    if (artim == 0) {\n"
    "        fprintf(stderr, \"parsc hatası: aralık adımı 0 olamaz\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    l = ListeOlustur();\n"
    "    if (artim > 0) {\n"
    "        for (i = ilk; i < son; i += artim)\n"
    "            ListeEkle(l, Tam(i));\n"
    "    } else {\n"
    "        for (i = ilk; i > son; i += artim)\n"
    "            ListeEkle(l, Tam(i));\n"
    "    }\n"
    "    return ListeDeger(l);\n"
    "}\n"
    "\n"
    "static inline Liste *Yinelenebilir(Deger d)\n"
    "{\n"
    "    if (d.tur == 4) {\n"
    "        Liste *anahtarlar = ListeOlustur();\n"
    "        size_t i;\n"
    "        for (i = 0; i < d.liste_deger->adet; i++)\n"
    "            ListeEkle(anahtarlar, d.liste_deger->ogeler[i].liste_deger->ogeler[0]);\n"
    "        return anahtarlar;\n"
    "    }\n"
    "    if (d.tur != 3 && d.tur != 5) {\n"
    "        fprintf(stderr, \"parsc hatası: yalnızca liste, sözlük ve kümeler üzerinde yinelenebilir\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    return d.liste_deger;\n"
    "}\n"
    "\n"
    "static inline int DegerEsit(Deger a, Deger b)\n"
    "{\n"
    "    if (a.tur != b.tur) {\n"
    "        if ((a.tur == 0 || a.tur == 1) && (b.tur == 0 || b.tur == 1)) {\n"
    "            double x = a.tur == 0 ? (double)a.tam_deger : a.ondalik_deger;\n"
    "            double y = b.tur == 0 ? (double)b.tam_deger : b.ondalik_deger;\n"
    "            return x == y;\n"
    "        }\n"
    "        return 0;\n"
    "    }\n"
    "    if (a.tur == 0)\n"
    "        return a.tam_deger == b.tam_deger;\n"
    "    if (a.tur == 1)\n"
    "        return a.ondalik_deger == b.ondalik_deger;\n"
    "    if (a.tur == 2)\n"
    "        return a.metin_deger != NULL && b.metin_deger != NULL &&\n"
    "               strcmp(a.metin_deger, b.metin_deger) == 0;\n"
    "    return a.liste_deger == b.liste_deger;\n"
    "}\n"
    "\n"
    "static inline void KumeEkle(Liste *l, Deger oge)\n"
    "{\n"
    "    size_t i;\n"
    "    for (i = 0; i < l->adet; i++)\n"
    "        if (DegerEsit(l->ogeler[i], oge))\n"
    "            return;\n"
    "    ListeEkle(l, oge);\n"
    "}\n"
    "\n"
    "static inline Deger SozlukAl(Deger sozluk, Deger anahtar)\n"
    "{\n"
    "    size_t i;\n"
    "    for (i = 0; i < sozluk.liste_deger->adet; i++) {\n"
    "        Liste *cift = sozluk.liste_deger->ogeler[i].liste_deger;\n"
    "        if (DegerEsit(cift->ogeler[0], anahtar))\n"
    "            return cift->ogeler[1];\n"
    "    }\n"
    "    fprintf(stderr, \"parsc hatası: sözlükte anahtar bulunamadı\\n\");\n"
    "    exit(1);\n"
    "}\n"
    "\n"
    "static inline Deger SozlukYap(int adet, const Deger *ogeler)\n"
    "{\n"
    "    Liste *l = ListeOlustur();\n"
    "    Deger d;\n"
    "    int i;\n"
    "    for (i = 0; i < adet; i++) {\n"
    "        Liste *cift = ListeOlustur();\n"
    "        ListeEkle(cift, ogeler[2 * i]);\n"
    "        ListeEkle(cift, ogeler[2 * i + 1]);\n"
    "        ListeEkle(l, ListeDeger(cift));\n"
    "    }\n"
    "    d = ListeDeger(l);\n"
    "    d.tur = 4;\n"
    "    return d;\n"
    "}\n"
    "\n"
    "static inline Deger KumeYap(int adet, const Deger *ogeler)\n"
    "{\n"
    "    Liste *l = ListeOlustur();\n"
    "    Deger d;\n"
    "    int i;\n"
    "    for (i = 0; i < adet; i++)\n"
    "        KumeEkle(l, ogeler[i]);\n"
    "    d = ListeDeger(l);\n"
    "    d.tur = 5;\n"
    "    return d;\n"
    "}\n"
    "\n"
    "static inline void EkleYontem(Deger hedef, Deger oge)\n"
    "{\n"
    "    if (hedef.tur == 5) {\n"
    "        KumeEkle(hedef.liste_deger, oge);\n"
    "        return;\n"
    "    }\n"
    "    if (hedef.tur != 3) {\n"
    "        fprintf(stderr, \"parsc hatası: 'ekle' yalnızca liste ve kümelerde kullanılabilir\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    ListeEkle(hedef.liste_deger, oge);\n"
    "}\n"
    "\n"
    "static inline Deger IndeksAl(Deger hedef, Deger indeks)\n"
    "{\n"
    "    long long i;\n"
    "    if (hedef.tur == 4)\n"
    "        return SozlukAl(hedef, indeks);\n"
    "    if (hedef.tur == 5) {\n"
    "        fprintf(stderr, \"parsc hatası: küme indekslenemez\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    if (hedef.tur != 3) {\n"
    "        fprintf(stderr, \"parsc hatası: indeksleme yalnızca listelerde ve sözlüklerde yapılabilir\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    if (indeks.tur == 2 || indeks.tur == 3) {\n"
    "        fprintf(stderr, \"parsc hatası: liste indeksi sayı olmalıdır\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    i = indeks.tur == 0 ? indeks.tam_deger : (long long)indeks.ondalik_deger;\n"
    "    if (i < 0)\n"
    "        i += (long long)hedef.liste_deger->adet;\n"
    "    if (i < 0 || (size_t)i >= hedef.liste_deger->adet) {\n"
    "        fprintf(stderr, \"parsc hatası: liste indeksi sınır dışında (%lld)\\n\", i);\n"
    "        exit(1);\n"
    "    }\n"
    "    return hedef.liste_deger->ogeler[i];\n"
    "}\n"
    "\n"
    "static inline long long MetinUzunlugu(const char *m)\n"
    "{\n"
    "    long long sayi = 0;\n"
    "    const unsigned char *p = (const unsigned char *)m;\n"
    "    while (*p != '\\0') {\n"
    "        if ((*p & 0xC0) != 0x80)\n"
    "            sayi++;\n"
    "        p++;\n"
    "    }\n"
    "    return sayi;\n"
    "}\n"
    "\n"
    "static inline Deger Uzunluk(Deger d)\n"
    "{\n"
    "    if (d.tur == 2)\n"
    "        return Tam(MetinUzunlugu(d.metin_deger));\n"
    "    if (d.tur == 4 || d.tur == 5)\n"
    "        return Tam((long long)d.liste_deger->adet);\n"
    "    if (d.tur != 3) {\n"
    "        fprintf(stderr, \"parsc hatası: uzunluk yalnızca metin ve listelerde kullanılabilir\\n\");\n"
    "        exit(1);\n"
    "    }\n"
    "    return Tam((long long)d.liste_deger->adet);\n"
    "}\n"
    "\n"
    "static inline const char *MetinSahiplen(char *m)\n"
    "{\n"
    "    if (AyrilanMetinSayisi == AyrilanMetinKapasitesi) {\n"
    "        size_t yeni = AyrilanMetinKapasitesi == 0 ? 16 : AyrilanMetinKapasitesi * 2;\n"
    "        char **yeni_metinler = (char **)realloc(AyrilanMetinler, yeni * sizeof *yeni_metinler);\n"
    "        if (yeni_metinler == NULL) {\n"
    "            fprintf(stderr, \"parsc hatası: bellek yetersiz\\n\");\n"
    "            exit(1);\n"
    "        }\n"
    "        AyrilanMetinler = yeni_metinler;\n"
    "        AyrilanMetinKapasitesi = yeni;\n"
    "    }\n"
    "    AyrilanMetinler[AyrilanMetinSayisi++] = m;\n"
    "    return m;\n"
    "}\n"
    "\n"
    "static inline void Temizle(void)\n"
    "{\n"
    "    size_t i;\n"
    "    for (i = 0; i < AyrilanListeSayisi; i++) {\n"
    "        free(AyrilanListeler[i]->ogeler);\n"
    "        free(AyrilanListeler[i]);\n"
    "    }\n"
    "    free(AyrilanListeler);\n"
    "    AyrilanListeler = NULL;\n"
    "    AyrilanListeSayisi = 0;\n"
    "    AyrilanListeKapasitesi = 0;\n"
    "    for (i = 0; i < AyrilanMetinSayisi; i++)\n"
    "        free(AyrilanMetinler[i]);\n"
    "    free(AyrilanMetinler);\n"
    "    AyrilanMetinler = NULL;\n"
    "    AyrilanMetinSayisi = 0;\n"
    "    AyrilanMetinKapasitesi = 0;\n"
    "}\n"
    "\n";
static void girinti_yaz(FILE *cikti, int derinlik)
{
    int i;

    for (i = 0; i < derinlik; i++) {
        fputs("    ", cikti);
    }
}

/*
 * Turkce karakterleri ASCII karsiliklarina cevirir:
 * i -> i, s -> s, g -> g, u -> u, o -> o, c -> c (buyuk harfler korunur).
 * Baska ASCII disi baytlar '_' olur.
 */
static int turkce_harf_esle(const unsigned char *p, char *ascii)
{
    if (p[0] == 0xC3) {
        switch (p[1]) {
        case 0xA7: *ascii = 'c'; return 2; /* c */
        case 0x87: *ascii = 'C'; return 2; /* C */
        case 0xB6: *ascii = 'o'; return 2; /* o */
        case 0x96: *ascii = 'O'; return 2; /* O */
        case 0xBC: *ascii = 'u'; return 2; /* u */
        case 0x9C: *ascii = 'U'; return 2; /* U */
        default: return 0;
        }
    }
    if (p[0] == 0xC4) {
        switch (p[1]) {
        case 0x9F: *ascii = 'g'; return 2; /* g */
        case 0x9E: *ascii = 'G'; return 2; /* G */
        case 0xB1: *ascii = 'i'; return 2; /* i (noktasiz) */
        case 0xB0: *ascii = 'I'; return 2; /* I (noktali) */
        default: return 0;
        }
    }
    if (p[0] == 0xC5) {
        switch (p[1]) {
        case 0x9F: *ascii = 's'; return 2; /* s */
        case 0x9E: *ascii = 'S'; return 2; /* S */
        default: return 0;
        }
    }
    return 0;
}

static void ascii_ada_cevir(const char *girdi, char *cikti, size_t boyut)
{
    const unsigned char *p = (const unsigned char *)girdi;
    size_t i = 0;
    size_t j = 0;

    while (p[i] != '\0' && j + 1 < boyut) {
        char ascii;
        int uzunluk = turkce_harf_esle(p + i, &ascii);

        if (uzunluk > 0) {
            cikti[j++] = ascii;
            i += (size_t)uzunluk;
        } else if (p[i] < 0x80) {
            unsigned char c = p[i];

            if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
                (c >= '0' && c <= '9') || c == '_') {
                cikti[j++] = (char)c;
            } else {
                cikti[j++] = '_';
            }
            i++;
        } else {
            cikti[j++] = '_';
            i++;
        }
    }
    cikti[j] = '\0';

    if (j == 0) {
        snprintf(cikti, boyut, "degisken");
    } else if (cikti[0] >= '0' && cikti[0] <= '9') {
        size_t uzunluk = strlen(cikti);

        if (uzunluk + 3 <= boyut) {
            memmove(cikti + 2, cikti, uzunluk + 1);
            cikti[0] = 'd';
            cikti[1] = '_';
        }
    }
}

static Degisken *degisken_bul(DegiskenTablosu *tablo, const char *ad)
{
    size_t i;

    for (i = 0; i < tablo->adet; i++) {
        if (strcmp(tablo->ogeler[i].turkce, ad) == 0) {
            return &tablo->ogeler[i];
        }
    }
    return NULL;
}

static int ascii_ad_kullaniliyor(const DegiskenTablosu *tablo, const char *ascii)
{
    size_t i;

    for (i = 0; i < tablo->adet; i++) {
        if (strcmp(tablo->ogeler[i].ascii, ascii) == 0) {
            return 1;
        }
    }
    return 0;
}

static int degisken_ekle(DegiskenTablosu *tablo, const char *ad, char onek, Hata *hata)
{
    char ham[HAM_AD_UZUNLUGU];
    char aday[ASCII_AD_UZUNLUGU];
    int son_ek = 2;

    if (ad == NULL || degisken_bul(tablo, ad) != NULL) {
        return 1;
    }
    if (tablo->adet >= EN_FAZLA_DEGISKEN) {
        hata_ayarla(hata, 0, "çok fazla değişken (en fazla %d)", EN_FAZLA_DEGISKEN);
        return 0;
    }
    ascii_ada_cevir(ad, ham, sizeof ham);
    snprintf(aday, sizeof aday, "%c_%s", onek, ham);
    while (ascii_ad_kullaniliyor(tablo, aday)) {
        snprintf(aday, sizeof aday, "%c_%s_%d", onek, ham, son_ek);
        son_ek++;
    }
    tablo->ogeler[tablo->adet].turkce = ad;
    snprintf(tablo->ogeler[tablo->adet].ascii, sizeof tablo->ogeler[tablo->adet].ascii, "%s", aday);
    tablo->adet++;
    return 1;
}

static Fonksiyon *fonksiyon_bul(FonksiyonTablosu *tablo, const char *ad)
{
    size_t i;

    for (i = 0; i < tablo->adet; i++) {
        if (strcmp(tablo->ogeler[i].turkce, ad) == 0) {
            return &tablo->ogeler[i];
        }
    }
    return NULL;
}

static int fonksiyon_ascii_kullaniliyor(const FonksiyonTablosu *tablo, const char *ascii)
{
    size_t i;

    for (i = 0; i < tablo->adet; i++) {
        if (strcmp(tablo->ogeler[i].ascii, ascii) == 0) {
            return 1;
        }
    }
    return 0;
}

static int fonksiyon_ekle(FonksiyonTablosu *tablo, const Dugum *tanim, Hata *hata)
{
    char ham[HAM_AD_UZUNLUGU];
    char aday[ASCII_AD_UZUNLUGU];
    int son_ek = 2;
    size_t parametre = 0;
    const Dugum *p;

    if (fonksiyon_bul(tablo, tanim->metin) != NULL) {
        hata_ayarla(hata, tanim->satir, "fonksiyon zaten tanımlı: '%s'", tanim->metin);
        return 0;
    }
    if (tablo->adet >= EN_FAZLA_FONKSIYON) {
        hata_ayarla(hata, tanim->satir, "çok fazla fonksiyon (en fazla %d)", EN_FAZLA_FONKSIYON);
        return 0;
    }
    ascii_ada_cevir(tanim->metin, ham, sizeof ham);
    snprintf(aday, sizeof aday, "f_%s", ham);
    while (fonksiyon_ascii_kullaniliyor(tablo, aday)) {
        snprintf(aday, sizeof aday, "f_%s_%d", ham, son_ek);
        son_ek++;
    }
    for (p = tanim->argumanlar; p != NULL; p = p->sonraki) {
        parametre++;
    }
    tablo->ogeler[tablo->adet].turkce = tanim->metin;
    snprintf(tablo->ogeler[tablo->adet].ascii, sizeof tablo->ogeler[tablo->adet].ascii, "%s", aday);
    tablo->ogeler[tablo->adet].parametre_sayisi = parametre;
    tablo->ogeler[tablo->adet].tanim = tanim;
    tablo->adet++;
    return 1;
}

/*
 * Bir agactaki atamalari toplar. Fonksiyon tanimlari atlanir; cunku onlarin
 * govdeleri kendi yerel kapsaminda ayrica toplanir.
 */
static int agac_degiskenleri_topla_ic(const Dugum *d, DegiskenTablosu *tablo,
                                      char onek, Hata *hata, int derinlik)
{
    for (; d != NULL; d = d->sonraki) {
        if (d->tur == DUGUM_FONKSIYON) {
            continue;
        }
        if (derinlik >= EN_FAZLA_URETIM_DERINLIGI) {
            hata_ayarla(hata, d->satir,
                        "AST çok derin (en fazla %d düzey)", EN_FAZLA_URETIM_DERINLIGI);
            return 0;
        }
        if (d->tur == DUGUM_ATAMA && !degisken_ekle(tablo, d->metin, onek, hata)) {
            return 0;
        }
        if (d->tur == DUGUM_ICIN && !degisken_ekle(tablo, d->metin, onek, hata)) {
            return 0;
        }
        if (!agac_degiskenleri_topla_ic(d->sol, tablo, onek, hata, derinlik + 1)) {
            return 0;
        }
        if (!agac_degiskenleri_topla_ic(d->sag, tablo, onek, hata, derinlik + 1)) {
            return 0;
        }
        if (!agac_degiskenleri_topla_ic(d->kosul, tablo, onek, hata, derinlik + 1)) {
            return 0;
        }
        if (!agac_degiskenleri_topla_ic(d->govde, tablo, onek, hata, derinlik + 1)) {
            return 0;
        }
        if (!agac_degiskenleri_topla_ic(d->degilse_govde, tablo, onek, hata, derinlik + 1)) {
            return 0;
        }
        if (!agac_degiskenleri_topla_ic(d->argumanlar, tablo, onek, hata, derinlik + 1)) {
            return 0;
        }
    }
    return 1;
}

static int agac_degiskenleri_topla(const Dugum *d, DegiskenTablosu *tablo, char onek, Hata *hata)
{
    return agac_degiskenleri_topla_ic(d, tablo, onek, hata, 0);
}

static int fonksiyonlari_topla(const Dugum *d, FonksiyonTablosu *tablo, Hata *hata)
{
    for (; d != NULL; d = d->sonraki) {
        if (d->tur == DUGUM_FONKSIYON && !fonksiyon_ekle(tablo, d, hata)) {
            return 0;
        }
    }
    return 1;
}
static const char *islem_fonksiyonu(const char *islec)
{
    if (strcmp(islec, "+") == 0) return "Ekle";
    if (strcmp(islec, "-") == 0) return "Cikar";
    if (strcmp(islec, "*") == 0) return "Carp";
    if (strcmp(islec, "/") == 0) return "Bol";
    if (strcmp(islec, "%") == 0) return "Mod";
    if (strcmp(islec, "==") == 0) return "Esit";
    if (strcmp(islec, "!=") == 0) return "EsitDegil";
    if (strcmp(islec, "<") == 0) return "Kucuk";
    if (strcmp(islec, ">") == 0) return "Buyuk";
    if (strcmp(islec, "<=") == 0) return "KucukEsit";
    if (strcmp(islec, ">=") == 0) return "BuyukEsit";
    return NULL;
}

static void metin_yaz_guvenli(const char *metin, FILE *cikti)
{
    const unsigned char *p = (const unsigned char *)metin;

    while (*p != '\0') {
        switch (*p) {
        case '"': fputs("\\\"", cikti); break;
        case '\\': fputs("\\\\", cikti); break;
        case '\n': fputs("\\n", cikti); break;
        case '\t': fputs("\\t", cikti); break;
        case '\r': fputs("\\r", cikti); break;
        default:
            if (*p < 0x20) {
                fprintf(cikti, "\\%03o", (unsigned)*p);
            } else {
                fputc((int)*p, cikti);
            }
            break;
        }
        p++;
    }
}

/* Adi once yerel kapsamda, sonra genel kapsamda arar. */
static const char *degisken_coz(const Uretim *u, const char *ad, int satir)
{
    Degisken *d;

    if (u->yerel != NULL) {
        d = degisken_bul(u->yerel, ad);
        if (d != NULL) {
            return d->ascii;
        }
    }
    d = degisken_bul(u->genel, ad);
    if (d != NULL) {
        return d->ascii;
    }
    hata_ayarla(u->hata, satir, "tanımsız değişken: '%s'", ad);
    return NULL;
}

static int ifade_uret(const Dugum *d, Uretim *u);
static int ifade_uret_ic(const Dugum *d, Uretim *u);

static int cagri_uret(const Dugum *d, Uretim *u)
{
    Fonksiyon *f = fonksiyon_bul(u->fonksiyonlar, d->metin);
    size_t verilen = 0;
    const Dugum *arg;

    for (arg = d->argumanlar; arg != NULL; arg = arg->sonraki) {
        verilen++;
    }
    if (f != NULL) {
        if (verilen != f->parametre_sayisi) {
            hata_ayarla(u->hata, d->satir, "fonksiyon '%s' %d parametre bekliyor, %d verildi",
                        d->metin, (int)f->parametre_sayisi, (int)verilen);
            return 0;
        }
        fprintf(u->cikti, "%s(", f->ascii);
        for (arg = d->argumanlar; arg != NULL; arg = arg->sonraki) {
            if (!ifade_uret(arg, u)) {
                return 0;
            }
            if (arg->sonraki != NULL) {
                fputs(", ", u->cikti);
            }
        }
        fputs(")", u->cikti);
        return 1;
    }
    if (strcmp(d->metin, "aralık") == 0) {
        const Dugum *ilk = d->argumanlar;

        if (verilen < 1 || verilen > 3) {
            hata_ayarla(u->hata, d->satir,
                        "'aralık' 1, 2 ya da 3 parametre bekliyor, %d verildi",
                        (int)verilen);
            return 0;
        }
        fputs("Aralik(", u->cikti);
        if (verilen == 1) {
            fputs("Tam(0), ", u->cikti);
            if (!ifade_uret(ilk, u)) {
                return 0;
            }
            fputs(", Tam(1)", u->cikti);
        } else {
            if (!ifade_uret(ilk, u)) {
                return 0;
            }
            fputs(", ", u->cikti);
            if (!ifade_uret(ilk->sonraki, u)) {
                return 0;
            }
            fputs(", ", u->cikti);
            if (verilen == 3) {
                if (!ifade_uret(ilk->sonraki->sonraki, u)) {
                    return 0;
                }
            } else {
                fputs("Tam(1)", u->cikti);
            }
        }
        fputs(")", u->cikti);
        return 1;
    }
    if (strcmp(d->metin, "uzunluk") == 0) {
        if (verilen != 1) {
            hata_ayarla(u->hata, d->satir, "'uzunluk' 1 parametre bekliyor, %d verildi",
                        (int)verilen);
            return 0;
        }
        fputs("Uzunluk(", u->cikti);
        if (!ifade_uret(d->argumanlar, u)) {
            return 0;
        }
        fputs(")", u->cikti);
        return 1;
    }
    hata_ayarla(u->hata, d->satir, "tanımsız fonksiyon: '%s'", d->metin);
    return 0;
}

static int liste_uret(const Dugum *d, Uretim *u)
{
    size_t adet = 0;
    const Dugum *oge;

    for (oge = d->argumanlar; oge != NULL; oge = oge->sonraki) {
        adet++;
    }
    if (adet == 0) {
        fputs("ListeYap(0, NULL)", u->cikti);
        return 1;
    }
    fprintf(u->cikti, "ListeYap(%d, (Deger[]){", (int)adet);
    for (oge = d->argumanlar; oge != NULL; oge = oge->sonraki) {
        if (!ifade_uret(oge, u)) {
            return 0;
        }
        if (oge->sonraki != NULL) {
            fputs(", ", u->cikti);
        }
    }
    fputs("})", u->cikti);
    return 1;
}

static int sozluk_uret(const Dugum *d, Uretim *u)
{
    size_t adet = 0;
    const Dugum *oge;

    for (oge = d->argumanlar; oge != NULL; oge = oge->sonraki) {
        adet++;
    }
    adet /= 2; /* anahtar/deger ciftleri */
    if (adet == 0) {
        fputs("SozlukYap(0, NULL)", u->cikti);
        return 1;
    }
    fprintf(u->cikti, "SozlukYap(%d, (Deger[]){", (int)adet);
    for (oge = d->argumanlar; oge != NULL; oge = oge->sonraki) {
        if (!ifade_uret(oge, u)) {
            return 0;
        }
        if (oge->sonraki != NULL) {
            fputs(", ", u->cikti);
        }
    }
    fputs("})", u->cikti);
    return 1;
}

static int kume_uret(const Dugum *d, Uretim *u)
{
    size_t adet = 0;
    const Dugum *oge;

    for (oge = d->argumanlar; oge != NULL; oge = oge->sonraki) {
        adet++;
    }
    if (adet == 0) {
        fputs("KumeYap(0, NULL)", u->cikti);
        return 1;
    }
    fprintf(u->cikti, "KumeYap(%d, (Deger[]){", (int)adet);
    for (oge = d->argumanlar; oge != NULL; oge = oge->sonraki) {
        if (!ifade_uret(oge, u)) {
            return 0;
        }
        if (oge->sonraki != NULL) {
            fputs(", ", u->cikti);
        }
    }
    fputs("})", u->cikti);
    return 1;
}

static int ifade_uret(const Dugum *d, Uretim *u)
{
    int sonuc;

    if (u->derinlik >= EN_FAZLA_URETIM_DERINLIGI) {
        hata_ayarla(u->hata, d->satir,
                    "iç içe ifade çok derin (en fazla %d düzey)", EN_FAZLA_URETIM_DERINLIGI);
        return 0;
    }
    u->derinlik++;
    sonuc = ifade_uret_ic(d, u);
    u->derinlik--;
    return sonuc;
}

static int ifade_uret_ic(const Dugum *d, Uretim *u)
{
    switch (d->tur) {
    case DUGUM_SAYI:
        fprintf(u->cikti, "Tam(%lldLL)", d->tam_deger);
        return 1;
    case DUGUM_ONDALIK:
        fprintf(u->cikti, "Ondalik(%.17g)", d->ondalik_deger);
        return 1;
    case DUGUM_METIN:
        fputs("Metin(\"", u->cikti);
        metin_yaz_guvenli(d->metin, u->cikti);
        fputs("\")", u->cikti);
        return 1;
    case DUGUM_DEGISKEN: {
        const char *ad = degisken_coz(u, d->metin, d->satir);

        if (ad == NULL) {
            return 0;
        }
        fputs(ad, u->cikti);
        return 1;
    }
    case DUGUM_IKILI_ISLEM: {
        const char *islev;

        if (strcmp(d->metin, "ve") == 0 || strcmp(d->metin, "veya") == 0) {
            int ve = strcmp(d->metin, "ve") == 0;

            fputs("Tam(Dogru(", u->cikti);
            if (!ifade_uret(d->sol, u)) {
                return 0;
            }
            fputs(ve ? ") && Dogru(" : ") || Dogru(", u->cikti);
            if (!ifade_uret(d->sag, u)) {
                return 0;
            }
            fputs("))", u->cikti);
            return 1;
        }
        islev = islem_fonksiyonu(d->metin);
        if (islev == NULL) {
            hata_ayarla(u->hata, d->satir, "bilinmeyen işleç: %s", d->metin);
            return 0;
        }
        fprintf(u->cikti, "%s(", islev);
        if (!ifade_uret(d->sol, u)) {
            return 0;
        }
        fputs(", ", u->cikti);
        if (!ifade_uret(d->sag, u)) {
            return 0;
        }
        fputs(")", u->cikti);
        return 1;
    }
    case DUGUM_TEKLI_EKSI:
        fputs("Eksi(", u->cikti);
        if (!ifade_uret(d->sol, u)) {
            return 0;
        }
        fputs(")", u->cikti);
        return 1;
    case DUGUM_TEKLI_DEGIL:
        fputs("Tam(!Dogru(", u->cikti);
        if (!ifade_uret(d->sol, u)) {
            return 0;
        }
        fputs("))", u->cikti);
        return 1;
    case DUGUM_METOT_CAGRISI:
        hata_ayarla(u->hata, d->satir, "metot çağrısı yalnızca deyim olarak kullanılabilir");
        return 0;
    case DUGUM_CAGRII:
        return cagri_uret(d, u);
    case DUGUM_LISTE:
        return liste_uret(d, u);
    case DUGUM_SOZLUK:
        return sozluk_uret(d, u);
    case DUGUM_KUME:
        return kume_uret(d, u);
    case DUGUM_INDEKS:
        fputs("IndeksAl(", u->cikti);
        if (!ifade_uret(d->sol, u)) {
            return 0;
        }
        fputs(", ", u->cikti);
        if (!ifade_uret(d->sag, u)) {
            return 0;
        }
        fputs(")", u->cikti);
        return 1;
    default:
        hata_ayarla(u->hata, d->satir, "ifade bekleniyordu");
        return 0;
    }
}

static int blok_uret(const Dugum *ilk, Uretim *u, int derinlik);
static int deyim_uret_ic(const Dugum *d, Uretim *u, int derinlik);

static int deyim_uret(const Dugum *d, Uretim *u, int derinlik)
{
    int sonuc;

    if (u->derinlik >= EN_FAZLA_URETIM_DERINLIGI) {
        hata_ayarla(u->hata, d->satir,
                    "iç içe deyim çok derin (en fazla %d düzey)", EN_FAZLA_URETIM_DERINLIGI);
        return 0;
    }
    u->derinlik++;
    sonuc = deyim_uret_ic(d, u, derinlik);
    u->derinlik--;
    return sonuc;
}

static int deyim_uret_ic(const Dugum *d, Uretim *u, int derinlik)
{
    switch (d->tur) {
    case DUGUM_ATAMA: {
        const char *ad = degisken_coz(u, d->metin, d->satir);

        if (ad == NULL) {
            return 0;
        }
        girinti_yaz(u->cikti, derinlik);
        fprintf(u->cikti, "%s = ", ad);
        if (!ifade_uret(d->sol, u)) {
            return 0;
        }
        fputs(";\n", u->cikti);
        return 1;
    }
    case DUGUM_GENEL:
        return 1;
    case DUGUM_YAZ: {
        const Dugum *arg = d->argumanlar;
        int ilk = 1;

        while (arg != NULL) {
            if (!ilk) {
                girinti_yaz(u->cikti, derinlik);
                fputs("printf(\" \");\n", u->cikti);
            }
            girinti_yaz(u->cikti, derinlik);
            fputs("Yaz(", u->cikti);
            if (!ifade_uret(arg, u)) {
                return 0;
            }
            fputs(");\n", u->cikti);
            ilk = 0;
            arg = arg->sonraki;
        }
        girinti_yaz(u->cikti, derinlik);
        fputs("printf(\"\\n\");\n", u->cikti);
        return 1;
    }
    case DUGUM_EGER:
        girinti_yaz(u->cikti, derinlik);
        fputs("if (Dogru(", u->cikti);
        if (!ifade_uret(d->kosul, u)) {
            return 0;
        }
        fputs(")) {\n", u->cikti);
        if (!blok_uret(d->govde, u, derinlik + 1)) {
            return 0;
        }
        if (d->degilse_govde != NULL) {
            girinti_yaz(u->cikti, derinlik);
            fputs("} else {\n", u->cikti);
            if (!blok_uret(d->degilse_govde, u, derinlik + 1)) {
                return 0;
            }
        }
        girinti_yaz(u->cikti, derinlik);
        fputs("}\n", u->cikti);
        return 1;
    case DUGUM_IKEN:
        girinti_yaz(u->cikti, derinlik);
        fputs("while (Dogru(", u->cikti);
        if (!ifade_uret(d->kosul, u)) {
            return 0;
        }
        fputs(")) {\n", u->cikti);
        u->dongu_derinligi++;
        if (!blok_uret(d->govde, u, derinlik + 1)) {
            u->dongu_derinligi--;
            return 0;
        }
        u->dongu_derinligi--;
        girinti_yaz(u->cikti, derinlik);
        fputs("}\n", u->cikti);
        return 1;
    case DUGUM_ICIN: {
        const char *ad = degisken_coz(u, d->metin, d->satir);
        int kimlik = u->sayac++;

        if (ad == NULL) {
            return 0;
        }
        girinti_yaz(u->cikti, derinlik);
        fputs("{\n", u->cikti);
        girinti_yaz(u->cikti, derinlik + 1);
        fprintf(u->cikti, "Deger k_%d = ", kimlik);
        if (!ifade_uret(d->sol, u)) {
            return 0;
        }
        fputs(";\n", u->cikti);
        girinti_yaz(u->cikti, derinlik + 1);
        fprintf(u->cikti, "Liste *l_%d = Yinelenebilir(k_%d);\n", kimlik, kimlik);
        girinti_yaz(u->cikti, derinlik + 1);
        fprintf(u->cikti, "size_t i_%d;\n", kimlik);
        girinti_yaz(u->cikti, derinlik + 1);
        fprintf(u->cikti, "for (i_%d = 0; i_%d < l_%d->adet; i_%d++) {\n",
                kimlik, kimlik, kimlik, kimlik);
        girinti_yaz(u->cikti, derinlik + 2);
        fprintf(u->cikti, "%s = l_%d->ogeler[i_%d];\n", ad, kimlik, kimlik);
        u->dongu_derinligi++;
        if (!blok_uret(d->govde, u, derinlik + 2)) {
            u->dongu_derinligi--;
            return 0;
        }
        u->dongu_derinligi--;
        girinti_yaz(u->cikti, derinlik + 1);
        fputs("}\n", u->cikti);
        girinti_yaz(u->cikti, derinlik);
        fputs("}\n", u->cikti);
        return 1;
    }
    case DUGUM_KIR:
        if (u->dongu_derinligi == 0) {
            hata_ayarla(u->hata, d->satir, "'kır' yalnızca döngü içinde kullanılabilir");
            return 0;
        }
        girinti_yaz(u->cikti, derinlik);
        fputs("break;\n", u->cikti);
        return 1;
    case DUGUM_DEVAM:
        if (u->dongu_derinligi == 0) {
            hata_ayarla(u->hata, d->satir, "'devam_et' yalnızca döngü içinde kullanılabilir");
            return 0;
        }
        girinti_yaz(u->cikti, derinlik);
        fputs("continue;\n", u->cikti);
        return 1;
    case DUGUM_IFADE: {
        const Dugum *ifade = d->sol;

        if (ifade == NULL || ifade->tur != DUGUM_METOT_CAGRISI) {
            hata_ayarla(u->hata, d->satir,
                        "yalnızca metot çağrıları deyim olarak kullanılabilir");
            return 0;
        }
        if (strcmp(ifade->metin, "ekle") != 0) {
            hata_ayarla(u->hata, d->satir, "bilinmeyen metot: '%s'", ifade->metin);
            return 0;
        }
        if (ifade->argumanlar == NULL || ifade->argumanlar->sonraki != NULL) {
            hata_ayarla(u->hata, d->satir, "'ekle' 1 parametre bekliyor");
            return 0;
        }
        girinti_yaz(u->cikti, derinlik);
        fputs("EkleYontem(", u->cikti);
        if (!ifade_uret(ifade->sol, u)) {
            return 0;
        }
        fputs(", ", u->cikti);
        if (!ifade_uret(ifade->argumanlar, u)) {
            return 0;
        }
        fputs(");\n", u->cikti);
        return 1;
    }
    case DUGUM_DONDUR:
        if (!u->fonksiyon_icinde) {
            hata_ayarla(u->hata, d->satir, "'döndür' yalnızca fonksiyon içinde kullanılabilir");
            return 0;
        }
        girinti_yaz(u->cikti, derinlik);
        fputs("return ", u->cikti);
        if (!ifade_uret(d->sol, u)) {
            return 0;
        }
        fputs(";\n", u->cikti);
        return 1;
    case DUGUM_FONKSIYON:
        hata_ayarla(u->hata, d->satir, "fonksiyon tanımı yalnızca en üst düzeyde yapılabilir");
        return 0;
    default:
        hata_ayarla(u->hata, d->satir, "beklenmeyen deyim türü");
        return 0;
    }
}

static int blok_uret(const Dugum *ilk, Uretim *u, int derinlik)
{
    const Dugum *d = ilk;

    while (d != NULL) {
        if (!deyim_uret(d, u, derinlik)) {
            return 0;
        }
        d = d->sonraki;
    }
    return 1;
}

static int ana_govde_uret(const Dugum *ilk, Uretim *u, int derinlik)
{
    const Dugum *d;

    for (d = ilk; d != NULL; d = d->sonraki) {
        if (d->tur == DUGUM_FONKSIYON) {
            continue;
        }
        if (!deyim_uret(d, u, derinlik)) {
            return 0;
        }
    }
    return 1;
}

/*
 * Fonksiyon icindeki "genel ad" bildirimlerini yerel tablodan dusurur.
 * Boylece ad cozulurken en ust duzey (global) degiskene gidilir ve
 * gereksiz yerel tanim uretilmez. Parametreler korunur.
 */
static int genel_bildirimlerini_uygula(const Dugum *d, DegiskenTablosu *yerel,
                                      size_t korunacak, int derinlik, Hata *hata)
{
    for (; d != NULL; d = d->sonraki) {
        if (d->tur == DUGUM_FONKSIYON) {
            continue;
        }
        if (derinlik >= EN_FAZLA_URETIM_DERINLIGI) {
            hata_ayarla(hata, d->satir,
                        "AST çok derin (en fazla %d düzey)", EN_FAZLA_URETIM_DERINLIGI);
            return 0;
        }
        if (d->tur == DUGUM_GENEL) {
            const Dugum *ad;

            for (ad = d->argumanlar; ad != NULL; ad = ad->sonraki) {
                size_t i;

                for (i = korunacak; i < yerel->adet; i++) {
                    if (strcmp(yerel->ogeler[i].turkce, ad->metin) == 0) {
                        size_t j;

                        for (j = i; j + 1 < yerel->adet; j++) {
                            yerel->ogeler[j] = yerel->ogeler[j + 1];
                        }
                        yerel->adet--;
                        break;
                    }
                }
            }
        }
        if (!genel_bildirimlerini_uygula(d->sol, yerel, korunacak, derinlik + 1, hata)) {
            return 0;
        }
        if (!genel_bildirimlerini_uygula(d->sag, yerel, korunacak, derinlik + 1, hata)) {
            return 0;
        }
        if (!genel_bildirimlerini_uygula(d->kosul, yerel, korunacak, derinlik + 1, hata)) {
            return 0;
        }
        if (!genel_bildirimlerini_uygula(d->govde, yerel, korunacak, derinlik + 1, hata)) {
            return 0;
        }
        if (!genel_bildirimlerini_uygula(d->degilse_govde, yerel, korunacak, derinlik + 1, hata)) {
            return 0;
        }
        if (!genel_bildirimlerini_uygula(d->argumanlar, yerel, korunacak, derinlik + 1, hata)) {
            return 0;
        }
    }
    return 1;
}

static int fonksiyon_uret(const Fonksiyon *f, DegiskenTablosu *genel,
                          FonksiyonTablosu *fonksiyonlar, FILE *cikti, Hata *hata)
{
    DegiskenTablosu *yerel = (DegiskenTablosu *)bellek_ayir(sizeof *yerel);
    Uretim u;
    const Dugum *param;
    size_t i;
    int sonuc = 0;

    for (param = f->tanim->argumanlar; param != NULL; param = param->sonraki) {
        if (degisken_bul(yerel, param->metin) != NULL) {
            hata_ayarla(hata, param->satir, "parametre adı yinelenmiş: '%s'", param->metin);
            goto temizle;
        }
        if (!degisken_ekle(yerel, param->metin, 'l', hata)) {
            goto temizle;
        }
    }
    if (!agac_degiskenleri_topla(f->tanim->govde, yerel, 'l', hata)) {
        goto temizle;
    }
    if (!genel_bildirimlerini_uygula(f->tanim->govde, yerel, f->parametre_sayisi, 0, hata)) {
        goto temizle;
    }

    fprintf(cikti, "static Deger %s(", f->ascii);
    for (i = 0; i < f->parametre_sayisi; i++) {
        if (i > 0) {
            fputs(", ", cikti);
        }
        fprintf(cikti, "Deger %s", yerel->ogeler[i].ascii);
    }
    if (f->parametre_sayisi == 0) {
        fputs("void", cikti);
    }
    fputs(")\n{\n", cikti);
    for (i = f->parametre_sayisi; i < yerel->adet; i++) {
        fprintf(cikti, "    Deger %s = Tam(0);\n", yerel->ogeler[i].ascii);
    }

    u.genel = genel;
    u.yerel = yerel;
    u.fonksiyonlar = fonksiyonlar;
    u.fonksiyon_icinde = 1;
    u.dongu_derinligi = 0;
    u.sayac = 0;
    u.derinlik = 0;
    u.cikti = cikti;
    u.hata = hata;

    if (!blok_uret(f->tanim->govde, &u, 1)) {
        goto temizle;
    }
    fputs("    return Tam(0);\n}\n\n", cikti);
    sonuc = 1;
temizle:
    free(yerel);
    return sonuc;
}

int c_kodu_uret(const Dugum *kok, FILE *cikti, Hata *hata)
{
    DegiskenTablosu *genel = (DegiskenTablosu *)bellek_ayir(sizeof *genel);
    FonksiyonTablosu *fonksiyonlar = (FonksiyonTablosu *)bellek_ayir(sizeof *fonksiyonlar);
    Uretim u;
    size_t i;
    int sonuc = 0;

    if (!agac_degiskenleri_topla(kok, genel, 'v', hata)) {
        goto temizle;
    }
    if (!fonksiyonlari_topla(kok, fonksiyonlar, hata)) {
        goto temizle;
    }

    fputs(ON_BOLUM, cikti);

    /* Ozyinelemeyi desteklemek icin once tum fonksiyonlarin ileri bildirimi. */
    for (i = 0; i < fonksiyonlar->adet; i++) {
        const Fonksiyon *f = &fonksiyonlar->ogeler[i];
        size_t p;

        fprintf(cikti, "static Deger %s(", f->ascii);
        if (f->parametre_sayisi == 0) {
            fputs("void", cikti);
        } else {
            for (p = 0; p < f->parametre_sayisi; p++) {
                if (p > 0) {
                    fputs(", ", cikti);
                }
                fputs("Deger", cikti);
            }
        }
        fputs(");\n", cikti);
    }
    if (fonksiyonlar->adet > 0) {
        fputc('\n', cikti);
    }

    /* En ust duzey degiskenler dosya kapsaminda: fonksiyonlar da erisebilsin. */
    for (i = 0; i < genel->adet; i++) {
        fprintf(cikti, "static Deger %s;\n", genel->ogeler[i].ascii);
    }
    if (genel->adet > 0) {
        fputc('\n', cikti);
    }

    for (i = 0; i < fonksiyonlar->adet; i++) {
        if (!fonksiyon_uret(&fonksiyonlar->ogeler[i], genel, fonksiyonlar, cikti, hata)) {
            goto temizle;
        }
    }

    u.genel = genel;
    u.yerel = NULL;
    u.fonksiyonlar = fonksiyonlar;
    u.fonksiyon_icinde = 0;
    u.dongu_derinligi = 0;
    u.sayac = 0;
    u.derinlik = 0;
    u.cikti = cikti;
    u.hata = hata;

    fputs("int main(void)\n{\n", cikti);
    if (!ana_govde_uret(kok, &u, 1)) {
        goto temizle;
    }
    fputs("    Temizle();\n", cikti);
    fputs("    return 0;\n}\n", cikti);
    sonuc = 1;
temizle:
    free(genel);
    free(fonksiyonlar);
    return sonuc;
}