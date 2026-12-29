/* CV121 QoL: during auto-repeat, go from a won result straight to the game's own
 * "next run" check (the path it already takes after a lost run). The last result
 * screens show Zel, Karma, EXP, units and items for the whole series. MissionEnd
 * has already paid every run; everything changed here is what the screens read. */
#include <sys/mman.h>
#include "cv121_policy.h"

/* libc++ std::string. Short: size*2 in byte 0. Long: capacity|1, size, data. */
typedef struct { unsigned char b[24]; } cv121_str;

static void (*cv121_orig_init)(void *), (*cv121_orig_update)(void *);
static void *(*cv121_config)(void), *(*cv121_reward)(void), *(*cv121_state)(void), *(*cv121_drops)(void);
static _Bool (*cv121_repeating)(void *);
static int (*cv121_count)(void *), (*cv121_rest)(void *), (*cv121_mission_state)(void *);
static int (*cv121_zel)(void *), (*cv121_karma)(void *), (*cv121_exp)(void *), (*cv121_exp_guild)(void *);
static int (*cv121_before_lv)(void *), (*cv121_before_exp)(void *), (*cv121_lv_up)(void *);
static void (*cv121_set_zel)(void *, int), (*cv121_set_karma)(void *, int), (*cv121_set_exp)(void *, int);
static void (*cv121_set_exp_guild)(void *, int), (*cv121_set_before_lv)(void *, int);
static void (*cv121_set_before_exp)(void *, int), (*cv121_set_lv_up)(void *, int);
static cv121_str (*cv121_units)(void *), (*cv121_item_id)(void *);
static void (*cv121_set_units)(void *, cv121_str), (*cv121_add_drop)(void *, cv121_str);
static void *(*cv121_item_list)(void *);
static int (*cv121_item_num)(void *);
static void *(*cv121_new)(size_t);
static void (*cv121_delete)(void *), (*cv121_new_check)(void *);
static struct cv121_series cv121_series;
static void *cv121_skip_scene;

static const char *cv121_text(const cv121_str *s, size_t *len) {
    const char *data;
    if (s->b[0] & 1) {
        memcpy(len, s->b + 8, sizeof(*len));
        memcpy(&data, s->b + 16, sizeof(data));
    } else {
        *len = s->b[0] >> 1;
        data = (const char *)s->b + 1;
    }
    return data;
}

static void cv121_free(cv121_str *s) {
    void *data;
    if (!(s->b[0] & 1)) return;
    memcpy(&data, s->b + 16, sizeof(data));
    cv121_delete(data);
}

/* Items collected in the run just finished, as the materials screen reads them. */
static void cv121_each_item(void (*visit)(const char *, size_t, int, void *), void *arg) {
    void *list = cv121_item_list(cv121_drops());
    if (!list) return;
    void **item = at(list, 0x18), **end = at(list, 0x20);
    for (; item && item < end; item++) {
        cv121_str id = cv121_item_id(*item);
        size_t len;
        const char *text = cv121_text(&id, &len);
        visit(text, len, cv121_item_num(*item), arg);
        cv121_free(&id);
    }
}

static void cv121_collect(const char *id, size_t len, int n, void *arg) {
    cv121_add_item(arg, id, len, n);
}

struct cv121_find { const char *id; size_t len; int n; };
static void cv121_match(const char *id, size_t len, int n, void *arg) {
    struct cv121_find *f = arg;
    if (len == f->len && !memcmp(id, f->id, len)) f->n += n;
}

