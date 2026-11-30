#!/usr/bin/env python3
"""CV32 co-resident worker and original startup, derived from exact CV31/CV27."""
import pathlib, subprocess, sys, shutil
here=pathlib.Path(__file__).resolve().parent
parent=here.parent
out=pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(parent/"cv30/prepare_startup.py"),str(out)],check=True)
def edit(file,old,new):
 p=out/file;s=p.read_text()
 assert s.count(old)==1,(file,old)
 p.write_text(s.replace(old,new))
def put(file,body):
 p=out/file
 assert not p.exists()
 p.write_text(body)
edit("AndroidManifest.xml",'package="org.bravefrontier.cv31startup" android:versionCode="31001" android:versionName="CV31.1"','package="org.bravefrontier.cv32worker" android:versionCode="32001" android:versionName="CV32.1"')
edit("AndroidManifest.xml","BF Offline CV31 Startup Test","BF Offline CV32 Integrated Startup")
edit("AndroidManifest.xml","    </application>",'''        <activity android:name="org.bravefrontier.cv29activity.WorkerEntry" android:exported="false" android:process=":engine" android:screenOrientation="portrait" android:configChanges="orientation|screenSize|keyboardHidden"/>
    </application>''')
edit("MainActivity.java","private Button importButton,runButton,engineButton;","private Button importButton,runButton,engineButton,dataButton;")
edit("MainActivity.java","CV31 — Original native startup test","CV32 — Original engine + embedded server")
edit("MainActivity.java","        engineButton=new Button(this);",'''        dataButton=new Button(this);dataButton.setText("Import CV27 private data ZIP");layout.addView(dataButton);
        dataButton.setOnClickListener(v->{
            try{PrivateInputs.requireOffline(this);Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("*/*");i.addCategory(Intent.CATEGORY_OPENABLE);startActivityForResult(i,32);}
            catch(Exception e){status.setText(PrivateInputs.error(e));}
        });
        engineButton=new Button(this);''')
edit("MainActivity.java","Launch original renderer once","Start local server + original renderer once")
edit("MainActivity.java",'startActivity(new Intent(this,EngineEntry.class));','PrivateInputs.check(LocalData.ready(this)&&!WorkerEntry.receipt(this).exists(),"worker data not ready or prior attempt exists");startActivity(new Intent(this,WorkerEntry.class));')
edit("MainActivity.java","        engineButton.setEnabled(!busy&&staged&&!PrivateInputs.receipt(this,true).exists());",'''        boolean attempted=WorkerEntry.receipt(this).exists()||PrivateInputs.receipt(this,true).exists();
        dataButton.setEnabled(!busy&&!attempted&&!LocalData.root(this).exists());
        engineButton.setEnabled(!busy&&staged&&LocalData.ready(this)&&!attempted);''')
edit("MainActivity.java",r'report.setText("ORIGINAL COCOS STARTUP ROUTE\n"+PrivateInputs.readReport(this,true)+exitEvidence());',r'report.setText("CO-RESIDENT SERVER\n"+WorkerEntry.read(this)+"\nORIGINAL COCOS STARTUP ROUTE\n"+PrivateInputs.readReport(this,true)+exitEvidence());')
edit("MainActivity.java","        if(request!=PICK||result!=RESULT_OK||data==null||data.getData()==null||busy)return;",'''        if(request==32&&result==RESULT_OK&&data!=null&&data.getData()!=null&&!busy){
            final android.net.Uri uri=data.getData();busy=true;status.setText("Verifying private data pack…");refresh();
            executor.execute(()->{
                String resultLine;
                try(InputStream in=getContentResolver().openInputStream(uri)){
                    PrivateInputs.check(in!=null,"cannot open data ZIP");
                    LocalData.stage(this,in);
                    resultLine="PASS: exact CV27 data staged in new CV32 sandbox.";
                }catch(Throwable e){resultLine="FAIL data import: "+PrivateInputs.error(e);}
                final String text=resultLine;runOnUiThread(()->{busy=false;status.setText(text);refresh();});
            });
            return;
        }
        if(request!=PICK||result!=RESULT_OK||data==null||data.getData()==null||busy)return;''')
edit("RuntimeSupport.java","    static Activity create(HostApplication a,ClassLoader parent,boolean engineMode)throws Exception{",'''    private static boolean prepared, constructed;
    static void prepareEngine(HostApplication a,ClassLoader parent)throws Exception{
        PrivateInputs.check(!prepared&&!constructed,"original engine already prepared");
        prepare(a,parent,true);
        prepared=true;
    }
    private static void prepare(HostApplication a,ClassLoader parent,boolean engineMode)throws Exception{''')
