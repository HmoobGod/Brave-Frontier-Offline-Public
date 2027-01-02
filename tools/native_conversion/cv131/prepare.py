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
shutil.copyfile(here / "cv131_repeat.inc", out / "cv131_repeat.inc")
shutil.copyfile(here / "GoList.java", out / "GoList.java")
shutil.copyfile(here / "GameButton.java", out / "GameButton.java")
shutil.copyfile(here / "CraftableButton.java", out / "CraftableButton.java")
# How to get also lists the 3% material drops the server adds.
edit("GoList.java", "@RARE@", ",".join((here / "rare_drops.txt").read_text().splitlines()))
# After cv129's grey face, which would otherwise replace the game style.
edit("AutoFusionBar.java", "button.setBackground(face);button.setTextColor(0xffffffff);button.setIncludeFontPadding(false);",
     "button.setBackground(face);button.setTextColor(0xffffffff);button.setIncludeFontPadding(false);GameButton.style(button);")
edit("cv112_native.inc", '#include "cv130_stack.inc"', '#include "cv130_stack.inc"\n#include "cv131_energy.inc"\n#include "cv131_go.inc"')
edit("route.c", "||!cv130_bind())return 13;", "||!cv130_bind()||!cv131_bind())return 13;")
edit("build.sh", '"$here/cv130_stack.inc"', '"$here/cv130_stack.inc" "$here/cv131_energy.inc" "$here/cv131_go.inc" "$here/cv131_repeat.inc"')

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
edit("StandIns.java", '{"world_heroes","World Heroes"}};', '{"world_heroes","World Heroes"},\n        {"farming","Farming"},{"paradise","Power-Up Paradise"},{"collab","Collaborations"},\n        {"star7","7 Star & Omni"},{"star4","4-6 Star"}};')
edit("StandIns.java", 'int kind=file.startsWith("gacha_bg_")?1:file.startsWith("tile_")?0:-1;',
     'if(file.startsWith("cv131_folder_v5_")&&file.endsWith(".png")){\n            String folder=file.substring(16,file.length()-4);\n            for(int i=10;i<NAMES.length;i++)if(NAMES[i][0].equals(folder))return FIXED+2*i;\n        }\n        int kind=file.startsWith("gacha_bg_")?1:file.startsWith("tile_")?0:-1;')
edit("StandIns.java", "COUNT=FIXED+2*10,", "COUNT=FIXED+2*15,")
edit("StandIns.java", "600,background?632:band?150:440,art", "i>=10?640:600,background?632:band?150:i>=10?200:440,art")

# The frame is cut from a real area banner in the local archive (its name plate is dropped).
edit("ContentCatalog.java", 'byte[] picture=picture("unit_ills_full_"+unit+".png");',
     'byte[] picture=picture(unit.startsWith("sp_")||unit.endsWith(".jpg")?unit:"unit_ills_full_"+unit+".png");')
# Folder banners: a gold border like the game's own around scenery from the game's packaged pictures
# (640 wide with clear margins). Farming and Paradise show their monsters facing each other on a sunburst.
edit("StandIns.java", '{"world_heroes","760006","750317","740247"}};',
     '{"world_heroes","760006","750317","740247"},\n        {"farming","sp_quest_banner_worldcollabo.png","60133","50132","60142"},\n        {"paradise","sp_quest_banner_worldcollabo.png","10313","10344","50612"},\n        {"collab","sp_quest_banner_worldcollabo.png"},\n        {"star7","sp_quest_banner_worldcollabo.png","841028","850808","851018","dungeon_battle_80050.jpg"},\n        {"star4","sp_quest_banner_worldcollabo.png","810146","60946","820116","dungeon_battle_80026.jpg"}};')