static void cv121_show_totals(void *reward) {
    struct cv121_series *s = &cv121_series;
    cv121_set_zel(reward, cv121_cap(s->zel));
    cv121_set_karma(reward, cv121_cap(s->karma));
    cv121_set_exp(reward, cv121_cap(s->exp));
    cv121_set_exp_guild(reward, cv121_cap(s->exp_guild));
    if (s->before_lv) {
        cv121_set_before_lv(reward, s->before_lv);
        cv121_set_before_exp(reward, s->before_exp);
    }
    cv121_set_lv_up(reward, s->lv_up);

    if (s->unit_len) {
        /* The setter copies, so lend it our buffer. */
        cv121_str units;
        size_t cap = sizeof(s->units) | 1;
        const char *data = s->units;
        memcpy(units.b, &cap, sizeof(cap));
        memcpy(units.b + 8, &s->unit_len, sizeof(s->unit_len));
        memcpy(units.b + 16, &data, sizeof(data));
        cv121_set_units(reward, units);
    }

    /* The list already holds the last run; add what earlier runs collected. */
    for (int i = 0; i < s->item_count; i++) {
        struct cv121_find f = {s->items[i].id, strlen(s->items[i].id), 0};
        cv121_each_item(cv121_match, &f);
        cv121_str id = {{0}};
        id.b[0] = (unsigned char)(f.len << 1);
        memcpy(id.b + 1, f.id, f.len);
        for (int left = s->items[i].n - f.n; left > 0; left--) cv121_add_drop(cv121_drops(), id);
    }
}

static void cv121_init(void *self) {
    int error_state;
    memcpy(&error_state, (char *)self + 0x3e8, sizeof(error_state));
    cv121_skip_scene = 0;
    if (armed && pthread_equal(mailbox.owner, pthread_self()) &&
        !__atomic_load_n(&closing, __ATOMIC_ACQUIRE) &&
        error_state != 0x50 && cv121_mission_state(cv121_state()) == 2) {
        void *config = cv121_config(), *reward = cv121_reward();
        int step = cv121_open(&cv121_series, cv121_repeating(config), cv121_count(config),
                              cv121_rest(config));
        if (step != CV121_IGNORE) {
            cv121_add_rewards(&cv121_series, cv121_zel(reward), cv121_karma(reward),
                              cv121_exp(reward), cv121_exp_guild(reward),
                              cv121_before_lv(reward), cv121_before_exp(reward),
                              cv121_lv_up(reward));
            cv121_str units = cv121_units(reward);
            size_t len;
            const char *text = cv121_text(&units, &len);
            cv121_add_units(&cv121_series, text, len);
            cv121_free(&units);
            cv121_each_item(cv121_collect, &cv121_series);
        }
        if (step == CV121_ADD) {
            /* The original screen setup takes this run's reward off the shown
             * balance to animate it back. A skipped screen never does that. */
            cv121_set_zel(reward, 0);
            cv121_set_karma(reward, 0);
            cv121_skip_scene = self;
        } else if (step == CV121_ADD_LAST) {
            cv121_show_totals(reward);
            logline("PASS CV121: auto-repeat totals placed on final result screens");
        }
    }
    cv121_orig_init(self);
}

static void cv121_update(void *self) {
    if (self == cv121_skip_scene) {
        void *next = cv121_new(0x388);
        cv121_new_check(next);
        void (**vtable)(void *, void *) = *(void (***)(void *, void *))self;
        vtable[0x318 / sizeof(void *)](self, next);
        return;
    }
    cv121_orig_update(self);
}

static int cv121_bind(void) {
    int ready = 1;
#define CV121(p, name, off) do { *(void **)(&p) = sym(game_handle, name, game_base); \
        ready = ready && cv112_at((void *)p, off); } while (0)
