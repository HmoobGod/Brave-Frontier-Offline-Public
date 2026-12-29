#ifndef CV120_POLICY_H
#define CV120_POLICY_H
#include <stdint.h>

/* One auto-repeat series. rest includes the run whose result is being shown. */
struct cv120_series { int live, count, rest; int64_t zel, karma; };
enum { CV120_ORIGINAL, CV120_SKIP, CV120_SHOW_TOTAL };

static inline int cv120_cap(int64_t v) { return v > INT32_MAX ? INT32_MAX : v < 0 ? 0 : (int)v; }

/* Call for every frame of a won result screen; a run is added only once.
 * A skipped run keeps answering CV120_SKIP until the screen changes. */
static inline int cv120_step(struct cv120_series *s, int repeating, int count, int rest, int zel, int karma) {
    int same = s->live && count == s->count;
    if (!repeating) {
        /* Cancelled mid-series: this last result still gets the running total. */
        if (!same || rest >= s->rest) return CV120_ORIGINAL;
        s->live = 0;
        s->zel += zel;
        s->karma += karma;
        return CV120_SHOW_TOTAL;
    }
    if (same && rest == s->rest) return rest > 1 ? CV120_SKIP : CV120_ORIGINAL;
    if (!same || rest > s->rest) { s->zel = 0; s->karma = 0; }
    s->live = 1;
    s->count = count;
    s->rest = rest;
    s->zel += zel;
    s->karma += karma;
    return rest > 1 ? CV120_SKIP : CV120_SHOW_TOTAL;
}
#endif
