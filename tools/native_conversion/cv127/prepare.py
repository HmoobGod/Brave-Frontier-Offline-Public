#!/usr/bin/env python3
"""CV127: auto-pick buttons for fusion; unit artwork on the summon name tiles."""
import pathlib
import shutil
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(here.parent / "cv126/prepare.py"), str(out), sys.argv[2]], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

# 1. Auto-pick buttons.
shutil.copyfile(here / "cv127_auto.inc", out / "cv127_auto.inc")
shutil.copyfile(here / "AutoFusionBar.java", out / "AutoFusionBar.java")
edit("cv112_native.inc", '#include "cv126_fusion.inc"', '#include "cv126_fusion.inc"\n#include "cv127_auto.inc"')
edit("route.c", "||!cv126_bind())return 13;", "||!cv126_bind()||!cv127_bind())return 13;")
edit("build.sh", '"$here/cv126_fusion.inc"', '"$here/cv126_fusion.inc" "$here/cv127_auto.inc"')
adapter = "adapter/org/bravefrontier/cv29adapter/"
edit(adapter + "NativeRoute.java", "    public static native void afterFrame();\n",
     "    public static native void afterFrame();\n    public static native int fusionTick(int request);\n")
edit(adapter + "ObservedRenderer.java", "NativeRoute.afterFrame();",
     "NativeRoute.afterFrame();int auto=org.bravefrontier.cv29activity.AutoFusionBar.pending();"
     "org.bravefrontier.cv29activity.AutoFusionBar.frame(auto,NativeRoute.fusionTick(auto));")
edit("RuntimeSupport.java", "    public static void afterCreate(Activity a){",
     "    public static void afterCreate(Activity a){AutoFusionBar.attach(a);")

# 2. Unit artwork instead of dungeon banners.
shutil.copyfile(here / "NameTile.java", out / "NameTile.java")
s = (out / "StandIns.java").read_text()
a = s.index("    /** The game's own dungeon banner")
b = s.index("    static byte[] read(int slot)throws java.io.IOException{return read(slot,null);}")
s = s[:a] + """    /** Units on sale at each gate; per group the first picture found is used. */
    static final String[][] ART={
        {"chainchronicle","850265 810265","60795 60794","50775 50774"},
        {"smt","860367 850367 840367","60965 60964","50956 50955"},
        {"deemo","60865 60864","50564 50563"},
        {"fairytail","860547 850547 810547","860637 850637","860647 850647 830647"},
        {"mha","850588 840587 810587"},
        {"tokyoghoul","850767 840767 810767","810778"},
        {"trigun","860867 840867 820867","840878"},
        {"collabmix","860838 830838","850507","850977"},
        {"world_heroes","760006","750317","740247"}};
    static String[] art(int slot){
        if(slot<FIXED||slot>=COUNT)return null;
        String key=NAMES[(slot-FIXED)/2][0];
        for(String[] row:ART)if(row[0].equals(key))return java.util.Arrays.copyOfRange(row,1,row.length);
        return null;
    }
""" + s[b:]
(out / "StandIns.java").write_text(s)
edit("StandIns.java", "int height,byte[] art) throws", "int height,byte[][] art) throws")
edit("StandIns.java", "static byte[] read(int slot,byte[] art)throws", "static byte[] read(int slot,byte[][] art)throws")
s = (out / "ContentCatalog.java").read_text()
a = s.index("    /** Bytes of a bundled picture found by file name")
b = s.index("    private int locate(String suffix)")
s = s[:a] + """    /** Unit artwork found by ID in any local archive; groups with none are left out. */
    private byte[][] pictures(String[] groups){
        if(groups==null)return null;
        List<byte[]> found=new ArrayList<>();
        for(String group:groups)for(String unit:group.split(" ")){
            byte[] picture=picture("unit_ills_full_"+unit+".png");
            if(picture!=null){found.add(picture);break;}
        }
        return found.toArray(new byte[0][]);
    }
    private byte[] picture(String file){
        try{
            Integer id;
            synchronized(pictures){id=pictures.get(file);if(id==null){id=locate("/"+file);pictures.put(file,id);}}
            return id<0?null:read(id);
        }catch(IOException|RuntimeException unavailable){return null;}
    }
""" + s[b:]
(out / "ContentCatalog.java").write_text(s)
edit("ContentCatalog.java", "picture(StandIns.art(id-standInBase()))", "pictures(StandIns.art(id-standInBase()))")

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV126" in s, name
    p.write_text(s.replace("CV126", "CV127").replace("126001", "127001"))
print("CV127 client generated")
