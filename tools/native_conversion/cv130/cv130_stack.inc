/* CV130: unit stacking on the All Units screen. Copies that are identical in every value that
 * matters are shown as one tile with an X-count. Only the screen's own display array is
 * trimmed; the player's unit list and save are never touched. Level 1 only: leveled,
 * favourite, party, sphere-equipped and bonded units are always shown on their own. */
#define CV130_TAG 0x42460130
static void (*cv130_orig_sort)(void *);
static void (*cv130_orig_thumb)(void *, void *, void *, int, int, float, float, void *);
static void *(*cv130_orig_sprite)(void *, void *, _Bool);
static _Bool (*cv130_party)(cv121_str *), (*cv130_remove_tag)(void *, int, _Bool);
static void (*cv130_release)(void *), (*cv130_add_child)(void *, void *, int, int);
static void *(*cv130_label)(const char *, const char *);
static void *(*cv130_dbb_list)(void), *(*cv130_dbb)(void *, cv121_str);
static int (*cv130_favorite)(void *), (*cv130_skill_p)(void *), (*cv130_fe_bp)(void *), (*cv130_ext_cnt)(void *);
static int (*cv130_limit_hp)(void *);
static int (*cv130_int[11])(void *);
static cv121_str (*cv130_str[7])(void *);
static void (*cv130_set_x)(void *, float), (*cv130_set_y)(void *, float);
static cv121_str (*cv130_bonded)(void *, cv121_str); /* partner id, "" when free */
static void *cv130_box_vptr;
static void *(*cv130_mst_list)(void), *(*cv130_mst)(void *, cv121_str);
static int (*cv130_max_lv)(void *);
static cv121_str (*cv130_type_name)(int);
static void *(*cv130_text)(const char *, const char *, float);
static void (*cv130_color)(void *, const unsigned char *);
static void (*cv130_orig_sphere)(void *, cv121_str, int, void *, float, float, float, float, int, void **, void **);
static struct cv130_stack { void *unit; int count; char key[512]; } *cv130_stacks;
static int cv130_used, cv130_room;
static void **cv130_dupes; /* units on screen that the player owns more than one copy of */
static int cv130_dupe_count, cv130_dupe_room;

/* Appends one string value; returns 1 when it holds something other than "" or "0". */
static int cv130_put(char *key, size_t size, size_t *at_, cv121_str value) {
    size_t len;
    const char *text = cv121_text(&value, &len);
    int set = len && !(len == 1 && text[0] == '0');
    if (*at_ < size) *at_ += (size_t)snprintf(key + *at_, size - *at_, "|%.*s", set ? (int)len : 0, text); /* "0" and "" match */
    cv121_free(&value);
    return set;
}

/* Units that cannot level (frogs and other materials) have no use for a type. */
static int cv130_material(void *unit) {
    cv121_str id = ((cv121_str (*)(void *))(*(void ***)unit)[0x90 / 8])(unit);
    void *mst = cv130_mst(cv130_mst_list(), id);
    cv121_free(&id);
    return mst && cv130_max_lv(mst) == 1;
}

/* 0 when the unit must stay on its own. */
static int cv130_key(void *unit, char *key, size_t size) {
    void **table = *(void ***)unit;
    if (((int (*)(void *))table[0xb0 / 8])(unit) != 1 || cv130_favorite(unit)) return 0;
    /* getUserUnitID returns a reference, not a copy: nothing here may free it. */
    cv121_str owner = *((const cv121_str *(*)(void *))table[0x30 / 8])(unit);
    int alone = cv130_party(&owner);
    if (!alone) alone = cv130_dbb(cv130_dbb_list(), owner) != 0;
    if (!alone) {
        cv121_str partner = cv130_bonded(cv130_dbb_list(), owner);
        size_t len;
        cv121_text(&partner, &len);
        alone = len != 0;
        cv121_free(&partner);
    }
    if (alone) return 0;
    size_t used = 0;
    cv130_put(key, size, &used, ((cv121_str (*)(void *))table[0x90 / 8])(unit));
    /* The first two strings are the sphere slots. */
    for (int i = 0; i < 7; i++)
        if (cv130_put(key, size, &used, cv130_str[i](unit)) && i < 2) return 0;
    for (int i = cv130_material(unit) ? 1 : 0; i < 11; i++) /* 0 is the type */
        if (used < size) used += (size_t)snprintf(key + used, size - used, ",%d", cv130_int[i](unit));
    if (used < size)
        used += (size_t)snprintf(key + used, size - used, ",%d,%d,%d,%d", cv130_skill_p(unit),
                                 cv130_fe_bp(unit), cv130_ext_cnt(unit), cv130_limit_hp(unit));
    return used < size; /* a cut-off key is never compared */
}

