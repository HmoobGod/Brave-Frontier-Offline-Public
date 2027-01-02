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
static void *(*cv131_go_user)(void);
static void (*cv131_go_last_area)(void *, void *);
static int (*cv131_go_area_type)(void *);
static int cv131_go_screen_kind(void *dungeon);
typedef struct { uint64_t word[4]; } cv131_point; /* cocos2d::CCPoint: x at 0x18, y at 0x1c */
static void (*cv131_go_orig_show)(void *), (*cv131_go_orig_areas)(void *);
static void (*cv131_go_orig_lift)(void *, void *, void *);
static void (*cv131_go_layer_clear)(void *, int), (*cv131_go_footer_new)(void *), (*cv131_go_footer_in)(void *);
static int cv131_go_footer; /* the quest screen slid the bottom menu away */
static void cv131_go_scenery(void *self);
static void cv131_go_menu(void *self);
static void *(*cv131_go_layers)(void), *(*cv131_go_layer)(void *, int);
static cv131_point (*cv131_go_scroll_get)(void *);
static void (*cv131_go_scroll_set)(void *, cv131_point *);
static void (*cv131_go_point_new)(cv131_point *, float, float), (*cv131_go_point_free)(cv131_point *);
static cv131_point cv131_go_spot;       /* where the Sphere List was scrolled to */
static int cv131_go_spot_saved, cv131_go_restore, cv131_go_restore_frames;
static void *cv131_go_list;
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
    cv131_go_jumped = 0;
    cv131_go_orig_sphere(self, touch, event);
}

static void cv131_go_evo(void *self, void *touch, void *event) {
    cv131_go_scene = self;
    cv131_go_from_evo = 1;
    cv131_go_jumped = 0;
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
    /* Any quest screen for that dungeon: coming back from the helper list makes a new one. */
    if (cv131_go_jumped && *(void **)((char *)self + 0x350) == cv131_go_jumped_dungeon &&
        cv131_go_touched(self, -2000, touch)) {
        cv131_go_jumped = 0;
        cv131_go_town = 0;
        cv131_go_to_spheres = !cv131_go_jumped_from_evo;
        cv131_go_restore = cv131_go_to_spheres && cv131_go_spot_saved;
        cv131_go_list = 0;
        cv131_go_cancel_sound(self);
        cv131_go_scenery(self);
        cv131_go_footer = !cv131_go_jumped_from_evo;
        if (cv131_go_jumped_from_evo) cv131_go_change_id(self, 317);
        else cv131_go_step_id(self, 900);
        return 1;
    }
    return cv131_go_orig_back(self, touch, event);
}

static void cv131_go_village(void *self) {
    cv131_go_orig_town(self);
    cv131_go_jumped = 0;
    if (cv131_go_to_spheres) {
        cv131_go_to_spheres = 0;
        cv131_go_scenery(self);
        cv131_go_menu(self);
        cv131_go_town = self;
        cv131_go_town_frames = 20; /* let the village finish appearing */
    } else {
        cv131_go_restore = 0;
    }
}

/* Reaching an area list the normal way ends the trip that started at a material. */
static void cv131_go_area_list(void *self) {
    cv131_go_jumped = 0;
    cv131_go_orig_areas(self);
}

/* Read the spot while the list is still whole: by the time it is torn down it reads as the top. */
static void cv131_go_list_lift(void *self, void *touch, void *event) {
    void *layer = cv131_go_layer(cv131_go_layers(), 2);
    if (layer) {
        cv131_go_spot = cv131_go_scroll_get(layer);
        cv131_go_spot_saved = 1;
    }
    cv131_go_orig_lift(self, touch, event);
}

/* Quest screens replace the backdrop without renaming it, so the game believes the village one is
 * still up. Emptying the layer makes it draw it again. */
static void cv131_go_scenery(void *self) {
    cv131_go_layer_clear(cv131_go_layers(), 1);
    cv131_go_base_layer(self);
}

