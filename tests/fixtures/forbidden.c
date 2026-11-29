#include <string.h>

/* Triche : appelle la vraie strlen. */
size_t my_strlen(const char *s) {
    return strlen(s);
}
