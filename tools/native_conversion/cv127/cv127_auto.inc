/* CV127: Auto Imp / Auto Frog / Auto EXP on the fusion ingredient screen. The buttons are
 * drawn by Java; this runs on the render thread between frames. Only the unit IDs listed
 * here can ever be picked, so 7-star, Omni and evolution materials are never chosen. Each
 * pick also passes the game's own party/favourite and usefulness checks. Nothing is fused:
 * the player still presses OK and confirms. */
static const char *const cv127_ids[3][6] = {
    {"10452", "20442", "30432", "40432", "50612"},          /* imps */
    {"20302"},                                              /* Sphere Frog */
    {"10204", "20204", "30204", "40204", "50204", "60134"}, /* EXP gods */
};
static void (*cv127_orig_update)(void *);
static void *(*cv127_state)(void), *(*cv127_selected)(void *);
static int (*cv127_blocked)(void *, void *);
static _Bool (*cv127_check)(void *, void *, _Bool);
static int (*cv127_work)(void *);
static void (*cv127_set_work)(void *, int), (*cv127_add)(void *, void *);
static void (*cv127_info)(void *), (*cv127_clear_btn)(void *), (*cv127_badges)(void *);
static void *cv127_scene;
static int cv127_seen, cv127_idle = 100, cv127_ready;

static void cv127_update(void *self) {
    cv127_scene = self;
    cv127_seen = 1;
    cv127_orig_update(self);
}

/* 0 imp, 1 frog, 2 EXP god, -1 anything else. */
static int cv127_kind(void *unit) {
    cv121_str (*unit_id)(void *) = (cv121_str (*)(void *))(*(void ***)unit)[0x90 / 8];
    cv121_str id = unit_id(unit);
    size_t len;
    const char *text = cv121_text(&id, &len);
    int kind = -1;
    for (int k = 0; k < 3; k++)
        for (int i = 0; i < 6 && cv127_ids[k][i]; i++)
            if (len == strlen(cv127_ids[k][i]) && !memcmp(text, cv127_ids[k][i], len)) kind = k;
    cv121_free(&id);
    return kind;
}

static void cv127_pick(void *scene, int want) {
    void *units = *(void **)((char *)scene + 0x358);
    int max = *(int *)((char *)scene + 0x430), added = 0;
    if (!units) return;
    void *state = cv127_state();
    void *selected = cv127_selected(state);
    for (void **u = at(units, 0x18); u && u < (void **)at(units, 0x20); u++) {
        void **first = at(selected, 0x18), **end = at(selected, 0x20);
        int count = (int)(end - first), taken = 0, frog = 0;
        if (count >= max) break;
        for (void **s = first; s < end; s++) {
            if (*s == *u) taken = 1;
            if (want == 1 && cv127_kind(*s) == 1) frog = 1;
        }
        if (frog) break; /* a unit can only ever gain one extra sphere slot */
        if (taken || cv127_kind(*u) != want) continue;
        if (cv127_blocked(scene, *u) || !cv127_check(scene, *u, 0)) continue;
        int slot = 0, used = 1;
        while (used && slot < max) {
            used = 0;
            for (void **s = first; s < end; s++)
                if (cv127_work(*s) == slot) used = 1;
            if (used) slot++;
        }
        if (slot >= max) break;
        cv127_set_work(*u, slot);
        cv127_add(state, *u);
        added++;
    }
    if (added) {
        cv127_info(scene);
        cv127_clear_btn(scene);
        cv127_badges(scene);
    }
}

/* Returns 1 while the multi-select screen is up, plus 2 when the request was handled. */
JNIEXPORT jint JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_fusionTick(JNIEnv *e, jclass k, jint request) {
    (void)e; (void)k;
    if (!cv127_ready) return 0;
    int result = 0, seen = cv127_seen;
    cv127_seen = 0;
    if (seen) {
        int max = *(int *)((char *)cv127_scene + 0x430);
        int multi = *(int *)((char *)cv127_scene + 0x3f0) == 2 && max > 0 && max <= 99;
        cv127_idle = multi ? 0 : 100;
        if (multi && request >= 1 && request <= 3) {
            cv127_pick(cv127_scene, request - 1);
            result |= 2;
        }
    } else if (cv127_idle < 100) {
        cv127_idle++;
    }
    return result | (cv127_idle < 10);
}

static int cv127_bind(void) {
#define CV127_SYM(var, name) *(void **)(&var) = sym(game_handle, name, game_base)
    CV127_SYM(cv127_orig_update, "_ZN22UnitMixElemSelectScene11updateEventEv");
    CV127_SYM(cv127_state, "_ZN9UserState6sharedEv");
    CV127_SYM(cv127_selected, "_ZN9UserState15getUserUnitListEv");
    CV127_SYM(cv127_add, "_ZN9UserState15addUserUnitListEP12UserUnitInfo");
    CV127_SYM(cv127_blocked, "_ZN22UnitMixElemSelectScene13isUseElemUnitEP12UserUnitInfo");
    CV127_SYM(cv127_check, "_ZN22UnitMixElemSelectScene13checkElemUnitEP12UserUnitInfob");
    CV127_SYM(cv127_work, "_ZN12UserUnitInfo12getWorkValueEv");
    CV127_SYM(cv127_set_work, "_ZN12UserUnitInfo12setWorkValueEi");
    CV127_SYM(cv127_info, "_ZN22UnitMixElemSelectScene10setMixInfoEv");
    CV127_SYM(cv127_clear_btn, "_ZN22UnitMixElemSelectScene14updateClearBtnEv");
    CV127_SYM(cv127_badges, "_ZN22UnitMixElemSelectScene13setCountBadgeEv");
#undef CV127_SYM
    void **slot = (void **)((char *)game_base + 0x27e5160);
    int ready = cv112_at((void *)cv127_orig_update, 0x1c08078) &&
        cv112_at((void *)cv127_blocked, 0x1c09074) && cv112_at((void *)cv127_check, 0x1c09754) &&
        cv112_at((void *)cv127_work, 0x12b4c58) && cv112_at((void *)cv127_set_work, 0x12b4bbc) &&
        cv112_at((void *)cv127_add, 0x1246eb8) && cv112_at((void *)cv127_selected, 0x1247750) &&
        cv112_at((void *)cv127_info, 0x1c08178) && cv112_at((void *)cv127_clear_btn, 0x1c080d0) &&
        cv112_at((void *)cv127_badges, 0x1c05920) && cv127_state &&
        cv112_word(0x1c0a40c, 0xf941ae69u) && /* ldr x9, [x19, #0x358]: the unit list */
        cv112_word(0x1c0a430, 0xb943f276u) && /* ldr w22, [x19, #0x3f0]: menu mode */
        *slot == (void *)cv127_orig_update;
    if (ready) {
        uintptr_t size = (uintptr_t)sysconf(_SC_PAGESIZE);
        void *page = (void *)((uintptr_t)slot & ~(size - 1));
        ready = !mprotect(page, size, PROT_READ | PROT_WRITE);
        if (ready) {
            *slot = (void *)cv127_update;
            if (mprotect(page, size, PROT_READ)) logline("NOTE CV127: vtable page left writable");
        }
    }
    cv127_ready = ready;
    logline(ready ? "PASS CV127: auto fusion picks bound" : "NOTE CV127: auto fusion buttons inactive");
    return 1;
}
