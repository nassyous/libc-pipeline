#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <stdbool.h>

#define SIZE 16

void *my_memmove(void *dest, const void *src, size_t n);

// Copies à l'intérieur d'un même buffer : dest = buf + dst, src = buf + src.
bool execute_tests(void) {
    bool failed = false;
    const char init[SIZE + 1] = "0123456789abcdef";
    struct { size_t dst; size_t src; size_t n; } tests[] = {
        {2, 0, 8},      // chevauchement, dest après src
        {0, 2, 8},      // chevauchement, dest avant src
        {1, 0, 15},     // chevauchement maximal
        {0, 8, 8},      // sans chevauchement
        {4, 4, 8},      // dest == src
        {3, 1, 0},      // n = 0
        {0, 0, (size_t)-1}
    };

    for (int i = 0; tests[i].n != (size_t)-1; i++) {
        char expected[SIZE];
        char got[SIZE];
        memcpy(expected, init, SIZE);
        memcpy(got, init, SIZE);

        memmove(expected + tests[i].dst, expected + tests[i].src, tests[i].n);
        void *ret = my_memmove(got + tests[i].dst, got + tests[i].src, tests[i].n);

        if (ret != got + tests[i].dst) {
            printf("[FAIL] test %d ❌ : dest=buf+%zu src=buf+%zu n=%zu : valeur de retour différente de dest\n",
                   i, tests[i].dst, tests[i].src, tests[i].n);
            failed = true;
        } else if (memcmp(expected, got, SIZE) != 0) {
            printf("[FAIL] test %d ❌ : dest=buf+%zu src=buf+%zu n=%zu buf=\"%s\" : expected=\"%.16s\" got=\"%.16s\"\n",
                   i, tests[i].dst, tests[i].src, tests[i].n, init, expected, got);
            failed = true;
        } else
            printf("[SUCCESS] test %d ✅\n", i);
        fflush(stdout);
    }
    return failed;
}

// Fuzzing différentiel : positions et tailles aléatoires dans un buffer de 32 octets.
#define FUZZ_RUNS 1000
#define FUZZ_SIZE 32

bool fuzz_tests(void) {
    int fails = 0;
    srand(42);
    for (int i = 0; i < FUZZ_RUNS; i++) {
        unsigned char expected[FUZZ_SIZE];
        unsigned char got[FUZZ_SIZE];
        for (int k = 0; k < FUZZ_SIZE; k++)
            expected[k] = got[k] = (unsigned char)k;
        size_t dst = rand() % FUZZ_SIZE;
        size_t src = rand() % FUZZ_SIZE;
        size_t max = FUZZ_SIZE - (dst > src ? dst : src);
        size_t n = rand() % (max + 1);

        memmove(expected + dst, expected + src, n);
        void *ret = my_memmove(got + dst, got + src, n);
        if ((ret != got + dst || memcmp(expected, got, FUZZ_SIZE) != 0) && fails++ < 5) {
            printf("[FAIL] fuzz %d ❌ : dest=buf+%zu src=buf+%zu n=%zu : %s\n", i, dst, src, n,
                   ret != got + dst ? "valeur de retour différente de dest" : "contenu différent");
            fflush(stdout);
        }
    }
    if (!fails)
        printf("[SUCCESS] fuzz : %d entrées aléatoires ✅\n", FUZZ_RUNS);
    return fails > 0;
}

int main(void) {
    bool failed = execute_tests();
    failed |= fuzz_tests();
    return failed;
}