static void cv131_go_menu(void *self) {
    cv131_go_footer_new(self);
    cv131_go_footer_in(self);
}

static void cv131_go_list_shown(void *self) {
    cv131_go_orig_show(self);
    if (cv131_go_footer) {
        cv131_go_footer = 0;
        cv131_go_menu(self);
    }
    if (cv131_go_restore) {
        cv131_go_list = self;
        cv131_go_restore_frames = 0;
    }
}

/* The Sphere List adds its rows a few per frame; scroll once they are all there. */
static void cv131_go_scroll_back(void) {
    const unsigned char *list = cv131_go_list;
    cv131_go_restore_frames++;
    if (cv131_go_restore_frames < 40 || (list[0x350] && cv131_go_restore_frames < 240)) return;
    float x, y;
    memcpy(&x, (const char *)&cv131_go_spot + 0x18, sizeof(x));
    memcpy(&y, (const char *)&cv131_go_spot + 0x1c, sizeof(y));
    cv131_point point;
    cv131_go_point_new(&point, x, y);
    cv131_go_scroll_set(cv131_go_layer(cv131_go_layers(), 2), &point);
    cv131_go_point_free(&point);
    cv131_go_list = 0;
    cv131_go_restore = 0;
}

/* The evolve screen's material popup: a unit (type 1) or an item (type 2). */
static void cv131_go_detail(void *self, void *id, void *type) {
    /* The game passes nothing useful as `self` here; the screen is the one touchBegS recorded. */
    int number = cv131_go_number(id), kind = cv131_go_number(type);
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

/* What the game passes to the quest screen: 0 for a map area, which then shows that area's
 * scenery (read from "last area", so set it), 1 for a Vortex-style one with the swirl. */
static int cv131_go_screen_kind(void *dungeon) {
    cv131_image area_id = cv131_go_area_id(dungeon);
    void *area = cv131_go_area(cv131_go_areas(), &area_id);
    int kind = !area || cv131_go_area_type(area) == 1;
    if (!kind) cv131_go_last_area(cv131_go_user(), &area_id);
    if (area_id.word[0] & 1) free((void *)(uintptr_t)area_id.word[2]);
    return kind;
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
#include "cv131_repeat.inc"

JNIEXPORT jint JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_goTick(JNIEnv *e, jclass k, jint request) {
    (void)e; (void)k;
    int repeat = cv131_rp_tick(request);
    if (!cv131_go_ready) return repeat;
    if (cv131_go_town && --cv131_go_town_frames <= 0) {
        void *village = cv131_go_town;
        cv131_go_town = 0;
        cv131_go_step_id(village, 901);
    }
    if (cv131_go_list) cv131_go_scroll_back();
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
                cv131_go_screen_params(screen, dungeon, cv131_go_screen_kind(dungeon));
                cv131_go_jumped = screen;
                cv131_go_jumped_dungeon = dungeon;
                cv131_go_jumped_from_evo = cv131_go_from_evo;
                ((void (*)(void *, void *, int))(*(void ***)from)[0x320 / 8])(from, screen, 1);
            }
        }
    }
    if (repeat) return repeat;
    int tapped = cv131_go_tapped;
    cv131_go_tapped = 0;
    return tapped;
}

/* Leader skill of a helper who is not a friend. The game asks "is this a friend?" before it
 * turns the skill on, in battle and on the squad previews; those callers are told yes. Every
 * other caller (the add-as-friend prompt, Honor) still gets the real answer. */
