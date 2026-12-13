/*
 * parsc giris noktasi.
 *
 * Kullanim:
 *   parsc girdi.pars -o cikti.c          -> C kodu uretir
 *   parsc girdi.pars -o program(.exe)     -> sistemdeki C derleyicisiyle
 *                                           calistirilabilir dosya uretir
 */
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <windows.h>
#endif

#include "codegen.h"
#include "lexer.h"
#include "parser.h"
#include "parsc.h"

static void kullanim(FILE *akim, const char *program)
{
    fprintf(akim, "Kullanım: %s <girdi.pars> -o <çıktı.c|çalıştırılabilir>\n", program);
    fprintf(akim, "  Çıktı .c ile biterse C kodu üretilir;\n");
    fprintf(akim, "  aksi halde sistemdeki C derleyicisiyle çalıştırılabilir dosya üretilir.\n");
    fprintf(akim, "  Seçenekler: -o, --cikti <dosya>; -h, --yardim\n");
}

static char *dosya_oku(const char *yol, size_t *uzunluk)
{
    FILE *dosya = fopen(yol, "rb");
    long boyut;
    char *icerik;

    if (dosya == NULL) {
        fprintf(stderr, "parsc: '%s' açılamadı: %s\n", yol, strerror(errno));
        return NULL;
    }
    if (fseek(dosya, 0, SEEK_END) != 0) {
        fprintf(stderr, "parsc: '%s' dosya sonuna gidilemedi\n", yol);
        fclose(dosya);
        return NULL;
    }
    boyut = ftell(dosya);
    if (boyut < 0) {
        fprintf(stderr, "parsc: '%s' dosya boyutu okunamadı\n", yol);
        fclose(dosya);
        return NULL;
    }
    rewind(dosya);
    icerik = (char *)malloc((size_t)boyut + 1);
    if (icerik == NULL) {
        fprintf(stderr, "parsc: bellek yetersiz\n");
        fclose(dosya);
        return NULL;
    }
    if (fread(icerik, 1, (size_t)boyut, dosya) != (size_t)boyut) {
        fprintf(stderr, "parsc: '%s' dosyası tam okunamadı\n", yol);
        free(icerik);
        fclose(dosya);
        return NULL;
    }
    icerik[boyut] = '\0';
    fclose(dosya);
    *uzunluk = (size_t)boyut;
    return icerik;
}

static int c_uzantili_mi(const char *yol)
{
    size_t uzunluk = strlen(yol);

    return uzunluk >= 2 && yol[uzunluk - 2] == '.' &&
           (yol[uzunluk - 1] == 'c' || yol[uzunluk - 1] == 'C');
}

static int komut_var_mi(const char *komut)
{
    char sorgu[256];

#ifdef _WIN32
    snprintf(sorgu, sizeof sorgu, "where %s >NUL 2>&1", komut);
#else
    snprintf(sorgu, sizeof sorgu, "command -v %s >/dev/null 2>&1", komut);
#endif
    return system(sorgu) == 0;
}

static int c_derle(const char *c_kaynak, const char *cikti)
{
    static const char *const ADINLAR[] = { "cc", "gcc", "clang", "zig", "cl" };
    size_t i;

    for (i = 0; i < sizeof ADINLAR / sizeof ADINLAR[0]; i++) {
        const char *aday = ADINLAR[i];
        char komut[4096];
        int yazilan;
        int durum;

        if (!komut_var_mi(aday)) {
            continue;
        }
        if (strcmp(aday, "zig") == 0) {
            yazilan = snprintf(komut, sizeof komut, "zig cc \"%s\" -o \"%s\"", c_kaynak, cikti);
        } else if (strcmp(aday, "cl") == 0) {
            yazilan = snprintf(komut, sizeof komut, "cl /nologo /Fe:\"%s\" \"%s\"", cikti, c_kaynak);
        } else {
            yazilan = snprintf(komut, sizeof komut, "%s \"%s\" -o \"%s\"", aday, c_kaynak, cikti);
        }
        if (yazilan < 0 || (size_t)yazilan >= sizeof komut) {
            fprintf(stderr, "parsc: derleyici komutu çok uzun\n");
            return 0;
        }
        fprintf(stderr, "parsc: C derleyicisi: %s\n", aday);
        durum = system(komut);
        if (durum != 0) {
            fprintf(stderr, "parsc: C derleyicisi başarısız oldu (çıkış kodu %d)\n", durum);
            return 0;
        }
        return 1;
    }
    fprintf(stderr, "parsc: sistemde C derleyicisi bulunamadı (cc, gcc, clang, zig cc, cl).\n");
    return 0;
}

