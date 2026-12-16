/* CV115 QoL: Native Infinite Energy client hook on UserTeamInfo::getActionPoint().
 * Paired with pre-start SQLite energy top-up (99999) so both client UI/gates and
 * embedded server UserEnergy::consume always succeed without touching gems or saves. */
#include "cv115_policy.h"

static int (*cv115_orig_get_ap)(void *);
static int cv115_energy_ready, cv115_energy_logged;

__attribute__((visibility("default"), noinline)) int cv115_get_ap(void *) __asm__("_ZN12UserTeamInfo14getActionPointEv");
int cv115_get_ap(void *self) {
    if (!cv115_orig_get_ap) stop("STOP CV115: original getActionPoint unavailable");
    int orig = cv115_orig_get_ap(self);
    int out = cv115_effective_energy(cv115_energy_ready, armed, __atomic_load_n(&closing, __ATOMIC_ACQUIRE), orig);
    if (cv115_energy_ready && !cv115_energy_logged && out == CV115_DISPLAY_ENERGY) {
        cv115_energy_logged = 1;
        logline("PASS CV115: native Infinite Energy active (client display/gate=999)");
    }
    return out;
}

static int cv115_bind(const char *game) {
    *(void **)(&cv115_orig_get_ap) = sym(game_handle, "_ZN12UserTeamInfo14getActionPointEv", game_base);
    if (!cv115_orig_get_ap || (void *)cv115_orig_get_ap == (void *)cv115_get_ap) return 0;
    cv115_energy_ready =
        cv112_at((void *)cv115_orig_get_ap, 0x12ab038) &&
        cv112_word(0x12ab038, 0xb9404808u) &&
        cv112_word(0x12ab03c, 0x39413009u) &&
        cv112_word(0x12ab040, 0x4a090100u) &&
        cv112_word(0x12ab044, 0xd65f03c0u) &&
        cv49_bound_slot(game, "_ZN12UserTeamInfo14getActionPointEv", game_base, (void *)cv115_get_ap);
    logline(cv115_energy_ready
                ? "PASS CV115: exact V26 Infinite Energy profile and JUMP_SLOT bound"
                : "NOTE CV115: Infinite Energy profile inactive; original energy retained");
    return 1;
}
