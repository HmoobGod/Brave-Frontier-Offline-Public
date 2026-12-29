#!/usr/bin/env python3
"""CV122: stand-in pictures, EventTokenInfo route and a simple auto-starting launcher."""
import pathlib
import shutil
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
sha = sys.argv[2]
subprocess.run([sys.executable, str(here.parent / "cv121/prepare.py"), str(out), sha], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

# 1. Stand-in pictures, tried only after every real catalog has missed.
shutil.copyfile(here / "StandIns.java", out / "StandIns.java")
edit("ContentCatalog.java",
     'else if(path.startsWith("/content/"))name=path.substring(1);\n            else return -1;',
     'else if(path.startsWith("/content/"))name=path.substring(1);\n'
     '            else if(standIns&&path.startsWith("/gacha/"))name="content"+path;\n'
     '            else return -1;')
edit("ContentCatalog.java",
     'int extra=recovered==null?-1:recovered.find(name);return extra<0?-1:originalCount()+extra;',
     'int extra=recovered==null?-1:recovered.find(name);if(extra>=0)return originalCount()+extra;\n'
     '            return standIns&&leaf(name)&&StandIns.image(name)?standIn(name):-1;')
edit("ContentCatalog.java",
     '    public int count(){return shopCompatId()+(hasShopCompat()?1:0);}\n',
     '    private boolean standIns;\n'
     '    ContentCatalog withStandIns(){\n'
     '        ContentCatalog result=new ContentCatalog(root,entries,ids);result.bulk=bulk;result.recovered=recovered;result.standIns=true;return result;\n'
     '    }\n'
     '    private int find(String name)throws IOException{\n'
     '        int id=originalId(name);if(id>=0)return id;\n'
     '        int extra=recovered==null?-1:recovered.find(name);return extra<0?-1:originalCount()+extra;\n'
     '    }\n'
     '    private int standInBase(){return shopCompatId()+(hasShopCompat()?1:0);}\n'
     '    private int standIn(String name)throws IOException{\n'
     '        int id=-1;\n'
     '        if(name.startsWith("content/gacha/tile_"))id=find("content/gacha/gacha_rare_bg_img.png");\n'
     '        if(name.equals("content/_dlcbundle/event_total_token_earned1.png")){\n'
     '            id=find("content/_dlcbundle/event_total_token_earned.png");\n'
     '            if(id<0)id=find("content/event/event_total_token_earned.png");\n'
     '        }\n'
     '        return id>=0?id:standInBase()+StandIns.slot(name);\n'
     '    }\n'
     '    public int count(){return standInBase()+(standIns?StandIns.COUNT:0);}\n')
edit("ContentCatalog.java",
     'if(id<0||id>=count())throw new IOException("content index");\n',
     'if(id<0||id>=count())throw new IOException("content index");\n'
     '        if(standIns&&id>=standInBase())return StandIns.read(id-standInBase());\n')
edit("OfflineResourcePolicy.java",
     ".withRecovered(EmbeddedRecoveredAssets.open(context));",
     ".withRecovered(EmbeddedRecoveredAssets.open(context)).withStandIns();")
edit("RuntimeSupport.java",
     "        res.addLoaders(resources); // public, idempotent API; no hidden getLoaders call\n",
     "        res.addLoaders(resources); // public, idempotent API; no hidden getLoaders call\n"
     "        StandIns.assets=name->res.getAssets().open(name);\n")

# 2. EventTokenInfo: a read-only balance query the pinned server already answers.
edit("reward_route.h", "CV114_SUMMONER_MIX,CV114_SUMMONER_SKILL};",
     "CV114_SUMMONER_MIX,CV114_SUMMONER_SKILL};\nenum {CV122_EVENT_TOKEN=77};")
p = out / "reward_routes.inc"
p.write_text(p.read_text() + 'CV78_ROUTE(CV122_EVENT_TOKEN,"f49als4D","94lDsgh4","EventTokenInfo")\n')
# Auxiliary like the CV111 queries: menu only, never advances the completed request.
edit("gameplay_sequence.inc",
     "static int cv111_aux(int k){return k>=CV111_WORLD_EVENT&&k<=CV111_FEATURE_VISIT;}",
     "static int cv111_aux(int k){return (k>=CV111_WORLD_EVENT&&k<=CV111_FEATURE_VISIT)||k==CV122_EVENT_TOKEN;}")
edit("route.c", "||(kind>=CV114_SHOP_USE&&kind<=CV114_SUMMONER_SKILL))return phase==0?",
     "||(kind>=CV114_SHOP_USE&&kind<=CV114_SUMMONER_SKILL)||kind==CV122_EVENT_TOKEN)return phase==0?")

# 3. Launcher: centred version, Play and Save log; starts by itself after two seconds.
shutil.copyfile(here / "LauncherScreen.java", out / "LauncherScreen.java")
edit("MainActivity.java", "        setContentView(layout);\n",
     "        LauncherScreen screen=new LauncherScreen(this,\"CV121\",importButton,engineButton,status,()->report.getText().toString());\n"
     "        setContentView(screen.view);\n")
edit("MainActivity.java", "        refresh.setOnClickListener(v->refresh());\n",
     "        refresh.setOnClickListener(v->refresh());\n"
     "        refresh();launcher=screen;if(b==null)screen.autoStart();\n")
edit("MainActivity.java", "    private boolean busy;\n",
     "    private boolean busy;\n    private LauncherScreen launcher;\n"
     "    @Override public boolean dispatchTouchEvent(android.view.MotionEvent e){if(launcher!=null)launcher.cancel();return super.dispatchTouchEvent(e);}\n")
edit("MainActivity.java", "@Override protected void onPause(){play.pause();",
     "@Override protected void onPause(){if(launcher!=null)launcher.cancel();play.pause();")
edit("MainActivity.java", "        importButton.setEnabled(!busy&&!play.occupied()&&!staged);\n",
     "        importButton.setEnabled(!busy&&!play.occupied()&&!staged);\n"
     "        importButton.setVisibility(staged?android.view.View.GONE:android.view.View.VISIBLE);\n")

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV121" in s, name
    p.write_text(s.replace("CV121", "CV122").replace("121001", "122001"))
print("CV122 client generated")
