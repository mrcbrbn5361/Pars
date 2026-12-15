/*
 * parsc parser: girinti tabanli bloklari olan kucuk bir PARS alt kumesi.
 *
 * Desteklenen deyimler:
 *   x = ifade
 *   yaz(ifade[, ifade...])
 *   eger kosul:
 *       ...
 *   degilse:
 *       ...
 *   iken kosul:
 *       ...
 *   fonksiyon ad(p1, p2):
 *       ...
 *   dondur ifade
 *
 * Ifadeler: sayi, ondalik, metin, degisken, fonksiyon cagrisi, liste,
 * indeks erisimi, ikili/tekli islemler ve parantez.
 *
 * Not: yaz/cagri argumanlari, liste ogeleri ve fonksiyon parametreleri
 * Dugum.argumanlar alaninda sonraki ile zincirlenir.
 */
#include "parser.h"

#include <stdlib.h>
#include <string.h>

/* Icerik derinligi siniri: asiri ic ice ifade/blok yigin tasmasini onler. */
#define EN_FAZLA_DERINLIK 256

typedef struct {
    const TokenListesi *tokenler;
    size_t konum;
    int derinlik;
    Hata *hata;
} Ayristirici;

static Dugum *deyim_ayristir(Ayristirici *a);
static Dugum *ifade_ayristir(Ayristirici *a);
static Dugum *ifade_ayristir_ic(Ayristirici *a);
static Dugum *blok_ayristir(Ayristirici *a);
static Dugum *blok_ayristir_ic(Ayristirici *a);

static void *bellek_ayir(size_t boyut)
{
    void *alan = calloc(1, boyut);

    if (alan == NULL) {
        fprintf(stderr, "parsc: bellek yetersiz\n");
        exit(1);
    }
    return alan;
}

static void *bellek_buyut(void *alan, size_t boyut)
{
    void *yeni = realloc(alan, boyut);

    if (yeni == NULL) {
        fprintf(stderr, "parsc: bellek yetersiz\n");
        exit(1);
    }
    return yeni;
}

static char *metin_kopyala(const char *kaynak)
{
    size_t uzunluk = strlen(kaynak);
    char *kopya = (char *)bellek_ayir(uzunluk + 1);

    memcpy(kopya, kaynak, uzunluk + 1);
    return kopya;
}

static const Token *simdiki(const Ayristirici *a)
{
    return &a->tokenler->ogeler[a->konum];
}

static TokenTuru sonraki_tur(const Ayristirici *a)
{
    if (a->konum + 1 >= a->tokenler->adet) {
        return TOKEN_DOSYA_SONU;
    }
    return a->tokenler->ogeler[a->konum + 1].tur;
}

static int kontrol(const Ayristirici *a, TokenTuru tur)
{
    return simdiki(a)->tur == tur;
}

static int kontrol_anahtar(const Ayristirici *a, const char *ad)
{
    const Token *t = simdiki(a);

    return t->tur == TOKEN_ANAHTAR && t->metin != NULL && strcmp(t->metin, ad) == 0;
}

static const Token *ilerle(Ayristirici *a)
{
    const Token *t = simdiki(a);

    if (t->tur != TOKEN_DOSYA_SONU) {
        a->konum++;
    }
    return t;
}

static int bekle(Ayristirici *a, TokenTuru tur, const char *ne)
{
    if (kontrol(a, tur)) {
        ilerle(a);
        return 1;
    }
    hata_ayarla(a->hata, simdiki(a)->satir, "%s bekleniyordu, '%s' bulundu",
                ne, token_turu_adi(simdiki(a)->tur));
    return 0;
}

static int satir_sonu_bekle(Ayristirici *a)
{
    if (kontrol(a, TOKEN_SATIR_SONU)) {
        ilerle(a);
        return 1;
    }
    hata_ayarla(a->hata, simdiki(a)->satir, "satır sonu bekleniyordu, '%s' bulundu",
                token_turu_adi(simdiki(a)->tur));
    return 0;
}

static Dugum *dugum_olustur(DugumTuru tur, int satir)
{
    Dugum *d = (Dugum *)bellek_ayir(sizeof *d);

    d->tur = tur;
    d->satir = satir;
    return d;
}

