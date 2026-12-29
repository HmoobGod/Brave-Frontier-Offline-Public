/* CV120 QoL: during auto-repeat, go from a won result straight to the game's own
 * "next run" check (the path it already takes after a lost run). The last result
 * screen shows Zel and Karma totals for the series. MissionEnd has already paid
 * every run before this screen updates. */
#include <sys/mman.h>
#include "cv120_policy.h"

static void (*cv120_orig_update)(void *);
static void *(*cv120_config)(void), *(*cv120_reward)(void), *(*cv120_state)(void);
static _Bool (*cv120_repeating)(void *);
static int (*cv120_count)(void *), (*cv120_rest)(void *), (*cv120_mission_state)(void *);
static int (*cv120_zel)(void *), (*cv120_karma)(void *);
static void (*cv120_set_zel)(void *, int), (*cv120_set_karma)(void *, int);
static void *(*cv120_new)(size_t);
static void (*cv120_new_check)(void *);
static struct cv120_series cv120_series;

static void cv120_update(void *self) {
    int error_state;
    memcpy(&error_state, (char *)self + 0x3e8, sizeof(error_state));
    if (armed && pthread_equal(mailbox.owner, pthread_self()) &&
        !__atomic_load_n(&closing, __ATOMIC_ACQUIRE) &&
        error_state != 0x50 && cv120_mission_state(cv120_state()) == 2) {
        void *config = cv120_config(), *reward = cv120_reward();
        int step = cv120_step(&cv120_series, cv120_repeating(config), cv120_count(config),
                              cv120_rest(config), cv120_zel(reward), cv120_karma(reward));
        if (step == CV120_SKIP) {
            void *next = cv120_new(0x388);
            cv120_new_check(next);
            void (**vtable)(void *, void *) = *(void (***)(void *, void *))self;
            vtable[0x318 / sizeof(void *)](self, next);
            return;
        }
        if (step == CV120_SHOW_TOTAL) {
            cv120_set_zel(reward, cv120_cap(cv120_series.zel));
            cv120_set_karma(reward, cv120_cap(cv120_series.karma));
            logline("PASS CV120: auto-repeat totals placed on final result screen");
        }
    }
    cv120_orig_update(self);
}

static int cv120_bind(void) {
#define CV120(p, name) *(void **)(&p) = sym(game_handle, name, game_base)
    CV120(cv120_orig_update, "_ZN18MissionResultScene11updateEventEv");
    CV120(cv120_config, "_ZN23MissionRepeatConfigInfo6sharedEv");
    CV120(cv120_repeating, "_ZN23MissionRepeatConfigInfo16getAutoRepeatFlgEv");
    CV120(cv120_count, "_ZN23MissionRepeatConfigInfo14getRepeatCountEv");
    CV120(cv120_rest, "_ZN23MissionRepeatConfigInfo18getRestRepeatCountEv");
    CV120(cv120_reward, "_ZN17MissionRewardInfo6sharedEv");
    CV120(cv120_zel, "_ZN17MissionRewardInfo6getZelEv");
    CV120(cv120_set_zel, "_ZN17MissionRewardInfo6setZelEi");
    CV120(cv120_karma, "_ZN17MissionRewardInfo8getKarmaEv");
    CV120(cv120_set_karma, "_ZN17MissionRewardInfo8setKarmaEi");
    CV120(cv120_state, "_ZN9UserState6sharedEv");
    CV120(cv120_mission_state, "_ZN9UserState15getMissionStateEv");
    CV120(cv120_new_check, "_ZN29MissionResultRepeatCheckSceneC1Ev");
#undef CV120
    *(void **)(&cv120_new) = dlsym(game_handle, "_Znwm");
    void **slot = (void **)((char *)game_base + 0x27a7428);
    int ready =
        cv112_at((void *)cv120_orig_update, 0x18cb2bc) &&
        cv112_at((void *)cv120_config, 0x1268234) &&
        cv112_at((void *)cv120_repeating, 0x12683d4) &&
        cv112_at((void *)cv120_count, 0x12683e8) &&
        cv112_at((void *)cv120_rest, 0x1268424) &&
        cv112_at((void *)cv120_reward, 0x126851c) &&
        cv112_at((void *)cv120_zel, 0x1268d04) &&
        cv112_at((void *)cv120_set_zel, 0x1268c6c) &&
        cv112_at((void *)cv120_karma, 0x1268dac) &&
        cv112_at((void *)cv120_set_karma, 0x1268d14) &&
        cv112_at((void *)cv120_state, 0x12455c0) &&
        cv112_at((void *)cv120_mission_state, 0x1246dd8) &&
        cv112_at((void *)cv120_new_check, 0x18c7424) && cv120_new &&
        cv112_word(0x18cb2f0, 0xb943e808u) && /* ldr w8, [x0, #0x3e8] */
        cv112_word(0x18cb550, 0x52807100u) && /* mov w0, #0x388 */
        cv112_word(0x18cb56c, 0xf9418d08u) && /* ldr x8, [x8, #0x318] */
        *slot == (void *)cv120_orig_update;
    if (ready) {
        uintptr_t size = (uintptr_t)sysconf(_SC_PAGESIZE);
        void *page = (void *)((uintptr_t)slot & ~(size - 1));
        ready = !mprotect(page, size, PROT_READ | PROT_WRITE);
        if (ready) {
            *slot = (void *)cv120_update;
            if (mprotect(page, size, PROT_READ)) logline("NOTE CV120: vtable page left writable");
        }
    }
    logline(ready ? "PASS CV120: repeat result summary bound"
                  : "NOTE CV120: repeat result summary inactive; original screens retained");
    return 1;
}