static int hatayi_bildir(const Hata *hata)
{
    fprintf(stderr, "parsc: derleme hatası: satır %d: %s\n", hata->satir, hata->mesaj);
    return 1;
}

int main(int argc, char **argv)
{
#ifdef _WIN32
    /* UTF-8 ciktisinin Windows konsolunda bozulmamasini saglar. */
    SetConsoleOutputCP(65001);
#endif
    const char *girdi;
    const char *cikti = NULL;
    char *kaynak;
    size_t uzunluk = 0;
    TokenListesi tokenler;
    Dugum *kok = NULL;
    Hata hata;
    int i;
    int sonuc = 1;

    if (argc >= 2 && (strcmp(argv[1], "-h") == 0 || strcmp(argv[1], "--yardim") == 0)) {
        kullanim(stdout, argv[0]);
        return 0;
    }
    if (argc < 2) {
        kullanim(stderr, argv[0]);
        return 2;
    }
    girdi = argv[1];
    for (i = 2; i < argc; i++) {
        if (strcmp(argv[i], "-o") == 0 || strcmp(argv[i], "--cikti") == 0) {
            if (i + 1 >= argc) {
                fprintf(stderr, "parsc: -o için dosya adı belirtilmedi\n");
                return 2;
            }
            cikti = argv[++i];
        } else {
            fprintf(stderr, "parsc: bilinmeyen seçenek: %s\n", argv[i]);
            kullanim(stderr, argv[0]);
            return 2;
        }
    }
    if (cikti == NULL) {
        fprintf(stderr, "parsc: çıktı dosyası belirtilmedi (-o <dosya>)\n");
        return 2;
    }

    kaynak = dosya_oku(girdi, &uzunluk);
    if (kaynak == NULL) {
        return 1;
    }

    if (!tokenlestir(kaynak, uzunluk, &tokenler, &hata)) {
        sonuc = hatayi_bildir(&hata);
        free(kaynak);
        token_listesini_bosalt(&tokenler);
        return sonuc;
    }
    if (!ayristir(&tokenler, &kok, &hata)) {
        sonuc = hatayi_bildir(&hata);
        token_listesini_bosalt(&tokenler);
        free(kaynak);
        return sonuc;
    }
    token_listesini_bosalt(&tokenler);

    if (c_uzantili_mi(cikti)) {
        FILE *dosya = fopen(cikti, "wb");

        if (dosya == NULL) {
            fprintf(stderr, "parsc: '%s' yazılamadı: %s\n", cikti, strerror(errno));
        } else if (!c_kodu_uret(kok, dosya, &hata)) {
            sonuc = hatayi_bildir(&hata);
        } else {
            sonuc = 0;
        }
        if (dosya != NULL) {
            fclose(dosya);
        }
    } else {
        size_t gecici_uzunluk = strlen(cikti) + 64;
        char *gecici = (char *)malloc(gecici_uzunluk);

        if (gecici == NULL) {
            fprintf(stderr, "parsc: bellek yetersiz\n");
        } else {
            int yazilan = snprintf(gecici, gecici_uzunluk, "%s.parsc-gecici.c", cikti);

            if (yazilan < 0 || (size_t)yazilan >= gecici_uzunluk) {
                fprintf(stderr, "parsc: geçici dosya adı çok uzun\n");
            } else {
                FILE *dosya = fopen(gecici, "wb");

                if (dosya == NULL) {
                    fprintf(stderr, "parsc: '%s' yazılamadı: %s\n", gecici, strerror(errno));
                } else {
                    int uretildi = c_kodu_uret(kok, dosya, &hata);

                    fclose(dosya);
                    if (!uretildi) {
                        sonuc = hatayi_bildir(&hata);
                    } else if (c_derle(gecici, cikti)) {
                        sonuc = 0;
                    }
                }
                remove(gecici);
            }
            free(gecici);
        }
    }

    dugumu_serbest_birak(kok);
    free(kaynak);
    return sonuc;
}
