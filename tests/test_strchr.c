#include <string.h>
#include <stdio.h>
#include <stdbool.h>

char *my_strchr(const char *s, int c);

// Affiche un résultat sous la forme "s+N" ou "NULL".
static void print_ptr(const char *s, const char *p) {
    if (p)
        printf("s+%td", p - s);
    else
        printf("NULL");
}

bool execute_tests(void) {
    bool failed = false;
    struct { const char *s; int c; } tests[] = {
        {"hello", 'h'},         // premier caractère
        {"hello", 'l'},         // première occurrence seulement
        {"hello", 'o'},         // dernier caractère
        {"hello", 'z'},         // absent : NULL
        {"hello", '\0'},        // '\0' final : pointeur sur la fin
        {"", '\0'},
        {"", 'a'},
        {"hello", 'l' + 256},   // c converti en char : cherche 'l'
        {"a\200b", 128},        // octet non ASCII
        {NULL, 0}
    };

    for (int i = 0; tests[i].s; i++) {
        const char *expected = strchr(tests[i].s, tests[i].c);
        const char *got = my_strchr(tests[i].s, tests[i].c);

        if (expected == got)
            printf("[SUCCESS] test %d ✅\n", i);
        else {
            printf("[FAIL] test %d ❌ : s=\"%s\" c=%d expected=", i, tests[i].s, tests[i].c);
            print_ptr(tests[i].s, expected);
            printf(" got=");
            print_ptr(tests[i].s, got);
            printf("\n");
            failed = true;
        }
        fflush(stdout);
    }
    return failed;
}

int main(void) {
    if (execute_tests())
        return 1;
    return 0;
}
