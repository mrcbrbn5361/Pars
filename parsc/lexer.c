/*
 * parsc lexer: UTF-8 kaynagi token listesine cevirir.
 *
 * - Turkce harfler (cok baytli UTF-8) tanimlayicilarda gecerlidir.
 * - Satir basindaki girinti GIRINTI / GERI_GIRINTI tokenlari uretir.
 * - Sekme, GIRINTI_BIRIMI bosluk sayilir.
 */
#include "lexer.h"

#include <stdlib.h>
#include <string.h>

#define GIRINTI_BIRIMI 4
#define GIRINTI_YIGIN_KAPASITESI 128
#define BASLANGIC_TOKEN_KAPASITESI 64
#define EN_UZUN_SAYI 63

static const char *const ANAHTAR_SOZCUKLER[] = {
    "yaz", "eğer", "değilse", "iken", "fonksiyon", "döndür",
    "için", "içinde", "aralık", "kır", "kes", "devam_et", "devam",
    "genel", "ve", "veya", "değil"
};

typedef struct {
    const char *kaynak;
    size_t uzunluk;
    size_t konum;
    int satir;
    size_t girinti_yigin[GIRINTI_YIGIN_KAPASITESI];
    int girinti_derinligi;
    int parantez_derinligi;
    int satir_basi;
    int satir_dolu;
    TokenListesi *liste;
    Hata *hata;
} Lexer;

static void *bellek_ayir(size_t boyut)
{
    void *alan = malloc(boyut);

    if (alan == NULL) {
        fprintf(stderr, "parsc: bellek yetersiz\n");
        exit(1);
    }
    return alan;
}

static char *dilim_kopyala(const char *kaynak, size_t uzunluk)
{
    char *kopya = (char *)bellek_ayir(uzunluk + 1);

    memcpy(kopya, kaynak, uzunluk);
    kopya[uzunluk] = '\0';
    return kopya;
}

static void token_ekle(Lexer *l, TokenTuru tur)
{
    TokenListesi *liste = l->liste;

    if (liste->adet == liste->kapasite) {
        size_t yeni_kapasite = liste->kapasite == 0 ? BASLANGIC_TOKEN_KAPASITESI : liste->kapasite * 2;
        Token *yeni = (Token *)realloc(liste->ogeler, yeni_kapasite * sizeof *yeni);

        if (yeni == NULL) {
            fprintf(stderr, "parsc: bellek yetersiz\n");
            exit(1);
        }
        liste->ogeler = yeni;
        liste->kapasite = yeni_kapasite;
    }
    liste->ogeler[liste->adet].tur = tur;
    liste->ogeler[liste->adet].satir = l->satir;
    liste->ogeler[liste->adet].metin = NULL;
    liste->ogeler[liste->adet].tam_deger = 0;
    liste->ogeler[liste->adet].ondalik_deger = 0.0;
    liste->adet++;
}

static Token *son_token(Lexer *l)
{
    return &l->liste->ogeler[l->liste->adet - 1];
}

static int harf_mi(unsigned char c)
{
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_' || c >= 0x80;
}

static int devam_mi(unsigned char c)
{
    return harf_mi(c) || (c >= '0' && c <= '9');
}

/* UTF-8 çok baytlı dizinin bayt uzunluğunu döndürür; geçersizse 0. */
static size_t utf8_dizi_uzunlugu(const unsigned char *p, size_t kalan)
{
    unsigned char c = p[0];
    size_t gerekli;
    size_t i;

    if (c < 0x80) {
        return 1;
    }
    if (c >= 0xC2 && c <= 0xDF) {
        gerekli = 1;
    } else if (c >= 0xE0 && c <= 0xEF) {
        gerekli = 2;
    } else if (c >= 0xF0 && c <= 0xF4) {
        gerekli = 3;
    } else {
        return 0;
    }
    if (kalan < gerekli + 1) {
        return 0;
    }
    for (i = 1; i <= gerekli; i++) {
        if ((p[i] & 0xC0) != 0x80) {
            return 0;
        }
    }
    /* Aşırı uzun ve aralık dışı kod noktalarını reddet. */
    if (c == 0xE0 && p[1] < 0xA0) {
        return 0;
    }
    if (c == 0xED && p[1] > 0x9F) {
        return 0;
    }
    if (c == 0xF0 && p[1] < 0x90) {
        return 0;
    }
    if (c == 0xF4 && p[1] > 0x8F) {
        return 0;
    }
    return gerekli + 1;
}