edit("RuntimeSupport.java",'        record("PASS: original initializer in Activity class loader");','''        record("PASS: original initializer in Activity class loader");
    }
    static Activity create(HostApplication a,ClassLoader parent,boolean engineMode)throws Exception{
        PrivateInputs.requireOffline(a);
        PrivateInputs.check(engineMode&&prepared&&!constructed&&a==app&&LocalWorker.ready(),"original Activity requires live same-process worker and prepared engine");
        constructed=true;
        record("PASS: original Activity and embedded worker share process pid="+android.os.Process.myPid()+"; worker READY");
        // Do not recreate the original class loader or native initializer.
''')
edit("RuntimeSupport.java","CV31 renderer result saved.","CV32 renderer result saved.")
put("LocalData.java",'''package org.bravefrontier.cv29activity;
import android.content.Context;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.zip.*;
/** Reuses CV27 exact pack identity and limits, never an installed player's save. */
final class LocalData {
    static final String SHA="8ad54dfaf30f4a6f59edbead0771ed13e5ff14d84d3857ce7888a1791039347c";
    static final long SIZE=9065535L, UNPACKED=141875017L;
    static final int COUNT=151;
    static File root(Context c){return new File(c.getFilesDir(),"cv32-local-root");}
    static boolean ready(Context c){return root(c).isDirectory()&&new File(root(c),".cv27-ready").isFile();}
    static void check(boolean b,String s)throws IOException{PrivateInputs.check(b,s);}
    static long copy(InputStream in,OutputStream out,long limit)throws IOException{
        byte[] b=new byte[65536];long total=0;
        for(int n;(n=in.read(b))!=-1;){total+=n;check(total<=limit,"pack size limit");out.write(b,0,n);}
        return total;
    }
    static boolean allowed(String p){
        if(p.isEmpty()||p.startsWith("/")||p.contains("\\\\")||p.contains(":"))return false;
        for(String part:p.split("/",-1))if(part.isEmpty()||part.equals(".")||part.equals(".."))return false;
        return p.equals("asset_name_index.tsv")||p.startsWith("mst/")||p.startsWith("archive/")||p.startsWith("system/")||p.startsWith("game_content/");
    }
    private static void remove(File f){if(f.isDirectory()){File[] children=f.listFiles();if(children!=null)for(File child:children)remove(child);}f.delete();}
    static void stage(Context c,InputStream in)throws Exception{
        PrivateInputs.requireOffline(c);File root=root(c);
        check(!root.exists()&&!WorkerEntry.receipt(c).exists()&&!PrivateInputs.receipt(c,true).exists(),"existing test data or attempt");
        check(c.getFilesDir().getUsableSpace()>UNPACKED+SIZE+64L*1024*1024,"need 220 MB free after original APK import");
        File zip=null,temp=null;
        try{
            zip=File.createTempFile("cv32-pack-",".zip",c.getCacheDir());
            try(FileOutputStream o=new FileOutputStream(zip)){check(copy(in,o,SIZE)==SIZE,"incorrect ZIP length");o.getFD().sync();}
            check(SHA.equals(PrivateInputs.sha(zip)),"incorrect ZIP hash");
            temp=new File(c.getFilesDir(),"cv32-stage-"+UUID.randomUUID());check(temp.mkdir(),"stage failed");
            Set<String> seen=new HashSet<>();long total=0;
            try(ZipInputStream z=new ZipInputStream(new BufferedInputStream(new FileInputStream(zip)))){
                for(ZipEntry e;(e=z.getNextEntry())!=null;){
                    String name=e.getName();check(!e.isDirectory()&&allowed(name)&&seen.add(name)&&seen.size()<=COUNT,"unexpected entry");
                    File f=new File(temp,name);check(f.getCanonicalPath().startsWith(temp.getCanonicalPath()+File.separator),"unsafe entry");
                    File p=f.getParentFile();check(p.isDirectory()||p.mkdirs(),"parent failed");check(f.createNewFile(),"duplicate entry");
                    try(FileOutputStream o=new FileOutputStream(f)){total+=copy(z,o,Math.min(64L*1024*1024,UNPACKED-total));o.getFD().sync();}
                    z.closeEntry();
                }
            }
            check(seen.size()==COUNT&&total==UNPACKED,"coverage mismatch");
            for(String n:new String[]{"save","scratch"})check(new File(temp,n).mkdir(),"private path setup");
            try(FileOutputStream o=new FileOutputStream(new File(temp,".cv27-ready"))){o.write(SHA.getBytes(StandardCharsets.US_ASCII));o.getFD().sync();}
            check(!root.exists()&&temp.renameTo(root),"publication failed");temp=null;
        }finally{if(zip!=null)zip.delete();if(temp!=null)remove(temp);}
    }
    static void requireFresh(Context c)throws Exception{
        File root=root(c).getCanonicalFile();
        check(ready(c)&&root.getParentFile().equals(c.getFilesDir().getCanonicalFile()),"not own private root");
        String[] files=new File(root,"save").list();check(files!=null&&files.length==0,"save root not fresh; do not overwrite");
        File marker=new File(root,".cv27-ready");
        check(marker.length()==64&&SHA.equals(new String(java.nio.file.Files.readAllBytes(marker.toPath()),StandardCharsets.US_ASCII)),"pack marker mismatch");
    }
}
''')
put("LocalWorker.java",'''package org.bravefrontier.cv29activity;
/** Existing CV14/CV19 native bridge, no sockets and no client transport replacement. */
final class LocalWorker {
    private static native int nativeCheck();
    private static native int nativeStart(String root);
    private static native int nativeState();
    private static native byte[] nativeDlsProbe() throws java.io.IOException;
    private static volatile boolean loaded;
    static void start(String root)throws Exception{
        System.loadLibrary("cv32worker");loaded=true;
        PrivateInputs.check(nativeCheck()==0,"ARM64 or ABI mismatch");
        PrivateInputs.check(nativeState()==0&&nativeStart(root)==0,"worker startup rejected");
    }
    static boolean ready(){return loaded&&nativeState()==2;}
    static int state(){return loaded?nativeState():-1;}
    static void proveDls()throws Exception{
        byte[] response=nativeDlsProbe();
        PrivateInputs.check(response!=null&&response.length>0&&response.length<65536,"DLS response size");
        org.json.JSONObject obj=new org.json.JSONObject(new String(response,java.nio.charset.StandardCharsets.UTF_8));
        PrivateInputs.check(!obj.getString("SREE").isEmpty(),"DLS response envelope missing");
    }
}
''')
put("WorkerEntry.java",'''package org.bravefrontier.cv29activity;
import android.app.Activity;
import android.content.*;
import android.os.*;
import android.widget.TextView;
import java.io.*;
import java.nio.charset.StandardCharsets;
/** Prepare actual original loader first, then bring worker READY in this exact process. */
public final class WorkerEntry extends Activity {
    private TextView view;
    private volatile boolean foreground;
    private boolean launched;
    static File receipt(Context c){return new File(c.getFilesDir(),"worker-receipt.txt");}
    static String read(Context c){
        File f=receipt(c);
        if(!f.isFile())return "No worker trial yet.";
        try{if(f.length()>65536)return "Report limit";return new String(java.nio.file.Files.readAllBytes(f.toPath()),StandardCharsets.UTF_8);}
        catch(IOException e){return "Worker report unavailable";}
    }
    private synchronized void log(String s)throws IOException{
        try(FileOutputStream o=new FileOutputStream(receipt(this),true)){o.write((s+"\\n").getBytes(StandardCharsets.UTF_8));o.getFD().sync();}
        runOnUiThread(()->{if(!isDestroyed())view.setText(read(this));});
    }
    @Override protected void onCreate(Bundle b){
        super.onCreate(b);view=new TextView(this);view.setTextIsSelectable(true);view.setText("Preparing original native engine and local server. Stay in foreground.");setContentView(view);
        try{
            PrivateInputs.requireOffline(this);
            PrivateInputs.check(android.app.Application.getProcessName().equals(getPackageName()+":engine"),"wrong process");
            LocalData.requireFresh(this);
            PrivateInputs.check(receipt(this).createNewFile(),"worker already attempted");
            log("START: CV32 original + worker process pid="+android.os.Process.myPid());
            // Preserve actual original library load order observed in CV28.
            RuntimeSupport.prepareEngine(HostApplication.current,getClassLoader());
            log("PASS: exact original client initializer before embedded worker");
            new Thread(()->runWorker(),"cv32-worker-start").start();
        }catch(Throwable e){try{log("FAIL preparation: "+PrivateInputs.error(e));}catch(IOException ignored){}}
    }
    @Override protected void onResume(){super.onResume();foreground=true;}
    @Override protected void onPause(){foreground=false;super.onPause();}
    private void runWorker(){
        try{
            LocalWorker.start(LocalData.root(this).getCanonicalPath());
            long deadline=SystemClock.elapsedRealtime()+180000;
            while(!LocalWorker.ready()){
                PrivateInputs.check(LocalWorker.state()<3&&SystemClock.elapsedRealtime()<deadline,"worker failed or timed out");
                Thread.sleep(200);
            }
            log("PASS: real embedded native worker READY");
            LocalWorker.proveDls();
            log("PASS: same-process local DLS response envelope (host probe, not original client request)");
            runOnUiThread(()->{
                try{
                    PrivateInputs.requireOffline(this);
                    PrivateInputs.check(foreground&&!isFinishing()&&!isDestroyed()&&!launched,"foreground lost; preserve result");
                    PrivateInputs.check(LocalWorker.ready(),"worker no longer ready");
                    launched=true;
                    log("START: actual original Activity with co-resident worker; original transport not connected");
                    startActivity(new Intent(this,EngineEntry.class));finish();
                }catch(Throwable e){try{log("FAIL Activity admission: "+PrivateInputs.error(e));}catch(IOException ignored){}}
            });
        }catch(Throwable e){try{log("FAIL worker: "+PrivateInputs.error(e));}catch(IOException ignored){}}
    }
}
''')
put("worker.cpp",'''#include <jni.h>
#include <thread>
#include <mutex>
#include <string>
#include "cv19/worker_transport.hpp"
static bf::cv19::WorkerTransport worker(&bf_dispatch_v1);
static JavaVM* vm=nullptr;
static std::mutex lock;
static bool started=false;
static bf_slice sl(const std::string& s){return {s.data(),s.size()};}
static void fail(JNIEnv* env,const char* m){
    if(env->ExceptionCheck())return;
    jclass c=env->FindClass("java/io/IOException");
    if(c)env->ThrowNew(c,m);
}
extern "C" JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* v,void*){
    JNIEnv* e=nullptr;
    if(v->GetEnv(reinterpret_cast<void**>(&e),JNI_VERSION_1_6)!=JNI_OK||!e)return JNI_ERR;
    vm=v;return JNI_VERSION_1_6;
}
extern "C" JNIEXPORT jint JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeCheck(JNIEnv* e,jclass){
    JavaVM* current=nullptr;
#if defined(__aarch64__)
    return e->GetJavaVM(&current)==JNI_OK&&current==vm&&bf_bridge_version()==1?0:1;
#else
    (void)e;(void)current;return 2;
#endif
}
extern "C" JNIEXPORT jint JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeState(JNIEnv*,jclass){return bf_state_v1();}
extern "C" JNIEXPORT jint JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeStart(JNIEnv* e,jclass,jstring root){
    if(!root)return 1;
    const char* p=e->GetStringUTFChars(root,nullptr);
    if(!p)return 1;
    std::string path;
    try{path=p;}catch(...){e->ReleaseStringUTFChars(root,p);return 2;}
    e->ReleaseStringUTFChars(root,p);
    try{
        std::lock_guard<std::mutex> guard(lock);
        if(started||bf_state_v1()!=0||path.empty()||path.front()!='/')return 3;
        std::thread([path]{bf_run_v1(sl(path));}).detach();started=true;return 0;
    }catch(...){return 4;}
}
extern "C" JNIEXPORT jbyteArray JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeDlsProbe(JNIEnv* e,jclass){
    try{
        const std::string method="GET",target="/dls",empty="";
        bf_request_v1 req{sl(method),sl(target),sl(empty),nullptr,0};
        auto reply=worker.request(req,std::chrono::seconds(90));
        if(reply.outcome!=bf::cv19::Outcome::reply||reply.http_status!=200||reply.body.empty()||reply.body.size()>=65536){
            fail(e,"Local DLS rejected or uncertain; no retry");return nullptr;
        }
        auto n=static_cast<jsize>(reply.body.size());
        jbyteArray out=e->NewByteArray(n);
        if(out)e->SetByteArrayRegion(out,0,n,reinterpret_cast<const jbyte*>(reply.body.data()));
        return out;
    }catch(...){fail(e,"Local DLS failed");return nullptr;}
}
''')
# exact existing public headers + private source not needed for compilation.
for directory,name in [("cv14","bridge.h"),("cv19","worker_transport.hpp")]:
 p=out/directory;p.mkdir()
 shutil.copyfile(parent/directory/name,p/name)
