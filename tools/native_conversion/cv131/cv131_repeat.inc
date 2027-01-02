/* Quest Repeat: ON/OFF and the run count are remembered, the settings screen takes quick count
 * taps, and the screen stays awake while repeat is on. Java keeps the saved values.
 * Request (negative): kind*1000+count; kind 1 = quick count, 2 = saved off, 3 = saved on.
 * Report: 0x40000000 | event<<16 | data; event 1 = settings screen, 2 = awake, 3 = save. */
static void *(*cv131_rp_config)(void);
static _Bool (*cv131_rp_repeating)(void *);
static int (*cv131_rp_count)(void *);
static void (*cv131_rp_set_count)(void *, int), (*cv131_rp_set_flag)(void *, _Bool);
static _Bool (*cv131_rp_add)(void *, int, void *);
static float (*cv131_rp_now)(void *);
static void (*cv131_rp_orig_visible)(void *), (*cv131_rp_orig_hidden)(void *);
static void (*cv131_rp_orig_check)(void *);
static void *cv131_rp_screen;
static int cv131_rp_ready, cv131_rp_known, cv131_rp_on, cv131_rp_saved_count = 1;
static int cv131_rp_save_due, cv131_rp_shown, cv131_rp_awake;
static int (*cv131_rp_dungeon_type)(void *);
static void *(*cv131_rp_clears)(void);

/* Keep the helper: repeat runs would otherwise draw a new one each time. */
typedef struct { unsigned char b[24]; } cv131_text; /* libc++ std::string */
static void *(*cv131_rp_user)(void), *(*cv131_rp_helpers)(void), *(*cv131_rp_helper)(void *, int);
static cv131_text (*cv131_rp_user_id)(void *), (*cv131_rp_helper_id)(void *);
static void (*cv131_rp_set_user_id)(void *, cv131_text), (*cv131_rp_set_deck)(void *, int);
static void (*cv131_rp_set_points)(void *, int), (*cv131_rp_set_vary)(void *, _Bool), (*cv131_rp_delete)(void *);
static int (*cv131_rp_deck)(void *), (*cv131_rp_helper_count)(void *);
static int (*cv131_rp_helper_deck)(void *), (*cv131_rp_helper_points)(void *);
static _Bool (*cv131_rp_vary)(void *), (*cv131_rp_episode3)(void *);
static void (*cv131_rp_orig_helper)(void *);
static cv131_text (*cv131_rp_mission_id)(void *);
static void *(*cv131_rp_cleared)(void *, cv131_text);

static const unsigned char *cv131_rp_chars(const cv131_text *s, size_t *size) {
    const unsigned char *data = s->b + 1;
    if (s->b[0] & 1) {
        memcpy(size, s->b + 8, sizeof(*size));
        memcpy(&data, s->b + 16, sizeof(data));
    } else *size = s->b[0] >> 1;
    return data;
}

static void cv131_rp_drop(cv131_text *s) {
    void *data;
    if (!(s->b[0] & 1)) return;
    memcpy(&data, s->b + 16, sizeof(data));
    cv131_rp_delete(data);
}

static void cv131_rp_keep_helper(void *self) {
    void *user = cv131_rp_user(), *config = cv131_rp_config();
    cv131_text before = cv131_rp_user_id(user);
    int deck = cv131_rp_deck(user);
    _Bool vary = cv131_rp_vary(config);
    cv131_rp_set_vary(config, 0); /* keeps the game from removing helpers already used */
    cv131_rp_orig_helper(self);
    cv131_rp_set_vary(config, vary);
    size_t size;
    const unsigned char *id = cv131_rp_chars(&before, &size);
    void *list = cv131_rp_helpers();
    if (size && size < 23 && list && !cv131_rp_episode3(user)) {
        int count = cv131_rp_helper_count(list);
        for (int i = 0; i < count; i++) {
            void *helper = cv131_rp_helper(list, i);
            if (!helper) continue;
            cv131_text other = cv131_rp_helper_id(helper);
            size_t length;
            const unsigned char *text = cv131_rp_chars(&other, &length);
            int same = length == size && !memcmp(text, id, size) &&
                       cv131_rp_helper_deck(helper) == deck;
            cv131_rp_drop(&other);
            if (!same) continue;
            cv131_text keep = {{0}}; /* short string: the setter takes a copy, nothing to free */
            keep.b[0] = (unsigned char)(size << 1);
            memcpy(keep.b + 1, id, size);
            cv131_rp_set_user_id(user, keep);
            cv131_rp_set_deck(user, deck);
            cv131_rp_set_points(user, cv131_rp_helper_points(helper));
            break;
        }
    }
    cv131_rp_drop(&before);
}

static void cv131_rp_visible(void *self) {
    cv131_rp_orig_visible(self);
    cv131_rp_screen = self;
}

