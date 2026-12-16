/* CV114 QoL: Auto-start native Auto Battle once per battle when player party is
 * ready for input. Uses V26's genuine MissionBattleManager::sgToggleAutoBattle.
 * Player-only automation; manual toggle-off is preserved; enemy/NPC AI untouched. */
#include "cv114_policy.h"

static void (*cv114_orig_update_menu_btn)(void *);
static _Bool (*cv114_is_auto_on)(void *);
static void (*cv114_toggle_auto)(void *);
static const unsigned char *cv114_func_autobattle;
static int cv114_auto_ready, cv114_auto_logged;
static void *cv114_last_mgr;
static void *cv114_last_party;

__attribute__((visibility("default"), noinline)) void cv114_update_menu_btn(void *) __asm__("_ZN20MissionBattleManager13updateMenuBtnEv");
void cv114_update_menu_btn(void *self) {
    void *caller = __builtin_extract_return_addr(__builtin_return_address(0));
    if (!cv114_orig_update_menu_btn) stop("STOP CV114: original updateMenuBtn unavailable");
    cv114_orig_update_menu_btn(self);
    if (!cv114_auto_ready || !self || !armed ||
        !pthread_equal(mailbox.owner, pthread_self()) ||
        __atomic_load_n(&closing, __ATOMIC_ACQUIRE)) {
        return;
    }
    uintptr_t pc = (uintptr_t)caller - (uintptr_t)game_base;
    if (!cv114_autobattle_site(pc)) return;
    if (!cv114_func_autobattle || !(*cv114_func_autobattle)) return;
    void *user = cv113_user ? cv113_user() : 0;
    if (!user || !cv113_tutorial) return;
    int tuto = cv113_tutorial(user) ? 1 : 0;
    void *btn = at(self, 0x590);
    void *lbl = at(self, 0x598);
    void *party = at(self, 0x168);
    if (!btn || !lbl || !party) return;
    if (self == cv114_last_mgr && party == cv114_last_party) return;
    void **vtable = *(void ***)party;
    if (!vtable || !vtable[0x48 / sizeof(void *)]) return;
    typedef _Bool (*cv114_party_ready_fn)(void *);
    cv114_party_ready_fn party_ready_fn = (cv114_party_ready_fn)vtable[0x48 / sizeof(void *)];
    int ready = party_ready_fn(party) ? 1 : 0;
    int is_on = cv114_is_auto_on(self) ? 1 : 0;
    if (cv114_autobattle_allowed(1, 1, 1, 0, pc, tuto, 1, 1, ready, is_on, 0)) {
        cv114_last_mgr = self;
        cv114_last_party = party;
        cv114_toggle_auto(self);
        if (!cv114_auto_logged && cv114_is_auto_on(self)) {
            cv114_auto_logged = 1;
            logline("PASS CV114: native Auto Battle auto-started on first player-ready frame (manual toggle preserved)");
        }
    }
}

static int cv114_bind(const char *game) {
    *(void **)(&cv114_orig_update_menu_btn) = sym(game_handle, "_ZN20MissionBattleManager13updateMenuBtnEv", game_base);
    if (!cv114_orig_update_menu_btn || (void *)cv114_orig_update_menu_btn == (void *)cv114_update_menu_btn) return 0;
    *(void **)(&cv114_is_auto_on) = sym(game_handle, "_ZN20MissionBattleManager14isAutoBattleOnEv", game_base);
    *(void **)(&cv114_toggle_auto) = sym(game_handle, "_ZN20MissionBattleManager18sgToggleAutoBattleEv", game_base);
    cv114_func_autobattle = (const unsigned char *)sym(game_handle, "FUNC_AUTOBATTLE", game_base);
    cv114_auto_ready =
        cv112_at((void *)cv114_orig_update_menu_btn, 0x1078d40) &&
        cv112_at((void *)cv114_is_auto_on, 0x1079af0) &&
        cv112_at((void *)cv114_toggle_auto, 0x1c39510) &&
        cv112_at((void *)(uintptr_t)cv114_func_autobattle, 0x288742d) &&
        cv112_word(0x1078d40, 0xa9be4ff4u) &&
        cv112_word(0x1078d44, 0xa9017bfdu) &&
        cv112_word(0x1078d48, 0x910043fdu) &&
        cv112_word(0x1079af0, 0x39562000u) &&
        cv112_word(0x1079af4, 0xd65f03c0u) &&
        cv112_word(0x1c39510, 0xd102c3ffu) &&
        cv112_word(0x1c39544, 0x39562008u) &&
        cv112_word(0x1c3954c, 0x52000109u) &&
        cv112_word(0x1c39554, 0x39162269u) &&
        cv112_word(0x10783b0, 0x97ee6008u) &&
        cv112_word(0x1078400, 0x39562268u) &&
        cv112_word(0x107840c, 0x97ef9481u) &&
        cv49_bound_slot(game, "_ZN20MissionBattleManager13updateMenuBtnEv", game_base, (void *)cv114_update_menu_btn);
    logline(cv114_auto_ready
                ? "PASS CV114: exact V26 Auto Battle auto-start profile and JUMP_SLOT bound"
                : "NOTE CV114: Auto Battle auto-start profile inactive; original manual toggle retained");
    return 1;
}
