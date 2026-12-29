#!/usr/bin/env python3
"""CV125: skip the after-quest unit introduction; name tiles for summon banners with no art."""
import pathlib
import shutil
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(here.parent / "cv124/prepare.py"), str(out), sys.argv[2]], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

# 1. Unit introduction after quests.
shutil.copyfile(here / "cv125_intro.inc", out / "cv125_intro.inc")
edit("cv112_native.inc", '#include "cv121_repeat.inc"', '#include "cv121_repeat.inc"\n#include "cv125_intro.inc"')
edit("route.c", "||!cv121_bind())return 13;", "||!cv121_bind()||!cv125_bind())return 13;")
edit("build.sh", '"$here/cv121_repeat.inc"', '"$here/cv121_repeat.inc" "$here/cv125_intro.inc"')

# 2. A tile with the summon's name instead of identical "Rare Summon" art.
edit("StandIns.java", "static final int COUNT=4, ",
     """/** Draws a named tile; set on the device, absent in host tests. */
    interface Painter { byte[] paint(String label,int width,int height) throws java.io.IOException; }
    static volatile Painter painter;
    static final String[][] NAMES={{"chainchronicle","Chain Chronicle"},{"collabmix","Collab Mix"},{"smt","Shin Megami Tensei"},
        {"divine_summon","Divine Summon"},{"deemo","DEEMO"},{"fairytail","Fairy Tail"},{"mha","My Hero Academia"},
        {"tokyoghoul","Tokyo Ghoul"},{"trigun","Trigun"},{"world_heroes","World Heroes"}};
    /** Slot of the named tile for this picture, or -1. Title bands, tiles and backgrounds differ in size. */
    static int named(String name){
        if(!image(name))return -1;
        String file=name.substring(name.lastIndexOf('/')+1);
        int kind=file.startsWith("gacha_bg_")?1:file.startsWith("tile_")?0:-1;
        if(kind<0)return -1;
        String key=file.substring(kind==1?9:5,file.lastIndexOf('.')).replaceAll("_bfr[0-9]+$","");
        for(int i=0;i<NAMES.length;i++)if(NAMES[i][0].equals(key))return FIXED+2*i+kind;
        return -1;
    }
    static final int FIXED=4, COUNT=FIXED+2*10, """)
edit("StandIns.java", "    static int slot(String name){\n",
     "    static int slot(String name){\n        int tile=named(name);if(tile>=0)return tile;\n")
edit("StandIns.java", '        throw new java.io.IOException("stand-in slot");\n',
     """        if(slot>=FIXED&&slot<COUNT){
            int i=(slot-FIXED)/2;boolean background=(slot-FIXED)%2==1;Painter draw=painter;
            if(draw==null)return java.util.Base64.getDecoder().decode(PNG);
            boolean band=NAMES[i][0].equals("divine_summon")&&!background;
            return draw.paint(NAMES[i][1],600,background?632:band?150:440);
        }
        throw new java.io.IOException("stand-in slot");
""")
edit("ContentCatalog.java", 'if(name.startsWith("content/gacha/tile_"))',
     'if(name.startsWith("content/gacha/tile_")&&StandIns.named(name)<0)')
edit("RuntimeSupport.java", "        StandIns.assets=name->res.getAssets().open(name);\n",
     "        StandIns.assets=name->res.getAssets().open(name);\n        StandIns.painter=NameTile::png;\n")
shutil.copyfile(here / "NameTile.java", out / "NameTile.java")
# Copies of the old "Rare Summon" stand-in stay cached on the phone; drop only those names.
s = (out / "RuntimeSupport.java").read_text()
marker = '        record("PASS: original Activity and embedded worker share process pid='
assert s.count(marker) == 1
(out / "RuntimeSupport.java").write_text(s.replace(marker, '        NameTile.evictCached(a.getFilesDir(),3);\n' + marker))

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV124" in s, name
    p.write_text(s.replace("CV124", "CV125").replace("124001", "125001"))
print("CV125 client generated")
