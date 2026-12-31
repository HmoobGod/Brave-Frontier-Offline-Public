/* CV131: unlimited energy reads as an infinity sign, and the header's energy plus button is
 * gone. The number font has no such sign, so the two number labels are hidden (not emptied:
 * the game centres the next refresh on their widths) and a text label is drawn over them. */
#define CV131_TAG 0x42460131
static void (*cv131_orig_update)(void *);
static void (*cv131_orig_header)(void *, void *, void *);
static void (*cv131_orig_set)(void *, const char *);
static void *(*cv131_orig_init)(const char *, const char *);
static void *(*cv131_team)(void), *(*cv131_layer_host)(void), *(*cv131_layer)(void *, int);
static int (*cv131_points)(void *);
static void (*cv131_add)(void *, int, int, void *);
static int (*cv131_tag)(void *);
static float (*cv131_width)(void *), (*cv131_get_x)(void *), (*cv131_get_y)(void *);
static void **cv131_value, **cv131_limit; /* the game's own label pointers */
static int cv131_depth, cv131_seen;       /* seen: the value label was touched in this call */
static void *cv131_made[8];
static int cv131_made_count;

/* The game asks for a Multi Summon button picture it does not ship, leaving the button
 * invisible. Hand it the one it does ship. Argument: a libc++ long string. */
typedef struct { uint64_t capacity, size; const char *data; } cv131_string;
typedef struct { uint64_t word[3]; } cv131_image; /* a libc++ string returned by value */
static void *(*cv131_orig_resource)(const void *);
/* A downloaded file of the same name shows other lettering (PREMIUM), and the game's own
 * resource-path lookup prefers it too. A bare name is read from the APK's assets. */
static void *(*cv131_load)(const void *, _Bool, _Bool);
static int cv131_art_missing;
static void *cv131_multi_art(void) {
    static const char shipped[] = "gacha_rare_multi_summons_btn1.png";
    const cv131_string name = {48 | 1, sizeof(shipped) - 1, shipped};
    void *texture = cv131_load(&name, 0, 0);
    cv131_art_missing = !texture;
    return texture ? texture : cv131_orig_resource(&name);
}
static void *cv131_resource(const void *name) {
    static const char missing[] = "gacha_multi_summons_btn1.png";
    const cv131_string *text = name;
    if ((text->capacity & 1) && text->size == sizeof(missing) - 1 &&
        !memcmp(text->data, missing, sizeof(missing) - 1))
        return cv131_multi_art();
    return cv131_orig_resource(name);
}

/* The game draws Multi Summon only on gates with no gem price, though its tap handling (tag 3,
 * count at scene+0x338) serves every gate. On gem gates, add that button beside Summon. */
static void (*cv131_orig_info)(void *);
static cv131_image (*cv131_orig_button)(void *);
static void (*cv131_orig_child)(void *, int, void *);
static void *(*cv131_gem_team)(void), *(*cv131_game_sprite)(void *);
static int (*cv131_price)(void *), (*cv131_gems)(void *);
static _Bool (*cv131_ticket)(void *), (*cv131_selector)(void *);
static int (*cv131_sprite_w)(void *), (*cv131_sprite_h)(void *);
static void (*cv131_place)(void *, float, float), (*cv131_mask)(void *);
static void (*cv131_badge)(int, int, float, float, float, float);
static void (*cv131_point_ctor)(void *, float, float), (*cv131_point_dtor)(void *);
static void *cv131_scene, *cv131_gate; /* valid only while the scene draws itself */

/* Honor gates (no gem price): the game caps its own Multi Summon at 10 pulls. It draws the
 * count badge straight after storing that count, so the badge call raises the cap to 100.
 * A multi pull there skips the door animation and results grid for a one-line notice. */
static void (*cv131_orig_count)(void *, int);
static void (*cv131_orig_done)(void *);
static void (*cv131_notice)(void *, int, const void *, _Bool, int);
static int (*cv131_honor_price)(void *);
static void *cv131_shown; /* the action scene that already posted its notice */
static int cv131_requested, cv131_honor;

