#include <assert.h>
#include <stdio.h>
#include "cv121_policy.h"

static struct cv121_series s, t;

int main(void) {
    /* 49 runs: 48 skipped, the last shows everything. */
    for (int rest = 49; rest >= 1; rest--) {
        assert(cv121_open(&s, 1, 49, rest) == (rest > 1 ? CV121_ADD : CV121_ADD_LAST));
        assert(cv121_open(&s, 1, 49, rest) == CV121_IGNORE);
        cv121_add_rewards(&s, 100, 10, 1000, 0, rest == 49 ? 5 : 9, rest == 49 ? 7 : 1, rest == 30);
        cv121_add_item(&s, "10000", 5, 2);
        cv121_add_item(&s, "1000", 4, 1);
        cv121_add_units(&s, "1:2:0:1,3:4:1:1", 15);
    }
    assert(s.zel == 4900 && s.karma == 490 && s.exp == 49000);
    assert(s.before_lv == 5 && s.before_exp == 7 && s.lv_up == 1);
    assert(s.item_count == 2 && s.items[0].n == 98 && s.items[1].n == 49);
    assert(s.unit_count == 98 && s.unit_len == strlen(s.units) && s.unit_len == 49 * 16 - 1);
    /* The next series starts clean. */
    assert(cv121_open(&s, 1, 49, 49) == CV121_ADD && !s.zel && !s.unit_len && !s.item_count);
    /* Cancel mid-series still shows the total, once. */
    assert(cv121_open(&s, 0, 49, 48) == CV121_ADD_LAST);
    assert(cv121_open(&s, 0, 49, 48) == CV121_IGNORE);
    /* Ordinary play is untouched. */
    assert(cv121_open(&t, 0, 0, 0) == CV121_IGNORE);
    /* Limits and bad input never overflow. */
    char id[8];
    for (int i = 0; i < 500; i++) {
        int n = snprintf(id, sizeof(id), "%d", i);
        cv121_add_item(&t, id, (size_t)n, 1);
        cv121_add_units(&t, "99999999:99999999:1:1", 21);
    }
    assert(t.item_count == CV121_ITEMS && t.unit_count == CV121_UNITS && t.unit_len < sizeof(t.units));
    cv121_add_item(&t, "01234567890123456789012", 23, 1);
    cv121_add_units(&t, ",,", 2);
    assert(cv121_cap((int64_t)INT32_MAX + 1) == INT32_MAX);
    puts("PASS CV121 series totals");
    return 0;
}
