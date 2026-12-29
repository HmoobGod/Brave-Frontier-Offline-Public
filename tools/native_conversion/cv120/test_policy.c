#include <assert.h>
#include <stdio.h>
#include "cv120_policy.h"

int main(void) {
    struct cv120_series s = {0};
    /* 49 runs: 48 skipped, the last shows the sum, extra frames change nothing. */
    for (int rest = 49; rest > 1; rest--) {
        assert(cv120_step(&s, 1, 49, rest, 100, 10) == CV120_SKIP);
        assert(cv120_step(&s, 1, 49, rest, 100, 10) == CV120_SKIP);
    }
    assert(cv120_step(&s, 1, 49, 1, 100, 10) == CV120_SHOW_TOTAL);
    assert(cv120_step(&s, 1, 49, 1, cv120_cap(s.zel), cv120_cap(s.karma)) == CV120_ORIGINAL);
    assert(s.zel == 4900 && s.karma == 490);
    /* A new series starts from zero. */
    assert(cv120_step(&s, 1, 49, 49, 7, 1) == CV120_SKIP && s.zel == 7);
    /* Cancel mid-series shows what was earned, once. */
    assert(cv120_step(&s, 0, 49, 48, 5, 2) == CV120_SHOW_TOTAL && s.zel == 12 && s.karma == 3);
    assert(cv120_step(&s, 0, 49, 48, 12, 3) == CV120_ORIGINAL && s.zel == 12);
    /* Ordinary play is untouched; a single "repeat" shows its own result. */
    struct cv120_series t = {0};
    assert(cv120_step(&t, 0, 0, 0, 50, 5) == CV120_ORIGINAL && t.zel == 0);
    assert(cv120_step(&t, 1, 1, 1, 50, 5) == CV120_SHOW_TOTAL && t.zel == 50);
    assert(cv120_cap((int64_t)INT32_MAX + 1) == INT32_MAX);
    puts("PASS CV120 series policy");
    return 0;
}
