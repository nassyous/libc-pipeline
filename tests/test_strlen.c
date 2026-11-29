#include <string.h>
#include <stdio.h>
#include <stdbool.h>

size_t my_strlen(const char *s);

static char long_str[4096];

bool execute_tests(void) {
    bool failed = false;
    memset(long_str, 'x', sizeof(long_str) - 1);
    const char *tests[] = {
        "",
        "a",
        "hello",
        "hello world",
        long_str,               // 4095 caractères
        "\200\377",             // octets non ASCII (char signé)
        "abc\0def",             // '\0' au milieu : doit s'arrêter à 3
        "hello world" + 1,      // pointeur non aligné
        NULL
    };

    for (int i = 0; tests[i]; i++) {
        size_t ret1 = strlen(tests[i]);
        size_t ret2 = my_strlen(tests[i]);

        if (ret1 == ret2)
            printf("[SUCCESS] test %d ✅\n", i);
        else {
            printf("[FAIL] test %d ❌ : input=\"%s\" expected=%zu got=%zu\n", i, tests[i], ret1, ret2);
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
