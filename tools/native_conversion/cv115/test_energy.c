#include <assert.h>
#include <stdio.h>
#include "cv115_policy.h"

static unsigned checks;
#define OK(x) do { ++checks; assert(x); } while (0)

int main(void) {
    /* Active profile returns 999 regardless of original AP (0, 18, 99999) */
    OK(cv115_effective_energy(1, 1, 0, 0) == 999);
    OK(cv115_effective_energy(1, 1, 0, 18) == 999);
    OK(cv115_effective_energy(1, 1, 0, 99999) == 999);

    /* Inactive profile, unarmed, or closing fails closed to original AP */
    OK(cv115_effective_energy(0, 1, 0, 12) == 12);
    OK(cv115_effective_energy(1, 0, 0, 12) == 12);
    OK(cv115_effective_energy(1, 1, 1, 12) == 12);

    printf("PASS CV115 Infinite Energy policy checks=%u\n", checks);
    return 0;
}
