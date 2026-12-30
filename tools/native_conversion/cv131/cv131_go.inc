/* "How to get": tapping a material records its id for the Java list; picking a quest there opens
 * the dungeon's quest list the way DungeonEventScene does for its own links. */
static int cv131_go_ready;
static void *cv131_go_scene;          /* screen the material was tapped on */
static int cv131_go_tapped;           /* unit id, or minus the item id */
static void (*cv131_go_orig_sphere)(void *, void *, void *);
static void (*cv131_go_orig_evo)(void *, void *, void *);
static cv131_image (*cv131_go_orig_item_id)(void *);
static void *(*cv131_go_orig_unit)(void *, void *);
static void *(*cv131_go_missions)(void), *(*cv131_go_dungeons)(void);
static void *(*cv131_go_mission)(void *, void *), *(*cv131_go_dungeon)(void *, void *);
static cv131_image (*cv131_go_dungeon_id)(void *);
static void (*cv131_go_screen_new)(void *), (*cv131_go_screen_params)(void *, void *, int);

static int (*cv131_go_orig_type)(void *);
static void (*cv131_go_orig_notice)(void *, int, const void *, _Bool, int);

static cv131_image (*cv131_go_dungeon_name)(void *), (*cv131_go_area_id)(void *), (*cv131_go_area_name)(void *);
static void *(*cv131_go_areas)(void), *(*cv131_go_area)(void *, void *);

static void *(*cv131_go_permits)(void);
static _Bool (*cv131_go_permitted)(void *, void *);

static long (*cv131_go_orig_back)(void *, void *, void *);
static _Bool (*cv131_go_touched)(void *, int, void *);
static void (*cv131_go_cancel_sound)(void *), (*cv131_go_base_layer)(void *);
static void (*cv131_go_step_id)(void *, int), (*cv131_go_change_id)(void *, int);
static void (*cv131_go_orig_town)(void *);
static void (*cv131_go_orig_detail)(void *, void *, void *);
static void *cv131_go_town;    /* village screen on its way to the Sphere List */
static int cv131_go_to_spheres, cv131_go_town_frames;
static int cv131_go_want, cv131_go_want_frames; /* quest waiting for the popup to close */
static void *cv131_go_jumped, *cv131_go_jumped_dungeon; /* quest screen opened from the list */
static int cv131_go_from_evo, cv131_go_jumped_from_evo;

static int cv131_go_number(const void *string) { /* digits of a libc++ string */
    const unsigned char *raw = string;
    const cv131_image *image = string;
    const char *text = (raw[0] & 1) ? (const char *)(uintptr_t)image->word[2] : (const char *)raw + 1;
    size_t size = (raw[0] & 1) ? (size_t)image->word[1] : (size_t)(raw[0] >> 1);
    if (!size || size > 9) return 0;
    int value = 0;
    for (size_t i = 0; i < size; i++) {
        if (text[i] < '0' || text[i] > '9') return 0;
        value = value * 10 + (text[i] - '0');
    }
    return value;
}

static void cv131_go_sphere(void *self, void *touch, void *event) {
    cv131_go_scene = self;
    cv131_go_from_evo = 0;
    cv131_go_orig_sphere(self, touch, event);
}

static void cv131_go_evo(void *self, void *touch, void *event) {
    cv131_go_scene = self;
    cv131_go_from_evo = 1;
    cv131_go_orig_evo(self, touch, event);
}

static cv131_image cv131_go_item_id(void *material) {
    cv131_image id = cv131_go_orig_item_id(material);
    if ((char *)__builtin_return_address(0) == (char *)game_base + 0x190c22c)
        cv131_go_tapped = -cv131_go_number(&id);
    return id;
}

static void *cv131_go_unit(void *list, void *id) {
    if ((char *)__builtin_return_address(0) == (char *)game_base + 0x1bf02b8)
        cv131_go_tapped = cv131_go_number(id);
    return cv131_go_orig_unit(list, id);
}

/* The sphere screen gives a tap tag to sphere materials only (item type 3). Answering 3 to
 * that one check makes item materials such as Green Claw tappable too. */
static int cv131_go_type(void *item) {
    int type = cv131_go_orig_type(item);
    return (char *)__builtin_return_address(0) == (char *)game_base + 0x19099e4 ? 3 : type;
}

/* A tapped material without a recipe raises "no recipe"; the How to get list replaces it. */
static void cv131_go_notice(void *scene, int kind, const void *text, _Bool flag, int extra) {
    if ((char *)__builtin_return_address(0) == (char *)game_base + 0x190c364) return;
    cv131_go_orig_notice(scene, kind, text, flag, extra);
}

