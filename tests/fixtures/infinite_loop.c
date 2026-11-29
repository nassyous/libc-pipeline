#include <stddef.h>

/* Bug : i n'est jamais incrémenté. */
size_t my_strlen(const char *s) {
    size_t i = 0;
    while (s[i]) {
    }
    return i;
}