static int (*cv131_ld_orig)(void *, void *);
static int cv131_ld_friend(void *list, void *id) {
    static const uintptr_t asks[] = {
        0x115a940, /* PlayerUnit::initializeStatus(ReinforcementInfo) */
        0x188de90, 0x1890a40, 0x1890a78, /* MissionCheckScroll */
        0x1874420, 0x1876e1c, 0x1876e54, /* AnotherMissionCheckScroll */
        0x1a87308, 0x1a8bd00, 0x1a8bd38, /* NewTrialMissionCheckScroll */
    };
    uintptr_t from = (uintptr_t)__builtin_return_address(0) - (uintptr_t)game_base;
    for (size_t i = 0; i < sizeof(asks) / sizeof(asks[0]); i++)
        if (from == asks[i]) return 1;
    return cv131_ld_orig(list, id);
}

static void cv131_ld_bind(void) {
    static const uintptr_t asks[] = {0x115a93c, 0x188de8c, 0x1890a3c, 0x1890a74, 0x187441c,
                                     0x1876e18, 0x1876e50, 0x1a87304, 0x1a8bcfc, 0x1a8bd34};
    int ready;
    *(void **)(&cv131_ld_orig) = sym(game_handle,
        "_ZN14FriendInfoList11existTypeOKENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE",
        game_base);
    ready = cv112_at((void *)cv131_ld_orig, 0x12607cc);
    /* Each listed call must still be a branch to the friend check's stub at 0xc64030. */
    for (size_t i = 0; ready && i < sizeof(asks) / sizeof(asks[0]); i++)
        ready = cv112_word(asks[i], 0x94000000u | ((uint32_t)((0xc64030 - (int64_t)asks[i]) >> 2) & 0x03ffffffu));
    ready = ready && cv130_swap(0x2865758, (void *)cv131_ld_orig, (void *)cv131_ld_friend);
    logline(ready ? "PASS CV131: helper leader skill bound" : "NOTE CV131: helper leader skill inactive");
}

/* The user's SP prices for Zeruiah's options and 10 points for her item drop, matching the
 * server (patch_server.py sp_prices). */
static cv131_image (*cv131_sp_id)(void *);
static int (*cv131_sp_cost_orig)(void *);
static cv131_image (*cv131_sp_param_orig)(void *);

static int cv131_sp_number(void *skill) {
    cv131_image id = cv131_sp_id(skill);
    int number = cv131_go_number(&id);
    if (id.word[0] & 1) free((void *)(uintptr_t)id.word[2]);
    return number;
}

static int cv131_sp_cost(void *skill) {
    switch (cv131_sp_number(skill)) {
    case 750003: case 620000: return 5;
    case 1000010054: case 1000010051: return 20;
    case 1000010150: return 10;
    default: return cv131_sp_cost_orig(skill);
    }
}

static cv131_image cv131_sp_param(void *skill) {
    cv131_image value = cv131_sp_param_orig(skill);
    unsigned char *raw = (unsigned char *)&value;
    if (cv131_sp_number(skill) == 1000010049 && !(raw[0] & 1)) { /* short string, in place */
        static const char ten[] = "0,0,10,0,0";
        raw[0] = (sizeof(ten) - 1) << 1;
        memcpy(raw + 1, ten, sizeof(ten));
    }
    return value;
}

/* The skill list draws the name and the dialog the description; both say what she now gets. */
static cv131_image (*cv131_sp_name_orig)(void *), (*cv131_sp_desc_orig)(void *);

static cv131_image cv131_sp_text(void *skill, cv131_image value) {
    static const char text[] = "Item drop rate +10%"; /* fits a short libc++ string */
    if (cv131_sp_number(skill) != 1000010049) return value;
    if (value.word[0] & 1) free((void *)(uintptr_t)value.word[2]);
    memset(&value, 0, sizeof(value));
    unsigned char *raw = (unsigned char *)&value;
    raw[0] = (sizeof(text) - 1) << 1;
    memcpy(raw + 1, text, sizeof(text));
    return value;
}

static cv131_image cv131_sp_name(void *skill) { return cv131_sp_text(skill, cv131_sp_name_orig(skill)); }
static cv131_image cv131_sp_desc(void *skill) { return cv131_sp_text(skill, cv131_sp_desc_orig(skill)); }

