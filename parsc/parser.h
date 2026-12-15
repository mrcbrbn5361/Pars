/*
 * parsc parser arayuzu: token listesinden soyut sozdizimi agaci (AST) uretir.
 */
#ifndef PARSC_PARSER_H
#define PARSC_PARSER_H

#include "lexer.h"
#include "parsc.h"

typedef enum {
    DUGUM_SAYI,
    DUGUM_ONDALIK,
    DUGUM_METIN,
    DUGUM_DEGISKEN,
    DUGUM_IKILI_ISLEM,
    DUGUM_TEKLI_EKSI,
    DUGUM_ATAMA,
    DUGUM_GENEL,
    DUGUM_YAZ,
    DUGUM_EGER,
    DUGUM_IKEN,
    DUGUM_FONKSIYON,
    DUGUM_DONDUR,
    DUGUM_CAGRII,
    DUGUM_LISTE,
    DUGUM_SOZLUK,
    DUGUM_KUME,
    DUGUM_INDEKS,
    DUGUM_ICIN,
    DUGUM_KIR,
    DUGUM_DEVAM,
    DUGUM_METOT_CAGRISI,
    DUGUM_IFADE,
    DUGUM_TEKLI_DEGIL
} DugumTuru;

typedef struct Dugum Dugum;

struct Dugum {
    DugumTuru tur;
    int satir;
    char *metin;              /* degisken adi, metin icerigi ya da islec */
    long long tam_deger;
    double ondalik_deger;
    Dugum *sol;               /* atama degeri / ikili islem sol tarafi */
    Dugum *sag;               /* ikili islem sag tarafi */
    Dugum *kosul;             /* eger / iken kosulu */
    Dugum *govde;             /* blok deyim listesi (ilk deyim) */
    Dugum *degilse_govde;     /* degilse blok deyim listesi */
    Dugum *argumanlar;        /* yaz/cagri argumanlari, liste ogeleri ya da fonksiyon parametreleri (sonraki ile zincirli) */
    Dugum *sonraki;           /* listedeki sonraki deyim */
};

/* Token listesini ayristirir; hata durumunda 0 doner ve *hata doldurulur. */
int ayristir(const TokenListesi *tokenler, Dugum **kok, Hata *hata);

/* AST'nin sahip oldugu bellegi serbest birakir. */
void dugumu_serbest_birak(Dugum *kok);

#endif /* PARSC_PARSER_H */
