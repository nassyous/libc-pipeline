#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <stdbool.h>

int my_strncmp(const char *s1, const char *s2, size_t n);

static int sign(int x) {
    return (x > 0) - (x < 0);
}

// Seul le signe du résultat compte.
bool execute_tests(void) {
    bool failed = false;
    struct { const char *s1; const char *s2; size_t n; } tests[] = {
        {"abc", "abc", 3},
        {"abc", "abd", 3},
        {"abd", "abc", 3},
        {"abc", "abd", 2},      // différence au-delà de n
        {"abc", "ab", 3},       // s2 plus courte
        {"ab", "abc", 3},       // s1 plus courte
        {"abc", "abc", 10},     // n plus grand que les chaînes
        {"abc", "xyz", 0},      // n = 0
        {"", "", 1},
        {"", "a", 1},
        {"a\200", "a\001", 2},  // comparaison en unsigned char
        {"abc\0x", "abc\0y", 5},// arrêt au '\0'
        {NULL, NULL, 0}
    };

    for (int i = 0; tests[i].s1; i++) {
        int expected = sign(strncmp(tests[i].s1, tests[i].s2, tests[i].n));
        int got = sign(my_strncmp(tests[i].s1, tests[i].s2, tests[i].n));

        if (expected == got)
            printf("[SUCCESS] test %d ✅\n", i);
        else {
            printf("[FAIL] test %d ❌ : s1=\"%s\" s2=\"%s\" n=%zu expected signe=%d got signe=%d\n",
                   i, tests[i].s1, tests[i].s2, tests[i].n, expected, got);
            failed = true;
        }
        fflush(stdout);
    }
    return failed;
}

// Fuzzing différentiel : chaînes aléatoires (octets non ASCII compris), seed fixe.
#define FUZZ_RUNS 1000

static void random_str(char *s, int max_len) {
    const char alphabet[] = {'a', 'b', 'z', (char)0x80, (char)0xff};
    int len = rand() % (max_len + 1);
    for (int i = 0; i < len; i++)
        s[i] = alphabet[rand() % 5];
    s[len] = '\0';
}

bool fuzz_tests(void) {
    int fails = 0;
    srand(42);
    for (int i = 0; i < FUZZ_RUNS; i++) {
        char s1[9];
        char s2[9];
        random_str(s1, 8);
        random_str(s2, 8);
        size_t n = rand() % 11;
        int expected = sign(strncmp(s1, s2, n));
        int got = sign(my_strncmp(s1, s2, n));
        if (expected != got && fails++ < 5) {
            printf("[FAIL] fuzz %d ❌ : s1=\"%s\" s2=\"%s\" n=%zu expected signe=%d got signe=%d\n",
                   i, s1, s2, n, expected, got);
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
