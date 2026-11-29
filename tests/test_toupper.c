#include <ctype.h>
#include <stdio.h>
#include <stdbool.h>

int my_toupper(int c);

bool execute_tests(void) {
    bool failed = false;

    for (int c = -1; c <= 255; c++) {
        int expected = toupper(c);
        int got = my_toupper(c);

        if (expected != got) {
            printf("[FAIL] c=%d ❌ : expected=%d got=%d\n", c, expected, got);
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
