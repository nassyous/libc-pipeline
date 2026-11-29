#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <stdbool.h>

void *my_calloc(size_t nmemb, size_t size);

// ASan détecte une zone trop petite (écriture de nmemb * size octets) et les fuites.
bool execute_tests(void) {
    bool failed = false;
    struct { size_t nmemb; size_t size; bool overflow; } tests[] = {
        {1, 1, false},
        {10, 4, false},
        {100, 1, false},
        {1, 100, false},
        {SIZE_MAX, 2, true},            // overflow : NULL attendu
        {SIZE_MAX / 2 + 1, 2, true},    // overflow qui donne 0 : NULL attendu
        {0, 0, false}
    };

    for (int i = 0; tests[i].nmemb; i++) {
        size_t nmemb = tests[i].nmemb;
        size_t size = tests[i].size;
        unsigned char *got = my_calloc(nmemb, size);

        if (tests[i].overflow) {
            if (got != NULL) {
                printf("[FAIL] test %d ❌ : nmemb=%zu size=%zu : overflow, expected=NULL got=pointeur\n", i, nmemb, size);
                failed = true;
            } else
                printf("[SUCCESS] test %d ✅\n", i);
        } else if (got == NULL) {
            printf("[FAIL] test %d ❌ : nmemb=%zu size=%zu : renvoie NULL\n", i, nmemb, size);
            failed = true;
        } else {
            size_t k = 0;
            while (k < nmemb * size && got[k] == 0)
                k++;
            if (k < nmemb * size) {
                printf("[FAIL] test %d ❌ : nmemb=%zu size=%zu : octet %zu expected=0 got=%d\n", i, nmemb, size, k, got[k]);
                failed = true;
            } else {
                memset(got, 'x', nmemb * size);
                printf("[SUCCESS] test %d ✅\n", i);
            }
        }
        fflush(stdout);
        free(got);
    }
    return failed;
}

int main(void) {
    if (execute_tests())
        return 1;
    return 0;
}
