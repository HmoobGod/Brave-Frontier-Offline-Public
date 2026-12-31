#!/usr/bin/env python3
"""CV131 (first part): infinity sign for unlimited energy, no energy plus button, the game
restarts itself after Android closes it in the background, the launch screen stays only
after a crash, and a stray macOS .DS_Store request is answered with an empty file."""
import pathlib
import shutil
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(here.parent / "cv130/prepare.py"), str(out), sys.argv[2]], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

shutil.copyfile(here / "cv131_energy.inc", out / "cv131_energy.inc")
shutil.copyfile(here / "cv131_go.inc", out / "cv131_go.inc")
shutil.copyfile(here / "GoList.java", out / "GoList.java")
edit("cv112_native.inc", '#include "cv130_stack.inc"', '#include "cv130_stack.inc"\n#include "cv131_energy.inc"\n#include "cv131_go.inc"')
edit("route.c", "||!cv130_bind())return 13;", "||!cv130_bind()||!cv131_bind())return 13;")
edit("build.sh", '"$here/cv130_stack.inc"', '"$here/cv130_stack.inc" "$here/cv131_energy.inc" "$here/cv131_go.inc"')

# Android restores the game screen into a fresh process, where nothing is set up and only the
# log could be shown. Start over from the launcher instead.
edit("GameFactory.java", "        try{return RuntimeSupport.create(",
     "        if(name.equals(EngineEntry.class.getName())&&!LocalWorker.ready())return new Restart();\n"
     "        try{return RuntimeSupport.create(")
edit("GameFactory.java", "    public static final class Failure extends Activity {",
     "    public static final class Restart extends Activity {\n"
     "        @Override protected void onCreate(Bundle b){super.onCreate(null);\n"
     "            startActivity(new Intent(this,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TASK));finish();}\n"
     "    }\n"
     "    public static final class Failure extends Activity {")
edit("MainActivity.java", "if(b==null)screen.autoStart();", "screen.autoStart();")

# Start at once; after a crash (seen once) stay, so the log can be saved.
edit("LauncherScreen.java", "DELAY_MS=2000", "DELAY_MS=0")
edit("LauncherScreen.java", "        if(!play.isEnabled())return;\n",
     "        if(!play.isEnabled())return;\n"
     "        if(crashed()){hint.setText(\"The game closed from an error. Save the log, then tap Play.\");return;}\n")
edit("LauncherScreen.java", '"Starting in 2 seconds. Touch to stay here."', '"Starting…"')
edit("LauncherScreen.java", "    void cancel(){",
     "    private boolean crashed(){\n"
     "        try{\n"
     "            android.app.ActivityManager am=activity.getSystemService(android.app.ActivityManager.class);\n"
     "            if(am==null)return false;\n"
     "            for(android.app.ApplicationExitInfo e:am.getHistoricalProcessExitReasons(activity.getPackageName(),0,12)){\n"
     "                if(!e.getProcessName().equals(activity.getPackageName()+\":engine\"))continue;\n"
     "                int r=e.getReason(); // newest first: only the last engine exit counts\n"
     "                if(r!=android.app.ApplicationExitInfo.REASON_CRASH&&r!=android.app.ApplicationExitInfo.REASON_CRASH_NATIVE\n"
     "                        &&r!=android.app.ApplicationExitInfo.REASON_ANR)return false;\n"
     "                android.content.SharedPreferences p=activity.getSharedPreferences(\"launcher\",0);\n"
     "                if(p.getLong(\"seen_crash\",0)>=e.getTimestamp())return false;\n"
     "                p.edit().putLong(\"seen_crash\",e.getTimestamp()).apply();return true;\n"
     "            }\n"
     "        }catch(RuntimeException ignored){}\n"
     "        return false;\n"
     "    }\n"
     "    void cancel(){")

