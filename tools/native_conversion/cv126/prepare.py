#!/usr/bin/env python3
"""CV126: 99-material fusion for every unit; collab art on the summon name tiles."""
import pathlib
import shutil
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(here.parent / "cv125/prepare.py"), str(out), sys.argv[2]], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

# 1. Fusion.
shutil.copyfile(here / "cv126_fusion.inc", out / "cv126_fusion.inc")
edit("cv112_native.inc", '#include "cv125_intro.inc"', '#include "cv125_intro.inc"\n#include "cv126_fusion.inc"')
edit("route.c", "||!cv125_bind())return 13;", "||!cv125_bind()||!cv126_bind())return 13;")
edit("build.sh", '"$here/cv125_intro.inc"', '"$here/cv125_intro.inc" "$here/cv126_fusion.inc"')

# 2. Art on the name tiles, read from the archives already on the phone.
shutil.copyfile(here / "NameTile.java", out / "NameTile.java")
edit("StandIns.java", "byte[] paint(String label,int width,int height) throws",
     "byte[] paint(String label,int width,int height,byte[] art) throws")
edit("StandIns.java", "    static byte[] read(int slot)throws java.io.IOException{\n",
     """    /** The game's own dungeon banner for a collab, by file name; null when it has none. */
    static final String[][] ART={{"chainchronicle","sp_quest_banner_chenkuro_1.png"},
        {"smt","sp_quest_banner_megami_tensei_1.png"},{"deemo","sp_quest_banner_deemo.png"},
        {"fairytail","sp_quest_banner_800131.png"},{"tokyoghoul","sp_quest_banner_800145.png"},
        {"trigun","sp_quest_banner_800172.png"},{"world_heroes","sp_quest_banner_worldcollabo.png"}};
    static String art(int slot){
        if(slot<FIXED||slot>=COUNT)return null;
        String key=NAMES[(slot-FIXED)/2][0];
        for(String[] row:ART)if(row[0].equals(key))return row[1];
        return null;
    }
    static byte[] read(int slot)throws java.io.IOException{return read(slot,null);}
    static byte[] read(int slot,byte[] art)throws java.io.IOException{
""")
edit("StandIns.java", "return draw.paint(NAMES[i][1],600,background?632:band?150:440);",
     "return draw.paint(NAMES[i][1],600,background?632:band?150:440,art);")
edit("ContentCatalog.java", "if(standIns&&id>=standInBase())return StandIns.read(id-standInBase());",
     "if(standIns&&id>=standInBase())return StandIns.read(id-standInBase(),picture(StandIns.art(id-standInBase())));")
edit("ContentCatalog.java", "    private int standInBase()",
     """    private final Map<String,Integer> pictures=new HashMap<>();
    /** Bytes of a bundled picture found by file name in any local archive, or null. */
    private byte[] picture(String file){
        if(file==null)return null;
        try{
            Integer id;
            synchronized(pictures){id=pictures.get(file);if(id==null){id=locate("/"+file);pictures.put(file,id);}}
            return id<0?null:read(id);
        }catch(IOException|RuntimeException unavailable){return null;}
    }
    private int locate(String suffix)throws IOException{
        for(Map.Entry<String,Integer> e:ids.entrySet())if(e.getKey().endsWith(suffix))return e.getValue();
        if(recovered!=null)for(int i=0;i<recovered.count();i++)if(recovered.name(i).endsWith(suffix))return originalCount()+i;
        if(bulk!=null)for(int i=BulkArchiveCatalog.BASE;i<bulk.totalCount();i++)if(bulk.name(i).endsWith(suffix))return i;
        return -1;
    }
    private int standInBase()""")

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV125" in s, name
    p.write_text(s.replace("CV125", "CV126").replace("125001", "126001"))
print("CV126 client generated")