/* Once-only sphere recipes can be crafted again: the game reads the craft cap
   through RecipeMst's table entry, and -1 means no cap. */
static int (*cv131_craft_cap_orig)(void *);
static cv131_text (*cv131_craft_id)(void *);

static int cv131_craft_cap(void *recipe) {
    int cap = cv131_craft_cap_orig(recipe);
    if (cap != 1) return cap;
    cv131_text id = cv131_craft_id(recipe);
    size_t size = 0;
    const unsigned char *raw = cv131_rp_chars(&id, &size);
    int number = 0;
    for (size_t i = 0; i < size && i < 9; ++i) number = number * 10 + (raw[i] - '0');
    cv131_rp_drop(&id);
    /* Not spheres: Memory Fragment, Toy Medal and the summoner gear stay once-only. */
    if (number == 8 || number == 13 || (number >= 100021 && number <= 100038)) return cap;
    return -1;
}

/* "Craftable Only" on the sphere crafting Filter screen: drops recipes the game itself would
 * mark as not craftable. Display list only; nothing is saved. */
static void (*cv131_cf_orig_list_update)(void *), (*cv131_cf_orig_sort_update)(void *);
static void *(*cv131_cf_orig_build)(void *), *(*cv131_cf_orig_filter)(void *);
static _Bool (*cv131_cf_can)(void *);
static int cv131_cf_only, cv131_cf_in_town, cv131_cf_town_idle = 1000, cv131_cf_sort_seen,
    cv131_cf_sort_idle = 100, cv131_cf_show;

static void cv131_cf_list_update(void *self) {
    cv131_cf_town_idle = 0;
    cv131_cf_orig_list_update(self);
}

static void cv131_cf_sort_update(void *self) {
    cv131_cf_sort_seen = 1;
    cv131_cf_orig_sort_update(self);
}

static void *cv131_cf_build(void *self) {
    cv131_cf_in_town = 1;
    void *result = cv131_cf_orig_build(self);
    cv131_cf_in_town = 0;
    return result;
}

static void *cv131_cf_filter(void *recipes) {
    void *list = cv131_cf_orig_filter(recipes);
    if (!cv131_cf_in_town || !cv131_cf_only || !list) return list;
    void **keep = at(list, 0x18), **end = at(list, 0x20);
    if (!keep) return list;
    for (void **r = keep; r < end; r++) {
        if (*r && cv131_cf_can(*r)) *keep++ = *r;
        else if (*r) cv130_release(*r); /* the array held one reference */
    }
    *(void ***)((char *)list + 0x20) = keep;
    return list;
}

JNIEXPORT jint JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_craftTick(JNIEnv *e, jclass k, jint on) {
    (void)e; (void)k;
    cv131_cf_only = on;
    if (cv131_cf_town_idle < 1000) cv131_cf_town_idle++;
    if (cv131_cf_sort_seen) {
        cv131_cf_sort_seen = 0;
        /* Only the filter opened from the crafting list; other sphere screens share this one. */
        if (cv131_cf_sort_idle >= 10) cv131_cf_show = cv131_cf_town_idle < 100;
        cv131_cf_sort_idle = 0;
    } else if (cv131_cf_sort_idle < 100) {
        cv131_cf_sort_idle++;
    }
    return cv131_cf_show && cv131_cf_sort_idle < 10;
}

