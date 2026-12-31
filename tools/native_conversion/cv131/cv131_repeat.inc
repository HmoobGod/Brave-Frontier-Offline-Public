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

/* Quest start screen. A running series keeps the flag on, so it is left alone. */
static void cv131_rp_check(void *self) {
    void *config = cv131_rp_config();
    if (cv131_rp_known && cv131_rp_on && !cv131_rp_repeating(config)) {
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
#undef CV131_RP
    void **slots[] = { (void **)((char *)game_base + 0x27907e0),
                       (void **)((char *)game_base + 0x27907f8),
                       (void **)((char *)game_base + 0x27a3998) };
    void *was[] = { (void *)cv131_rp_orig_visible, (void *)cv131_rp_orig_hidden,
                    (void *)cv131_rp_orig_check };
    void *now[] = { (void *)cv131_rp_visible, (void *)cv131_rp_hidden, (void *)cv131_rp_check };
    for (int i = 0; i < 3; i++) if (*slots[i] != was[i]) goto off;
    uintptr_t size = (uintptr_t)sysconf(_SC_PAGESIZE);
    for (int i = 0; i < 3; i++) {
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
