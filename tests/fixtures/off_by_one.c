#include <stddef.h>

/* Bug : compte le '\0' final. */
size_t my_strlen(const char *s) {
    size_t i = 0;
    while (s[i])
        i++;
    return i + 1;
}