/* The quest screen's own Back rebuilds an area list that was never set up (empty screen). On a
 * screen opened from the list, Back instead goes to the evolution unit list, or to the village
 * and on into the Sphere List, the way a player would get there. */
static long cv131_go_back(void *self, void *touch, void *event) {
    if (self == cv131_go_jumped && *(void **)((char *)self + 0x350) == cv131_go_jumped_dungeon &&
        cv131_go_touched(self, -2000, touch)) {
        cv131_go_jumped = 0;
        cv131_go_town = 0;
        cv131_go_to_spheres = !cv131_go_jumped_from_evo;
        cv131_go_cancel_sound(self);
        cv131_go_base_layer(self);
        if (cv131_go_jumped_from_evo) cv131_go_change_id(self, 317);
        else cv131_go_step_id(self, 900);
        return 1;
    }
    return cv131_go_orig_back(self, touch, event);
}

static void cv131_go_village(void *self) {
    cv131_go_orig_town(self);
    if (cv131_go_to_spheres) {
        cv131_go_to_spheres = 0;
        cv131_go_town = self;
        cv131_go_town_frames = 20; /* let the village finish appearing */
    }
}

/* The evolve screen's material popup: a unit (type 1) or an item (type 2). */
static void cv131_go_detail(void *self, void *id, void *type) {
    int number = cv131_go_number(id), kind = cv131_go_number(type);
    cv131_go_scene = self;
    cv131_go_from_evo = 1;
    cv131_go_orig_detail(self, id, type);
    if (number && (kind == 1 || kind == 2)) cv131_go_tapped = kind == 1 ? number : -number;
}

static int cv131_go_id(int mission, cv131_image *id) { /* the number as a short libc++ string */
    char digits[16];
    int size = snprintf(digits, sizeof(digits), "%d", mission);
    if (mission <= 0 || size <= 0 || size > 15) return 0;
    memset(id, 0, sizeof(*id));
    ((unsigned char *)id)[0] = (unsigned char)(size << 1);
    memcpy((unsigned char *)id + 1, digits, (size_t)size);
    return 1;
}

/* The quest's dungeon, or null when this game has no such quest or dungeon. */
static void *cv131_go_find(int mission) {
    cv131_image id;
    if (!cv131_go_id(mission, &id)) return 0;
    void *entry = cv131_go_mission(cv131_go_missions(), &id);
    if (!entry) return 0;
    cv131_image dungeon = cv131_go_dungeon_id(entry);
    void *found = cv131_go_dungeon(cv131_go_dungeons(), &dungeon);
    if (dungeon.word[0] & 1) free((void *)(uintptr_t)dungeon.word[2]);
    return found;
}

JNIEXPORT jboolean JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_goCheck(JNIEnv *e, jclass k, jint mission) {
    (void)e; (void)k;
    if (mission == -1) return (jboolean)cv131_go_ready; /* are the tap hooks in place */
    if (mission == -2) return (jboolean)cv131_art_missing; /* button picture not in the game files */
    return cv131_go_ready && cv131_go_find(mission) ? 1 : 0;
}

static size_t cv131_go_text(const cv131_image *value, char *out, size_t room) { /* copies, then frees */
    const unsigned char *raw = (const void *)value;
    const char *text = (raw[0] & 1) ? (const char *)(uintptr_t)value->word[2] : (const char *)raw + 1;
    size_t size = (raw[0] & 1) ? (size_t)value->word[1] : (size_t)(raw[0] >> 1);
    if (size > room) size = room;
    memcpy(out, text, size);
    if (raw[0] & 1) free((void *)(uintptr_t)value->word[2]);
    return size;
}

/* Where the quest is, as "area\ndungeon\n1" (0 while the account has not unlocked it) in
 * UTF-8; null when this game has no such quest. */
