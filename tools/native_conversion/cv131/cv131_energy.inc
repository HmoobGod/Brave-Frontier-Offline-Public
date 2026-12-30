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
static void *(*cv131_orig_resource)(const void *);
static void *cv131_resource(const void *name) {
    static const char missing[] = "gacha_multi_summons_btn1.png";
    static const char shipped[] = "gacha_rare_multi_summons_btn1.png";
    const cv131_string *text = name;
    if ((text->capacity & 1) && text->size == sizeof(missing) - 1 &&
        !memcmp(text->data, missing, sizeof(missing) - 1)) {
        const cv131_string other = {48 | 1, sizeof(shipped) - 1, shipped};
        return cv131_orig_resource(&other);
    }
    return cv131_orig_resource(name);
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
    logline(ready ? "PASS CV131: energy header bound" : "NOTE CV131: energy header inactive");
    return 1;
}