static void cv131_rp_hidden(void *self) {
    void *config = cv131_rp_config();
    cv131_rp_on = cv131_rp_repeating(config);
    cv131_rp_saved_count = cv131_rp_count(config);
    cv131_rp_known = cv131_rp_save_due = 1;
    cv131_rp_screen = 0;
    cv131_rp_orig_hidden(self);
}

/* The game's own rule for showing the repeat button: a normal dungeon and a cleared quest. */
static int cv131_rp_allowed(void *self) {
    void *dungeon = *(void **)((char *)self + 0x340), *mission = *(void **)((char *)self + 0x348);
    if (!dungeon || !mission || cv131_rp_dungeon_type(dungeon)) return 0;
    cv131_text id = cv131_rp_mission_id(mission);
    size_t size;
    const unsigned char *text = cv131_rp_chars(&id, &size);
    if (size >= 23) { cv131_rp_drop(&id); return 0; }
    cv131_text copy = {{0}}; /* short string: nothing to free after the by-value call */
    copy.b[0] = (unsigned char)(size << 1);
    memcpy(copy.b + 1, text, size);
    cv131_rp_drop(&id);
    return cv131_rp_cleared(cv131_rp_clears(), copy) != 0;
}

/* Quest start screen. A running series is always on a cleared quest, so it is left alone. */
static void cv131_rp_check(void *self) {
    void *config = cv131_rp_config();
    if (!cv131_rp_allowed(self)) {
        if (cv131_rp_repeating(config)) cv131_rp_set_flag(config, 0); /* saved choice is kept */
    } else if (cv131_rp_known && cv131_rp_on && !cv131_rp_repeating(config)) {
        cv131_rp_set_count(config, cv131_rp_saved_count);
        cv131_rp_set_flag(config, 1);
    }
    cv131_rp_orig_check(self);
}

static int cv131_rp_tick(int request) {
    if (!cv131_rp_ready) return 0;
    if (request < 0) {
        int kind = -request / 1000, count = -request % 1000;
        if (count < 1 || count > 300) return 0;
        if (kind >= 2) {
            cv131_rp_known = 1;
            cv131_rp_on = kind == 3;
            cv131_rp_saved_count = count;
        } else if (cv131_rp_screen) {
            void *slider = *(void **)((char *)cv131_rp_screen + 0x358);
            if (slider) cv131_rp_add(cv131_rp_screen, count - (int)cv131_rp_now(slider), slider);
        }
    }
    int shown = cv131_rp_screen != 0;
    if (shown != cv131_rp_shown) {
        cv131_rp_shown = shown;
        return 0x40010000 | shown;
    }
    int awake = cv131_rp_repeating(cv131_rp_config());
    if (awake != cv131_rp_awake) {
        cv131_rp_awake = awake;
        return 0x40020000 | awake;
    }
    if (cv131_rp_save_due) {
        cv131_rp_save_due = 0;
        return 0x40030000 | (cv131_rp_on << 12) | (cv131_rp_saved_count & 0xfff);
    }
    return 0;
}

/* "Stop Repeat" sits 16 points left of the game's spot, flush with the speed button under it. */
static void *(*cv131_rp_orig_button)(int, float, float, int, void *, void *, void *, void *);

static void *cv131_rp_button(int kind, float x, float y, int tag, void *a, void *b, void *c, void *d) {
    if (kind == 3 && tag == 0x40b) x -= 16.0f;
    return cv131_rp_orig_button(kind, x, y, tag, a, b, c, d);
}

static void cv131_rp_align(void) {
    *(void **)(&cv131_rp_orig_button) = sym(game_handle,
        "_ZN12SpriteButton19initForChangeSpriteEiffiPN7cocos2d11CCTexture2DES2_S2_S2_", game_base);
    _Bool ready = cv112_at((void *)cv131_rp_orig_button, 0xfa8334) &&
        cv130_swap(0x2838e18, (void *)cv131_rp_orig_button, (void *)cv131_rp_button);
    logline(ready ? "PASS CV131: Stop Repeat aligned" : "NOTE CV131: Stop Repeat left in place");
}

