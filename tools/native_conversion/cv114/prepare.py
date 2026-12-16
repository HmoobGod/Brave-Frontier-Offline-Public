#!/usr/bin/env python3
"""CV114: Core progression & material acquisition routes + QoL auto-start Auto Battle."""
import pathlib
import shutil
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
if "--existing" not in sys.argv[2:]:
    subprocess.run([sys.executable, str(here.parent / "cv113/prepare.py"), str(out)], check=True)


def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))


# 1. Admit 9 exact V26 core progression & material acquisition routes implemented in libofflinemod.so
edit(
    "reward_route.h",
    "enum {CV111_WORLD_EVENT=64,CV111_PERMIT_REFRESH,CV111_SCENARIO_INFO,CV111_FEATURE_VISIT};",
    "enum {CV111_WORLD_EVENT=64,CV111_PERMIT_REFRESH,CV111_SCENARIO_INFO,CV111_FEATURE_VISIT};\n"
    "enum {CV114_SHOP_USE=68,CV114_SLOT_ACTION,CV114_JOURNAL_INFO,CV114_JOURNAL_TASK,"
    "CV114_JOURNAL_MILESTONE,CV114_GIFT_INFO,CV114_GIFT_FIX,"
    "CV114_SUMMONER_MIX,CV114_SUMMONER_SKILL};",
)

p = out / "reward_routes.inc"
s = p.read_text()
assert "CV114_SHOP_USE" not in s
p.write_text(
    s
    + """
/* CV114 exact V26 progression & material acquisition routes; pinned server owns all mutations. */
CV78_ROUTE(CV114_SHOP_USE,"xe8tiSf4","T10fSAQ6","ShopUse")
CV78_ROUTE(CV114_SLOT_ACTION,"vChFp73J","IX2Mx90h","SlotAction")
CV78_ROUTE(CV114_JOURNAL_INFO,"32Gwida0","","SummonerJournalInfo")
CV78_ROUTE(CV114_JOURNAL_TASK,"2y48D13d","","SummonerJournalTaskRewards")
CV78_ROUTE(CV114_JOURNAL_MILESTONE,"3a83iY3r","","SummonerJournalMilestoneRewards")
CV78_ROUTE(CV114_GIFT_INFO,"ifYoPJ46","sgeM70Nz","GetGiftInfo")
CV78_ROUTE(CV114_GIFT_FIX,"gLRIn74v","L0Q3rMBW","FixGiftInfo")
CV78_ROUTE(CV114_SUMMONER_MIX,"nv4d3O7F","95qK947w","SummonerMix")
CV78_ROUTE(CV114_SUMMONER_SKILL,"qWkYyw5i","449Pf7Dx","SummonerSkillGet")
"""
)

# Register CV114 routes in gameplay_sequence.inc:
# - Menu-safe progression/material routes allowed in post-account ready state (never mid-battle)
# - Reward claims (Journal Task/Milestone, FixGiftInfo) strictly require their info predecessor
edit(
    "gameplay_sequence.inc",
    "||(k>=CV110_SELECTOR&&k<=CV110_BRAVE_CLAIM);}",
    "||(k>=CV110_SELECTOR&&k<=CV110_BRAVE_CLAIM)||(k>=CV114_SHOP_USE&&k<=CV114_SUMMONER_SKILL);}",
)
edit(
    "gameplay_sequence.inc",
    " if(b==CV110_BRAVE_CLAIM)return a==CV110_BRAVE_INFO||a==CV110_BRAVE_CLAIM;",
    " if(b==CV110_BRAVE_CLAIM)return a==CV110_BRAVE_INFO||a==CV110_BRAVE_CLAIM;\n"
    " if(b==CV114_JOURNAL_TASK||b==CV114_JOURNAL_MILESTONE)"
    "return a==CV114_JOURNAL_INFO||a==CV114_JOURNAL_TASK||a==CV114_JOURNAL_MILESTONE;\n"
    " if(b==CV114_GIFT_FIX)return a==CV114_GIFT_INFO||a==CV114_GIFT_FIX;",
)
edit(
    "route.c",
    "||(kind>=CV111_WORLD_EVENT&&kind<=CV111_FEATURE_VISIT))return phase==0?",
    "||(kind>=CV111_WORLD_EVENT&&kind<=CV111_FEATURE_VISIT)"
    "||(kind>=CV114_SHOP_USE&&kind<=CV114_SUMMONER_SKILL))return phase==0?",
)

# 2. Wire CV114 native Auto Battle auto-start QoL hook (preserving CV112 touch & CV113 full-skip)
for fname in ("cv114_policy.h", "cv114_autobattle.inc"):
    shutil.copyfile(here / fname, out / fname)