static void listeye_ekle(Dugum **ilk, Dugum **son, Dugum *deyim)
{
    deyim->sonraki = NULL;
    if (*son == NULL) {
        *ilk = deyim;
    } else {
        (*son)->sonraki = deyim;
    }
    *son = deyim;
}

/*
 * AST'yi acik yiginla serbest birakir. Boylece cok uzun "sonraki" zincirleri
 * ya da sol tarafa yigilmis derin agaclar ozyineleme yapmadan temizlenir;
 * yigin tasmasi riski kalmaz.
 */
static void dugum_serbest_birak(Dugum *kok)
{
    Dugum **yigin;
    size_t adet = 0;
    size_t kapasite = 64;

    if (kok == NULL) {
        return;
    }
    yigin = (Dugum **)bellek_ayir(kapasite * sizeof *yigin);
    yigin[adet++] = kok;
    while (adet > 0) {
        Dugum *d = yigin[--adet];

        if (adet + 7 > kapasite) {
            kapasite *= 2;
            yigin = (Dugum **)bellek_buyut(yigin, kapasite * sizeof *yigin);
        }
        if (d->sol != NULL) {
            yigin[adet++] = d->sol;
        }
        if (d->sag != NULL) {
            yigin[adet++] = d->sag;
        }
        if (d->kosul != NULL) {
            yigin[adet++] = d->kosul;
        }
        if (d->govde != NULL) {
            yigin[adet++] = d->govde;
        }
        if (d->degilse_govde != NULL) {
            yigin[adet++] = d->degilse_govde;
        }
        if (d->argumanlar != NULL) {
            yigin[adet++] = d->argumanlar;
        }
        if (d->sonraki != NULL) {
            yigin[adet++] = d->sonraki;
        }
        free(d->metin);
        free(d);
    }
    free(yigin);
}

void dugumu_serbest_birak(Dugum *kok)
{
    dugum_serbest_birak(kok);
}

static Dugum *ikili_dugum(const char *islec, Dugum *sol, Dugum *sag, int satir)
{
    Dugum *d = dugum_olustur(DUGUM_IKILI_ISLEM, satir);

    d->metin = metin_kopyala(islec);
    d->sol = sol;
    d->sag = sag;
    return d;
}

static const char *karsilastirma_operatoru(TokenTuru tur)
{
    switch (tur) {
    case TOKEN_ESIT_ESIT: return "==";
    case TOKEN_ESIT_DEGIL: return "!=";
    case TOKEN_KUCUK: return "<";
    case TOKEN_BUYUK: return ">";
    case TOKEN_KUCUK_ESIT: return "<=";
    case TOKEN_BUYUK_ESIT: return ">=";
    default: return NULL;
    }
}

static const char *toplama_operatoru(TokenTuru tur)
{
    switch (tur) {
    case TOKEN_ARTI: return "+";
    case TOKEN_EKSI: return "-";
    default: return NULL;
    }
}

static const char *carpma_operatoru(TokenTuru tur)
{
    switch (tur) {
    case TOKEN_YILDIZ: return "*";
    case TOKEN_BOLU: return "/";
    case TOKEN_YUZDE: return "%";
    default: return NULL;
    }
}

static Dugum *liste_ayristir(Ayristirici *a)
{
    const Token *t = ilerle(a);
    Dugum *d = dugum_olustur(DUGUM_LISTE, t->satir);
    Dugum *ilk = NULL;
    Dugum *son = NULL;

    if (!kontrol(a, TOKEN_SAG_KOSELI)) {
        for (;;) {
            Dugum *oge = ifade_ayristir(a);

            if (oge == NULL) {
                dugumu_serbest_birak(ilk);
                dugumu_serbest_birak(d);
                return NULL;
            }
            listeye_ekle(&ilk, &son, oge);
            if (kontrol(a, TOKEN_VIRGUL)) {
                ilerle(a);
                continue;
            }
            break;
        }
    }
    d->argumanlar = ilk;
    if (!bekle(a, TOKEN_SAG_KOSELI, "']'")) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    return d;
}