static int anahtar_mi(const char *metin)
{
    size_t i;

    for (i = 0; i < sizeof ANAHTAR_SOZCUKLER / sizeof ANAHTAR_SOZCUKLER[0]; i++) {
        if (strcmp(metin, ANAHTAR_SOZCUKLER[i]) == 0) {
            return 1;
        }
    }
    return 0;
}

const char *token_turu_adi(TokenTuru tur)
{
    switch (tur) {
    case TOKEN_SAYI: return "tam sayı";
    case TOKEN_ONDALIK: return "ondalıklı sayı";
    case TOKEN_METIN: return "metin";
    case TOKEN_TANIMLATICI: return "tanımlayıcı";
    case TOKEN_ANAHTAR: return "anahtar sözcük";
    case TOKEN_ARTI: return "'+'";
    case TOKEN_EKSI: return "'-'";
    case TOKEN_YILDIZ: return "'*'";
    case TOKEN_BOLU: return "'/'";
    case TOKEN_YUZDE: return "'%'";
    case TOKEN_ESITTIR: return "'='";
    case TOKEN_ESIT_ESIT: return "'=='";
    case TOKEN_ESIT_DEGIL: return "'!='";
    case TOKEN_KUCUK: return "'<'";
    case TOKEN_BUYUK: return "'>'";
    case TOKEN_KUCUK_ESIT: return "'<='";
    case TOKEN_BUYUK_ESIT: return "'>='";
    case TOKEN_IKI_NOKTA: return "':'";
    case TOKEN_SOL_PARANTEZ: return "'('";
    case TOKEN_SAG_PARANTEZ: return "')'";
    case TOKEN_VIRGUL: return "','";
    case TOKEN_NOKTA: return "'.'";
    case TOKEN_SOL_KOSELI: return "'['";
    case TOKEN_SAG_KOSELI: return "']'";
    case TOKEN_SOL_KIVIRLI: return "'{'";
    case TOKEN_SAG_KIVIRLI: return "'}'";
    case TOKEN_SATIR_SONU: return "satır sonu";
    case TOKEN_GIRINTI: return "girinti";
    case TOKEN_GERI_GIRINTI: return "geri girinti";
    case TOKEN_DOSYA_SONU: return "dosya sonu";
    }
    return "bilinmeyen token";
}

