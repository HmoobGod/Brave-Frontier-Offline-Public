package org.bravefrontier.cv27tablet;

import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.net.Uri;
import android.opengl.GLSurfaceView;
import android.os.Bundle;
import android.util.Base64;
import android.widget.*;
import android.view.ViewGroup;
import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;
import javax.crypto.Cipher;
import javax.crypto.spec.SecretKeySpec;
import javax.crypto.spec.IvParameterSpec;
import org.json.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.*;
import java.util.concurrent.*;
import java.util.zip.*;

public final class TabletActivity extends Activity {
    private static final String PACK_SHA="8ad54dfaf30f4a6f59edbead0771ed13e5ff14d84d3857ce7888a1791039347c";
    private static final long PACK_SIZE=9065535L, UNPACKED=141875017L;
    private static final int PACK_COUNT=151, PICK=27;
    private static final String HOME_SHA="f9e5dd25cfd9ff64444c0a8ff224fccfd22e3fbe95eb4d4cefb8753761bc164d";
    private static final String WALL_SHA="26317c9fa8bcaaca3c52d5fa717c19cf849428ae31945eeb84e3972c949e6fae";
    private static final String MST_SHA="c742f537867436f6da7f06e8cc1f224b424f0dbc2c155af0c6303359d69d1633";
    private static final String DLS_KEY="7410958164354871", DLS_IV="Bfw4encrypedPass";
    private static final String INIT_KEY="EmcshnQoDr20TZz1", CREATE_KEY="4agnATy2DrJsWzQk", USER_KEY="ScJx6ywWEb0A3njT";
    private static final String GUEST="/accounts/guest/login/?dn=cv27-disposable&dp=Android&v=16&identifiers=%7B%22android_id%22%3A%22ab3489cd11880700%22%7D";
    private static native int nativeCheck();
    private static native int nativeState();
    private static native int nativeStart(String root);
    private static native byte[] nativeRequest(String method,String target,byte[] body,int status) throws IOException;
    private static native int nativePublish(String dir,String name,byte[] body,int expected);
    private static native int nativeDraw();
    private final ExecutorService executor=Executors.newSingleThreadExecutor();
    private TextView report; private Button run,importData; private GLSurfaceView surface;
    private File root; private boolean loaded=false, busy=false;
    private final SecureRandom random=new SecureRandom();

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        root=new File(getFilesDir(),"cv27-root");
        LinearLayout layout=new LinearLayout(this);layout.setOrientation(LinearLayout.VERTICAL);layout.setPadding(16,16,16,16);
        TextView title=new TextView(this);title.setText("BF Offline • CV27 tablet test");title.setTextSize(20);layout.addView(title);
        TextView help=new TextView(this);help.setText("Diagnostic only. Turn on airplane mode. Import the private CV27 data ZIP once, then run. No original game or owner saves are used.");layout.addView(help);
        importData=new Button(this);importData.setText("Import CV27 data ZIP");layout.addView(importData);
        run=new Button(this);run.setText("Run offline test");layout.addView(run);
        ScrollView scroll=new ScrollView(this);report=new TextView(this);report.setTextIsSelectable(true);report.setTextSize(15);scroll.addView(report);
        layout.addView(scroll,new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,0,1));
        setContentView(layout);
        importData.setOnClickListener(v->{Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);i.setType("*/*");startActivityForResult(i,PICK);});
        run.setOnClickListener(v->startTest());
        try{
            System.loadLibrary("cv27tablet");
            check(nativeCheck()==0,"ARM64 JNI or bridge ABI mismatch");loaded=true;line("PASS: ARM64 JNI + exact bridge ABI 1");
            surface=new GLSurfaceView(this);surface.setEGLContextClientVersion(2);
            surface.setRenderer(new GLSurfaceView.Renderer(){
                boolean reported;
                public void onSurfaceCreated(GL10 gl,EGLConfig config){reported=false;}
                public void onSurfaceChanged(GL10 gl,int w,int h){gl.glViewport(0,0,w,h);}
                public void onDrawFrame(GL10 gl){if(!reported){reported=true;int rc=nativeDraw();line(rc==0?"PASS: native GLES frame + pixel readback":"FAIL: native GLES probe "+rc);}}
            });
            surface.setRenderMode(GLSurfaceView.RENDERMODE_WHEN_DIRTY);
            layout.addView(surface,2,new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,48));
        }catch(Throwable e){line("FAIL: native library initialization ("+e.getClass().getSimpleName()+")");}
        String last=getPreferences(0).getString("lastStage","");
        if(!last.isEmpty())line("Previous recorded stage: "+last);
        line(ready()?"Private data already staged. Run test.":"Import BF_CV27_Tablet_Test_Data.zip to begin.");
        refresh();
    }
    @Override protected void onResume(){super.onResume();if(surface!=null){surface.onResume();surface.requestRender();}}
    @Override protected void onPause(){if(surface!=null)surface.onPause();super.onPause();}
    private void line(String s){runOnUiThread(()->report.append(s+"\n"));}
    private void stage(String s){getPreferences(0).edit().putString("lastStage",s).commit();line(s);}
    private void refresh(){importData.setEnabled(loaded&&!busy&&!root.exists());run.setEnabled(loaded&&!busy&&ready()&&nativeState()==0);}
    private boolean ready(){return root.isDirectory()&&new File(root,".cv27-ready").isFile();}
    private static void check(boolean b,String s) throws IOException {if(!b)throw new IOException(s);}
    private static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte x:b)s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();}
    private static String hash(byte[] b)throws Exception{return hex(MessageDigest.getInstance("SHA-256").digest(b));}
    private static String hashFile(File f)throws Exception{
        MessageDigest d=MessageDigest.getInstance("SHA-256");
        try(InputStream in=new FileInputStream(f)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)d.update(b,0,n);}return hex(d.digest());
    }
    private static long copy(InputStream in,OutputStream out,long limit)throws IOException{
        byte[] b=new byte[65536];long total=0;for(int n;(n=in.read(b))!=-1;){total+=n;check(total<=limit,"file size limit");out.write(b,0,n);}return total;
    }
    private static boolean allowed(String p){
        if(p.isEmpty()||p.startsWith("/")||p.contains("\\")||p.contains(":"))return false;
        for(String part:p.split("/",-1))if(part.isEmpty()||part.equals(".")||part.equals(".."))return false;
        return p.equals("asset_name_index.tsv")||p.startsWith("mst/")||p.startsWith("archive/")||p.startsWith("system/")||p.startsWith("game_content/");
    }
    private static void removeOwn(File f){if(f.isDirectory()){File[] children=f.listFiles();if(children!=null)for(File x:children)removeOwn(x);}f.delete();}
    @Override protected void onActivityResult(int request,int result,Intent data){
        super.onActivityResult(request,result,data);
        if(request!=PICK||result!=RESULT_OK||data==null||data.getData()==null||busy||root.exists())return;
        Uri uri=data.getData();busy=true;refresh();
        executor.execute(()->{
            File zip=null,temp=null;
            try{
                check(!root.exists(),"private test root already exists");
                check(getFilesDir().getUsableSpace()>UNPACKED+PACK_SIZE+64L*1024*1024,"need 220 MB free internal storage");
                stage("Import: verifying exact private data ZIP");
                zip=File.createTempFile("cv27-pack-",".zip",getCacheDir());
                try(InputStream in=getContentResolver().openInputStream(uri);FileOutputStream out=new FileOutputStream(zip)){
                    check(in!=null,"cannot open selected file");check(copy(in,out,PACK_SIZE)==PACK_SIZE,"incorrect ZIP size");out.getFD().sync();
                }
                check(PACK_SHA.equals(hashFile(zip)),"incorrect ZIP SHA-256");
                temp=new File(getFilesDir(),"cv27-staging-"+UUID.randomUUID());check(temp.mkdir(),"staging directory");
                Set<String> seen=new HashSet<>();long total=0;
                try(ZipInputStream in=new ZipInputStream(new BufferedInputStream(new FileInputStream(zip)))){
                    for(ZipEntry e;(e=in.getNextEntry())!=null;){
                        String name=e.getName();check(!e.isDirectory()&&allowed(name)&&seen.add(name)&&seen.size()<=PACK_COUNT,"unexpected ZIP entry");
                        File f=new File(temp,name);check(f.getCanonicalPath().startsWith(temp.getCanonicalPath()+File.separator),"unsafe ZIP entry");
                        File parent=f.getParentFile();check(parent.isDirectory()||parent.mkdirs(),"entry parent");check(f.createNewFile(),"duplicate entry");
                        try(FileOutputStream out=new FileOutputStream(f)){total+=copy(in,out,Math.min(64L*1024*1024,UNPACKED-total));out.getFD().sync();}
                        in.closeEntry();
                    }
                }
                check(seen.size()==PACK_COUNT&&total==UNPACKED,"data coverage mismatch");
                for(String name:new String[]{"save","scratch"})check(new File(temp,name).mkdir(),"private directory setup");
                try(FileOutputStream f=new FileOutputStream(new File(temp,".cv27-ready"))){f.write(PACK_SHA.getBytes(StandardCharsets.US_ASCII));f.getFD().sync();}
                check(!root.exists()&&temp.renameTo(root),"staging publication failed");temp=null;
                stage("PASS: private data imported (126 master tables, 18 archives, 3 test assets)");
            }catch(Exception e){line("FAIL import: "+e.getMessage());}
            finally{if(zip!=null)zip.delete();if(temp!=null)removeOwn(temp);runOnUiThread(()->{busy=false;refresh();});}
        });
    }
    private static JSONObject obj(byte[] b)throws Exception{return new JSONObject(new String(b,StandardCharsets.UTF_8));}
    private static byte[] crypt(String key,byte[] bytes,boolean decrypt,String iv)throws Exception{
        byte[] k=Arrays.copyOf(key.getBytes(StandardCharsets.US_ASCII),16);
        Cipher c=Cipher.getInstance(iv==null?"AES/ECB/PKCS5Padding":"AES/CBC/PKCS5Padding");
        SecretKeySpec spec=new SecretKeySpec(k,"AES");
        if(iv==null)c.init(decrypt?Cipher.DECRYPT_MODE:Cipher.ENCRYPT_MODE,spec);
        else c.init(decrypt?Cipher.DECRYPT_MODE:Cipher.ENCRYPT_MODE,spec,new IvParameterSpec(iv.getBytes(StandardCharsets.US_ASCII)));
        return c.doFinal(bytes);
    }
    private static JSONObject login(String guest,String token,String uid)throws Exception{
        return new JSONObject().put("iN7buP2h",guest).put("iN7buP1i",token).put("h7eY3sAK",uid);
    }
    private static JSONObject wrap(JSONObject row)throws Exception{return new JSONObject().put("IKqx1Cn9",new JSONArray().put(row));}
    private JSONObject action(String group,String key,JSONObject body)throws Exception{
        byte[] nonce=new byte[4];random.nextBytes(nonce);
        JSONObject e=new JSONObject().put("F4q6i9xe",new JSONObject().put("Hhgi79M1",group).put("aV6cLn3v",hex(nonce)))
            .put("a3vSYuq2",new JSONObject().put("Kn51uR4Y",Base64.encodeToString(crypt(key,body.toString().getBytes(StandardCharsets.UTF_8),false,null),Base64.NO_WRAP)));
        JSONObject outer=obj(nativeRequest("POST","/bf/gme/action.php",e.toString().getBytes(StandardCharsets.UTF_8),200));
        check(!outer.has("b5PH6mZa")&&outer.has("a3vSYuq2"),"encrypted action returned error");
        return obj(crypt(key,Base64.decode(outer.getJSONObject("a3vSYuq2").getString("Kn51uR4Y"),Base64.DEFAULT),true,null));
    }
    private static int noticeMatches(Object value,String expected)throws Exception{
        int found=0;
        if(value instanceof JSONObject){
            JSONObject o=(JSONObject)value;
            if(o.has("xJNom6i0")&&o.has("jsRoN50z")){
                check(o.getString("xJNom6i0").equals("0")&&o.getString("jsRoN50z").equals(expected),"offline notice mismatch");found++;
            }
            for(Iterator<String> i=o.keys();i.hasNext();)found+=noticeMatches(o.get(i.next()),expected);
        }else if(value instanceof JSONArray){JSONArray a=(JSONArray)value;for(int i=0;i<a.length();i++)found+=noticeMatches(a.get(i),expected);}
        return found;
    }
    private void verifyInit(JSONObject response,String notice)throws Exception{
        check(response.getJSONArray("KeC10fuL").length()==169,"master version count mismatch");
        check(noticeMatches(response,notice)==1,"offline notice count mismatch");
        check(response.getJSONArray("IKqx1Cn9").length()==1,"login row count mismatch");
    }
    private static byte[] smallFile(File f)throws IOException{
        try(InputStream in=new FileInputStream(f);ByteArrayOutputStream out=new ByteArrayOutputStream()){copy(in,out,65536);return out.toByteArray();}
    }
    private void asset(String target,String file,int size,String expected)throws Exception{
        byte[] bytes=nativeRequest("GET",target,null,200);
        check(bytes.length==size&&hash(bytes).equals(expected),"asset bytes mismatch");
        File dir=new File(root,"scratch");check(nativePublish(dir.getAbsolutePath(),file,bytes,size)==0,"atomic asset publication failed");
        check(hashFile(new File(dir,file)).equals(expected),"published file mismatch");
    }
    private static long count(SQLiteDatabase db,String table){try(Cursor c=db.rawQuery("select count(*) from "+table,null)){c.moveToFirst();return c.getLong(0);}}
    private String databaseSnapshot()throws Exception{
        File dbFile=new File(root,"save/gme.sqlite");
        check(dbFile.isFile(),"native save missing");
        try(SQLiteDatabase db=SQLiteDatabase.openDatabase(dbFile.getAbsolutePath(),null,SQLiteDatabase.OPEN_READONLY)){
            try(Cursor c=db.rawQuery("PRAGMA integrity_check",null)){check(c.moveToFirst()&&c.getString(0).equals("ok")&&!c.moveToNext(),"SQLite integrity failed");}
            check(count(db,"gumi_live_users")==1&&count(db,"user_info")==1&&count(db,"user_units")==3,"guest/user/starter counts mismatch");
            MessageDigest d=MessageDigest.getInstance("SHA-256");
            String[] sql={"select id,gumi_user_id,username,level,exp,zel,karma,gems,tutorial_status,tutorial_end_flag from user_info order by id",
                "select user_unit_id,user_id,unit_id,unit_type_id,unit_lvl,exp,bb_lvl,sbb_lvl from user_units order by user_unit_id",
                "select * from user_decks order by user_id,deck_type,deck_num,member_type,disp_order",
                "select present_id,user_id,present_type,target_id,target_cnt,is_receipt from user_presents order by present_id"};
            for(String q:sql){d.update(q.getBytes(StandardCharsets.UTF_8));try(Cursor c=db.rawQuery(q,null)){while(c.moveToNext())for(int i=0;i<c.getColumnCount();i++){
                String s=c.isNull(i)?"<null>":c.getType(i)==Cursor.FIELD_TYPE_BLOB?hex(c.getBlob(i)):c.getString(i);
                byte[] v=s.getBytes(StandardCharsets.UTF_8);d.update(Integer.toString(v.length).getBytes(StandardCharsets.US_ASCII));d.update((byte)':');d.update(v);
            }}}
            return hex(d.digest());
        }
    }
    private void startTest(){
        if(busy||!loaded||!ready()||nativeState()!=0)return;
        busy=true;refresh();
        executor.execute(()->{
            try{
                stage("START: embedded server");
                check(nativeStart(root.getAbsolutePath())==0,"server already started or failed");
                long deadline=android.os.SystemClock.elapsedRealtime()+180000;
                while(nativeState()!=2){check(nativeState()<3&&android.os.SystemClock.elapsedRealtime()<deadline,"server failed or timed out");Thread.sleep(200);}
                stage("PASS: embedded native server READY");
                JSONObject outer=obj(nativeRequest("GET","/dls",null,200));
                JSONObject dls=obj(crypt(DLS_KEY,Base64.decode(outer.getString("SREE"),Base64.DEFAULT),true,DLS_IV));
                check(dls.getString("game").equals("bf-offline.invalid")&&dls.getString("resource").equals("bf-offline.invalid")&&dls.getString("gumilive").equals("bf-offline.invalid/"),"unexpected endpoint");
                stage("PASS: local DLS endpoint");
                JSONObject g=obj(nativeRequest("GET",GUEST,null,200));
                String guest=g.getString("game_user_id"),token=g.getString("token");
                check(g.getString("status").equals("successful")&&g.getString("status_no").equals("0")&&!guest.isEmpty()&&token.matches("[0-9a-f]{32}"),"guest response");
                stage("PASS: offline guest authentication");
                String notice=obj(smallFile(new File(root,"system/notice_info.json"))).getString("jsRoN50z");
                JSONObject init=action("MfZyu1q9",INIT_KEY,wrap(login(guest,token,"")));verifyInit(init,notice);
                String uid=init.getJSONArray("IKqx1Cn9").getJSONObject(0).getString("h7eY3sAK");
                SharedPreferences prefs=getPreferences(0);
                String previous=prefs.getString("snapshot",""),identity=prefs.getString("identity","");
                if(uid.isEmpty()){
                    check(previous.isEmpty()&&identity.isEmpty(),"prior save identity lost; no recreation");
                    stage("PASS: new-player Initialize");
                    JSONObject row=login(guest,token,"").put("B5JQyV8j","CV27Test");
                    action("uV6yH5MX",CREATE_KEY,wrap(row).put("9u45RGcV",new JSONArray().put(new JSONObject().put("Kn51uR4Y","1"))));
                    stage("PASS: encrypted CreateUser response");
                    init=action("MfZyu1q9",INIT_KEY,wrap(login(guest,token,"")));verifyInit(init,notice);
                    uid=init.getJSONArray("IKqx1Cn9").getJSONObject(0).getString("h7eY3sAK");
                }
                check(!uid.isEmpty(),"missing game user ID");
                stage("PASS: existing player Initialize + 169 master versions + offline notice");
                JSONObject info=action("cTZ3W2JG",USER_KEY,wrap(login(guest,token,uid)));
                check(info.length()==63&&noticeMatches(info,notice)==1,"UserInfo response mismatch");
                stage("PASS: encrypted UserInfo");
                asset("/content/wallpaper/title_logo20151028.jpg","wallpaper.bin",967326,WALL_SHA);
                asset("/content/home/home_new_btn_menu3.png","home.bin",4096,HOME_SHA);
                asset("/content/home_new_btn_menu3.png","alias.bin",4096,HOME_SHA);
                asset("/mst/Ver1002_B57MJYoF.dat","mst.bin",731352,MST_SHA);
                nativeRequest("GET","/content/not-present-cv27.png",null,503);
                stage("PASS: 4 byte-exact native downloads + missing asset rejected");
                String snapshot=databaseSnapshot(), id=hash((guest+"\n"+uid).getBytes(StandardCharsets.UTF_8));
                stage("PASS: SQLite integrity; one guest, one player, three starters");
                if(!previous.isEmpty()){
                    check(previous.equals(snapshot)&&identity.equals(id),"restart data changed");
                    stage("PASS: restart persistence (same identity, player, units, decks, presents)");
                }else{
                    check(prefs.edit().putString("snapshot",snapshot).putString("identity",id).commit(),"baseline commit failed");
                    stage("PASS: save baseline recorded");
                    line("For persistence: force-stop ONLY this test app, reopen, tap Run offline test again.");
                }
                stage("COMPLETE: offline diagnostic passed");
                line("Screenshot this report. This is not the original game Home.");
            }catch(Exception e){stage("FAIL: "+e.getClass().getSimpleName()+": "+e.getMessage());line("Stop here; screenshot the report. Do not clear data or retry uncertain writes.");}
            finally{runOnUiThread(()->{busy=false;importData.setEnabled(false);run.setEnabled(false);});}
        });
    }
}