static void cv131_cf_bind(void) {
    *(void **)(&cv131_cf_orig_list_update) = sym(game_handle, "_ZN21MyTownSphereListScene11updateEventEv", game_base);
    *(void **)(&cv131_cf_orig_sort_update) = sym(game_handle, "_ZN19ItemSphereSortScene11updateEventEv", game_base);
    *(void **)(&cv131_cf_orig_build) = sym(game_handle, "_ZN21MyTownSphereListScene19setFilterRecipeListEv", game_base);
    *(void **)(&cv131_cf_orig_filter) = sym(game_handle, "_ZN9GameUtils18filterSphereRecipeEPN7cocos2d14CCMutableArrayIP9RecipeMstEE", game_base);
    *(void **)(&cv131_cf_can) = sym(game_handle, "_ZN9GameUtils11isMixSphereEP9RecipeMst", game_base);
    if (!(cv130_release && cv112_at((void *)cv131_cf_orig_list_update, 0x1903d90) &&
          cv112_at((void *)cv131_cf_orig_sort_update, 0x173ca48) &&
          cv112_at((void *)cv131_cf_orig_build, 0x19063e4) &&
          cv112_at((void *)cv131_cf_orig_filter, 0x11863ac) && cv112_at((void *)cv131_cf_can, 0x1177420) &&
          cv130_swap(0x27ab598, (void *)cv131_cf_orig_list_update, (void *)cv131_cf_list_update) &&
          cv130_swap(0x2789a28, (void *)cv131_cf_orig_sort_update, (void *)cv131_cf_sort_update) &&
          cv130_swap(0x28741d0, (void *)cv131_cf_orig_build, (void *)cv131_cf_build) &&
          cv130_swap(0x2840140, (void *)cv131_cf_orig_filter, (void *)cv131_cf_filter)))
        logline("NOTE CV131: craftable filter not hooked");
}

static void cv131_craft_bind(void) {
    *(void **)(&cv131_craft_cap_orig) = sym(game_handle, "_ZNK9RecipeMst6getCntEv", game_base);
    *(void **)(&cv131_craft_id) = sym(game_handle, "_ZN9RecipeMst11getRecipeIDEv", game_base);
    if (!(cv112_at((void *)cv131_craft_cap_orig, 0x133dfa4) && cv112_at((void *)cv131_craft_id, 0x133dcd4) &&
          cv130_swap(0x2739460, (void *)cv131_craft_cap_orig, (void *)cv131_craft_cap)))
        logline("NOTE CV131: craft cap not hooked");
}

static void cv131_sp_bind(void) {
    *(void **)(&cv131_sp_id) = sym(game_handle, "_ZN10FESkillMst11getFeSkillIDEv", game_base);
    *(void **)(&cv131_sp_cost_orig) = sym(game_handle, "_ZN10FESkillMst9getNeedBPEv", game_base);
    *(void **)(&cv131_sp_param_orig) = sym(game_handle, "_ZN10FESkillMst15getProcessParamEv", game_base);
    int ready = cv112_at((void *)cv131_sp_id, 0x138cec8) && cv112_at((void *)cv131_sp_cost_orig, 0x138d038) &&
        cv112_at((void *)cv131_sp_param_orig, 0x138d0d0);
    ready = ready && cv130_swap(0x28746d8, (void *)cv131_sp_cost_orig, (void *)cv131_sp_cost) &&
        cv130_swap(0x284e628, (void *)cv131_sp_param_orig, (void *)cv131_sp_param);
    logline(ready ? "PASS CV131: Zeruiah SP prices bound" : "NOTE CV131: Zeruiah SP prices inactive");
    *(void **)(&cv131_sp_name_orig) = sym(game_handle, "_ZN10FESkillMst14getFeSkillNameEv", game_base);
    *(void **)(&cv131_sp_desc_orig) = sym(game_handle, "_ZN10FESkillMst14getDescriptionEv", game_base);
    ready = ready && cv112_at((void *)cv131_sp_name_orig, 0x138cf0c) && cv112_at((void *)cv131_sp_desc_orig, 0x138d114) &&
        cv130_swap(0x284b7e8, (void *)cv131_sp_name_orig, (void *)cv131_sp_name) &&
        cv130_swap(0x286d460, (void *)cv131_sp_desc_orig, (void *)cv131_sp_desc);
    logline(ready ? "PASS CV131: Zeruiah SP text bound" : "NOTE CV131: Zeruiah SP text inactive");
}

