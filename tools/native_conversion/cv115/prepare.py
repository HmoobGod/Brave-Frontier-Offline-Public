#!/usr/bin/env python3
"""CV115: Aligned V2 Shop header bar + Infinite Energy QoL (client + pre-start DB top-up)."""
import pathlib
import shutil
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
if "--existing" not in sys.argv[2:]:
    subprocess.run([sys.executable, str(here.parent / "cv114/prepare.py"), str(out)], check=True)


def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))


# 1. Replace Shop V2 compatibility layout with pixel-aligned V2 header bar (5 buttons across btn_base,
# scroll/bundle area cleanly below at y=390..800) so btn_base never overlaps buttons.
edit(
    "ContentCatalog.java",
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
    '    private static final byte[] SHOP_V2_LAYOUT=(\n'
    '        "0,256,640,120,0,btn_base,\\r\\n"+\n'
    '        "18,276,110,80,0,unit_box_ext_btn,\\r\\n"+\n'
    '        "132,276,110,80,0,item_box_ext_btn,\\r\\n"+\n'
    '        "265,276,110,80,0,buy_coin_btn,\\r\\n"+\n'
    '        "398,276,110,80,0,hel_fight_btn,\\r\\n"+\n'
    '        "512,276,110,80,0,buy_stamp_btn,\\r\\n"+\n'
    '        "20,396,600,400,0,bundle_list,\\r\\n"+\n'
    '        "0,390,640,410,0,clip_area,\\r\\n"+\n'
    '        "0,390,640,410,0,scroll_area,\\r\\n"+\n'
    '        "618,396,10,398,0,scroll_bar,\\r\\n").getBytes(StandardCharsets.US_ASCII);\n'
    '    private boolean hasShopCompat(){return ids.containsKey("content/_dlcbundle/layout_shop_top.csv");}\n'
    '    private int shopCompatId(){return originalCount()+(recovered==null?0:recovered.count());}\n'
    '    public int count(){return shopCompatId()+(hasShopCompat()?1:0);}\n'
    '    public byte[] read(int id)throws IOException{\n'
    '        if(id<0||id>=count())throw new IOException("content index");\n'
    '        if(hasShopCompat()&&id==shopCompatId()){\n'
    '            int baseId=originalId("content/_dlcbundle/layout_shop_top.csv");\n'
    '            if(baseId<0)throw new IOException("shop base layout missing");\n'
    '            read(baseId);\n'
    '            return SHOP_V2_LAYOUT.clone();\n'
    '        }',
)

# Update stale Shop layout eviction marker to "265,276" so CV114.4 cached file refreshes cleanly
edit(
    "RuntimeSupport.java",
    'if(!new String(sb,java.nio.charset.StandardCharsets.US_ASCII).contains("scroll_area"))sf.delete();',
    'if(!new String(sb,java.nio.charset.StandardCharsets.US_ASCII).contains("265,276"))sf.delete();',
)

# 2. Pre-start SQLite energy top-up (99999, energy_full_ts=0) right before LocalWorker.start(root)
# so libofflinemod.so UserEnergy::consume always succeeds with zero lock contention or schema edits.
edit(
    "LocalWorker.java",
    '        PrivateInputs.check(nativeState()==0&&nativeStart(root)==0,"worker startup rejected");',
    '        try{java.io.File db=new java.io.File(root,"save/gme.sqlite");\n'
    '            if(db.isFile()){\n'
    '                try(android.database.sqlite.SQLiteDatabase sql=android.database.sqlite.SQLiteDatabase.openDatabase(db.getPath(),null,android.database.sqlite.SQLiteDatabase.OPEN_READWRITE)){\n'
    '                    sql.execSQL("UPDATE user_info SET energy = 99999, energy_full_ts = 0 WHERE energy < 99999");\n'
    '                }\n'
    '            }\n'
    '        }catch(Exception ignored){/* Never block startup if fresh DB not yet created. */}\n'
    '        PrivateInputs.check(nativeState()==0&&nativeStart(root)==0,"worker startup rejected");',
)

# 3. Wire CV115 native Infinite Energy client hook (UserTeamInfo::getActionPoint -> 999)
for fname in ("cv115_policy.h", "cv115_energy.inc"):
    shutil.copyfile(here / fname, out / fname)

p = out / "cv112_native.inc"
s = p.read_text()
assert '#include "cv114_autobattle.inc"' in s and "cv115_energy.inc" not in s
p.write_text(s + '#include "cv115_energy.inc"\n')

edit(
    "route.c",
    " if(!cv112_bind(game)||!cv113_bind(game)||!cv114_bind(game))return 13;",
    " if(!cv112_bind(game)||!cv113_bind(game)||!cv114_bind(game)||!cv115_bind(game))return 13;",
)
edit(
    "build.sh",
    '"$here/cv114_autobattle.inc" "$here/cv114_policy.h"',
    '"$here/cv114_autobattle.inc" "$here/cv114_policy.h" "$here/cv115_energy.inc" "$here/cv115_policy.h"',
)

# 4. Bump version to CV115 / 115001 (package org.bravefrontier.offlinenative and permissions unchanged)
for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV114.4" in s, name
    p.write_text(s.replace("CV114.4", "CV115").replace("114005", "115001"))

print("CV115: pixel-aligned V2 Shop bar + Infinite Energy QoL (client 999 + server DB 99999)")