static Dugum *kivrikli_ayristir(Ayristirici *a)
{
    const Token *t = ilerle(a); /* '{' */
    Dugum *ilk = NULL;
    Dugum *son = NULL;
    Dugum *oge;
    Dugum *d;

    if (kontrol(a, TOKEN_SAG_KIVIRLI)) {
        ilerle(a);
        return dugum_olustur(DUGUM_SOZLUK, t->satir); /* {} = bos sozluk */
    }
    oge = ifade_ayristir(a);
    if (oge == NULL) {
        return NULL;
    }
    if (kontrol(a, TOKEN_IKI_NOKTA)) {
        /* sozluk: anahtar: deger, ... */
        ilerle(a);
        listeye_ekle(&ilk, &son, oge);
        oge = ifade_ayristir(a);
        if (oge == NULL) {
            dugumu_serbest_birak(ilk);
            return NULL;
        }
        listeye_ekle(&ilk, &son, oge);
        while (kontrol(a, TOKEN_VIRGUL)) {
            ilerle(a);
            if (kontrol(a, TOKEN_SAG_KIVIRLI)) {
                break;
            }
            oge = ifade_ayristir(a);
            if (oge == NULL) {
                dugumu_serbest_birak(ilk);
                return NULL;
            }
            listeye_ekle(&ilk, &son, oge);
            if (!bekle(a, TOKEN_IKI_NOKTA, "':'")) {
                dugumu_serbest_birak(ilk);
                return NULL;
            }
            oge = ifade_ayristir(a);
            if (oge == NULL) {
                dugumu_serbest_birak(ilk);
                return NULL;
            }
            listeye_ekle(&ilk, &son, oge);
        }
        d = dugum_olustur(DUGUM_SOZLUK, t->satir);
    } else {
        /* kume: oge, oge, ... */
        listeye_ekle(&ilk, &son, oge);
        while (kontrol(a, TOKEN_VIRGUL)) {
            ilerle(a);
            if (kontrol(a, TOKEN_SAG_KIVIRLI)) {
                break;
            }
            oge = ifade_ayristir(a);
            if (oge == NULL) {
                dugumu_serbest_birak(ilk);
                return NULL;
            }
            listeye_ekle(&ilk, &son, oge);
        }
        d = dugum_olustur(DUGUM_KUME, t->satir);
    }
    d->argumanlar = ilk;
    if (!bekle(a, TOKEN_SAG_KIVIRLI, "'}'")) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    return d;
}

static Dugum *cagri_ayristir(Ayristirici *a, const Token *ad)
{
    Dugum *d = dugum_olustur(DUGUM_CAGRII, ad->satir);
    Dugum *ilk = NULL;
    Dugum *son = NULL;

    d->metin = metin_kopyala(ad->metin);
    ilerle(a); /* '(' */
    if (!kontrol(a, TOKEN_SAG_PARANTEZ)) {
        for (;;) {
            Dugum *arg = ifade_ayristir(a);

            if (arg == NULL) {
                dugumu_serbest_birak(ilk);
                dugumu_serbest_birak(d);
                return NULL;
            }
            listeye_ekle(&ilk, &son, arg);
            if (kontrol(a, TOKEN_VIRGUL)) {
                ilerle(a);
                continue;
            }
            break;
        }
    }
    d->argumanlar = ilk;
    if (!bekle(a, TOKEN_SAG_PARANTEZ, "')'")) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    return d;
}

