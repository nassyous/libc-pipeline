#include <stddef.h>

size_t my_strlen(const char *s) {
    size_t i = 0;
    for (; s[i]; i++);
    return i;
}
