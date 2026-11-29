#include <stddef.h>

/* Bug : point-virgule manquant. */
size_t my_strlen(const char *s) {
    size_t i = 0;
    while (s[i])
        i++;
    return i
}
