#include <ctype.h>
#include <stdio.h>
#include <stdbool.h>

int my_isalpha(int c);

// Seul compte le fait que le résultat soit nul ou non nul.
bool execute_tests(void) {
    bool failed = false;

    for (int c = -1; c <= 255; c++) {
        bool expected = isalpha(c) != 0;
        bool got = my_isalpha(c) != 0;

        if (expected != got) {
            printf("[FAIL] c=%d ❌ : expected=%s got=%s\n", c,
                   expected ? "non nul" : "0", got ? "non nul" : "0");
            fflush(stdout);
            failed = true;
        }
    }
    if (!failed)
        printf("[SUCCESS] c de -1 à 255 ✅\n");
    return failed;
}

int main(void) {
    if (execute_tests())
        return 1;
    return 0;
}