p=out/"build.sh";s=p.read_text()
s=s.replace("org.bravefrontier.cv31startup","org.bravefrontier.cv32worker").replace("BF_CV31_Original_Startup_Test.apk","BF_CV32_Integrated_Startup_Test.apk").replace("CV31 Independent Startup Diagnostic","CV32 Independent Integrated Startup")
s=s.replace('out="$(realpath -m "$1")"','bundle="$(realpath "$2")"\nout="$(realpath -m "$1")"')
anchor='"$bt/aapt2" link'
assert s.count(anchor)==1
s=s.replace(anchor,'''(cd "$bundle";sha256sum -c SHA256SUMS)
echo '20f856501929eb27aa7a5832defaf67dba0919a36a4e1c65a995774e22525d6f  libofflinemod.so' | (cd "$bundle";sha256sum -c -)
echo '572ef6335e09b7b64548d8d2afba22daa745fa41a58caa4c8fb7488830db56ab  libbfbridge.so' | (cd "$bundle";sha256sum -c -)
echo '0c52cfab2df0d957d8b346a2bdc5ae8d71feca2591924d77e1cd724d5bf74352  libc++_shared.so' | (cd "$bundle";sha256sum -c -)
echo '259e2f3d9f503621bb53072e99df58d0c26f9c30035959fc036adaf2fe32ece8  worker_transport.hpp' | (cd "$here/cv19";sha256sum -c -)
cp "$bundle"/{libofflinemod.so,libbfbridge.so,libc++_shared.so} "$out/lib/arm64-v8a/"
"$ndk/bin/aarch64-linux-android30-clang++" -shared -fPIC -fvisibility=hidden -std=c++17 -O2 -Wall -Wextra -Werror -Wl,-z,defs,-z,max-page-size=16384 -L"$bundle" -Wl,-rpath-link,"$bundle" "$here/worker.cpp" -lbfbridge -o "$out/lib/arm64-v8a/libcv32worker.so"
mkdir -p "$out/assets/notices"
cp "$bundle"/{LICENSE,source-pins.txt,CV05_compile_candidate.zip,upstream-changes.patch,cv08-capture.patch,cv09-tuning.patch,cv10-reflection.patch,bridge.cpp,bridge.h,embedded.hpp,native-conversion-compile.yml,cv14-native-bridge.yml} "$out/assets/notices/"
cp -a "$bundle/dependency-notices" "$out/assets/notices/"
cp "$here/worker.cpp" "$out/assets/source/"
cp -a "$here/cv14" "$here/cv19" "$out/assets/source/"
'''+anchor)
old="assert [n for n in z.namelist() if n.startswith('lib/') and n.endswith('.so')]==['lib/arm64-v8a/libcv29marker.so']"
assert s.count(old)==1
s=s.replace(old,'''assert {n for n in z.namelist() if n.startswith('lib/') and n.endswith('.so')}=={'lib/arm64-v8a/'+n for n in ['libcv29marker.so','libcv32worker.so','libbfbridge.so','libofflinemod.so','libc++_shared.so']}
 assert not any(n.startswith('assets/game_content/') for n in z.namelist())
 import hashlib
 pins={'libofflinemod.so':'20f856501929eb27aa7a5832defaf67dba0919a36a4e1c65a995774e22525d6f','libbfbridge.so':'572ef6335e09b7b64548d8d2afba22daa745fa41a58caa4c8fb7488830db56ab','libc++_shared.so':'0c52cfab2df0d957d8b346a2bdc5ae8d71feca2591924d77e1cd724d5bf74352'}
 for n,h in pins.items():assert hashlib.sha256(z.read('lib/arm64-v8a/'+n)).hexdigest()==h,n''')
s=s.replace("Only independent host/adapter classes and ARM64 marker packaged. No original game bytes or superclass stub dex.","Independent host/adapter and pinned community worker; no original game bytes or executable stubs.")
s=s.replace("Signed independent original Activity diagnostic only; original input imported privately on tablet. No original Activity runtime proof yet.","Signed CV32 co-resident startup candidate; device execution and original transport not established.")
p.write_text(s)
print("CV32 source generated; separate host, pinned native worker, no original binaries or data bundled.")