/* Runs on the full list, before any copy is trimmed away. */
static void cv130_find_dupes(void **units, int total) {
    char (*ids)[24] = calloc((size_t)total, sizeof(*ids));
    if (total > cv130_dupe_room) {
        void **grown = realloc(cv130_dupes, (size_t)total * sizeof(*grown));
        if (grown) { cv130_dupes = grown; cv130_dupe_room = total; }
    }
    if (ids && total <= cv130_dupe_room) {
        for (int i = 0; i < total; i++) {
            cv121_str id = ((cv121_str (*)(void *))(*(void ***)units[i])[0x90 / 8])(units[i]);
            size_t len;
            const char *text = cv121_text(&id, &len);
            snprintf(ids[i], sizeof(ids[i]), "%.*s", (int)len, text);
            cv121_free(&id);
        }
        for (int i = 0; i < total; i++) {
            int copies = 0;
            for (int j = 0; j < total && copies < 2; j++)
                copies += !strcmp(ids[i], ids[j]);
            if (copies > 1) cv130_dupes[cv130_dupe_count++] = units[i];
        }
    }
    free(ids);
}

static void cv130_sort(void *self) {
    cv130_orig_sort(self);
    if (*(void **)self != cv130_box_vptr) return;
    cv130_used = 0;
    cv130_dupe_count = 0;
    void *units = *(void **)((char *)self + 0x358);
    if (!units) return;
    void **keep = at(units, 0x18), **end = at(units, 0x20);
    if (!keep || end - keep < 2) return;
    int total = (int)(end - keep);
    cv130_find_dupes(keep, total);
    if (total > cv130_room) {
        struct cv130_stack *grown = realloc(cv130_stacks, (size_t)total * sizeof(*grown));
        if (!grown) return; /* show everything rather than guess */
        cv130_stacks = grown;
        cv130_room = total;
    }
    for (void **u = keep; u < end; u++) {
        struct cv130_stack *next = &cv130_stacks[cv130_used];
        if (!cv130_key(*u, next->key, sizeof(next->key))) {
            *keep++ = *u;
            continue;
        }
        int found = 0;
        for (int i = 0; i < cv130_used && !found; i++)
            if (!strcmp(cv130_stacks[i].key, next->key)) {
                cv130_stacks[i].count++;
                found = 1;
            }
        if (found) {
            cv130_release(*u); /* the array held one reference */
        } else {
            next->unit = *u;
            next->count = 1;
            cv130_used++;
            *keep++ = *u;
        }
    }
    *(void ***)((char *)units + 0x20) = keep;
}

/* Thumbnails are shared between screens, so no label of ours ever stays on one. */
static void cv130_clear(void *sprite) {
    for (int i = 0; i < 3; i++) cv130_remove_tag(sprite, CV130_TAG + i, 1);
}

static void *cv130_sprite(void *cache, void *unit, _Bool flag) {
    void *sprite = cv130_orig_sprite(cache, unit, flag);
    if (sprite) cv130_clear(sprite);
    return sprite;
}