static int cv131_is_honor(void *scene) {
    void *gate = *(void **)((char *)scene + 0x340);
    return gate && cv131_price(gate) <= 0 && cv131_honor_price(gate) > 0;
}

static void cv131_badge_hook(int layer, int count, float x, float y, float w, float h) {
    void *scene = cv131_scene;
    if (scene && __builtin_return_address(0) == (void *)((char *)game_base + 0x16a68ec) &&
        cv131_is_honor(scene)) {
        count = *(int *)((char *)scene + 0x33c); /* pulls the Honor balance affords */
        if (count > 100) count = 100;
        *(int *)((char *)scene + 0x338) = count;
    }
    cv131_badge(layer, count, x, y, w, h);
}

static void cv131_count(void *state, int count) {
    cv131_requested = count;
    cv131_shown = 0;
    cv131_orig_count(state, count);
}

static void cv131_done(void *scene) {
    if (scene == cv131_shown) return;
    if (!cv131_honor || cv131_requested < 2) {
        cv131_orig_done(scene);
        return;
    }
    char words[32];
    int length = snprintf(words, sizeof(words), "%d units received", cv131_requested);
    const cv131_string text = {sizeof(words) | 1, (uint64_t)length, words};
    cv131_requested = 0;
    cv131_shown = scene;
    cv131_notice(scene, 100, &text, 1, -1); /* 100: the game's OK returns to the summon screen */
}

static void cv131_info(void *scene) {
    void *before = cv131_scene;
    cv131_scene = scene;
    cv131_gate = 0;
    cv131_orig_info(scene);
    if (cv131_honor_price) cv131_honor = cv131_is_honor(scene);
    cv131_scene = before;
    cv131_gate = 0;
}

static cv131_image cv131_button(void *gate) {
    if (cv131_scene && __builtin_return_address(0) == (void *)((char *)game_base + 0x16a6014))
        cv131_gate = gate; /* the gate whose single Summon button is being drawn */
    return cv131_orig_button(gate);
}

static void cv131_child(void *host, int layer, void *node) {
    int single = cv131_scene && cv131_gate &&
        __builtin_return_address(0) == (void *)((char *)game_base + 0x16a60f0);
    cv131_orig_child(host, layer, node);
    if (!single) return;
    int price = cv131_price(cv131_gate);
    if (price <= 0 || cv131_ticket(cv131_scene) || cv131_selector(cv131_scene)) return;
    int count = cv131_gems(cv131_gem_team()) / price;
    if (count > 10) count = 10;
    void *texture = cv131_multi_art();
    if (!texture) return;
    void *multi = cv131_game_sprite(texture);
    if (!multi) return;
    float x = *(float *)((char *)node + 0x2ec), y = *(float *)((char *)node + 0x2f0); /* as set */
    float aside = (float)cv131_sprite_w(node) * 0.7f;
    cv131_place(node, x - aside, y);
    cv131_place(multi, x + aside, y);
    _Alignas(16) unsigned char anchor[64] = {0};
    cv131_point_ctor(anchor, 0.5f, 0.5f);
    ((void (*)(void *, const void *))(*(void ***)multi)[0xd8 / 8])(multi, anchor);
    cv131_point_dtor(anchor);
    if (count >= 2) {
        *(int *)((char *)cv131_scene + 0x338) = count;
        ((void (*)(void *, int))(*(void ***)multi)[0x110 / 8])(multi, 3);
    } else {
        cv131_mask(multi); /* greyed, and left without the tap tag */
    }
    cv131_orig_child(host, layer, multi);
    if (count >= 2)
        cv131_badge(layer, count, x + aside + (float)cv131_sprite_w(multi) * 0.5f - 48.0f,
                    y - (float)cv131_sprite_h(multi) * 0.5f, 48.0f, 48.0f);
}

static void cv131_set(void *label, const char *text) {
    if (cv131_depth && label == *cv131_value) cv131_seen = 1;
    cv131_orig_set(label, text);
}

