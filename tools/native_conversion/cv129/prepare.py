#!/usr/bin/env python3
"""CV129: Auto EXP picks Rainbow Crystals and stops at max level; button labels sit inside their buttons."""
import pathlib
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(here.parent / "cv128/prepare.py"), str(out), sys.argv[2]], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

C = "cv127_auto.inc"
edit(C, "cv127_ids[3][12]", "cv127_ids[3][13]")
edit(C, '"50364", "60334"}, /* Crystals */', '"50364", "60334", "750006"}, /* Crystals */')
edit(C, "i < 12 && cv127_ids[k][i]", "i < 13 && cv127_ids[k][i]")
# The game's own numbers: what the picks give, and what each level still needs.
edit(C, "static void *cv127_scene;", """static int (*cv127_gain)(void *, void *), (*cv127_need)(cv121_str, int);
static void *(*cv127_msts)(void), *(*cv127_mst)(void *, cv121_str);
static int (*cv127_max_lv)(void *), (*cv127_exp)(void *);
static void *cv127_scene;""")
edit(C, "static void cv127_pick(void *scene, int want) {", """/* EXP the base unit still needs to reach its max level. */
static long long cv127_room(void *unit) {
    cv121_str (*unit_id)(void *) = (cv121_str (*)(void *))(*(void ***)unit)[0x90 / 8];
    int (*level)(void *) = (int (*)(void *))(*(void ***)unit)[0xb0 / 8];
    cv121_str id = unit_id(unit);
    void *mst = cv127_mst(cv127_msts(), id);
    long long room = 0;
    if (mst) {
        for (int lv = level(unit) + 1, max = cv127_max_lv(mst); lv <= max; lv++) room += cv127_need(id, lv);
        if (room) room -= cv127_exp(unit);
    }
    cv121_free(&id);
    return room > 0 ? room : 0;
}

static void cv127_pick(void *scene, int want) {""")
edit(C, "    void *selected = cv127_selected(state);\n", """    void *selected = cv127_selected(state);
    void *base = *(void **)((char *)scene + 0x408);
    if (want == 2 && !base) return;
    long long room = want == 2 ? cv127_room(base) : 0;
""")
edit(C, "        if (taken || cv127_kind(*u) != want) continue;\n",
     "        if (want == 2 && cv127_gain(base, selected) >= room) break; /* max level is covered */\n"
     "        if (taken || cv127_kind(*u) != want) continue;\n")
edit(C, "#undef CV127_SYM", """    CV127_SYM(cv127_gain, "_ZN9GameUtils9getMixExpEP12UserUnitInfoPN7cocos2d14CCMutableArrayIS1_EE");
    CV127_SYM(cv127_need, "_ZN9GameUtils14getNeedUnitExpENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEEi");
    CV127_SYM(cv127_msts, "_ZN11UnitMstList6sharedEv");
    CV127_SYM(cv127_mst, "_ZN11UnitMstList9getObjectENSt6__ndk112basic_stringIcNS0_11char_traitsIcEENS0_9allocatorIcEEEE");
    CV127_SYM(cv127_max_lv, "_ZN7UnitMst8getMaxLvEv");
    CV127_SYM(cv127_exp, "_ZN12UserUnitInfo6getExpEv");
#undef CV127_SYM""")
edit(C, "        *slot == (void *)cv127_orig_update;", """        cv112_at((void *)cv127_gain, 0x1eaf014) && cv112_at((void *)cv127_need, 0x1eaec70) &&
        cv112_at((void *)cv127_msts, 0x1357920) && cv112_at((void *)cv127_mst, 0x1358120) &&
        cv112_at((void *)cv127_max_lv, 0x1355b98) && cv112_at((void *)cv127_exp, 0x12b3c7c) &&
        cv112_word(0x1c084e4, 0x97c0a8bbu) && /* setMixInfo calls getMixExp */
        *slot == (void *)cv127_orig_update;""")

# Android's default button background is inset, which left the labels hanging out of the short buttons.
edit("AutoFusionBar.java", "button.setFocusable(false);", """button.setFocusable(false);
                android.graphics.drawable.GradientDrawable face=new android.graphics.drawable.GradientDrawable();
                face.setColor(0xff58585a);face.setCornerRadius(10);
                button.setBackground(face);button.setTextColor(0xffffffff);button.setIncludeFontPadding(false);
                button.setGravity(Gravity.CENTER);""")

# Auto SP: Omni Frog, Omni Emperor and burst materials, only for a unit the game says can gain SP.
edit(C, "static void *cv127_scene;", """static int (*cv127_sp_units)(void *, void *), (*cv127_adjust)(void *);
static _Bool (*cv127_sp_ok)(void *, _Bool), (*cv127_sp_room)(void *, int, _Bool, int);
static void *cv127_scene;""")
edit(C, "static void cv127_pick(void *scene, int want) {", """/* 2 Omni Emperor, 1 another SP material, 0 anything else. */
static int cv127_sp_kind(void *unit) {
    cv121_str (*unit_id)(void *) = (cv121_str (*)(void *))(*(void ***)unit)[0x90 / 8];
    cv121_str id = unit_id(unit);
    size_t len;
    const char *text = cv121_text(&id, &len);
    int emperor = len == 6 && !memcmp(text, "750005", 6);
    int named = len == 6 && (!memcmp(text, "750003", 6) || !memcmp(text, "750004", 6));
    void *mst = cv127_mst(cv127_msts(), id);
    int kind = emperor ? 2 : named || (mst && cv127_adjust(mst) > 0);
    cv121_free(&id);
    return kind;
}

static void cv127_pick(void *scene, int want) {""")
edit(C, "    long long room = want == 2 ? cv127_room(base) : 0;\n",
     "    long long room = want == 2 ? cv127_room(base) : 0;\n"
     "    if (want == 3 && (!base || !cv127_sp_ok(base, 0))) return;\n")