edit("NameTile.java", "    static byte[] png(String label,int width,int height,byte[][] art)throws java.io.IOException{\n",
     r"""    private static byte[] folder(String label,byte[][] art)throws java.io.IOException{
        Bitmap bitmap=Bitmap.createBitmap(640,224,Bitmap.Config.ARGB_8888);
        Canvas canvas=new Canvas(bitmap);
        Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);
        android.graphics.RectF box=new android.graphics.RectF(30,37,610,193);
        if(label.startsWith("7")||label.startsWith("4"))canvas.translate(-20,0); // the summon rail sits right of centre
        Bitmap frame=null,scene=null;java.util.List<Bitmap> units=new java.util.ArrayList<>();
        for(int i=0;art!=null&&i<art.length;i++){
            Bitmap picture=android.graphics.BitmapFactory.decodeByteArray(art[i],0,art[i].length);
            if(picture==null)continue;
            if(picture.getWidth()==640&&picture.getHeight()==224&&frame==null)frame=picture;else if(picture.getWidth()==640&&picture.getHeight()==440)scene=picture;else units.add(picture);
        }
        if(frame!=null){
            // Top half of the real frame, then the same mirrored downwards.
            android.graphics.Rect half=new android.graphics.Rect(0,0,640,115);
            canvas.drawBitmap(frame,half,new android.graphics.RectF(0,0,640,115),paint);
            canvas.save();canvas.translate(0,230);canvas.scale(1,-1);
            canvas.drawBitmap(frame,half,new android.graphics.RectF(0,0,640,115),paint);
            canvas.restore();frame.recycle();
        }
        boolean gold=label.startsWith("Farm"),omni=label.startsWith("7"),lower=label.startsWith("4");
        boolean burst=gold||omni||lower||label.startsWith("Power");
        canvas.save();
        android.graphics.Path clip=new android.graphics.Path();
        clip.addRoundRect(box,10,10,android.graphics.Path.Direction.CW);
        canvas.clipPath(clip);
        if(burst){
            paint.setColor(gold?Color.rgb(196,110,10):omni?Color.rgb(150,24,40):lower?Color.rgb(14,84,146):Color.rgb(62,24,150));canvas.drawRect(box,paint);
            // Star gates show battle scenery; the others a soft glow and rays. All get sparkles.
            if(scene!=null){
                canvas.drawBitmap(scene,new android.graphics.Rect(0,40,640,212),box,paint);
                canvas.drawColor(Color.argb(40,0,0,0));scene.recycle();
            }
            for(int i=12;scene==null&&i>0;i--){
                paint.setColor(gold?Color.argb(34,255,246,170):omni?Color.argb(9,255,246,170):Color.argb(lower?9:34,170,250,255));
                canvas.drawRoundRect(new android.graphics.RectF(320-i*24,115-i*9,320+i*24,115+i*9),i*9,i*9,paint);
            }
            paint.setColor(Color.argb(60,255,255,235));
            for(int i=0;scene==null&&i<18;i++){
                double turn=i*Math.PI/9;
                android.graphics.Path ray=new android.graphics.Path();
                ray.moveTo(320,115);
                ray.lineTo((float)(320+450*Math.cos(turn)),(float)(115+450*Math.sin(turn)));
                ray.lineTo((float)(320+450*Math.cos(turn+.16)),(float)(115+450*Math.sin(turn+.16)));
                ray.close();canvas.drawPath(ray,paint);
            }
            paint.setColor(Color.argb(210,255,255,255));
            java.util.Random spot=new java.util.Random(gold?3:7);
            for(int i=0;i<30;i++){
                float x=30+spot.nextInt(580),y=40+spot.nextInt(150),r=3+spot.nextInt(6),n=r/4;
                android.graphics.Path star=new android.graphics.Path();
                star.moveTo(x,y-r);star.lineTo(x+n,y-n);star.lineTo(x+r,y);star.lineTo(x+n,y+n);
                star.lineTo(x,y+r);star.lineTo(x-n,y+n);star.lineTo(x-r,y);star.lineTo(x-n,y-n);star.close();
                canvas.drawPath(star,paint);
            }
        }else{
            paint.setColor(Color.rgb(30,40,90));canvas.drawRect(box,paint);
            if(StandIns.assets!=null)try(java.io.InputStream in=StandIns.assets.open("title_logo2.jpg")){
                Bitmap back=android.graphics.BitmapFactory.decodeStream(in);
                if(back!=null){
                    float scale=back.getWidth()/640f;
                    canvas.drawBitmap(back,new android.graphics.Rect(0,Math.round(612*scale),back.getWidth(),Math.round(797*scale)),new android.graphics.RectF(16,27,624,203),paint);
                    back.recycle();
                }
            }catch(java.io.IOException missing){/* keep the plain colour */}
            // Darken the middle so the name stays readable.
            int clear=Color.argb(0,8,6,30),dim=Color.argb(120,8,6,30);
            paint.setShader(new android.graphics.LinearGradient(60,0,320,0,clear,dim,android.graphics.Shader.TileMode.CLAMP));
            canvas.drawRect(30,37,320,193,paint);
            paint.setShader(new android.graphics.LinearGradient(320,0,580,0,dim,clear,android.graphics.Shader.TileMode.CLAMP));
            canvas.drawRect(320,37,610,193,paint);
            paint.setShader(null);
        }
        // Monsters: the first on the left, the next two on the right, all looking toward the middle.
        // Each is {centre, height, mirrored}; the art mostly looks left, so the left side is turned round.
        float[][] places=gold?new float[][]{{95,150,1},{545,128,0},{445,82,0}}:new float[][]{{100,155,1},{548,152,0},{438,105,0}};
        paint.setColor(Color.rgb(255,255,255));
        // Star gates: close-ups behind the name, in draw order (inner, left, outer right).
        // Each is {face x, face y in the art, art height, banner x, banner y, mirrored}.
        float[][] close=omni?new float[][]{{.45f,.41f,330,432,92,0},{.38f,.37f,330,135,88,1},{.49f,.39f,330,552,90,0}}
            :new float[][]{{.45f,.52f,215,425,96,0},{.50f,.48f,270,120,92,1},{.34f,.64f,200,552,104,0}};
        for(int i=0;(omni||lower)&&i<units.size()&&i<3;i++){
            Bitmap picture=units.get(i);
            float[] at=close[i];
            float h=at[2],w=picture.getWidth()*h/picture.getHeight(),fx=at[5]==1?1-at[0]:at[0];
            float x=at[3]-fx*w,y=at[4]-at[1]*h;
            canvas.save();
            if(at[5]==1){canvas.translate(2*x+w,0);canvas.scale(-1,1);}
            canvas.drawBitmap(picture,null,new android.graphics.RectF(x,y,x+w,y+h),paint);
            canvas.restore();
            picture.recycle();
        }
        for(int i=2;burst&&!omni&&!lower&&i>=0;i--){
            if(i>=units.size())continue;
            Bitmap picture=units.get(i);
            float scale=Math.min(places[i][1]/picture.getHeight(),175f/picture.getWidth());
            float w=picture.getWidth()*scale,h=picture.getHeight()*scale,centre=places[i][0];
            canvas.save();
            if(places[i][2]==1){canvas.translate(2*centre,0);canvas.scale(-1,1);}
            canvas.drawBitmap(picture,null,new android.graphics.RectF(centre-w/2,193-h,centre+w/2,193),paint);
            canvas.restore();
            picture.recycle();
        }
        canvas.restore();
        if(frame==null){ // No banner to borrow from: a plain gold line.
            paint.setStyle(Paint.Style.STROKE);paint.setStrokeWidth(8);paint.setColor(Color.rgb(214,166,54));
            canvas.drawRoundRect(box,10,10,paint);paint.setStyle(Paint.Style.FILL);
        }
        paint.setTextAlign(Paint.Align.CENTER);paint.setTypeface(Typeface.DEFAULT_BOLD);paint.setTextSize(omni||lower?48:58);
        float wide=paint.measureText(label);
        float most=burst?380:500;
        if(wide>most)paint.setTextSize(paint.getTextSize()*most/wide);
        float line=(omni||lower?165:115)-(paint.ascent()+paint.descent())/2;
        if(omni||lower){
            // The name melts into the scenery: a fade at the foot, a soft shadow and colors from the picture.
            int dark=omni?Color.rgb(40,4,2):Color.rgb(3,16,40);
            Paint fade=new Paint();
            fade.setShader(new android.graphics.LinearGradient(0,120,0,193,dark&0x00ffffff,dark&0x00ffffff|0xd2000000,
                android.graphics.Shader.TileMode.CLAMP));
            canvas.drawRect(30,120,610,193,fade);
            paint.setStyle(Paint.Style.STROKE);paint.setStrokeJoin(Paint.Join.ROUND);
            paint.setStrokeWidth(5);paint.setColor(dark);
            paint.setShadowLayer(12,0,0,dark);
            canvas.drawText(label,320,line,paint);
            paint.clearShadowLayer();
            paint.setStyle(Paint.Style.FILL);paint.setColor(Color.WHITE);
            paint.setShader(new android.graphics.LinearGradient(0,line+paint.ascent(),0,line,
                omni?Color.rgb(255,240,190):Color.rgb(244,253,255),omni?Color.rgb(255,132,40):Color.rgb(110,190,255),
                android.graphics.Shader.TileMode.CLAMP));
            canvas.drawText(label,320,line,paint);
            paint.setShader(null);
        }else{
        paint.setStyle(Paint.Style.STROKE);paint.setStrokeJoin(Paint.Join.ROUND);
        paint.setStrokeWidth(burst?16:10);paint.setColor(Color.rgb(40,14,10));
        canvas.drawText(label,320,line,paint);
        if(burst){paint.setStrokeWidth(6);paint.setColor(Color.rgb(255,255,255));canvas.drawText(label,320,line,paint);}
        paint.setStyle(Paint.Style.FILL);paint.setColor(Color.rgb(255,247,214));
        if(burst)paint.setShader(new android.graphics.LinearGradient(0,line+paint.ascent(),0,line,
            Color.rgb(255,250,200),Color.rgb(255,160,20),android.graphics.Shader.TileMode.CLAMP));
        canvas.drawText(label,320,line,paint);
        paint.setShader(null);
        }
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
# "Craftable Only" on the sphere crafting filter.
edit(adapter + "NativeRoute.java", "    public static native int goTick(int request);\n",
     "    public static native int goTick(int request);\n"
     "    public static native int craftTick(int on);\n")
edit(adapter + "ObservedRenderer.java", "NativeRoute.goTick(org.bravefrontier.cv29activity.GoList.pending()),this);",
     "NativeRoute.goTick(org.bravefrontier.cv29activity.GoList.pending()),this);"
     "org.bravefrontier.cv29activity.CraftableButton.frame("
     "NativeRoute.craftTick(org.bravefrontier.cv29activity.CraftableButton.pending()));")
edit("RuntimeSupport.java", "GoList.attach(a);", "GoList.attach(a);CraftableButton.attach(a);")

# Frontier Gate (Survey Office): its requests were never admitted, so entering it stopped the
# game. The embedded server already answers them. Like the CV123 menu requests they never
# advance the completed request; a run can also continue or retry from inside a battle.
edit("reward_route.h", "CV123_FRIEND_REFUSE,CV123_FRIEND_FAVORITE};",
     "CV123_FRIEND_REFUSE,CV123_FRIEND_FAVORITE};\nenum {CV131_FG_INFO=100,CV131_FG_START,CV131_FG_CONTINUE,CV131_FG_SAVE,CV131_FG_END,CV131_FG_RETRY,CV131_FG_RESTART};")
p = out / "reward_routes.inc"
p.write_text(p.read_text() + "".join(
    f'CV78_ROUTE(CV131_FG_{kind},"{ident}","{leaf}","FrontierGate{name}")\n' for kind, ident, leaf, name in (
        ("INFO", "M17pPotk", "sochkegz", "Info"), ("START", "l3lkDBSc", "vYPCD34q", "Start"),
        ("CONTINUE", "uiFIMUH6", "ZiosS4cd", "Continue"), ("SAVE", "Ng73nFHJ", "4SdtoczN", "Save"),
        ("END", "cAJp7U4l", "Vvpy7qZR", "End"), ("RETRY", "9pzHMBzq", "njsKMqGT", "Retry"),
        ("RESTART", "v0m1FU0g", "whb7Y2wX", "Restart"))))
edit("gameplay_sequence.inc", "(k>=CV123_CHALLENGE_BASE&&k<=CV123_FRIEND_FAVORITE);}",
     "(k>=CV123_CHALLENGE_BASE&&k<=CV123_FRIEND_FAVORITE)||(k>=CV131_FG_INFO&&k<=CV131_FG_RESTART);}")
edit("gameplay_sequence.inc", " if(cv111_aux(b))return ready;\n",
     " if(b>=CV131_FG_INFO&&b<=CV131_FG_RESTART)return ready||a==CV68_MISSION_START||cv78_battle(a);\n"
     " if(cv111_aux(b))return ready;\n")
edit("route.c", "(kind>=CV123_CHALLENGE_BASE&&kind<=CV123_FRIEND_FAVORITE))return phase==0?",
     "(kind>=CV123_CHALLENGE_BASE&&kind<=CV123_FRIEND_FAVORITE)||(kind>=CV131_FG_INFO&&kind<=CV131_FG_RESTART))return phase==0?")


# Auto Imp takes Almighty Imp Arton (50612) before the single-stat imps.
edit("cv127_auto.inc", "static void cv127_pick(void *scene, int want) {", """static int cv127_arton(void *unit) {
    cv121_str (*unit_id)(void *) = (cv121_str (*)(void *))(*(void ***)unit)[0x90 / 8];
    cv121_str id = unit_id(unit);
    size_t len;
    const char *text = cv121_text(&id, &len);
    int yes = len == 5 && !memcmp(text, "50612", 5);
    cv121_free(&id);
    return yes;
}

static void cv127_pick(void *scene, int want) {""")
edit("cv127_auto.inc", "pass < (want == 3 ? 2 : 1); pass++)", "pass < (want == 3 || want == 0 ? 2 : 1); pass++)")
edit("cv127_auto.inc", "} else if (cv127_kind(*u) != want) continue;",
     "} else if (cv127_kind(*u) != want) continue;\n        if (want == 0 && cv127_arton(*u) != (pass == 0)) continue;")

# Auto Frog: Sphere Frog, then Burst Emperor, then the other Burst Frogs, stopping once BB/SBB are covered.
edit("cv127_auto.inc", "static void cv127_pick(void *scene, int want) {", """/* Burst levels a Burst Frog gives; 0 for anything else (SP and omni frogs stay with Auto SP). */
static int cv127_burst(void *unit) {
    cv121_str (*unit_id)(void *) = (cv121_str (*)(void *))(*(void ***)unit)[0x90 / 8];
    cv121_str id = unit_id(unit);
    size_t len;
    const char *text = cv121_text(&id, &len);
    int omni = len == 6 && !memcmp(text, "75000", 5);
    void *mst = cv127_mst(cv127_msts(), id);
    int levels = !omni && mst ? cv127_adjust(mst) : 0;
    cv121_free(&id);
    return levels > 0 ? levels : 0;
}

/* Burst levels the base unit can still gain: BB and SBB each stop at 10. */
static int cv127_burst_room(void *unit) {
    void **vt = *(void ***)unit;
    int room = 0;
    for (int k = 0; k < 2; k++) {
        cv121_str (*skill_id)(void *) = (cv121_str (*)(void *))vt[(k ? 0xd0 : 0xc0) / 8];
        int (*skill_lv)(void *) = (int (*)(void *))vt[(k ? 0x50 : 0x40) / 8];
        cv121_str id = skill_id(unit);
        size_t len;
        const char *text = cv121_text(&id, &len);
        int has = len > 0 && !(len == 1 && text[0] == '0');
        cv121_free(&id);
        if (!has) break;
        int lv = skill_lv(unit);
        room += 10 - (lv < 1 ? 1 : lv > 10 ? 10 : lv);
    }
    return room;
}

static void cv127_pick(void *scene, int want) {""")
edit("cv127_auto.inc", "pass < (want == 3 || want == 0 ? 2 : 1); pass++)", "pass < (want == 3 || want == 0 ? 2 : want == 1 ? 3 : 1); pass++)")
edit("cv127_auto.inc", "if (frog) break; /*", "if (frog && pass == 0) break; /*")
edit("cv127_auto.inc", "} else if (cv127_kind(*u) != want) continue;",
     """} else if (want == 1 && pass) {
            int levels = cv127_burst(*u), picked = 0;
            if (!base || !levels || (pass == 1) != (levels > 4)) continue;
            for (void **s = first; s < end; s++) picked += cv127_burst(*s);
            if (picked >= cv127_burst_room(base)) break;
        } else if (cv127_kind(*u) != want) continue;""")

# Unit stacks also on Manage Squad, the fusion base list and Evolve Unit (all pick one unit at a time).
# Sell and fusion materials stay unstacked, so several copies can still be picked.
S = "cv130_stack.inc"
edit(S, "static void cv130_sort(void *self) {\n    cv130_orig_sort(self);\n    if (*(void **)self != cv130_box_vptr) return;",
"""static void *cv130_party_vptr, *cv130_mix_vptr, *cv130_evo_vptr;
static int cv130_hide_circle(void *scene, void *unit);
static void (*cv130_orig_party_sort)(void *), (*cv130_orig_mix_sort)(void *);
static void (*cv130_orig_sphere2)(void *, cv121_str, int, void *, float, float, float, float, int, _Bool, void **, void **);

static int cv130_mine(void *self) {
    void *vptr = *(void **)self;
    return vptr == cv130_box_vptr || vptr == cv130_party_vptr || vptr == cv130_mix_vptr ||
        vptr == cv130_evo_vptr;
}

static void cv130_trim(void *self) {""")
edit(S, "    for (void **u = keep; u < end; u++) {\n        struct cv130_stack *next",
     "    for (void **u = keep; u < end; u++) {\n        if (!*u) { *keep++ = *u; continue; }\n        struct cv130_stack *next")
edit(S, "/* Thumbnails are shared between screens", """/* Also reached from the squad screen's own sort, which has not finished filtering yet. */
static void cv130_sort(void *self) {
    cv130_orig_sort(self);
    if (*(void **)self == cv130_box_vptr || *(void **)self == cv130_evo_vptr) cv130_trim(self);
}

static void cv130_party_sort(void *self) {
    cv130_orig_party_sort(self);
    if (*(void **)self == cv130_party_vptr) cv130_trim(self);
}

static void cv130_mix_sort(void *self) {
    cv130_orig_mix_sort(self);
    if (*(void **)self == cv130_mix_vptr) cv130_trim(self);
}

/* Thumbnails are shared between screens""")
edit(S, "if (*(void **)self != cv130_box_vptr || !buffer) return;", "if (!cv130_mine(self) || !buffer) return;")
edit(S, "static int cv130_swap(uintptr_t offset", """/* 1 when this tile's empty sphere circle should be left out. */
static int cv130_hide_circle(void *scene, void *unit) {
    int duplicate = 0;
    for (int i = 0; i < cv130_dupe_count && !duplicate; i++) duplicate = cv130_dupes[i] == unit;
    if (!duplicate || !cv130_mine(scene)) return 0;
    char unused[64];
    size_t used = 0;
    int equipped = cv130_put(unused, sizeof(unused), &used, cv130_str[0](unit));
    equipped |= cv130_put(unused, sizeof(unused), &used, cv130_str[1](unit));
    return !equipped;
}

/* The fusion base and evolve lists draw their sphere icons through a second form. */
static void cv130_sphere2(void *scene, cv121_str name, int layer, void *unit, float x, float y,
                          float w, float h, int z, _Bool flag, void **first, void **second) {
    if (cv130_hide_circle(scene, unit)) {
        if (first) *first = 0;
        if (second) *second = 0;
        return;
    }
    cv130_orig_sphere2(scene, name, layer, unit, x, y, w, h, z, flag, first, second);
}

static int cv130_swap(uintptr_t offset""")
s0 = (here.parent / "cv130" / S).read_text()
a = s0.index("    int duplicate = 0;", s0.index("static void cv130_sphere(void *scene"))
b = s0.index("    cv130_orig_sphere(scene, name", a)
edit(S, s0[a:b], """    if (cv130_hide_circle(scene, unit)) {
        if (first) *first = 0;
        if (second) *second = 0;
        return;
    }
""")
edit(S, "    logline(ready ? \"PASS CV130: unit stacking bound\"", """    /* The other screens are added only once the shared hooks are in. */
    if (ready) {
        *(void **)(&cv130_orig_party_sort) = sym(game_handle, "_ZN19PartyEditListScene212sortUnitListEv", game_base);
        *(void **)(&cv130_orig_mix_sort) = sym(game_handle, "_ZN22UnitMixBaseSelectScene12sortUnitListEv", game_base);
        *(void **)(&cv130_orig_sphere2) = sym(game_handle, "_ZN9GameUtils18setEquipSphereIconEP9GameSceneNSt6__ndk112basic_stringIcNS2_11char_traitsIcEENS2_9allocatorIcEEEEiP12UserUnitInfoffffibPP10GameSpriteSD_", game_base);
        if (cv112_at((void *)cv130_orig_party_sort, 0x1911a20) &&
            cv130_swap(0x27abe78, (void *)cv130_orig_party_sort, (void *)cv130_party_sort))
            cv130_party_vptr = (char *)game_base + 0x27aba70 + 0x10;
        if (cv112_at((void *)cv130_orig_mix_sort, 0x1c043b8) &&
            cv130_swap(0x27e4930, (void *)cv130_orig_mix_sort, (void *)cv130_mix_sort))
            cv130_mix_vptr = (char *)game_base + 0x27e4528 + 0x10;
        if (cv130_swap(0x27e3bd0, (void *)cv130_orig_sort, (void *)cv130_sort))
            cv130_evo_vptr = (char *)game_base + 0x27e37c8 + 0x10;
        if (!cv130_orig_sphere2 ||
            !cv130_swap(0x286d208, (void *)cv130_orig_sphere2, (void *)cv130_sphere2))
            logline("NOTE CV131: second sphere icon form not hooked");
        if (!cv130_party_vptr || !cv130_mix_vptr || !cv130_evo_vptr)
            logline("NOTE CV131: unit stacking missing on a squad, fusion or evolve list");
    }
    logline(ready ? \"PASS CV130: unit stacking bound\"""")

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV130" in s, name
    p.write_text(s.replace("CV130", "CV131").replace("130001", "131046"))
# Unit pictures for the How to get list, from the local game files.
edit("ContentCatalog.java", "    private int standInBase()", "    byte[] named(String file){return picture(file);}\n    private int standInBase()")
edit("OfflineResourcePolicy.java", " static int contentCount(){", " static byte[] picture(String file){ContentCatalog c=content;return c==null?null:c.named(file);}\n static int contentCount(){")

# CV131: the client deletes its data tables when it decides to "refresh" them, and
# its re-download fails offline. Put back any missing one from the pinned pack.
edit('MstCatalog.java','    public byte[] read(int id)throws IOException{','''    int restore(File directory)throws IOException{
        Path base=directory.toPath().toRealPath();int restored=0;
        for(int i=0;i<entries.size();i++){Entry e=entries.get(i);Path target=base.resolve(e.name);
            if(Files.isRegularFile(target,LinkOption.NOFOLLOW_LINKS)&&Files.size(target)==e.size)continue;
            Path temp=base.resolve(e.name+".restore");
            Files.write(temp,read(i));
            Files.move(temp,target,StandardCopyOption.REPLACE_EXISTING,StandardCopyOption.ATOMIC_MOVE);
            restored++;
        }return restored;
    }
    public byte[] read(int id)throws IOException{''')
edit('OfflineResourcePolicy.java',' static int mstCount(){',''' static int restoreMst(java.io.File root)throws IOException{if(mst==null)throw new IOException("MST catalog unavailable");return mst.restore(root);}
 static int mstCount(){''')
edit('RuntimeSupport.java','OfflineResourcePolicy.installMst(LocalData.root(app));',
     'OfflineResourcePolicy.installMst(LocalData.root(app));record("CV131: data tables restored="+OfflineResourcePolicy.restoreMst(app.getFilesDir()));')
print("CV131 client generated")