static Dugum *temel_ayristir(Ayristirici *a)
{
    const Token *t = simdiki(a);
    Dugum *d;

    if (t->tur == TOKEN_SAYI) {
        ilerle(a);
        d = dugum_olustur(DUGUM_SAYI, t->satir);
        d->tam_deger = t->tam_deger;
        return d;
    }
    if (t->tur == TOKEN_ONDALIK) {
        ilerle(a);
        d = dugum_olustur(DUGUM_ONDALIK, t->satir);
        d->ondalik_deger = t->ondalik_deger;
        return d;
    }
    if (t->tur == TOKEN_METIN) {
        ilerle(a);
        d = dugum_olustur(DUGUM_METIN, t->satir);
        d->metin = metin_kopyala(t->metin);
        return d;
    }
    if (t->tur == TOKEN_TANIMLATICI) {
        ilerle(a);
        if (kontrol(a, TOKEN_SOL_PARANTEZ)) {
            return cagri_ayristir(a, t);
        }
        d = dugum_olustur(DUGUM_DEGISKEN, t->satir);
        d->metin = metin_kopyala(t->metin);
        return d;
    }
    if (t->tur == TOKEN_SOL_KOSELI) {
        return liste_ayristir(a);
    }
    if (t->tur == TOKEN_SOL_KIVIRLI) {
        return kivrikli_ayristir(a);
    }
    if (t->tur == TOKEN_SOL_PARANTEZ) {
        ilerle(a);
        d = ifade_ayristir(a);
        if (d == NULL) {
            return NULL;
        }
        if (!bekle(a, TOKEN_SAG_PARANTEZ, "')'")) {
            dugumu_serbest_birak(d);
            return NULL;
        }
        return d;
    }
    if (t->tur == TOKEN_ANAHTAR && t->metin != NULL) {
        if (strcmp(t->metin, "aralık") == 0 && sonraki_tur(a) == TOKEN_SOL_PARANTEZ) {
            ilerle(a);
            return cagri_ayristir(a, t);
        }
        hata_ayarla(a->hata, t->satir, "'%s' bir ifade konumunda kullanılamaz", t->metin);
        return NULL;
    }
    hata_ayarla(a->hata, t->satir, "ifade bekleniyordu, '%s' bulundu", token_turu_adi(t->tur));
    return NULL;
}

static Dugum *birincil_ayristir(Ayristirici *a)
{
    Dugum *d = temel_ayristir(a);

    if (d == NULL) {
        return NULL;
    }
    while (kontrol(a, TOKEN_SOL_KOSELI) || kontrol(a, TOKEN_NOKTA)) {
        if (kontrol(a, TOKEN_SOL_KOSELI)) {
            const Token *t = ilerle(a);
            Dugum *indeks = ifade_ayristir(a);
            Dugum *yeni;

            if (indeks == NULL) {
                dugumu_serbest_birak(d);
                return NULL;
            }
            if (!bekle(a, TOKEN_SAG_KOSELI, "']'")) {
                dugumu_serbest_birak(indeks);
                dugumu_serbest_birak(d);
                return NULL;
            }
            yeni = dugum_olustur(DUGUM_INDEKS, t->satir);
            yeni->sol = d;
            yeni->sag = indeks;
            d = yeni;
        } else {
            const Token *nokta = ilerle(a);
            const Token *ad = simdiki(a);
            Dugum *cagri;

            if (ad->tur != TOKEN_TANIMLATICI) {
                hata_ayarla(a->hata, ad->satir,
                            "'.' sonrası metot adı bekleniyordu, '%s' bulundu",
                            token_turu_adi(ad->tur));
                dugumu_serbest_birak(d);
                return NULL;
            }
            ilerle(a);
            if (!kontrol(a, TOKEN_SOL_PARANTEZ)) {
                hata_ayarla(a->hata, nokta->satir, "'.' sonrası '(' bekleniyordu");
                dugumu_serbest_birak(d);
                return NULL;
            }
            cagri = cagri_ayristir(a, ad);
            if (cagri == NULL) {
                dugumu_serbest_birak(d);
                return NULL;
            }
            cagri->tur = DUGUM_METOT_CAGRISI;
            cagri->sol = d;
            d = cagri;
        }
    }
    return d;
}

static Dugum *tekli_ayristir(Ayristirici *a)
{
    if (kontrol(a, TOKEN_EKSI)) {
        const Token *t = ilerle(a);
        Dugum *d = dugum_olustur(DUGUM_TEKLI_EKSI, t->satir);

        d->sol = tekli_ayristir(a);
        if (d->sol == NULL) {
            dugumu_serbest_birak(d);
            return NULL;
        }
        return d;
    }
    return birincil_ayristir(a);
}

static Dugum *carpma_ayristir(Ayristirici *a)
{
    Dugum *sol = tekli_ayristir(a);

    if (sol == NULL) {
        return NULL;
    }
    for (;;) {
        const char *islec = carpma_operatoru(simdiki(a)->tur);
        int satir;
        Dugum *sag;

        if (islec == NULL) {
            break;
        }
        satir = simdiki(a)->satir;
        ilerle(a);
        sag = tekli_ayristir(a);
        if (sag == NULL) {
            dugumu_serbest_birak(sol);
            return NULL;
        }
        sol = ikili_dugum(islec, sol, sag, satir);
    }
    return sol;
}

