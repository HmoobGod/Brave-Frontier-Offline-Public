#ifndef CV115_POLICY_H
#define CV115_POLICY_H

/* CV115 QoL: Infinite Energy client display & gate policy.
 * Returns 999 when active (fits cleanly inside the HUD numeric frame, exceeds
 * every mission energy cost in the game, and keeps the Energy bar 100% full).
 * Falls back to original energy value if profile is inactive or closing. */
enum { CV115_DISPLAY_ENERGY = 999 };

static inline int cv115_effective_energy(int profile, int armed_flag, int is_closing, int original_ap) {
    if (!profile || !armed_flag || is_closing) return original_ap;
    return CV115_DISPLAY_ENERGY;
}
#endif
