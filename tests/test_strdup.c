#include <string.h>
#include <stdlib.h>
#include <stdio.h>
#include <stdbool.h>

char *my_strdup(const char *s);

static char long_str[1024];

// ASan détecte un buffer trop petit (oubli du '\0') et les fuites.
bool execute_tests(void) {
    bool failed = false;
    memset(long_str, 'x', sizeof(long_str) - 1);
    const char *tests[] = {"", "a", "hello world", long_str, "\200\377", "abc\0def", NULL};

    for (int i = 0; tests[i]; i++) {
        char *got = my_strdup(tests[i]);

        if (got == NULL) {
            printf("[FAIL] test %d ❌ : input=\"%s\" : renvoie NULL\n", i, tests[i]);
            failed = true;
        } else if (got == tests[i]) {
            printf("[FAIL] test %d ❌ : input=\"%s\" : renvoie le pointeur d'origine au lieu d'une copie\n", i, tests[i]);
            failed = true;
        } else if (strcmp(got, tests[i]) != 0) {
            printf("[FAIL] test %d ❌ : input=\"%s\" expected=\"%s\" got=\"%s\"\n", i, tests[i], tests[i], got);
            failed = true;
        } else
            printf("[SUCCESS] test %d ✅\n", i);
        fflush(stdout);
        if (got != tests[i])
            free(got);
    }
    return failed;
}

int main(void) {
    if (execute_tests())
        return 1;
    return 0;
}