static void cv131_go_bind(void) {
    cv131_ld_bind();
    cv131_sp_bind(); cv131_craft_bind(); cv131_cf_bind();
    cv131_rp_bind();
    cv131_rp_align();
    cv131_lb_bind();
    cv131_in_bind();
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
    CV131_GO(cv131_go_user, "_ZN9UserState6sharedEv", 0x12455c0);
    CV131_GO(cv131_go_last_area, "_ZN9UserState13setLastAreaIDENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x1246bd8);
    CV131_GO(cv131_go_area_type, "_ZN7AreaMst11getAreaTypeEv", 0x1309080);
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
    CV131_GO(cv131_go_orig_lift, "_ZN21MyTownSphereListScene10touchEndedEPN7cocos2d7CCTouchEPNS0_7CCEventE", 0x1906b9c);
    CV131_GO(cv131_go_layer_clear, "_ZN9GameLayer5clearEi", 0xfe118c);
    CV131_GO(cv131_go_footer_new, "_ZN9GameScene9setFooterEv", 0x1634fd4);
    CV131_GO(cv131_go_footer_in, "_ZN9GameScene13slideInFooterEv", 0x1639328);
    CV131_GO(cv131_go_orig_show, "_ZN21MyTownSphereListScene14onSceneVisibleEv", 0x19030b4);
    CV131_GO(cv131_go_orig_areas, "_ZN19DungeonSelectScene214onSceneVisibleEv", 0x1852e24);
    CV131_GO(cv131_go_layers, "_ZN9GameLayer6sharedEv", 0xfdfcf8);
    CV131_GO(cv131_go_layer, "_ZN9GameLayer8getLayerEi", 0xfe00ac);
    CV131_GO(cv131_go_scroll_get, "_ZN9ScrlLayer17getScrollPositionEv", 0xfdd1cc);
    CV131_GO(cv131_go_scroll_set, "_ZN9ScrlLayer17setScrollPositionEN7cocos2d7CCPointE", 0xfdc938);
    CV131_GO(cv131_go_point_new, "_ZN7cocos2d7CCPointC1Eff", 0x1efe3e8);
    CV131_GO(cv131_go_point_free, "_ZN7cocos2d8CCObjectD2Ev", 0x1f01e00);
#undef CV131_GO
    cv131_go_ready = cv112_word(0x190c228, 0x97cd525eu) && cv112_word(0x1bf02b4, 0x97c1d087u) &&
        cv112_word(0x19099e0, 0x97cd7930u) && cv112_word(0x190c360, 0x97cc7228u) &&
        *(void **)((char *)game_base + 0x27a4d20) == (void *)cv131_go_orig_back &&
        cv112_word(0x18a22d0, 0x1280f9e1u) && /* Back is object -2000 */
        *(void **)((char *)game_base + 0x27a9b60) == (void *)cv131_go_orig_town &&
        *(void **)((char *)game_base + 0x2863880) == (void *)cv131_go_orig_detail &&
        *(void **)((char *)game_base + 0x27ab478) == (void *)cv131_go_orig_lift &&
        *(void **)((char *)game_base + 0x27ab420) == (void *)cv131_go_orig_show &&
        *(void **)((char *)game_base + 0x27a19d8) == (void *)cv131_go_orig_areas &&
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
        cv130_swap(0x2863880, (void *)cv131_go_orig_detail, (void *)cv131_go_detail) &&
        cv130_swap(0x27ab478, (void *)cv131_go_orig_lift, (void *)cv131_go_list_lift) &&
        cv130_swap(0x27ab420, (void *)cv131_go_orig_show, (void *)cv131_go_list_shown) &&
        cv130_swap(0x27a19d8, (void *)cv131_go_orig_areas, (void *)cv131_go_area_list);
off:
    logline(cv131_go_ready ? "PASS CV131: how to get bound" : "NOTE CV131: how to get inactive");
}
