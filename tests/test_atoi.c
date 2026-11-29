#include <limits.h>
#include <stdlib.h>
#include <stdio.h>
#include <stdbool.h>

int my_atoi(const char *nptr);

bool execute_tests(void) {
    bool failed = false;
    const char *tests[] = {
        "42",
        "-42",
        "+42",
        "0",
        "",
        "abc",                  // aucun chiffre : 0
        "   42",
        "\t\n\v\f\r 42",        // tous les espaces
        "12abc34",              // arrêt au premier non-chiffre
        "--42",                 // un seul signe
        "+-42",
        "- 42",                 // pas d'espace après le signe
        "  -0042",
        "2147483647",           // INT_MAX
        "-2147483648",          // INT_MIN
        NULL
    };

    for (int i = 0; tests[i]; i++) {
        int expected = atoi(tests[i]);
        int got = my_atoi(tests[i]);

        if (expected == got)
            printf("[SUCCESS] test %d ✅\n", i);
        else {
            printf("[FAIL] test %d ❌ : input=\"%s\" expected=%d got=%d\n", i, tests[i], expected, got);
            failed = true;
        }
        fflush(stdout);
    }
    return failed;
}

// Fuzzing différentiel : int aléatoires (INT_MIN/INT_MAX compris), espaces et signe '+' aléatoires.
#define FUZZ_RUNS 1000

bool fuzz_tests(void) {
    int fails = 0;
    const char spaces[] = " \t\n\v\f\r";
    srand(42);
    for (int i = 0; i < FUZZ_RUNS; i++) {
        char buf[64];
        int pos = 0;
        int value;
        if (i == 0)
            value = INT_MIN;
        else if (i == 1)
            value = INT_MAX;
        else
            value = (int)((unsigned)rand() << 16 ^ (unsigned)rand());
        int nspaces = rand() % 4;
        for (int k = 0; k < nspaces; k++)
            buf[pos++] = spaces[rand() % 6];
        if (value >= 0 && rand() % 2)
            buf[pos++] = '+';
        snprintf(buf + pos, sizeof(buf) - pos, "%d%s", value, rand() % 2 ? "abc" : "");

        int expected = atoi(buf);
        int got = my_atoi(buf);
        if (expected != got && fails++ < 5) {
            printf("[FAIL] fuzz %d ❌ : input=\"%s\" expected=%d got=%d\n", i, buf, expected, got);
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