static void cv131_rp_bind(void) {
#define CV131_RP(var, name, offset) \
    do { *(void **)(&var) = sym(game_handle, name, game_base); \
         if ((char *)(uintptr_t)var != (char *)game_base + (offset)) goto off; } while (0)
#define CONFIG "_ZN23MissionRepeatConfigInfo"
#define SCREEN "_ZN24OptionRepeatMissionScene"
    CV131_RP(cv131_rp_config, CONFIG "6sharedEv", 0x1268234);
    CV131_RP(cv131_rp_repeating, CONFIG "16getAutoRepeatFlgEv", 0x12683d4);
    CV131_RP(cv131_rp_set_flag, CONFIG "16setAutoRepeatFlgEb", 0x12683ac);
    CV131_RP(cv131_rp_count, CONFIG "14getRepeatCountEv", 0x12683e8);
    CV131_RP(cv131_rp_set_count, CONFIG "14setRepeatCountEi", 0x12683dc);
    CV131_RP(cv131_rp_add, SCREEN "12sliderCntAddEiP6Slider", 0x17789bc);
    CV131_RP(cv131_rp_now, "_ZN6Slider11getNowValueEv", 0xfb23fc);
    CV131_RP(cv131_rp_orig_visible, SCREEN "14onSceneVisibleEv", 0x177532c);
    CV131_RP(cv131_rp_orig_hidden, SCREEN "16onSceneInvisibleEv", 0x1775428);
    CV131_RP(cv131_rp_orig_check, "_ZN17MissionCheckScene10initializeEv", 0x187a9dc);
#undef CONFIG
#undef SCREEN
#define USER "_ZN9UserState"
#define LIST "_ZN21ReinforcementInfoList"
#define HELPER "_ZN17ReinforcementInfo"
    CV131_RP(cv131_rp_user, USER "6sharedEv", 0x12455c0);
    CV131_RP(cv131_rp_user_id, USER "22getReinforcementUserIDEv", 0x1248330);
    CV131_RP(cv131_rp_set_user_id, USER "22setReinforcementUserIDENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x124833c);
    CV131_RP(cv131_rp_deck, USER "26getReinforcementUserDeckNoEv", 0x1248374);
    CV131_RP(cv131_rp_set_deck, USER "26setReinforcementUserDeckNoEi", 0x124837c);
    CV131_RP(cv131_rp_set_points, USER "14setFriendPointEi", 0x1247f74);
    CV131_RP(cv131_rp_episode3, USER "13getEp3ModeFlgEv", 0x124a1ac);
    CV131_RP(cv131_rp_helpers, LIST "6sharedEv", 0x1273c84);
    CV131_RP(cv131_rp_helper_count, LIST "8getCountEv", 0x1273edc);
    CV131_RP(cv131_rp_helper, LIST "9getObjectEi", 0x1273ef0);
    CV131_RP(cv131_rp_helper_id, HELPER "9getUserIDEv", 0x126dca8);
    CV131_RP(cv131_rp_helper_deck, HELPER "9getDeckNoEv", 0x126e06c);
    CV131_RP(cv131_rp_helper_points, HELPER "14getFriendPointEv", 0x126dda8);
    CV131_RP(cv131_rp_vary, "_ZN23MissionRepeatConfigInfo19getReinforcementFlgEv", 0x12684d8);
    CV131_RP(cv131_rp_set_vary, "_ZN23MissionRepeatConfigInfo19setReinforcementFlgEb", 0x12684cc);
    CV131_RP(cv131_rp_orig_helper, "_ZN29MissionResultRepeatCheckScene15resetFriendUnitEv", 0x18c8a80);
    CV131_RP(cv131_rp_dungeon_type, "_ZN10DungeonMst14getDungeonTypeEv", 0x131da2c);
    CV131_RP(cv131_rp_mission_id, "_ZN10MissionMst12getMissionIDEv", 0x1331004);
    CV131_RP(cv131_rp_clears, "_ZN24UserClearMissionInfoList6sharedEv", 0x128adec);
    CV131_RP(cv131_rp_cleared, "_ZN24UserClearMissionInfoList9getObjectENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x128b2ec);
    *(void **)(&cv131_rp_delete) = dlsym(game_handle, "_ZdlPv");
    if (!cv131_rp_delete) goto off;
#undef USER
#undef LIST
#undef HELPER
#undef CV131_RP
    void **slots[] = { (void **)((char *)game_base + 0x27907e0),
                       (void **)((char *)game_base + 0x27907f8),
                       (void **)((char *)game_base + 0x27a3998),
                       (void **)((char *)game_base + 0x2860e28) }; /* GOT: resetFriendUnit */
    void *was[] = { (void *)cv131_rp_orig_visible, (void *)cv131_rp_orig_hidden,
                    (void *)cv131_rp_orig_check, (void *)cv131_rp_orig_helper };
    void *now[] = { (void *)cv131_rp_visible, (void *)cv131_rp_hidden, (void *)cv131_rp_check,
                    (void *)cv131_rp_keep_helper };
    for (int i = 0; i < 4; i++) if (*slots[i] != was[i]) goto off;
    uintptr_t size = (uintptr_t)sysconf(_SC_PAGESIZE);
    for (int i = 0; i < 4; i++) {
        void *page = (void *)((uintptr_t)slots[i] & ~(size - 1));
        if (mprotect(page, size, PROT_READ | PROT_WRITE)) goto off;
        *slots[i] = now[i];
        if (mprotect(page, size, PROT_READ)) logline("NOTE CV131: vtable page left writable");
    }
    cv131_rp_ready = 1;
    logline("PASS CV131: Quest Repeat extras bound");
    return;
off:
    logline("NOTE CV131: Quest Repeat extras inactive; original screens retained");
}

/* Unit lists: some skills have no short name in the game's text, which drew the raw key
 * (MST_EXTRAPASSIVESKILL_3_NAME) over the unit. Draw nothing for those. */
static cv131_text (*cv131_lb_orig)(void *);
static void (*cv131_lb_delete)(void *);

static cv131_text cv131_lb_short_name(void *skill) {
    cv131_text name = cv131_lb_orig(skill), none = {{0}};
    const unsigned char *data = name.b + 1;
    size_t size = name.b[0] >> 1;
    if (name.b[0] & 1) {
        memcpy(&size, name.b + 8, sizeof(size));
        memcpy(&data, name.b + 16, sizeof(data));
    }
    if (size < 4 || memcmp(data, "MST_", 4)) return name;
    if (name.b[0] & 1) cv131_lb_delete((void *)data);
    return none;
}

static void cv131_lb_bind(void) {
    *(void **)(&cv131_lb_orig) = sym(game_handle, "_ZN20ExtraPassiveSkillMst13getSkillNameSEv", game_base);
    *(void **)(&cv131_lb_delete) = dlsym(game_handle, "_ZdlPv");
    void **slot = (void **)((char *)game_base + 0x28598b8); /* GOT: getSkillNameS */
    if ((char *)(uintptr_t)cv131_lb_orig != (char *)game_base + 0x132079c || !cv131_lb_delete ||
        *slot != (void *)cv131_lb_orig) goto off;
    uintptr_t size = (uintptr_t)sysconf(_SC_PAGESIZE);
    void *page = (void *)((uintptr_t)slot & ~(size - 1));
    if (mprotect(page, size, PROT_READ | PROT_WRITE)) goto off;
    *slot = (void *)cv131_lb_short_name;
    if (mprotect(page, size, PROT_READ)) logline("NOTE CV131: vtable page left writable");
    logline("PASS CV131: unnamed skill labels hidden");
    return;
off:
    logline("NOTE CV131: skill label fix inactive");
}

/* Summons: go straight to the unit reveal, as if the door animation's script had finished.
 * The script gets one frame first, so it is set up before the game closes it. */
static _Bool (*cv131_in_done)(void *), (*cv131_in_tutorial)(void *);
static void *(*cv131_in_user)(void);
static void *cv131_in_seen;
static int cv131_in_frames;

static _Bool cv131_in_finished(void *engine) {
    _Bool done = cv131_in_done(engine);
    /* 0x169d0c4: the return address of the summon animation screen's own check. */
    if (__builtin_return_address(0) != (void *)((char *)game_base + 0x169d0c4)) return done;
    if (done || cv131_in_tutorial(cv131_in_user())) return done;
    if (cv131_in_seen != engine) { cv131_in_seen = engine; cv131_in_frames = 0; }
    if (!cv131_in_frames++) return 0;
    cv131_in_frames = 0;
    return 1;
}

static void cv131_in_bind(void) {
    *(void **)(&cv131_in_done) = sym(game_handle, "_ZN12ScriptEngine10isFinishedEv", game_base);
    *(void **)(&cv131_in_user) = sym(game_handle, "_ZN8UserInfo6sharedEv", game_base);
    *(void **)(&cv131_in_tutorial) = sym(game_handle, "_ZN8UserInfo13isTutoPlayingEv", game_base);
    void **slot = (void **)((char *)game_base + 0x2871db8); /* GOT: ScriptEngine::isFinished */
    if ((char *)(uintptr_t)cv131_in_done != (char *)game_base + 0xfce9ec ||
        (char *)(uintptr_t)cv131_in_user != (char *)game_base + 0x1295158 ||
        (char *)(uintptr_t)cv131_in_tutorial != (char *)game_base + 0x1295afc ||
        *slot != (void *)cv131_in_done) goto off;
    uintptr_t size = (uintptr_t)sysconf(_SC_PAGESIZE);
    void *page = (void *)((uintptr_t)slot & ~(size - 1));
    if (mprotect(page, size, PROT_READ | PROT_WRITE)) goto off;
    *slot = (void *)cv131_in_finished;
    if (mprotect(page, size, PROT_READ)) logline("NOTE CV131: table page left writable");
    logline("PASS CV131: summon intro skip bound");
    return;
off:
    logline("NOTE CV131: summon intro skip inactive");
}
