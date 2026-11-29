#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <stdbool.h>

#define SIZE 16

size_t my_strlcpy(char *dst, const char *src, size_t size);

bool execute_tests(void) {
    bool failed = false;
    struct { const char *src; size_t size; } tests[] = {
        {"hello", 10},      // assez de place
        {"hello", 6},       // place exacte
        {"hello", 5},       // troncature d'un caractère
        {"hello", 1},       // seulement le '\0'
        {"hello", 0},       // dst non modifié
        {"", 5},
        {"", 0},
        {NULL, 0}
    };

    for (int i = 0; tests[i].src; i++) {
        char expected[SIZE];
        char got[SIZE];
        memset(expected, '#', SIZE);
        memset(got, '#', SIZE);

        size_t ret_expected = strlcpy(expected, tests[i].src, tests[i].size);
        size_t ret_got = my_strlcpy(got, tests[i].src, tests[i].size);

        if (ret_expected != ret_got) {
            printf("[FAIL] test %d ❌ : src=\"%s\" size=%zu : retour expected=%zu got=%zu\n",
                   i, tests[i].src, tests[i].size, ret_expected, ret_got);
            failed = true;
        } else if (memcmp(expected, got, SIZE) != 0) {
            size_t k = 0;
            while (expected[k] == got[k])
                k++;
            printf("[FAIL] test %d ❌ : src=\"%s\" size=%zu : dst octet %zu expected=%d got=%d\n",
                   i, tests[i].src, tests[i].size, k, expected[k], got[k]);
            failed = true;
        } else
            printf("[SUCCESS] test %d ✅\n", i);
        fflush(stdout);
    }
    return failed;
}

// Fuzzing différentiel : longueurs de src et valeurs de size aléatoires.
#define FUZZ_RUNS 1000
#define FUZZ_SIZE 32

bool fuzz_tests(void) {
    int fails = 0;
    srand(42);
    for (int i = 0; i < FUZZ_RUNS; i++) {
        char src[FUZZ_SIZE];
        char expected[FUZZ_SIZE];
        char got[FUZZ_SIZE];
        int len = rand() % 21;
        for (int k = 0; k < len; k++)
            src[k] = 'a' + rand() % 26;
        src[len] = '\0';
        size_t size = rand() % 25;
        memset(expected, '#', FUZZ_SIZE);
        memset(got, '#', FUZZ_SIZE);

        size_t ret_expected = strlcpy(expected, src, size);
        size_t ret_got = my_strlcpy(got, src, size);
        if ((ret_expected != ret_got || memcmp(expected, got, FUZZ_SIZE) != 0) && fails++ < 5) {
            printf("[FAIL] fuzz %d ❌ : src=\"%s\" size=%zu : retour expected=%zu got=%zu%s\n",
                   i, src, size, ret_expected, ret_got,
                   ret_expected == ret_got ? ", contenu de dst différent" : "");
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