static Dugum *toplama_ayristir(Ayristirici *a)
{
    Dugum *sol = carpma_ayristir(a);

    if (sol == NULL) {
        return NULL;
    }
    for (;;) {
        const char *islec = toplama_operatoru(simdiki(a)->tur);
        int satir;
        Dugum *sag;

        if (islec == NULL) {
            break;
        }
        satir = simdiki(a)->satir;
        ilerle(a);
        sag = carpma_ayristir(a);
        if (sag == NULL) {
            dugumu_serbest_birak(sol);
            return NULL;
        }
        sol = ikili_dugum(islec, sol, sag, satir);
    }
    return sol;
}

static Dugum *karsilastirma_ayristir(Ayristirici *a)
{
    Dugum *sol = toplama_ayristir(a);

    if (sol == NULL) {
        return NULL;
    }
    for (;;) {
        const char *islec = karsilastirma_operatoru(simdiki(a)->tur);
        int satir;
        Dugum *sag;

        if (islec == NULL) {
            break;
        }
        satir = simdiki(a)->satir;
        ilerle(a);
        sag = toplama_ayristir(a);
        if (sag == NULL) {
            dugumu_serbest_birak(sol);
            return NULL;
        }
        sol = ikili_dugum(islec, sol, sag, satir);
    }
    return sol;
}

/* 'değil' en yuksek oncelikli mantiksal islectir ve sagdan birlesir. */
static Dugum *mantiksal_degil_ayristir(Ayristirici *a)
{
    if (kontrol_anahtar(a, "değil")) {
        const Token *t = ilerle(a);
        Dugum *d = dugum_olustur(DUGUM_TEKLI_DEGIL, t->satir);

        d->sol = mantiksal_degil_ayristir(a);
        if (d->sol == NULL) {
            dugumu_serbest_birak(d);
            return NULL;
        }
        return d;
    }
    return karsilastirma_ayristir(a);
}

static Dugum *mantiksal_ve_ayristir(Ayristirici *a)
{
    Dugum *sol = mantiksal_degil_ayristir(a);

    while (sol != NULL && kontrol_anahtar(a, "ve")) {
        int satir = simdiki(a)->satir;
        Dugum *sag;

        ilerle(a);
        sag = mantiksal_degil_ayristir(a);
        if (sag == NULL) {
            dugumu_serbest_birak(sol);
            return NULL;
        }
        sol = ikili_dugum("ve", sol, sag, satir);
    }
    return sol;
}

/* Oncelik: değil > ve > veya (Python ile ayni). */
static Dugum *ifade_ayristir(Ayristirici *a)
{
    Dugum *sonuc;

    if (a->derinlik >= EN_FAZLA_DERINLIK) {
        hata_ayarla(a->hata, simdiki(a)->satir,
                    "iç içe ifade çok derin (en fazla %d düzey)", EN_FAZLA_DERINLIK);
        return NULL;
    }
    a->derinlik++;
    sonuc = ifade_ayristir_ic(a);
    a->derinlik--;
    return sonuc;
}

static Dugum *ifade_ayristir_ic(Ayristirici *a)
{
    Dugum *sol = mantiksal_ve_ayristir(a);

    while (sol != NULL && kontrol_anahtar(a, "veya")) {
        int satir = simdiki(a)->satir;
        Dugum *sag;

        ilerle(a);
        sag = mantiksal_ve_ayristir(a);
        if (sag == NULL) {
            dugumu_serbest_birak(sol);
            return NULL;
        }
        sol = ikili_dugum("veya", sol, sag, satir);
    }
    return sol;
}

static Dugum *blok_ayristir(Ayristirici *a)
{
    Dugum *sonuc;

    if (a->derinlik >= EN_FAZLA_DERINLIK) {
        hata_ayarla(a->hata, simdiki(a)->satir,
                    "iç içe blok çok derin (en fazla %d düzey)", EN_FAZLA_DERINLIK);
        return NULL;
    }
    a->derinlik++;
    sonuc = blok_ayristir_ic(a);
    a->derinlik--;
    return sonuc;
}

