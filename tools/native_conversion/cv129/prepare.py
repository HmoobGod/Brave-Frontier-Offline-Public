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

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV128" in s, name
    p.write_text(s.replace("CV128", "CV129").replace("128001", "129001"))
print("CV129 client generated")
