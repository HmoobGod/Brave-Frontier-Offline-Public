#ifndef CV114_POLICY_H
#define CV114_POLICY_H
#include <stdint.h>

/* Exact return address of MissionBattleManager::updateMenuBtn() call inside
 * MissionBattleManager::updateChild() in pinned V26 libgame.so.
 * Never auto-enable Auto Battle from arbitrary or unknown callers. */
static inline int cv114_autobattle_site(uintptr_t pc) {
    return pc == 0x10783b4u;
}

/* Player-only Auto Battle auto-start policy:
 * - Requires verified V26 profile, armed runtime, GL owner thread, not closing
 * - Exact MissionBattleManager::updateChild() return site (0x10783b4)
 * - Never during tutorial
 * - Requires native FUNC_AUTOBATTLE enabled, Auto Battle UI nodes present, and
 *   player party ready for input
 * - Activates only when Auto Battle is currently OFF and has NOT already been
 *   auto-started for this (manager, party) battle instance, preserving full
 *   manual toggle-off fallback during the battle. */
static inline int cv114_autobattle_allowed(
    int profile,
    int armed_flag,
    int gl_owner,
    int is_closing,
    uintptr_t pc,
    int tutorial,
    int func_autobattle,
    int has_ui_nodes,
    int party_ready,
    int is_auto_on,
    int already_started
) {
    return profile && armed_flag && gl_owner && !is_closing &&
           cv114_autobattle_site(pc) && !tutorial && func_autobattle &&
           has_ui_nodes && party_ready && !is_auto_on && !already_started;
}
#endif