#define REWARD "_ZN17MissionRewardInfo"
    CV121(cv121_orig_init, "_ZN18MissionResultScene10initializeEv", 0x18ca55c);
    CV121(cv121_orig_update, "_ZN18MissionResultScene11updateEventEv", 0x18cb2bc);
    CV121(cv121_config, "_ZN23MissionRepeatConfigInfo6sharedEv", 0x1268234);
    CV121(cv121_repeating, "_ZN23MissionRepeatConfigInfo16getAutoRepeatFlgEv", 0x12683d4);
    CV121(cv121_count, "_ZN23MissionRepeatConfigInfo14getRepeatCountEv", 0x12683e8);
    CV121(cv121_rest, "_ZN23MissionRepeatConfigInfo18getRestRepeatCountEv", 0x1268424);
    CV121(cv121_reward, REWARD "6sharedEv", 0x126851c);
    CV121(cv121_zel, REWARD "6getZelEv", 0x1268d04);
    CV121(cv121_set_zel, REWARD "6setZelEi", 0x1268c6c);
    CV121(cv121_karma, REWARD "8getKarmaEv", 0x1268dac);
    CV121(cv121_set_karma, REWARD "8setKarmaEi", 0x1268d14);
    CV121(cv121_exp, REWARD "9getIncExpEv", 0x12689cc);
    CV121(cv121_set_exp, REWARD "9setIncExpEi", 0x12689dc);
    CV121(cv121_exp_guild, REWARD "11getExpGuildEv", 0x1268e90);
    CV121(cv121_set_exp_guild, REWARD "11setExpGuildEi", 0x1268e88);
    CV121(cv121_before_lv, REWARD "11getBeforeLvEv", 0x1268924);
    CV121(cv121_set_before_lv, REWARD "11setBeforeLvEi", 0x1268934);
    CV121(cv121_before_exp, REWARD "12getBeforeExpEv", 0x1268a74);
    CV121(cv121_set_before_exp, REWARD "12setBeforeExpEi", 0x1268a84);
    CV121(cv121_lv_up, REWARD "10getLvupFlgEv", 0x1268914);
    CV121(cv121_set_lv_up, REWARD "10setLvupFlgEi", 0x126891c);
    CV121(cv121_units, REWARD "14getRewardUnitsEv", 0x1268c1c);
    CV121(cv121_set_units, REWARD "14setRewardUnitsENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x1268be4);
    CV121(cv121_drops, "_ZN16BattleRewardList6sharedEv", 0x10de18c);
    CV121(cv121_item_list, "_ZN16BattleRewardList11getItemListEv", 0x10dedec);
    CV121(cv121_add_drop, "_ZN16BattleRewardList7addItemENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x10de420);
    CV121(cv121_item_id, "_ZN16BattleRewardItem9getItemIDEv", 0x10ddbc0);
    CV121(cv121_item_num, "_ZN16BattleRewardItem10getItemNumEv", 0x10ddfec);
    CV121(cv121_state, "_ZN9UserState6sharedEv", 0x12455c0);
    CV121(cv121_mission_state, "_ZN9UserState15getMissionStateEv", 0x1246dd8);
    CV121(cv121_new_check, "_ZN29MissionResultRepeatCheckSceneC1Ev", 0x18c7424);
#undef REWARD
#undef CV121
    *(void **)(&cv121_new) = dlsym(game_handle, "_Znwm");
    *(void **)(&cv121_delete) = dlsym(game_handle, "_ZdlPv");
    void **init_slot = (void **)((char *)game_base + 0x27a72a8);
    void **update_slot = (void **)((char *)game_base + 0x27a7428);
    ready = ready && cv121_new && cv121_delete &&
        cv112_word(0x18cb2f0, 0xb943e808u) && /* ldr w8, [x0, #0x3e8] */
        cv112_word(0x18cb550, 0x52807100u) && /* mov w0, #0x388 */
        cv112_word(0x18cb56c, 0xf9418d08u) && /* ldr x8, [x8, #0x318] */
        *init_slot == (void *)cv121_orig_init && *update_slot == (void *)cv121_orig_update;
    if (ready) {
        /* Both slots are in one vtable; open every page it spans once. */
        uintptr_t size = (uintptr_t)sysconf(_SC_PAGESIZE);
        uintptr_t first = (uintptr_t)init_slot & ~(size - 1);
        size_t span = ((uintptr_t)update_slot & ~(size - 1)) - first + size;
        ready = !mprotect((void *)first, span, PROT_READ | PROT_WRITE);
        if (ready) {
            *init_slot = (void *)cv121_init;
            *update_slot = (void *)cv121_update;
            if (mprotect((void *)first, span, PROT_READ)) logline("NOTE CV121: vtable page left writable");
        }
    }
    logline(ready ? "PASS CV121: repeat result totals bound"
                  : "NOTE CV121: repeat result totals inactive; original screens retained");
    return 1;
}