static Dugum *blok_ayristir_ic(Ayristirici *a)
{
    Dugum *ilk = NULL;
    Dugum *son = NULL;

    if (!bekle(a, TOKEN_GIRINTI, "girinti (blok gövdesi)")) {
        return NULL;
    }
    for (;;) {
        Dugum *deyim;

        while (kontrol(a, TOKEN_SATIR_SONU)) {
            ilerle(a);
        }
        if (kontrol(a, TOKEN_GERI_GIRINTI)) {
            ilerle(a);
            break;
        }
        if (kontrol(a, TOKEN_DOSYA_SONU)) {
            hata_ayarla(a->hata, simdiki(a)->satir, "blok kapanmadan dosya sona erdi");
            dugumu_serbest_birak(ilk);
            return NULL;
        }
        deyim = deyim_ayristir(a);
        if (deyim == NULL) {
            dugumu_serbest_birak(ilk);
            return NULL;
        }
        listeye_ekle(&ilk, &son, deyim);
    }
    return ilk;
}

static Dugum *atama_ayristir(Ayristirici *a)
{
    const Token *ad = ilerle(a);
    Dugum *d = dugum_olustur(DUGUM_ATAMA, ad->satir);

    d->metin = metin_kopyala(ad->metin);
    ilerle(a); /* '=' */
    d->sol = ifade_ayristir(a);
    if (d->sol == NULL) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (!satir_sonu_bekle(a)) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    return d;
}

static Dugum *yaz_ayristir(Ayristirici *a)
{
    const Token *anahtar = ilerle(a);
    Dugum *d = dugum_olustur(DUGUM_YAZ, anahtar->satir);
    Dugum *ilk = NULL;
    Dugum *son = NULL;

    if (!bekle(a, TOKEN_SOL_PARANTEZ, "'('")) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    for (;;) {
        Dugum *arg = ifade_ayristir(a);

        if (arg == NULL) {
            dugumu_serbest_birak(ilk);
            dugumu_serbest_birak(d);
            return NULL;
        }
        listeye_ekle(&ilk, &son, arg);
        if (kontrol(a, TOKEN_VIRGUL)) {
            ilerle(a);
            continue;
        }
        break;
    }
    d->argumanlar = ilk;
    if (!bekle(a, TOKEN_SAG_PARANTEZ, "')'")) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (!satir_sonu_bekle(a)) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    return d;
}

static Dugum *eger_ayristir(Ayristirici *a)
{
    const Token *anahtar = ilerle(a);
    Dugum *d = dugum_olustur(DUGUM_EGER, anahtar->satir);

    d->kosul = ifade_ayristir(a);
    if (d->kosul == NULL) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (!bekle(a, TOKEN_IKI_NOKTA, "':'")) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (!satir_sonu_bekle(a)) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    d->govde = blok_ayristir(a);
    if (d->govde == NULL) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (kontrol_anahtar(a, "değilse")) {
        ilerle(a);
        if (!bekle(a, TOKEN_IKI_NOKTA, "':'")) {
            dugumu_serbest_birak(d);
            return NULL;
        }
        if (!satir_sonu_bekle(a)) {
            dugumu_serbest_birak(d);
            return NULL;
        }
        d->degilse_govde = blok_ayristir(a);
        if (d->degilse_govde == NULL) {
            dugumu_serbest_birak(d);
            return NULL;
        }
    }
    return d;
}

static Dugum *iken_ayristir(Ayristirici *a)
{
    const Token *anahtar = ilerle(a);
    Dugum *d = dugum_olustur(DUGUM_IKEN, anahtar->satir);

    d->kosul = ifade_ayristir(a);
    if (d->kosul == NULL) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (!bekle(a, TOKEN_IKI_NOKTA, "':'")) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (!satir_sonu_bekle(a)) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    d->govde = blok_ayristir(a);
    if (d->govde == NULL) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    return d;
}