/* The type name under the frame, with a black copy behind it so it stays readable. */
static void cv130_type(void *sprite, void *unit, float width, float height) {
    if (cv130_material(unit)) return;
    cv121_str name = cv130_type_name(cv130_int[0](unit));
    size_t len;
    const char *text = cv121_text(&name, &len);
    if (len) {
        static const unsigned char black[3] = {0, 0, 0};
        for (int layer = 0; layer < 2; layer++) {
            void *label = cv130_text(text, "Helvetica-Bold", height * 0.17f);
            if (!label) break;
            if (!layer) cv130_color(label, black);
            cv130_set_x(label, width * 0.5f + (layer ? 0.0f : 1.5f));
            cv130_set_y(label, height * -0.09f - (layer ? 0.0f : 1.5f));
            cv130_add_child(sprite, label, 100 + layer, CV130_TAG + 1 + layer);
        }
    }
    cv121_free(&name);
}

static void cv130_thumb(void *self, void *unit, void *name, int layer, int z, float x, float y, void *buffer) {
    cv130_orig_thumb(self, unit, name, layer, z, x, y, buffer);
    if (*(void **)self != cv130_box_vptr || !buffer) return;
    void *sprite = *(void **)buffer;
    if (!sprite) return;
    cv130_clear(sprite);
    float *size = ((float *(*)(void *))(*(void ***)sprite)[0xe8 / 8])(sprite); /* CCSize */
    float width = size[0x18 / 4], height = size[0x1c / 4];
    cv130_type(sprite, unit, width, height);
    int count = 0;
    for (int i = 0; i < cv130_used; i++)
        if (cv130_stacks[i].unit == unit) count = cv130_stacks[i].count;
    /* The game already prints its own count on materials. */
    if (count < 2 || cv130_material(unit)) return;
    char text[16];
    snprintf(text, sizeof(text), "X%d", count); /* the number font has digits and a capital X */
    void *label = cv130_label(text, "num32_font.fnt");
    if (!label) return;
    ((void (*)(void *, float))(*(void ***)label)[0x2c0 / 8])(label, 0.8f);
    cv130_set_x(label, width * 0.72f);
    cv130_set_y(label, height * 0.84f);
    cv130_add_child(sprite, label, 100, CV130_TAG);
}

/* The grey circle on a tile is an empty sphere slot. As in Reborn, it shows only on a unit
 * the player has a single copy of. An equipped sphere always shows. The screen already
 * skips an icon pointer that is null. */
static void cv130_sphere(void *scene, cv121_str name, int layer, void *unit, float x, float y,
                         float w, float h, int z, void **first, void **second) {
    int duplicate = 0;
    for (int i = 0; i < cv130_dupe_count && !duplicate; i++) duplicate = cv130_dupes[i] == unit;
    if (*(void **)scene == cv130_box_vptr && duplicate) {
        char unused[64];
        size_t used = 0;
        int equipped = cv130_put(unused, sizeof(unused), &used, cv130_str[0](unit));
        equipped |= cv130_put(unused, sizeof(unused), &used, cv130_str[1](unit));
        if (!equipped) {
            if (first) *first = 0;
            if (second) *second = 0;
            return;
        }
    }
    cv130_orig_sphere(scene, name, layer, unit, x, y, w, h, z, first, second);
}

static int cv130_swap(uintptr_t offset, void *expected, void *hook) {
    void **slot = (void **)((char *)game_base + offset);
    if (*slot != expected) return 0;
    uintptr_t size = (uintptr_t)sysconf(_SC_PAGESIZE);
    void *page = (void *)((uintptr_t)slot & ~(size - 1));
    if (mprotect(page, size, PROT_READ | PROT_WRITE)) return 0;
    *slot = hook;
    if (mprotect(page, size, PROT_READ)) logline("NOTE CV130: table page left writable");
    return 1;
}