# The launch screen can outlive the game: Android closes the game in the background, then only
# resumes this screen. Start over, but only after a system kill, never after a quit or a crash.
edit("LauncherScreen.java", "    void cancel(){",
     "    private final long created=System.currentTimeMillis();\n"
     "    private boolean shown;\n"
     "    boolean reclaimed(){\n"
     "        if(!shown){shown=true;return false;}\n"
     "        try{\n"
     "            android.app.ActivityManager am=activity.getSystemService(android.app.ActivityManager.class);\n"
     "            if(am==null)return false;\n"
     "            for(android.app.ApplicationExitInfo e:am.getHistoricalProcessExitReasons(activity.getPackageName(),0,12)){\n"
     "                if(!e.getProcessName().equals(activity.getPackageName()+\":engine\"))continue;\n"
     "                int r=e.getReason(); // signalled, low memory, resource use, other, freezer\n"
     "                return e.getTimestamp()>created&&(r==2||r==3||r==9||r==13||r==14);\n"
     "            }\n"
     "        }catch(RuntimeException ignored){}\n"
     "        return false;\n"
     "    }\n"
     "    void cancel(){")
edit("MainActivity.java", "@Override protected void onResume(){super.onResume();",
     "@Override protected void onResume(){super.onResume();\n"
     "        if(launcher!=null&&launcher.reclaimed()){startActivity(new Intent(this,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TASK));finish();return;}\n"
     "        ")

edit("adapter/sg/gumi/util/Cv47LocalDownloadManager.java",
     "   Header[] headers=r.getAllHeaders();\n",
     "   Header[] headers=r.getAllHeaders();\n"
     "   String path=r.getURI()==null?null:r.getURI().getRawPath();\n"
     "   if(\"GET\".equals(r.getMethod())&&path!=null&&path.endsWith(\"/.DS_Store\")){ // macOS litter in a file list\n"
     "    BasicHttpResponse empty=new BasicHttpResponse(new HttpVersion(1,1),200,\"OK\");\n"
     "    empty.setEntity(new ByteArrayEntity(new byte[0]));return empty;\n"
     "   }\n")

# The named summon tiles were deleted on every launch, so the game fetched them again only when
# first drawn and they stayed invisible until that screen was rebuilt. Keep them.
edit("RuntimeSupport.java", "        NameTile.evictCached(a.getFilesDir(),3);\n", "")

# A request sent while the previous reply was still on its way stopped the whole engine (seen with
# UpdateEventInfo). Hold it like one sent during the reply: it is submitted once that reply retires,
# after the same sequence check. A third request while one is held still stops.
edit("route.c", 'if(__atomic_load_n(&published,__ATOMIC_ACQUIRE)!=1)stop("STOP route: overlapping unpublished original request");', "")

# Vortex folder pictures: the server names three banners no archive holds, drawn here with their names.
edit("StandIns.java", '{"world_heroes","World Heroes"}};', '{"world_heroes","World Heroes"},\n        {"farming","Farming"},{"paradise","Paradise and Frogs"},{"collab","Collaborations"}};')
edit("StandIns.java", 'int kind=file.startsWith("gacha_bg_")?1:file.startsWith("tile_")?0:-1;',
     'if(file.startsWith("cv131_folder_v2_")&&file.endsWith(".png")){\n            String folder=file.substring(16,file.length()-4);\n            for(int i=10;i<NAMES.length;i++)if(NAMES[i][0].equals(folder))return FIXED+2*i;\n        }\n        int kind=file.startsWith("gacha_bg_")?1:file.startsWith("tile_")?0:-1;')
edit("StandIns.java", "COUNT=FIXED+2*10,", "COUNT=FIXED+2*13,")
edit("StandIns.java", "600,background?632:band?150:440,art", "i>=10?640:600,background?632:band?150:i>=10?200:440,art")

# Folder banners: framed like the game's own (640 wide, clear margins), with units from each folder.
edit("StandIns.java", '{"world_heroes","760006","750317","740247"}};',
     '{"world_heroes","760006","750317","740247"},\n        {"farming","60133","50132","10452"},\n        {"paradise","10312","10313","50612"},\n        {"collab","30494 30493","40624","30654"}};')
