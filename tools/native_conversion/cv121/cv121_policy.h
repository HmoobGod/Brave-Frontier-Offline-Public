#ifndef CV121_POLICY_H
#define CV121_POLICY_H
#include <stdint.h>
#include <string.h>

/* One auto-repeat series. rest includes the run whose result is being shown. */
#define CV121_ITEMS 128
#define CV121_UNITS 200
#define CV121_UNIT_TEXT 8192
struct cv121_item { char id[23]; int n; };
struct cv121_series {
    int live, count, rest;
    int64_t zel, karma, exp, exp_guild;
    int before_lv, before_exp, lv_up;
    int item_count, unit_count;
    size_t unit_len;
    struct cv121_item items[CV121_ITEMS];
    char units[CV121_UNIT_TEXT];
};
enum { CV121_ORIGINAL, CV121_SKIP, CV121_SHOW_TOTAL };
enum { CV121_IGNORE, CV121_ADD, CV121_ADD_LAST };

static inline int cv121_cap(int64_t v) { return v > INT32_MAX ? INT32_MAX : v < 0 ? 0 : (int)v; }

/* Called once when a result screen opens. Says whether this run joins the series. */
static inline int cv121_open(struct cv121_series *s, int repeating, int count, int rest) {
    int same = s->live && count == s->count;
    if (!repeating) {
        /* Cancelled mid-series: this last result still gets the running total. */
        if (!same || rest >= s->rest) return CV121_IGNORE;
        s->live = 0;
        return CV121_ADD_LAST;
    }
    if (same && rest == s->rest) return CV121_IGNORE;
    if (!same || rest > s->rest) memset(s, 0, sizeof(*s));
    s->live = 1;
    s->count = count;
    s->rest = rest;
    return rest > 1 ? CV121_ADD : CV121_ADD_LAST;
}

static inline void cv121_add_rewards(struct cv121_series *s, int zel, int karma, int exp,
                                     int exp_guild, int before_lv, int before_exp, int lv_up) {
    if (!s->before_lv) { s->before_lv = before_lv; s->before_exp = before_exp; }
    s->zel += zel;
    s->karma += karma;
    s->exp += exp;
    s->exp_guild += exp_guild;
    s->lv_up |= lv_up;
}

static inline void cv121_add_item(struct cv121_series *s, const char *id, size_t len, int n) {
    if (!len || len >= sizeof(s->items[0].id) || n <= 0) return;
    int i = 0;
    while (i < s->item_count && (strlen(s->items[i].id) != len || memcmp(s->items[i].id, id, len))) i++;
    if (i == s->item_count) {
        if (i == CV121_ITEMS) return;
        memcpy(s->items[i].id, id, len);
        s->items[i].id[len] = 0;
        s->item_count++;
    }
    s->items[i].n = cv121_cap((int64_t)s->items[i].n + n);
}

/* text is the game's own list: unit:userunit:new:row,unit:userunit:new:row */
static inline void cv121_add_units(struct cv121_series *s, const char *text, size_t len) {
    size_t at = 0;
    while (at < len && s->unit_count < CV121_UNITS) {
        size_t end = at;
        while (end < len && text[end] != ',') end++;
        size_t n = end - at;
        if (n && s->unit_len + n + 2 <= sizeof(s->units)) {
            if (s->unit_len) s->units[s->unit_len++] = ',';
            memcpy(s->units + s->unit_len, text + at, n);
            s->unit_len += n;
            s->units[s->unit_len] = 0;
            s->unit_count++;
        }
        at = end + 1;
    }
}
#endif