p = out / "cv112_native.inc"
s = p.read_text()
assert '#include "cv113_fullskip.inc"' in s and "cv114_autobattle.inc" not in s
p.write_text(s + '#include "cv114_autobattle.inc"\n')

edit(
    "route.c",
    " if(!cv112_bind(game)||!cv113_bind(game))return 13;",
    " if(!cv112_bind(game)||!cv113_bind(game)||!cv114_bind(game))return 13;",
)
edit(
    "build.sh",
    '"$here/cv113_fullskip.inc" "$here/cv113_policy.h"',
    '"$here/cv113_fullskip.inc" "$here/cv113_policy.h" "$here/cv114_autobattle.inc" "$here/cv114_policy.h"',
)

# 3. Serve V2-compatible layout_shop_topV2.csv built from verified original layout_shop_top.csv
# plus the five V2 scroll/container coordinate rows required by ShopTopScene::initialize()
# Uses in-bounds catalog ID so OfflineResources.read() bounds check admits it cleanly.
edit(
    "ContentCatalog.java",
    '            if(name.equals("content/bundleshop/banner_bundle_light_211110.png")){\n'
    '                id=originalId("content/bundleshop/banner_bundle_Light_211110.png");if(id>=0)return id;\n'
    '            }',
    '            if(name.equals("content/bundleshop/banner_bundle_light_211110.png")){\n'
    '                id=originalId("content/bundleshop/banner_bundle_Light_211110.png");if(id>=0)return id;\n'
    '            }\n'
    '            if(name.equals("content/_dlcbundle/layout_shop_topV2.csv")&&hasShopCompat())return shopCompatId();',
)
edit(
    "ContentCatalog.java",
    '    public int count(){return originalCount()+(recovered==null?0:recovered.count());}\n'
    '    public byte[] read(int id)throws IOException{\n'
    '        if(id<0||id>=count())throw new IOException("content index");',
    '    private static final byte[] SHOP_V2_EXTRA=("0,260,640,540,0,btn_base,\\r\\n"'
    '+"341,282,245,151,0,bundle_list,\\r\\n"'
    '+"0,260,640,540,0,clip_area,\\r\\n"'
    '+"0,260,640,540,0,scroll_area,\\r\\n"'
    '+"618,266,10,520,0,scroll_bar,\\r\\n").getBytes(StandardCharsets.US_ASCII);\n'
    '    private boolean hasShopCompat(){return ids.containsKey("content/_dlcbundle/layout_shop_top.csv");}\n'
    '    private int shopCompatId(){return originalCount()+(recovered==null?0:recovered.count());}\n'
    '    public int count(){return shopCompatId()+(hasShopCompat()?1:0);}\n'
    '    public byte[] read(int id)throws IOException{\n'
    '        if(id<0||id>=count())throw new IOException("content index");\n'
    '        if(hasShopCompat()&&id==shopCompatId()){\n'
    '            int baseId=originalId("content/_dlcbundle/layout_shop_top.csv");\n'
    '            if(baseId<0)throw new IOException("shop base layout missing");\n'
    '            byte[] base=read(baseId);\n'
    '            byte[] combined=new byte[base.length+SHOP_V2_EXTRA.length];\n'
    '            System.arraycopy(base,0,combined,0,base.length);\n'
    '            System.arraycopy(SHOP_V2_EXTRA,0,combined,base.length,SHOP_V2_EXTRA.length);\n'
    '            return combined;\n'
    '        }',
)

# 4. Evict any stale CV114.1 cached layout_shop_topV2.csv lacking scroll_area so the engine
# cleanly downloads the V2-compatible layout (never touches saves or other cached files)
edit(
    "RuntimeSupport.java",
    '        record("PASS: original Activity and embedded worker share process pid="+android.os.Process.myPid()+"; worker READY");',
    '        record("PASS: original Activity and embedded worker share process pid="+android.os.Process.myPid()+"; worker READY");\n'
    '        for(String rel:new String[]{"layout_shop_topV2.csv","_dlcbundle/layout_shop_topV2.csv","content/_dlcbundle/layout_shop_topV2.csv"}){\n'
    '            try{File sf=new File(a.getFilesDir(),rel);\n'
    '                if(sf.isFile()&&sf.length()<2048){\n'
    '                    byte[] sb=java.nio.file.Files.readAllBytes(sf.toPath());\n'
    '                    if(!new String(sb,java.nio.charset.StandardCharsets.US_ASCII).contains("scroll_area"))sf.delete();\n'
    '                }\n'
    '            }catch(Exception ignored){}\n'
    '        }',
)

# 5. Bump version to CV114.4 / 114005 (package org.bravefrontier.offlinenative and permissions unchanged)
for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV113" in s, name
    p.write_text(s.replace("CV113", "CV114.4").replace("113001", "114005"))

print("CV114.4: 9 progression routes + Auto Battle + in-bounds Shop V2 layout + stale cache eviction")
