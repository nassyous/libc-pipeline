#include <string.h>
#include <stdio.h>
#include <stdbool.h>

#define SIZE 16

void *my_memcpy(void *dest, const void *src, size_t n);

bool execute_tests(void) {
    bool failed = false;
    const unsigned char src[SIZE] = "hello\0world\200\377!";  // '\0' au milieu
    size_t tests[] = {1, 5, 6, 12, SIZE, 0, (size_t)-1};

    for (int i = 0; tests[i] != (size_t)-1; i++) {
        size_t n = tests[i];
        unsigned char expected[SIZE];
        unsigned char got[SIZE];
        memset(expected, '#', SIZE);
        memset(got, '#', SIZE);

        memcpy(expected, src, n);
        void *ret = my_memcpy(got, src, n);

        if (ret != got) {
            printf("[FAIL] test %d ❌ : n=%zu : valeur de retour différente de dest\n", i, n);
            failed = true;
        } else if (memcmp(expected, got, SIZE) != 0) {
            size_t k = 0;
            while (expected[k] == got[k])
                k++;
            printf("[FAIL] test %d ❌ : n=%zu : octet %zu expected=%d got=%d\n",
                   i, n, k, expected[k], got[k]);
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