edit(C, "        if (taken || cv127_kind(*u) != want) continue;\n",
     "        if (taken) continue;\n"
     "        if (want == 3) {\n"
     "            int sp = cv127_sp_kind(*u), extra = 0;\n"
     "            if (!sp) continue;\n"
     "            for (void **s = first; s < end; s++)\n"
     "                if (cv127_sp_kind(*s) == 2) extra += 5;\n"
     "            /* An Emperor raises the limit itself; the game's check below caps it. */\n"
     "            if (sp == 1 && !cv127_sp_room(base, cv127_sp_units(state, base), 0, extra)) continue;\n"
     "        } else if (cv127_kind(*u) != want) continue;\n")
edit(C, "request >= 1 && request <= 3", "request >= 1 && request <= 4")
edit(C, "#undef CV127_SYM", """    CV127_SYM(cv127_sp_units, "_ZN9UserState22getUserUnitListEfPointEP12UserUnitInfo");
    CV127_SYM(cv127_adjust, "_ZN7UnitMst16getSkillUpAdjustEv");
    CV127_SYM(cv127_sp_ok, "_ZN9GameUtils11feUnitCheckEP12UserUnitInfob");
    CV127_SYM(cv127_sp_room, "_ZN9GameUtils12mixFeBpCheckEP12UserUnitInfoibi");
#undef CV127_SYM""")
edit(C, "        *slot == (void *)cv127_orig_update;", """        cv112_at((void *)cv127_sp_units, 0x1247888) && cv112_at((void *)cv127_adjust, 0x135756c) &&
        cv112_at((void *)cv127_sp_ok, 0x11a8504) && cv112_at((void *)cv127_sp_room, 0x1ec4c80) &&
        *slot == (void *)cv127_orig_update;""")
edit("AutoFusionBar.java", '{"Auto Imp","Auto Frog","Auto EXP"}', '{"Auto Imp","Auto Frog","Auto EXP","Auto SP"}')
edit("AutoFusionBar.java", "button.setPadding(tall/3,0,tall/3,0);", "button.setPadding(0,0,0,0);button.setMinWidth(0);button.setMinimumWidth(0);")
edit("AutoFusionBar.java", "if(size.height!=tall){size.height=tall;button.setLayoutParams(size);}",
     """LinearLayout.LayoutParams room=(LinearLayout.LayoutParams)size;
            if(room.height!=tall||room.width!=wide*22/100){
                room.height=tall;room.width=wide*22/100;room.leftMargin=room.rightMargin=wide/100;
                button.setLayoutParams(room);
            }""")

# Auto SP also offers ordinary 1-3 star units (UnitMst kind 0 with a Brave Burst), after the sure ones.
edit(C, "static void *cv127_scene;", """static int (*cv127_unit_kind)(void *), (*cv127_rare)(void *);
static cv121_str (*cv127_skill)(void *);
static void *cv127_scene;""")
edit(C, "static void cv127_pick(void *scene, int want) {", """/* Ordinary 1-3 star unit with a Brave Burst: never frogs, imps or evolution materials. */
static int cv127_low(void *unit) {
    cv121_str (*unit_id)(void *) = (cv121_str (*)(void *))(*(void ***)unit)[0x90 / 8];
    cv121_str id = unit_id(unit);
    void *mst = cv127_mst(cv127_msts(), id);
    cv121_free(&id);
    if (!mst || cv127_unit_kind(mst) != 0 || cv127_rare(mst) > 3) return 0;
    cv121_str skill = cv127_skill(mst);
    size_t len;
    const char *text = cv121_text(&skill, &len);
    int has = len > 0 && !(len == 1 && text[0] == '0');
    cv121_free(&skill);
    return has;
}

static void cv127_pick(void *scene, int want) {""")
# Two passes for Auto SP: sure SP materials first, then the low-star units while SP room remains.
edit(C, "    for (void **u = at(units, 0x18); u && u < (void **)at(units, 0x20); u++) {\n",
     "    for (int pass = 0; pass < (want == 3 ? 2 : 1); pass++)\n"
     "    for (void **u = at(units, 0x18); u && u < (void **)at(units, 0x20); u++) {\n")
edit(C, "            if (!sp) continue;\n",
     "            if (pass == 0 ? !sp : sp || !cv127_low(*u)) continue;\n")
edit(C, "if (sp == 1 && !cv127_sp_room", "if (sp != 2 && !cv127_sp_room")
edit(C, "#undef CV127_SYM", """    CV127_SYM(cv127_unit_kind, "_ZN7UnitMst7getKindEv");
    CV127_SYM(cv127_rare, "_ZN7UnitMst7getRareEv");
    CV127_SYM(cv127_skill, "_ZN7UnitMst10getSkillIDEv");
#undef CV127_SYM""")
edit(C, "        *slot == (void *)cv127_orig_update;", """        cv112_at((void *)cv127_unit_kind, 0x1355b88) && cv112_at((void *)cv127_rare, 0x1355ad0) &&
        cv112_at((void *)cv127_skill, 0x1356538) &&
        *slot == (void *)cv127_orig_update;""")

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV128" in s, name
    p.write_text(s.replace("CV128", "CV129").replace("128001", "129001"))
print("CV129 client generated")