static void *cv131_init(const char *text, const char *font) {
    void *label = cv131_orig_init(text, font);
    if (cv131_depth && cv131_made_count < 8) cv131_made[cv131_made_count++] = label;
    return label;
}

/* The plus button is the header's node with this tag. Never added, it is neither drawn nor
 * found by the tap test. The sprite is autoreleased, so dropping it leaks nothing. */
static void cv131_header_add(void *host, int layer, int z, void *node) {
    if (cv131_depth && layer == 59 && cv131_tag(node) == 0xa2c2c) return;
    cv131_add(host, layer, z, node);
}

static void cv131_show(void *label, int visible) {
    ((void (*)(void *, _Bool))(*(void ***)label)[0xc8 / 8])(label, visible);
}

/* Only called when this header refresh wrote or created the value label, so it is alive. */
static void cv131_apply(void) {
    void *value = *cv131_value, *limit = *cv131_limit;
    if (!value || !limit) return;
    /* The infinity sign is not wanted: energy keeps its numbers and only the plus button goes. */
    int unlimited = 0 && cv131_points(cv131_team()) >= 9999;
    void *host = cv131_layer_host();
    void *layer = cv131_layer(host, 59);
    if (layer) {
        cv130_remove_tag(layer, CV131_TAG, 1);
        cv130_remove_tag(layer, CV131_TAG + 1, 1);
    }
    cv131_show(value, !unlimited);
    cv131_show(limit, !unlimited);
    if (!unlimited) return;
    float *size = ((float *(*)(void *))(*(void ***)value)[0xe8 / 8])(value); /* CCSize */
    float height = size[0x1c / 4];
    float x = cv131_get_x(value) + (cv131_width(value) + cv131_width(limit)) * 0.5f;
    float y = cv131_get_y(value) - height * 0.5f; /* number labels hang from their top */
    static const unsigned char black[3] = {0, 0, 0};
    for (int pass = 0; pass < 2; pass++) {
        void *label = cv130_text("\xe2\x88\x9e", "Helvetica-Bold", height * 1.6f);
        if (!label) return;
        if (!pass) cv130_color(label, black);
        cv130_set_x(label, x + (pass ? 0.0f : 1.5f));
        cv130_set_y(label, y - (pass ? 0.0f : 1.5f));
        ((void (*)(void *, int))(*(void ***)label)[0x110 / 8])(label, CV131_TAG + pass);
        cv131_add(host, 59, 2 + pass, label);
    }
}

static void cv131_update(void *self) {
    int before = cv131_seen;
    cv131_seen = 0;
    cv131_depth++;
    cv131_orig_update(self);
    cv131_depth--;
    if (cv131_seen) cv131_apply();
    cv131_seen = before;
}

static void cv131_header(void *self, void *batch, void *control) {
    cv131_made_count = 0;
    cv131_depth++;
    cv131_orig_header(self, batch, control);
    cv131_depth--;
    for (int i = 0; i < cv131_made_count; i++)
        if (cv131_made[i] == *cv131_value) {
            cv131_apply();
            break;
        }
}

static void cv131_go_bind(void);