JNIEXPORT jbyteArray JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_goPlace(JNIEnv *e, jclass k, jint mission) {
    (void)k;
    void *dungeon = cv131_go_ready ? cv131_go_find(mission) : 0;
    if (!dungeon) return 0;
    char place[404];
    size_t size = 0;
    cv131_image area_id = cv131_go_area_id(dungeon);
    void *area = cv131_go_area(cv131_go_areas(), &area_id);
    if (area_id.word[0] & 1) free((void *)(uintptr_t)area_id.word[2]);
    if (area) {
        cv131_image name = cv131_go_area_name(area);
        size = cv131_go_text(&name, place, 200);
    }
    place[size++] = '\n';
    cv131_image name = cv131_go_dungeon_name(dungeon);
    size += cv131_go_text(&name, place + size, 200);
    cv131_image id; /* the server's list of places this account may enter */
    place[size++] = '\n';
    place[size++] = cv131_go_id(mission, &id) && cv131_go_permitted(cv131_go_permits(), &id) ? '1' : '0';
    jbyteArray bytes = (*e)->NewByteArray(e, (jsize)size);
    if (bytes) (*e)->SetByteArrayRegion(e, bytes, 0, (jsize)size, (const jbyte *)place);
    return bytes;
}

/* Render thread. A positive request opens that quest's dungeon; returns the material just tapped. */
JNIEXPORT jint JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_goTick(JNIEnv *e, jclass k, jint request) {
    (void)e; (void)k;
    if (!cv131_go_ready) return 0;
    if (cv131_go_town && --cv131_go_town_frames <= 0) {
        void *village = cv131_go_town;
        cv131_go_town = 0;
        cv131_go_step_id(village, 901);
    }
    if (request > 0) {
        cv131_go_want = request;
        cv131_go_want_frames = 0;
    }
    if (cv131_go_want && cv131_go_scene) {
        unsigned char *evolve = cv131_go_from_evo ? cv131_go_scene : 0;
        if (evolve && evolve[0x33c] && ++cv131_go_want_frames < 90) {
            /* close the material popup first, the way its OK button does */
            if (*(int *)(evolve + 0x340) == 0) *(int *)(evolve + 0x340) = 3;
        } else {
            void *dungeon = cv131_go_find(cv131_go_want);
            void *screen = dungeon ? malloc(0x388) : 0;
            cv131_go_want = 0;
            if (screen) {
                void *from = cv131_go_scene;
                cv131_go_scene = 0;
                cv131_go_screen_new(screen);
                cv131_go_screen_params(screen, dungeon, 1);
                cv131_go_jumped = screen;
                cv131_go_jumped_dungeon = dungeon;
                cv131_go_jumped_from_evo = cv131_go_from_evo;
                ((void (*)(void *, void *, int))(*(void ***)from)[0x320 / 8])(from, screen, 1);
            }
        }
    }
    int tapped = cv131_go_tapped;
    cv131_go_tapped = 0;
    return tapped;
}