int tokenlestir(const char *kaynak, size_t uzunluk, TokenListesi *liste, Hata *hata)
{
    Lexer l;

    liste->ogeler = NULL;
    liste->adet = 0;
    liste->kapasite = 0;

    memset(&l, 0, sizeof l);
    l.kaynak = kaynak;
    l.uzunluk = uzunluk;
    l.satir = 1;
    l.girinti_yigin[0] = 0;
    l.girinti_derinligi = 1;
    l.satir_basi = 1;
    l.liste = liste;
    l.hata = hata;

    /* UTF-8 BOM varsa atla. */
    if (uzunluk >= 3 && (unsigned char)kaynak[0] == 0xEF &&
        (unsigned char)kaynak[1] == 0xBB && (unsigned char)kaynak[2] == 0xBF) {
        l.konum = 3;
    }

    while (l.konum < l.uzunluk) {
        char c = kaynak[l.konum];

        /* Mantiksal satir basi: girinti isle (parantez icinde degilse). */
        if (l.satir_basi && l.parantez_derinligi == 0) {
            size_t bosluk = 0;
            size_t tarama = l.konum;

            while (tarama < l.uzunluk) {
                if (kaynak[tarama] == ' ') {
                    bosluk++;
                    tarama++;
                } else if (kaynak[tarama] == '\t') {
                    bosluk += GIRINTI_BIRIMI;
                    tarama++;
                } else {
                    break;
                }
            }
            if (tarama >= l.uzunluk) {
                l.konum = tarama;
                break;
            }
            if (kaynak[tarama] == '\n' || kaynak[tarama] == '\r' || kaynak[tarama] == '#') {
                /* Bos ya da yorum satiri: girinti uretmeden gec. */
                l.konum = tarama;
                while (l.konum < l.uzunluk && kaynak[l.konum] != '\n') {
                    l.konum++;
                }
                if (l.konum < l.uzunluk) {
                    l.konum++;
                }
                l.satir++;
                continue;
            }
            if (bosluk > l.girinti_yigin[l.girinti_derinligi - 1]) {
                if (l.girinti_derinligi >= GIRINTI_YIGIN_KAPASITESI) {
                    hata_ayarla(hata, l.satir, "girinti çok derin (en fazla %d düzey)",
                                GIRINTI_YIGIN_KAPASITESI);
                    return 0;
                }
                l.girinti_yigin[l.girinti_derinligi++] = bosluk;
                token_ekle(&l, TOKEN_GIRINTI);
            } else if (bosluk < l.girinti_yigin[l.girinti_derinligi - 1]) {
                while (l.girinti_derinligi > 0 &&
                       l.girinti_yigin[l.girinti_derinligi - 1] > bosluk) {
                    l.girinti_derinligi--;
                    token_ekle(&l, TOKEN_GERI_GIRINTI);
                }
                if (l.girinti_derinligi == 0 ||
                    l.girinti_yigin[l.girinti_derinligi - 1] != bosluk) {
                    hata_ayarla(hata, l.satir,
                                "tutarsız girinti: %d boşluk hiçbir blok düzeyiyle eşleşmiyor",
                                (int)bosluk);
                    return 0;
                }
            }
            l.konum = tarama;
            l.satir_basi = 0;
            continue;
        }

        if (c == ' ' || c == '\t' || c == '\r') {
            l.konum++;
            continue;
        }

        if (c == '\n') {
            l.konum++;
            if (l.parantez_derinligi == 0) {
                if (l.satir_dolu) {
                    token_ekle(&l, TOKEN_SATIR_SONU);
                    l.satir_dolu = 0;
                }
                l.satir_basi = 1;
            }
            l.satir++;
            continue;
        }

        if (c == '#') {
            while (l.konum < l.uzunluk && kaynak[l.konum] != '\n') {
                l.konum++;
            }
            continue;
        }

        l.satir_dolu = 1;

        if (harf_mi((unsigned char)c)) {
            size_t baslangic = l.konum;

            while (l.konum < l.uzunluk && devam_mi((unsigned char)kaynak[l.konum])) {
                if ((unsigned char)kaynak[l.konum] >= 0x80) {
                    size_t adim = utf8_dizi_uzunlugu(
                        (const unsigned char *)kaynak + l.konum, l.uzunluk - l.konum);

                    if (adim == 0) {
                        hata_ayarla(hata, l.satir, "tanımlatıcıda geçersiz UTF-8 dizisi");
                        return 0;
                    }
                    l.konum += adim;
                } else {
                    l.konum++;
                }
            }
            {
                char *ad = dilim_kopyala(kaynak + baslangic, l.konum - baslangic);

                token_ekle(&l, anahtar_mi(ad) ? TOKEN_ANAHTAR : TOKEN_TANIMLATICI);
                son_token(&l)->metin = ad;
            }
            continue;
        }

        if (c >= '0' && c <= '9') {
            char tampon[EN_UZUN_SAYI + 1];
            size_t uzunluk_t = 0;
            int ondalik = 0;

            while (l.konum < l.uzunluk && kaynak[l.konum] >= '0' && kaynak[l.konum] <= '9') {
                if (uzunluk_t >= EN_UZUN_SAYI) {
                    hata_ayarla(hata, l.satir, "sayı çok uzun");
                    return 0;
                }
                tampon[uzunluk_t++] = kaynak[l.konum++];
            }
            if (l.konum + 1 < l.uzunluk && kaynak[l.konum] == '.' &&
                kaynak[l.konum + 1] >= '0' && kaynak[l.konum + 1] <= '9') {
                ondalik = 1;
                tampon[uzunluk_t++] = kaynak[l.konum++];
                while (l.konum < l.uzunluk && kaynak[l.konum] >= '0' && kaynak[l.konum] <= '9') {
                    if (uzunluk_t >= EN_UZUN_SAYI) {
                        hata_ayarla(hata, l.satir, "sayı çok uzun");
                        return 0;
                    }
                    tampon[uzunluk_t++] = kaynak[l.konum++];
                }
            }
            tampon[uzunluk_t] = '\0';
            if (ondalik) {
                token_ekle(&l, TOKEN_ONDALIK);
                son_token(&l)->ondalik_deger = strtod(tampon, NULL);
            } else {
                token_ekle(&l, TOKEN_SAYI);
                son_token(&l)->tam_deger = strtoll(tampon, NULL, 10);
            }
            continue;
        }

        if (c == '"') {
            int baslangic_satir = l.satir;
            char *tampon = (char *)bellek_ayir(l.uzunluk - l.konum + 1);
            size_t uzunluk_t = 0;

            l.konum++;
            while (l.konum < l.uzunluk && kaynak[l.konum] != '"') {
                char k = kaynak[l.konum];

                if (k == '\n') {
                    free(tampon);
                    hata_ayarla(hata, baslangic_satir, "metin satır sonunda kapatılmadı");
                    return 0;
                }
                if ((unsigned char)k >= 0x80) {
                    size_t adim = utf8_dizi_uzunlugu(
                        (const unsigned char *)kaynak + l.konum, l.uzunluk - l.konum);

                    if (adim == 0) {
                        free(tampon);
                        hata_ayarla(hata, l.satir, "metinde geçersiz UTF-8 dizisi");
                        return 0;
                    }
                    memcpy(tampon + uzunluk_t, kaynak + l.konum, adim);
                    uzunluk_t += adim;
                    l.konum += adim;
                    continue;
                }
                if (k == '\\' && l.konum + 1 < l.uzunluk) {
                    char sonraki = kaynak[l.konum + 1];

                    if (sonraki == 'n') {
                        tampon[uzunluk_t++] = '\n';
                    } else if (sonraki == 't') {
                        tampon[uzunluk_t++] = '\t';
                    } else if (sonraki == '"') {
                        tampon[uzunluk_t++] = '"';
                    } else if (sonraki == '\\') {
                        tampon[uzunluk_t++] = '\\';
                    } else {
                        tampon[uzunluk_t++] = '\\';
                        tampon[uzunluk_t++] = sonraki;
                    }
                    l.konum += 2;
                    continue;
                }
                tampon[uzunluk_t++] = k;
                l.konum++;
            }
            if (l.konum >= l.uzunluk) {
                free(tampon);
                hata_ayarla(hata, baslangic_satir, "metin dosya sonunda kapatılmadı");
                return 0;
            }
            l.konum++; /* kapanis tirnagi */
            tampon[uzunluk_t] = '\0';
            token_ekle(&l, TOKEN_METIN);
            son_token(&l)->metin = tampon;
            continue;
        }

        switch (c) {
        case '+': l.konum++; token_ekle(&l, TOKEN_ARTI); break;
        case '-': l.konum++; token_ekle(&l, TOKEN_EKSI); break;
        case '*': l.konum++; token_ekle(&l, TOKEN_YILDIZ); break;
        case '/': l.konum++; token_ekle(&l, TOKEN_BOLU); break;
        case '%': l.konum++; token_ekle(&l, TOKEN_YUZDE); break;
        case ':': l.konum++; token_ekle(&l, TOKEN_IKI_NOKTA); break;
        case ',': l.konum++; token_ekle(&l, TOKEN_VIRGUL); break;
        case '.': l.konum++; token_ekle(&l, TOKEN_NOKTA); break;
        case '[': l.konum++; l.parantez_derinligi++; token_ekle(&l, TOKEN_SOL_KOSELI); break;
        case ']':
            l.konum++;
            if (l.parantez_derinligi > 0) {
                l.parantez_derinligi--;
            }
            token_ekle(&l, TOKEN_SAG_KOSELI);
            break;
        case '{': l.konum++; l.parantez_derinligi++; token_ekle(&l, TOKEN_SOL_KIVIRLI); break;
        case '}':
            l.konum++;
            if (l.parantez_derinligi > 0) {
                l.parantez_derinligi--;
            }
            token_ekle(&l, TOKEN_SAG_KIVIRLI);
            break;
        case '(':
            l.konum++;
            l.parantez_derinligi++;
            token_ekle(&l, TOKEN_SOL_PARANTEZ);
            break;
        case ')':
            l.konum++;
            if (l.parantez_derinligi > 0) {
                l.parantez_derinligi--;
            }
            token_ekle(&l, TOKEN_SAG_PARANTEZ);
            break;
        case '=':
            if (l.konum + 1 < l.uzunluk && kaynak[l.konum + 1] == '=') {
                l.konum += 2;
                token_ekle(&l, TOKEN_ESIT_ESIT);
            } else {
                l.konum++;
                token_ekle(&l, TOKEN_ESITTIR);
            }
            break;
        case '!':
            if (l.konum + 1 < l.uzunluk && kaynak[l.konum + 1] == '=') {
                l.konum += 2;
                token_ekle(&l, TOKEN_ESIT_DEGIL);
            } else {
                hata_ayarla(hata, l.satir, "beklenmeyen karakter '!': '!=' mi demek istediniz?");
                return 0;
            }
            break;
        case '<':
            if (l.konum + 1 < l.uzunluk && kaynak[l.konum + 1] == '=') {
                l.konum += 2;
                token_ekle(&l, TOKEN_KUCUK_ESIT);
            } else {
                l.konum++;
                token_ekle(&l, TOKEN_KUCUK);
            }
            break;
        case '>':
            if (l.konum + 1 < l.uzunluk && kaynak[l.konum + 1] == '=') {
                l.konum += 2;
                token_ekle(&l, TOKEN_BUYUK_ESIT);
            } else {
                l.konum++;
                token_ekle(&l, TOKEN_BUYUK);
            }
            break;
        default:
            hata_ayarla(hata, l.satir, "beklenmeyen karakter: '%c'", c);
            return 0;
        }
    }

    if (l.satir_dolu) {
        token_ekle(&l, TOKEN_SATIR_SONU);
    }
    while (l.girinti_derinligi > 1) {
        l.girinti_derinligi--;
        token_ekle(&l, TOKEN_GERI_GIRINTI);
    }
    token_ekle(&l, TOKEN_DOSYA_SONU);
    return 1;
}

void token_listesini_bosalt(TokenListesi *liste)
{
    size_t i;

    if (liste == NULL) {
        return;
    }
    for (i = 0; i < liste->adet; i++) {
        free(liste->ogeler[i].metin);
    }
    free(liste->ogeler);
    liste->ogeler = NULL;
    liste->adet = 0;
    liste->kapasite = 0;
}
