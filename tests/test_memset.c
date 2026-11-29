#include <string.h>
#include <stdio.h>
#include <stdbool.h>

#define SIZE 16

void *my_memset(void *s, int c, size_t n);

bool execute_tests(void) {
    bool failed = false;
    struct { int c; size_t n; } tests[] = {
        {'A', SIZE},
        {0, 5},
        {'A' + 256, 8},     // c converti en unsigned char : 'A'
        {-1, 3},            // 0xFF
        {'x', 0},           // n = 0 : rien n'est écrit
        {-2, 0}
    };

    for (int i = 0; tests[i].c != -2; i++) {
        unsigned char expected[SIZE];
        unsigned char got[SIZE];
        memset(expected, '#', SIZE);
        memset(got, '#', SIZE);

        memset(expected, tests[i].c, tests[i].n);
        void *ret = my_memset(got, tests[i].c, tests[i].n);

        if (ret != got) {
            printf("[FAIL] test %d ❌ : c=%d n=%zu : valeur de retour différente de s\n",
                   i, tests[i].c, tests[i].n);
            failed = true;
        } else if (memcmp(expected, got, SIZE) != 0) {
            size_t k = 0;
            while (expected[k] == got[k])
                k++;
            printf("[FAIL] test %d ❌ : c=%d n=%zu : octet %zu expected=%d got=%d\n",
                   i, tests[i].c, tests[i].n, k, expected[k], got[k]);
            failed = true;
        } else
            printf("[SUCCESS] test %d ✅\n", i);
        fflush(stdout);
    }
    return failed;
}

int main(void) {
    if (execute_tests())
        return 1;
    return 0;
}