static void cv131_go_bind(void) {
#define CV131_GO(var, name, offset) \
    do { *(void **)(&var) = sym(game_handle, name, game_base); \
         if ((char *)(uintptr_t)var != (char *)game_base + (offset)) goto off; } while (0)
    CV131_GO(cv131_go_orig_sphere, "_ZN20MyTownSphereMixScene10touchEndedEPN7cocos2d7CCTouchEPNS0_7CCEventE", 0x190c124);
    CV131_GO(cv131_go_orig_evo, "_ZN18UnitEvoDetailScene9touchBegSEPN7cocos2d7CCTouchEPNS0_7CCEventE", 0x1befbe0);
    CV131_GO(cv131_go_orig_item_id, "_ZN14RecipeMaterial9getItemIDEv", 0x18f4d14);
    CV131_GO(cv131_go_orig_type, "_ZN7ItemMst11getItemTypeEv", 0x132baf4);
    CV131_GO(cv131_go_orig_notice, "_ZN9GameScene17changeNoticeSceneEiRKNSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEEbi", 0x1608470);
    CV131_GO(cv131_go_orig_unit, "_ZN11UnitMstList9getObjectENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x1358120);
    CV131_GO(cv131_go_missions, "_ZN14MissionMstList6sharedEv", 0x1331f34);
    CV131_GO(cv131_go_mission, "_ZN14MissionMstList22getObjectWithMissionIDENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x13321c8);
    CV131_GO(cv131_go_dungeon_id, "_ZN10MissionMst12getDungeonIDEv", 0x13311dc);
    CV131_GO(cv131_go_dungeons, "_ZN14DungeonMstList6sharedEv", 0x131e1f4);
    CV131_GO(cv131_go_dungeon, "_ZN14DungeonMstList22getObjectWithDungeonIDENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x131e488);
    CV131_GO(cv131_go_dungeon_name, "_ZN10DungeonMst14getDungeonNameEv", 0x131d898);
    CV131_GO(cv131_go_area_id, "_ZN10DungeonMst9getAreaIDEv", 0x131d9e8);
    CV131_GO(cv131_go_areas, "_ZN11AreaMstList6sharedEv", 0x13095ac);
    CV131_GO(cv131_go_area, "_ZN11AreaMstList20getAreaMstWithAreaIDENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x1309840);
    CV131_GO(cv131_go_area_name, "_ZN7AreaMst11getAreaNameEv", 0x1308f74);
    CV131_GO(cv131_go_permits, "_ZN19PermitPlaceInfoList6sharedEv", 0x126b674);
    CV131_GO(cv131_go_permitted, "_ZN19PermitPlaceInfoList15isPermitMissionENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x126c824);
    CV131_GO(cv131_go_screen_new, "_ZN19MissionSelectScene2C1Ev", 0x189965c);
    CV131_GO(cv131_go_screen_params, "_ZN19MissionSelectScene29setParamsEP10DungeonMsti", 0x189d844);
    CV131_GO(cv131_go_orig_back, "_ZN19MissionSelectScene210touchBeganEPN7cocos2d7CCTouchEPNS0_7CCEventE", 0x18a2284);
    CV131_GO(cv131_go_touched, "_ZN9BaseScene13isTouchObjectEiPN7cocos2d7CCTouchE", 0xfffb0c);
    CV131_GO(cv131_go_cancel_sound, "_ZN9GameScene12playCancelSeEv", 0x163d478);
    CV131_GO(cv131_go_base_layer, "_ZN9GameScene12setBaseLayerEv", 0x1639128);
    CV131_GO(cv131_go_step_id, "_ZN9GameScene15changeStepSceneEi", 0x1615dcc);
    CV131_GO(cv131_go_change_id, "_ZN9GameScene22changeSceneWithSceneIDEi", 0x1609ca8);
    CV131_GO(cv131_go_orig_town, "_ZN14MyTownTopScene14onSceneVisibleEv", 0x18f1ee8);
    CV131_GO(cv131_go_orig_detail, "_ZN18UnitEvoDetailScene17setElemUnitDetailENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEES6_", 0x1bf1d44);
#undef CV131_GO
    cv131_go_ready = cv112_word(0x190c228, 0x97cd525eu) && cv112_word(0x1bf02b4, 0x97c1d087u) &&
        cv112_word(0x19099e0, 0x97cd7930u) && cv112_word(0x190c360, 0x97cc7228u) &&
        *(void **)((char *)game_base + 0x27a4d20) == (void *)cv131_go_orig_back &&
        cv112_word(0x18a22d0, 0x1280f9e1u) && /* Back is object -2000 */
        *(void **)((char *)game_base + 0x27a9b60) == (void *)cv131_go_orig_town &&
        *(void **)((char *)game_base + 0x2863880) == (void *)cv131_go_orig_detail &&
        *(void **)((char *)game_base + 0x2867690) == (void *)cv131_go_orig_type &&
        *(void **)((char *)game_base + 0x2847d40) == (void *)cv131_go_orig_notice &&
        *(void **)((char *)game_base + 0x27ab8c0) == (void *)cv131_go_orig_sphere &&
        *(void **)((char *)game_base + 0x28773b8) == (void *)cv131_go_orig_evo &&
        *(void **)((char *)game_base + 0x2863d10) == (void *)cv131_go_orig_item_id &&
        *(void **)((char *)game_base + 0x28659a8) == (void *)cv131_go_orig_unit &&
        cv130_swap(0x27ab8c0, (void *)cv131_go_orig_sphere, (void *)cv131_go_sphere) &&
        cv130_swap(0x28773b8, (void *)cv131_go_orig_evo, (void *)cv131_go_evo) &&
        cv130_swap(0x2863d10, (void *)cv131_go_orig_item_id, (void *)cv131_go_item_id) &&
        cv130_swap(0x28659a8, (void *)cv131_go_orig_unit, (void *)cv131_go_unit) &&
        cv130_swap(0x2867690, (void *)cv131_go_orig_type, (void *)cv131_go_type) &&
        cv130_swap(0x2847d40, (void *)cv131_go_orig_notice, (void *)cv131_go_notice) &&
        cv130_swap(0x27a4d20, (void *)cv131_go_orig_back, (void *)cv131_go_back) &&
        cv130_swap(0x27a9b60, (void *)cv131_go_orig_town, (void *)cv131_go_village) &&
        cv130_swap(0x2863880, (void *)cv131_go_orig_detail, (void *)cv131_go_detail);
off:
    logline(cv131_go_ready ? "PASS CV131: how to get bound" : "NOTE CV131: how to get inactive");
}