static Dugum *fonksiyon_ayristir(Ayristirici *a)
{
    const Token *anahtar = ilerle(a);
    Dugum *d = dugum_olustur(DUGUM_FONKSIYON, anahtar->satir);
    Dugum *ilk = NULL;
    Dugum *son = NULL;
    const Token *ad = simdiki(a);

    if (ad->tur != TOKEN_TANIMLATICI) {
        hata_ayarla(a->hata, ad->satir, "fonksiyon adı bekleniyordu, '%s' bulundu",
                    token_turu_adi(ad->tur));
        dugumu_serbest_birak(d);
        return NULL;
    }
    ilerle(a);
    d->metin = metin_kopyala(ad->metin);
    if (!bekle(a, TOKEN_SOL_PARANTEZ, "'('")) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (!kontrol(a, TOKEN_SAG_PARANTEZ)) {
        for (;;) {
            const Token *p = simdiki(a);
            Dugum *param;

            if (p->tur != TOKEN_TANIMLATICI) {
                hata_ayarla(a->hata, p->satir, "parametre adı bekleniyordu, '%s' bulundu",
                            token_turu_adi(p->tur));
                dugumu_serbest_birak(ilk);
                dugumu_serbest_birak(d);
                return NULL;
            }
            ilerle(a);
            param = dugum_olustur(DUGUM_DEGISKEN, p->satir);
            param->metin = metin_kopyala(p->metin);
            listeye_ekle(&ilk, &son, param);
            if (kontrol(a, TOKEN_VIRGUL)) {
                ilerle(a);
                continue;
            }
            break;
        }
    }
    d->argumanlar = ilk;
    if (!bekle(a, TOKEN_SAG_PARANTEZ, "')'")) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (!bekle(a, TOKEN_IKI_NOKTA, "':'")) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (kontrol(a, TOKEN_SATIR_SONU)) {
        ilerle(a);
        d->govde = blok_ayristir(a);
    } else {
        d->govde = deyim_ayristir(a);
    }
    if (d->govde == NULL) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    return d;
}

static Dugum *dondur_ayristir(Ayristirici *a)
{
    const Token *anahtar = ilerle(a);
    Dugum *d = dugum_olustur(DUGUM_DONDUR, anahtar->satir);

    d->sol = ifade_ayristir(a);
    if (d->sol == NULL) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (!satir_sonu_bekle(a)) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    return d;
}

static Dugum *icin_ayristir(Ayristirici *a)
{
    const Token *anahtar = ilerle(a);
    Dugum *d = dugum_olustur(DUGUM_ICIN, anahtar->satir);
    const Token *ad = simdiki(a);

    if (ad->tur != TOKEN_TANIMLATICI) {
        hata_ayarla(a->hata, ad->satir,
                    "döngü değişkeni adı bekleniyordu, '%s' bulundu",
                    token_turu_adi(ad->tur));
        dugumu_serbest_birak(d);
        return NULL;
    }
    ilerle(a);
    d->metin = metin_kopyala(ad->metin);
    if (!kontrol_anahtar(a, "içinde")) {
        hata_ayarla(a->hata, simdiki(a)->satir, "'içinde' bekleniyordu");
        dugumu_serbest_birak(d);
        return NULL;
    }
    ilerle(a);
    d->sol = ifade_ayristir(a);
    if (d->sol == NULL) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (!bekle(a, TOKEN_IKI_NOKTA, "':'")) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    if (!satir_sonu_bekle(a)) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    d->govde = blok_ayristir(a);
    if (d->govde == NULL) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    return d;
}

static Dugum *kir_ayristir(Ayristirici *a, DugumTuru tur)
{
    const Token *anahtar = ilerle(a);
    Dugum *d = dugum_olustur(tur, anahtar->satir);

    if (!satir_sonu_bekle(a)) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    return d;
}

static Dugum *genel_ayristir(Ayristirici *a)
{
    const Token *anahtar = ilerle(a);
    Dugum *d = dugum_olustur(DUGUM_GENEL, anahtar->satir);
    Dugum *ilk = NULL;
    Dugum *son = NULL;

    for (;;) {
        const Token *ad = simdiki(a);
        Dugum *oge;

        if (ad->tur != TOKEN_TANIMLATICI) {
            hata_ayarla(a->hata, ad->satir,
                        "genel sonrası değişken adı bekleniyordu, '%s' bulundu",
                        token_turu_adi(ad->tur));
            dugumu_serbest_birak(ilk);
            dugumu_serbest_birak(d);
            return NULL;
        }
        ilerle(a);
        oge = dugum_olustur(DUGUM_DEGISKEN, ad->satir);
        oge->metin = metin_kopyala(ad->metin);
        listeye_ekle(&ilk, &son, oge);
        if (kontrol(a, TOKEN_VIRGUL)) {
            ilerle(a);
            continue;
        }
        break;
    }
    d->argumanlar = ilk;
    if (!satir_sonu_bekle(a)) {
        dugumu_serbest_birak(d);
        return NULL;
    }
    return d;
}

