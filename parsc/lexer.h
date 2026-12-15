/*
 * parsc lexer arayuzu: UTF-8 kaynagi token listesine cevirir.
 */
#ifndef PARSC_LEXER_H
#define PARSC_LEXER_H

#include <stddef.h>

#include "parsc.h"

typedef enum {
    TOKEN_SAYI,
    TOKEN_ONDALIK,
    TOKEN_METIN,
    TOKEN_TANIMLATICI,
    TOKEN_ANAHTAR,
    TOKEN_ARTI,
    TOKEN_EKSI,
    TOKEN_YILDIZ,
    TOKEN_BOLU,
    TOKEN_YUZDE,
    TOKEN_ESITTIR,
    TOKEN_ESIT_ESIT,
    TOKEN_ESIT_DEGIL,
    TOKEN_KUCUK,
    TOKEN_BUYUK,
    TOKEN_KUCUK_ESIT,
    TOKEN_BUYUK_ESIT,
    TOKEN_IKI_NOKTA,
    TOKEN_SOL_PARANTEZ,
    TOKEN_SAG_PARANTEZ,
    TOKEN_VIRGUL,
    TOKEN_NOKTA,
    TOKEN_SOL_KOSELI,
    TOKEN_SAG_KOSELI,
    TOKEN_SOL_KIVIRLI,
    TOKEN_SAG_KIVIRLI,
    TOKEN_SATIR_SONU,
    TOKEN_GIRINTI,
    TOKEN_GERI_GIRINTI,
    TOKEN_DOSYA_SONU
} TokenTuru;

typedef struct {
    TokenTuru tur;
    int satir;
    char *metin;          /* tanimlayici, anahtar sozcuk, metin ya da sayi metni */
    long long tam_deger;
    double ondalik_deger;
} Token;

typedef struct {
    Token *ogeler;
    size_t adet;
    size_t kapasite;
} TokenListesi;

/* Kaynagi tokenlestirir; hata durumunda 0 doner ve *hata doldurulur. */
int tokenlestir(const char *kaynak, size_t uzunluk, TokenListesi *liste, Hata *hata);

/* Token listesinin sahip oldugu bellegi serbest birakir. */
void token_listesini_bosalt(TokenListesi *liste);

/* Hata mesajlarinda kullanilan Turkce token adi. */
const char *token_turu_adi(TokenTuru tur);

#endif /* PARSC_LEXER_H */