edit("NameTile.java", "    static byte[] png(String label,int width,int height,byte[][] art)throws java.io.IOException{\n",
     r"""    private static byte[] folder(String label,byte[][] art)throws java.io.IOException{
        Bitmap bitmap=Bitmap.createBitmap(640,200,Bitmap.Config.ARGB_8888);
        Canvas canvas=new Canvas(bitmap);
        Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);
        android.graphics.RectF box=new android.graphics.RectF(16,12,624,188);
        int top=label.startsWith("Farm")?Color.rgb(36,120,60):label.startsWith("Para")?Color.rgb(32,110,170):Color.rgb(132,42,120);
        canvas.save();
        android.graphics.Path clip=new android.graphics.Path();
        clip.addRoundRect(box,18,18,android.graphics.Path.Direction.CW);
        canvas.clipPath(clip);
        paint.setShader(new android.graphics.LinearGradient(0,12,0,188,top,Color.rgb(16,14,44),android.graphics.Shader.TileMode.CLAMP));
        canvas.drawRect(box,paint);
        paint.setShader(null);
        float[] centres={105,535,450};
        for(int i=(art==null?0:Math.min(art.length,3))-1;i>=0;i--){
            Bitmap picture=android.graphics.BitmapFactory.decodeByteArray(art[i],0,art[i].length);
            if(picture==null)continue;
            float scale=Math.min(190f/picture.getHeight(),210f/picture.getWidth());
            float w=picture.getWidth()*scale,h=picture.getHeight()*scale;
            canvas.drawBitmap(picture,null,new android.graphics.RectF(centres[i]-w/2,188-h,centres[i]+w/2,188),paint);
            picture.recycle();
        }
        canvas.restore();
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeWidth(10);paint.setColor(Color.rgb(214,166,54));canvas.drawRoundRect(box,18,18,paint);
        paint.setStrokeWidth(3);paint.setColor(Color.rgb(255,236,160));canvas.drawRoundRect(box,18,18,paint);
        paint.setTextAlign(Paint.Align.CENTER);paint.setTypeface(Typeface.DEFAULT_BOLD);paint.setTextSize(62);
        float wide=paint.measureText(label);
        if(wide>440)paint.setTextSize(62*440/wide);
        float line=100-(paint.ascent()+paint.descent())/2;
        paint.setStrokeJoin(Paint.Join.ROUND);paint.setStrokeWidth(11);paint.setColor(Color.rgb(30,18,10));
        canvas.drawText(label,320,line,paint);
        paint.setStyle(Paint.Style.FILL);paint.setColor(Color.rgb(255,247,214));
        canvas.drawText(label,320,line,paint);
        java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();
        boolean ok=bitmap.compress(Bitmap.CompressFormat.PNG,100,out);bitmap.recycle();
        if(!ok)throw new java.io.IOException("folder tile");
        return out.toByteArray();
    }
    static byte[] png(String label,int width,int height,byte[][] art)throws java.io.IOException{
        if(width==640&&height==200)return folder(label,art);
""")

# "How to get": the native side reports the tapped material, Java lists the quests that drop it.
adapter = "adapter/org/bravefrontier/cv29adapter/"
edit(adapter + "NativeRoute.java", "    public static native void afterFrame();\n",
     "    public static native void afterFrame();\n"
     "    public static native int goTick(int request);\n"
     "    public static native boolean goCheck(int mission);\n"
     "    public static native byte[] goPlace(int mission);\n")
# The renderer itself answers the check: a lambda would add a class to the adapter dex.
edit(adapter + "ObservedRenderer.java", "extends org.cocos2dx.lib.Cocos2dxRenderer {\n",
     "extends org.cocos2dx.lib.Cocos2dxRenderer implements org.bravefrontier.cv29activity.GoList.Check {\n"
     "    @Override public boolean open(int mission){return NativeRoute.goCheck(mission);}\n"
     "    @Override public byte[] place(int mission){return NativeRoute.goPlace(mission);}\n")
edit(adapter + "ObservedRenderer.java", "NativeRoute.afterFrame();",
     "NativeRoute.afterFrame();org.bravefrontier.cv29activity.GoList.frame("
     "NativeRoute.goTick(org.bravefrontier.cv29activity.GoList.pending()),this);")
edit("RuntimeSupport.java", "AutoFusionBar.attach(a);", "AutoFusionBar.attach(a);GoList.attach(a);")

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV130" in s, name
    p.write_text(s.replace("CV130", "CV131").replace("130001", "131022"))
print("CV131 client generated")