static int cv131_bind(void) {
    int ready = 1;
#define CV131_SYM(var, name, offset) \
    *(void **)(&var) = sym(game_handle, name, game_base); \
    ready = ready && cv112_at((void *)var, offset)
    CV131_SYM(cv131_orig_update, "_ZN9GameScene12updateHeaderEv", 0x1602af8);
    CV131_SYM(cv131_orig_header, "_ZN9GameScene16setHeaderControlEPN7cocos2d17CCSpriteBatchNodeEP13LayoutControl", 0x1627650);
    CV131_SYM(cv131_orig_set, "_ZN7cocos2d13CCLabelBMFont9setStringEPKc", 0x1f113b8);
    CV131_SYM(cv131_orig_init, "_ZN11BitmapLabel4initEPKcS1_", 0xfe844c);
    CV131_SYM(cv131_team, "_ZN12UserTeamInfo6sharedEv", 0x12aa8e0);
    CV131_SYM(cv131_points, "_ZN12UserTeamInfo14getActionPointEv", 0x12ab038);
    CV131_SYM(cv131_layer_host, "_ZN9GameLayer6sharedEv", 0xfdfcf8);
    CV131_SYM(cv131_layer, "_ZN9GameLayer8getLayerEi", 0xfe00ac);
    CV131_SYM(cv131_add, "_ZN9GameLayer8addChildEiiPN7cocos2d6CCNodeE", 0xfe1864);
    CV131_SYM(cv131_tag, "_ZN7cocos2d6CCNode6getTagEv", 0x1efc610);
    CV131_SYM(cv131_width, "_ZN11BitmapLabel8getWidthEv", 0xfe8608);
    CV131_SYM(cv131_get_x, "_ZN7cocos2d6CCNode12getPositionXEv", 0x1efc268);
    CV131_SYM(cv131_get_y, "_ZN7cocos2d6CCNode12getPositionYEv", 0x1efc270);
    CV131_SYM(cv131_orig_resource, "_ZN11CommonUtils21getTextureForResourceERKNSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE", 0x1ce7b84);
    CV131_SYM(cv131_orig_info, "_ZN18SummonsDetailScene12setGachaInfoEv", 0x16a19a4);
    CV131_SYM(cv131_orig_button, "_ZN9GachaInfo9getBtnImgEv", 0x1263434);
    CV131_SYM(cv131_orig_child, "_ZN9GameLayer8addChildEiPN7cocos2d6CCNodeE", 0xfe182c);
    CV131_SYM(cv131_price, "_ZN9GachaInfo16getNeedBraveCoinEv", 0x126338c);
    CV131_SYM(cv131_gem_team, "_ZN12UserTeamInfo6sharedEv", 0x12aa8e0);
    CV131_SYM(cv131_gems, "_ZN12UserTeamInfo12getBraveCoinEv", 0x12ab950);
    CV131_SYM(cv131_ticket, "_ZN18SummonsDetailScene16isSummonTicketV2Ev", 0x1d8e86c);
    CV131_SYM(cv131_selector, "_ZN18SummonsDetailScene25isUnitSelectorGachaTicketEv", 0x1d8e880);
    CV131_SYM(cv131_game_sprite, "_ZN10GameSprite4initEPN7cocos2d11CCTexture2DE", 0xfe3ea0);
    CV131_SYM(cv131_sprite_w, "_ZN10GameSprite8getWidthEv", 0xfe41c8);
    CV131_SYM(cv131_sprite_h, "_ZN10GameSprite9getHeightEv", 0xfe4214);
    CV131_SYM(cv131_place, "_ZN10GameSprite11setPositionEff", 0xfe46a8);
    CV131_SYM(cv131_mask, "_ZN10GameSprite7setMaskEv", 0xfe4918);
    CV131_SYM(cv131_badge, "_ZN9GameUtils14setCntBadgeRedEiiffff", 0x119497c);
    CV131_SYM(cv131_point_ctor, "_ZN7cocos2d7CCPointC1Eff", 0x1efe3e8);
    CV131_SYM(cv131_point_dtor, "_ZN7cocos2d8CCObjectD2Ev", 0x1f01e00);
    CV131_SYM(cv131_load, "_ZN11CommonUtils10getTextureERKNSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEEbb", 0x1ce7424);
#undef CV131_SYM
    cv131_value = (void **)((char *)game_base + 0x292de70); /* headerStaminaOverLabel: the number */
    cv131_limit = (void **)((char *)game_base + 0x292de68); /* headerStaminaLabel: the "/max" */
    ready = ready && cv112_at(sym(game_handle, "headerStaminaOverLabel", game_base), 0x292de70) &&
        cv112_at(sym(game_handle, "headerStaminaLabel", game_base), 0x292de68) &&
        cv112_word(0x1627c70, 0x52858581u) && cv112_word(0x1627c74, 0x72a00141u); /* plus button tag */
    ready = ready && *(void **)((char *)game_base + 0x284d970) == (void *)cv131_orig_update &&
        *(void **)((char *)game_base + 0x2874438) == (void *)cv131_orig_header &&
        *(void **)((char *)game_base + 0x270e4a0) == (void *)cv131_orig_set &&
        *(void **)((char *)game_base + 0x284b358) == (void *)cv131_orig_init &&
        *(void **)((char *)game_base + 0x283be00) == (void *)cv131_add;
    ready = ready && cv130_swap(0x270e4a0, (void *)cv131_orig_set, (void *)cv131_set) &&
        cv130_swap(0x284b358, (void *)cv131_orig_init, (void *)cv131_init) &&
        cv130_swap(0x283be00, (void *)cv131_add, (void *)cv131_header_add) &&
        cv130_swap(0x284d970, (void *)cv131_orig_update, (void *)cv131_update) &&
        cv130_swap(0x2874438, (void *)cv131_orig_header, (void *)cv131_header);
    int summon = *(void **)((char *)game_base + 0x2848940) == (void *)cv131_orig_resource &&
        cv130_swap(0x2848940, (void *)cv131_orig_resource, (void *)cv131_resource);
    logline(summon ? "PASS CV131: multi summon button bound" : "NOTE CV131: multi summon button inactive");
    int gems = summon && cv112_word(0x16a6010, 0x97d6696cu) && cv112_word(0x16a60ec, 0x97d68445u) &&
        cv112_word(0xfe46cc, 0xbd02ec00u) && cv112_word(0xfe46d0, 0xbd02f001u) && /* stored x, y */
        *(void **)((char *)game_base + 0x284f460) == (void *)cv131_orig_info &&
        *(void **)((char *)game_base + 0x2853a20) == (void *)cv131_orig_button &&
        *(void **)((char *)game_base + 0x2857040) == (void *)cv131_orig_child &&
        cv130_swap(0x2853a20, (void *)cv131_orig_button, (void *)cv131_button) &&
        cv130_swap(0x2857040, (void *)cv131_orig_child, (void *)cv131_child) &&
        cv130_swap(0x284f460, (void *)cv131_orig_info, (void *)cv131_info);
    logline(gems ? "PASS CV131: gem multi summon bound" : "NOTE CV131: gem multi summon inactive");
    int hundred = gems;
#define CV131_HONOR(var, name, offset) \
    *(void **)(&var) = sym(game_handle, name, game_base); \
    hundred = hundred && cv112_at((void *)var, offset)
    CV131_HONOR(cv131_orig_count, "_ZN9UserState23setNumberOfGachaRequestEi", 0x124a27c);
    CV131_HONOR(cv131_orig_done, "_ZN16GachaActionScene11updateEventEv", 0x16994a0);
    CV131_HONOR(cv131_notice, "_ZN9GameScene17changeNoticeSceneEiRKNSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEEbi", 0x1608470);
    CV131_HONOR(cv131_honor_price, "_ZN9GachaInfo18getNeedFriendPointEv", 0x126337c);
#undef CV131_HONOR
    hundred = hundred && cv112_word(0x16a68a0, 0x7100291fu) && /* the cap of 10 */
        *(void **)((char *)game_base + 0x285cb40) == (void *)cv131_badge &&
        *(void **)((char *)game_base + 0x2856730) == (void *)cv131_orig_count &&
        *(void **)((char *)game_base + 0x277ef38) == (void *)cv131_orig_done &&
        cv130_swap(0x2856730, (void *)cv131_orig_count, (void *)cv131_count) &&
        cv130_swap(0x277ef38, (void *)cv131_orig_done, (void *)cv131_done) &&
        cv130_swap(0x285cb40, (void *)cv131_badge, (void *)cv131_badge_hook);
    if (!hundred) cv131_honor_price = 0;
    logline(hundred ? "PASS CV131: honor 100 summon bound" : "NOTE CV131: honor 100 summon inactive");
    cv131_go_bind();
    logline(ready ? "PASS CV131: energy header bound" : "NOTE CV131: energy header inactive");
    return 1;
}