static Dugum *deyim_ayristir(Ayristirici *a)
{
    const Token *t = simdiki(a);

    if (t->tur == TOKEN_TANIMLATICI) {
        if (sonraki_tur(a) == TOKEN_ESITTIR) {
            return atama_ayristir(a);
        }
        if (sonraki_tur(a) == TOKEN_NOKTA) {
            Dugum *ifade = ifade_ayristir(a);
            Dugum *d;

            if (ifade == NULL) {
                return NULL;
            }
            if (!satir_sonu_bekle(a)) {
                dugumu_serbest_birak(ifade);
                return NULL;
            }
            d = dugum_olustur(DUGUM_IFADE, t->satir);
            d->sol = ifade;
            return d;
        }
        hata_ayarla(a->hata, t->satir, "tanımlayıcıdan sonra '=' bekleniyordu");
        return NULL;
    }
    if (t->tur == TOKEN_ANAHTAR && t->metin != NULL) {
        if (strcmp(t->metin, "yaz") == 0) {
            return yaz_ayristir(a);
        }
        if (strcmp(t->metin, "genel") == 0) {
            return genel_ayristir(a);
        }
        if (strcmp(t->metin, "eğer") == 0) {
            return eger_ayristir(a);
        }
        if (strcmp(t->metin, "iken") == 0) {
            return iken_ayristir(a);
        }
        if (strcmp(t->metin, "fonksiyon") == 0) {
            return fonksiyon_ayristir(a);
        }
        if (strcmp(t->metin, "döndür") == 0) {
            return dondur_ayristir(a);
        }
        if (strcmp(t->metin, "için") == 0) {
            return icin_ayristir(a);
        }
        if (strcmp(t->metin, "kır") == 0 || strcmp(t->metin, "kes") == 0) {
            return kir_ayristir(a, DUGUM_KIR);
        }
        if (strcmp(t->metin, "devam_et") == 0 || strcmp(t->metin, "devam") == 0) {
            return kir_ayristir(a, DUGUM_DEVAM);
        }
        if (strcmp(t->metin, "değilse") == 0) {
            hata_ayarla(a->hata, t->satir, "beklenmeyen 'değilse' (önce bir 'eğer' bloğu gerekir)");
            return NULL;
        }
        hata_ayarla(a->hata, t->satir, "'%s' henüz parsc çekirdeğinde desteklenmiyor", t->metin);
        return NULL;
    }
    if (t->tur == TOKEN_GIRINTI) {
        hata_ayarla(a->hata, t->satir, "beklenmeyen girinti");
        return NULL;
    }
    if (t->tur == TOKEN_GERI_GIRINTI) {
        hata_ayarla(a->hata, t->satir, "beklenmeyen geri girinti");
        return NULL;
    }
    if (t->tur == TOKEN_DOSYA_SONU) {
        hata_ayarla(a->hata, t->satir, "deyim bekleniyordu ama dosya sona erdi");
        return NULL;
    }
    hata_ayarla(a->hata, t->satir, "deyim bekleniyordu, '%s' bulundu", token_turu_adi(t->tur));
    return NULL;
}

int ayristir(const TokenListesi *tokenler, Dugum **kok, Hata *hata)
{
    Ayristirici a;
    Dugum *ilk = NULL;
    Dugum *son = NULL;

    a.tokenler = tokenler;
    a.konum = 0;
    a.derinlik = 0;
    a.hata = hata;

    while (kontrol(&a, TOKEN_SATIR_SONU)) {
        ilerle(&a);
    }
    while (!kontrol(&a, TOKEN_DOSYA_SONU)) {
        Dugum *deyim = deyim_ayristir(&a);

        if (deyim == NULL) {
            dugumu_serbest_birak(ilk);
            return 0;
        }
        listeye_ekle(&ilk, &son, deyim);
        while (kontrol(&a, TOKEN_SATIR_SONU)) {
            ilerle(&a);
        }
    }
    *kok = ilk;
    return 1;
}