static int cv130_bind(void) {
    int ready = 1;
#define CV130_SYM(var, name, offset) \
    *(void **)(&var) = sym(game_handle, name, game_base); \
    ready = ready && cv112_at((void *)var, offset)
    CV130_SYM(cv130_orig_sort, "_ZN17UnitListBaseScene12sortUnitListEv", 0x1ba47ec);
    CV130_SYM(cv130_orig_thumb, "_ZN17UnitListBaseScene18setupUnitThumbnailEP12UserUnitInfoNSt6__ndk112basic_stringIcNS2_11char_traitsIcEENS2_9allocatorIcEEEEiiffPNS_16UnitSpriteBufferE", 0x1ba6938);
    CV130_SYM(cv130_orig_sprite, "_ZN13UnitCacheList18getThumbnailSpriteEP12UserUnitInfob", 0x11e435c);
    CV130_SYM(cv130_party, "_ZN9GameUtils10isDeckUnitENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x118a8d4);
    CV130_SYM(cv130_remove_tag, "_ZN7cocos2d6CCNode16removeChildByTagEib", 0x1efcb3c);
    CV130_SYM(cv130_release, "_ZN7cocos2d8CCObject7releaseEv", 0x1f01f74);
    CV130_SYM(cv130_add_child, "_ZN7cocos2d8CCSprite8addChildEPNS_6CCNodeEii", 0x1f37d34);
    CV130_SYM(cv130_label, "_ZN11BitmapLabel4initEPKcS1_", 0xfe844c);
    CV130_SYM(cv130_set_x, "_ZN7cocos2d6CCNode12setPositionXEf", 0x1efc278);
    CV130_SYM(cv130_set_y, "_ZN7cocos2d6CCNode12setPositionYEf", 0x1efc2e4);
    CV130_SYM(cv130_dbb_list, "_ZN19UserUnitDbbInfoList6sharedEv", 0x1cc31dc);
    CV130_SYM(cv130_dbb, "_ZN19UserUnitDbbInfoList12objectForKeyENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x1cc3bb4);
    CV130_SYM(cv130_bonded, "_ZN19UserUnitDbbInfoList25isUnitBondedToAnotherUnitENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x1cc3bf0);
    CV130_SYM(cv130_favorite, "_ZN12UserUnitInfo11getFavoriteEv", 0x12b4f64);
    CV130_SYM(cv130_skill_p, "_ZN12UserUnitInfo9getSkillPEv", 0x12b3e34);
    CV130_SYM(cv130_fe_bp, "_ZN12UserUnitInfo7getFeBPEv", 0x12b4f7c);
    CV130_SYM(cv130_ext_cnt, "_ZN12UserUnitInfo9getExtCntEv", 0x12b4d44);
    CV130_SYM(cv130_limit_hp, "_ZN12UserUnitInfo14getLimitOverHpEv", 0x12b4c68);
    CV130_SYM(cv130_str[0], "_ZNK16UserUnitInfoBase14getEquipItemIDEv", 0xe68414);
    CV130_SYM(cv130_str[1], "_ZNK16UserUnitInfoBase15getEquipItemID2Ev", 0xe6849c);
    CV130_SYM(cv130_str[2], "_ZNK16UserUnitInfoBase15getExtraSkillIDEv", 0xe68200);
    CV130_SYM(cv130_str[3], "_ZNK16UserUnitInfoBase22getExtraPassiveSkillIDEv", 0xe68244);
    CV130_SYM(cv130_str[4], "_ZNK16UserUnitInfoBase23getExtraPassiveSkillID2Ev", 0xe68288);
    CV130_SYM(cv130_str[5], "_ZNK16UserUnitInfoBase23getExtraPassiveSkillID3Ev", 0xe682cc);
    CV130_SYM(cv130_str[6], "_ZN12UserUnitInfo25getAddExtraPassiveSkillIDEv", 0x12b508c);
    CV130_SYM(cv130_int[0], "_ZNK16UserUnitInfoBase13getUnitTypeIDEv", 0xe6819c);
    CV130_SYM(cv130_int[1], "_ZNK16UserUnitInfoBase10getSkillLvEv", 0x12b6648);
    CV130_SYM(cv130_int[2], "_ZNK16UserUnitInfoBase12getOmniLevelEv", 0xe68560);
    CV130_SYM(cv130_int[3], "_ZNK16UserUnitInfoBase8getAddHpEv", 0xe68350);
    CV130_SYM(cv130_int[4], "_ZNK16UserUnitInfoBase9getAddAtkEv", 0xe68370);
    CV130_SYM(cv130_int[5], "_ZNK16UserUnitInfoBase9getAddDefEv", 0xe68390);
    CV130_SYM(cv130_int[6], "_ZNK16UserUnitInfoBase10getAddHealEv", 0xe683b0);
    CV130_SYM(cv130_int[7], "_ZNK16UserUnitInfoBase8getExtHpEv", 0xe68360);
    CV130_SYM(cv130_int[8], "_ZNK16UserUnitInfoBase9getExtAtkEv", 0xe68380);
    CV130_SYM(cv130_int[9], "_ZNK16UserUnitInfoBase9getExtDefEv", 0xe683a0);
    CV130_SYM(cv130_int[10], "_ZNK16UserUnitInfoBase10getExtHealEv", 0xe683c0);
    CV130_SYM(cv130_mst_list, "_ZN11UnitMstList6sharedEv", 0x1357920);
    CV130_SYM(cv130_mst, "_ZN11UnitMstList9getObjectENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x1358120);
    CV130_SYM(cv130_max_lv, "_ZN7UnitMst8getMaxLvEv", 0x1355b98);
    CV130_SYM(cv130_type_name, "_ZN9GameUtils15getUnitTypeNameEi", 0x117e2e4);
    CV130_SYM(cv130_text, "_ZN7cocos2d10CCLabelTTF6createEPKcS2_f", 0x1f132c4);
    CV130_SYM(cv130_color, "_ZN7cocos2d8CCSprite8setColorERKNS_10_ccColor3BE", 0x1f38988);
    CV130_SYM(cv130_orig_sphere, "_ZN9GameUtils18setEquipSphereIconEP9GameSceneNSt6__ndk112basic_stringIcNS2_11char_traitsIcEENS2_9allocatorIcEEEEiP12UserUnitInfoffffiPP10GameSpriteSD_", 0x118f1fc);
#undef CV130_SYM
    cv130_box_vptr = (char *)game_base + 0x27e0928 + 0x10; /* vtable of UnitBoxScene */
    /* All four table entries have to hold exactly what is expected before any is replaced. */
    ready = ready && cv112_word(0x12b6638, 0x91006000u) && /* getUserUnitID: add x0, x0, #0x18 */
        *(void **)((char *)game_base + 0x2860680) == (void *)cv130_orig_sort &&
        *(void **)((char *)game_base + 0x27e0d30) == (void *)cv130_orig_sort &&
        *(void **)((char *)game_base + 0x2840c00) == (void *)cv130_orig_thumb &&
        *(void **)((char *)game_base + 0x2856f18) == (void *)cv130_orig_sprite &&
        *(void **)((char *)game_base + 0x286ba58) == (void *)cv130_orig_sphere;
    /* The count and its cleanup go in before the list is ever trimmed. */
    ready = ready && cv130_swap(0x2856f18, (void *)cv130_orig_sprite, (void *)cv130_sprite) &&
        cv130_swap(0x2840c00, (void *)cv130_orig_thumb, (void *)cv130_thumb) &&
        cv130_swap(0x2860680, (void *)cv130_orig_sort, (void *)cv130_sort) &&
        cv130_swap(0x27e0d30, (void *)cv130_orig_sort, (void *)cv130_sort) &&
        cv130_swap(0x286ba58, (void *)cv130_orig_sphere, (void *)cv130_sphere);
    logline(ready ? "PASS CV130: unit stacking bound" : "NOTE CV130: unit stacking inactive");
    return 1;
}
