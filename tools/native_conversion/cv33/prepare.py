#!/usr/bin/env python3
"""CV33 retains the accepted CV32 engine/worker and adds scene/crash recovery."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(here.parent/"cv32/prepare.py"),str(out)],check=True)
def edit(file,old,new):
 p=out/file;s=p.read_text()
 assert s.count(old)==1,(file,old)
 p.write_text(s.replace(old,new))
def put(file,s):
 p=out/file
 assert not p.exists()
 p.write_text(s)
edit("AndroidManifest.xml",'package="org.bravefrontier.cv32worker" android:versionCode="32001" android:versionName="CV32.1"','package="org.bravefrontier.cv33scene" android:versionCode="33001" android:versionName="CV33.1"')
edit("AndroidManifest.xml","BF Offline CV32 Integrated Startup","BF Offline CV33 Native Scene")
edit("MainActivity.java","CV32 — Original engine + embedded server","CV33 — Original native scene")
edit("MainActivity.java","private Button importButton,runButton,engineButton,dataButton;","private Button importButton,runButton,engineButton,dataButton,sceneButton,crashButton;")
edit("MainActivity.java","        ScrollView scroll=new ScrollView(this);",'''        sceneButton=new Button(this);sceneButton.setText("View saved original scene");layout.addView(sceneButton);
        sceneButton.setOnClickListener(v->showScene());
        crashButton=new Button(this);crashButton.setText("Read own native crash stack");layout.addView(crashButton);
        crashButton.setOnClickListener(v->readCrash());
        ScrollView scroll=new ScrollView(this);''')
edit("MainActivity.java",'        engineButton.setEnabled(!busy&&staged&&LocalData.ready(this)&&!attempted);','''        engineButton.setEnabled(!busy&&staged&&LocalData.ready(this)&&!attempted);
        sceneButton.setEnabled(SceneEvidence.file(this,0).isFile());
        crashButton.setEnabled(!busy&&attempted);''')
edit("MainActivity.java",r'+"\nORIGINAL COCOS STARTUP ROUTE\n"+PrivateInputs.readReport(this,true)+exitEvidence()',r'+"\nORIGINAL COCOS STARTUP ROUTE\n"+PrivateInputs.readReport(this,true)+exitEvidence()+"\n"+SceneEvidence.readCrashSummary(this)')
edit("MainActivity.java",'.append(" timestamp=").append(e.getTimestamp())','.append(" pid=").append(e.getPid()).append(" timestamp=").append(e.getTimestamp())')
edit("MainActivity.java","    private String exitEvidence(){",'''    private void showScene(){
        final java.util.ArrayList<java.io.File> files=new java.util.ArrayList<>();
        for(int i=0;i<3;i++){java.io.File f=SceneEvidence.file(this,i);if(f.isFile())files.add(f);}
        if(files.isEmpty()){status.setText("No original surface snapshot saved");return;}
        String[] labels=new String[files.size()];
        for(int i=0;i<labels.length;i++)labels[i]="Original surface sample "+(i+1);
        new android.app.AlertDialog.Builder(this).setTitle("Actual original surface captures")
          .setItems(labels,(dialog,index)->{
            java.io.File f=files.get(index);
            if(f.length()>2*1024*1024)return;
            android.graphics.BitmapFactory.Options opt=new android.graphics.BitmapFactory.Options();opt.inJustDecodeBounds=true;
            android.graphics.BitmapFactory.decodeFile(f.getPath(),opt);
            if(opt.outWidth<=0||opt.outHeight<=0||opt.outWidth>720||opt.outHeight>720)return;
            android.graphics.Bitmap b=android.graphics.BitmapFactory.decodeFile(f.getPath());
            if(b==null)return;
            ImageView image=new ImageView(this);image.setAdjustViewBounds(true);image.setImageBitmap(b);
            android.app.AlertDialog shown=new android.app.AlertDialog.Builder(this).setTitle(labels[index]).setView(image).setPositiveButton("Close",null).create();
            shown.setOnDismissListener(x->{image.setImageDrawable(null);b.recycle();});shown.show();
          }).setNegativeButton("Close",null).show();
    }
    private void readCrash(){
        if(busy)return;
        busy=true;refresh();status.setText("Reading own engine crash record…");
        executor.execute(()->{
            String result=SceneEvidence.collectCrash(this);
            runOnUiThread(()->{busy=false;refresh();status.setText(result);});
        });
    }
    private String exitEvidence(){''')
edit("WorkerEntry.java",'            log("START: CV32 original + worker process pid="+android.os.Process.myPid());','''            SceneEvidence.markStart(this);
            log("START: CV33 original + worker process pid="+android.os.Process.myPid());''')
edit("RuntimeSupport.java","    private static int epoch, attempts;","    private static int epoch, attempts, captured;\\n    private static boolean renderProven;".replace("\\n","\n"))
edit("RuntimeSupport.java",'            finished=true;record("INCOMPLETE: frame deadline; selected="+selected+" nativeInitReturned="+initReturned+" nativeRenderReturned="+firstFrameReturned+" copyAttempts="+attempts);return;','''            finished=true;record((renderProven?"COMPLETE: bounded scene sampling ended":"INCOMPLETE: frame deadline")+"; selected="+selected+" nativeInitReturned="+initReturned+" nativeRenderReturned="+firstFrameReturned+" copyAttempts="+attempts+" savedFrames="+captured);return;''')
edit("RuntimeSupport.java","        Bitmap b=Bitmap.createBitmap(64,64,Bitmap.Config.ARGB_8888);",'''        // Preserve the original aspect ratio, no artificial draw or replacement scene.
        double scale=Math.min(1.0,720.0/Math.max(s.getWidth(),s.getHeight()));
        int bw=Math.max(1,(int)Math.round(s.getWidth()*scale)), bh=Math.max(1,(int)Math.round(s.getHeight()*scale));
        Bitmap b=Bitmap.createBitmap(bw,bh,Bitmap.Config.ARGB_8888);''')
edit("RuntimeSupport.java",'''                    int[] px=new int[4096];b.getPixels(px,0,64,0,0,64,64);
                    int different=0;for(int pixel:px)if(pixel!=px[0])different++;
                    record("PASS: real surface buffer copied; nonuniform pixels="+different+"/4096");
                    if(selected&&initReturned&&firstFrameReturned){
                        finished=true;
                        record("COMPLETE: original renderer callback and actual surface buffer evidence; Home and gameplay NOT established");
                        Toast.makeText(a,"CV32 renderer result saved. Screenshot then Back.",Toast.LENGTH_LONG).show();
                    }else{again(a,ticket);}''','''                    int[] px=new int[bw*bh];b.getPixels(px,0,bw,0,0,bw,bh);
                    int different=0;for(int pixel:px)if(pixel!=px[0])different++;
                    if(selected&&initReturned&&firstFrameReturned){
                        if(!renderProven){
                            renderProven=true;
                            record("PASS: real original surface copied; nonuniform pixels="+different+"/"+px.length);
                            record("COMPLETE: original renderer evidence; Home and gameplay not established");
                        }
                        // Copy at most three actual frames, spaced out to expose scene progression.
                        // Persist before recycling; bounded <=720px edge and three local files.
                        try{
                            SceneEvidence.save(a,captured,b);
                            record("PASS: original scene sample "+(captured+1)+" saved "+bw+"x"+bh+" nonuniform="+different+"/"+px.length);
                            captured++;
                        }catch(IOException e){record("NOTE: scene save failed: "+e.getClass().getSimpleName());}
                        if(captured>=3){finished=true;return;}
                        main.postDelayed(()->observe(a,ticket),captured==1?1500:5000);
                    }else{again(a,ticket);}''')
# Preserve original callback behavior; sparse progress markers only.
edit("adapter/org/bravefrontier/cv29adapter/ObservedRenderer.java",'        if(returnedFrames==60)RuntimeSupport.record("PASS: 60 original frame callbacks returned");','''        if(returnedFrames==60||returnedFrames==300||returnedFrames==600)
            RuntimeSupport.record("PASS: "+returnedFrames+" original frame callbacks returned");''')
edit("adapter/org/bravefrontier/cv29adapter/EngineActivity.java",'    @Override public void onPause(){try{super.onPause();}','    @Override public void onPause(){RuntimeSupport.record("START: original onPause");try{super.onPause();}')
edit("adapter/org/bravefrontier/cv29adapter/EngineActivity.java",'    @Override public void onResume(){','''    @Override protected void onStop(){RuntimeSupport.record("START: original onStop");super.onStop();RuntimeSupport.record("PASS: original onStop returned");}
    @Override protected void onDestroy(){RuntimeSupport.record("START: original onDestroy");super.onDestroy();RuntimeSupport.record("PASS: original onDestroy returned");}
    @Override public void onResume(){''')
put("SceneEvidence.java",'''package org.bravefrontier.cv29activity;
import android.app.*;
import android.content.Context;
import android.graphics.Bitmap;
import android.util.AtomicFile;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
/** Stores only original surface samples and sanitized own-process crash summaries. */
final class SceneEvidence {
    static File file(Context c,int n){
        if(n<0||n>=3)throw new IllegalArgumentException("sample");
        return new File(c.getFilesDir(),"original-scene-"+n+".png");
    }
    static void save(Context c,int n,Bitmap b)throws IOException{
        if(b.getWidth()>720||b.getHeight()>720||b.getWidth()<1||b.getHeight()<1)throw new IOException("frame size");
        File target=file(c,n);
        if(target.exists())throw new IOException("preserve existing sample");
        AtomicFile a=new AtomicFile(target);FileOutputStream o=null;
        try{o=a.startWrite();if(!b.compress(Bitmap.CompressFormat.PNG,100,o))throw new IOException("encode failed");o.getFD().sync();a.finishWrite(o);o=null;}
        finally{if(o!=null)a.failWrite(o);}
    }
    static void markStart(Context c)throws IOException{
        File f=new File(c.getFilesDir(),"cv33-process.txt");
        if(!f.createNewFile())throw new IOException("prior process");
        try(FileOutputStream o=new FileOutputStream(f)){o.write((android.os.Process.myPid()+" "+System.currentTimeMillis()).getBytes(StandardCharsets.US_ASCII));o.getFD().sync();}
    }
    static File summary(Context c){return new File(c.getFilesDir(),"native-crash-summary.txt");}
    static String readCrashSummary(Context c){
        File f=summary(c);
        if(!f.isFile()||f.length()>16384)return "";
        try{return new String(java.nio.file.Files.readAllBytes(f.toPath()),StandardCharsets.UTF_8);}
        catch(IOException e){return "Crash summary unavailable";}
    }
    static String collectCrash(Context c){
        try{
            PrivateInputs.requireOffline(c);
            File marker=new File(c.getFilesDir(),"cv33-process.txt");
            if(!marker.isFile()||marker.length()>64)return "No engine process marker";
            String[] ids=new String(java.nio.file.Files.readAllBytes(marker.toPath()),StandardCharsets.US_ASCII).split(" ");
            if(ids.length!=2)return "Invalid engine marker";
            int pid=Integer.parseInt(ids[0]);long started=Long.parseLong(ids[1]);
            ActivityManager manager=c.getSystemService(ActivityManager.class);
            if(manager==null)return "Exit history unavailable";
            for(ApplicationExitInfo e:manager.getHistoricalProcessExitReasons(c.getPackageName(),pid,8)){
                if(e.getPid()!=pid||e.getTimestamp()<started||!e.getProcessName().equals(c.getPackageName()+":engine"))continue;
                if(e.getReason()!=ApplicationExitInfo.REASON_CRASH_NATIVE)return "Own engine exit is not recorded as native crash (reason "+e.getReason()+")";
                if(android.os.Build.VERSION.SDK_INT<31)return "Native trace requires Android 12 or newer";
                String report;
                try(InputStream in=e.getTraceInputStream()){
                    if(in==null)return "Android did not retain the native stack";
                    report=CrashStack.read(in,pid);
                }
                String text="OWN NATIVE CRASH (sanitized) pid="+pid+" status="+e.getStatus()+"\\n"+report;
                AtomicFile a=new AtomicFile(summary(c));FileOutputStream o=null;
                try{o=a.startWrite();o.write(text.getBytes(StandardCharsets.UTF_8));o.getFD().sync();a.finishWrite(o);o=null;}
                finally{if(o!=null)a.failWrite(o);}
                return "Native stack saved at bottom of report";
            }
            return "No matching engine exit recorded";
        }catch(Exception e){return "Native stack unavailable: "+e.getClass().getSimpleName();}
    }
}
''')
put("CrashStack.java",'''package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
/** Minimal bounded wire reader for AOSP tombstone fields (pid/tid/threads/current_backtrace).
 * Schema reference: https://android.googlesource.com/platform/system/core/+/a6e1ac8efec06f24916d829bb60b0c81758ef64d/debuggerd/proto/tombstone.proto
 * No raw registers, memory, log messages, absolute addresses or full paths are retained.
 */
final class CrashStack {
    static final int CAP=16*1024*1024;
    static final class Wire {
        final byte[] data;int p;final int end;
        Wire(byte[] data,int p,int end){this.data=data;this.p=p;this.end=end;}
        boolean more(){return p<end;}
        long var()throws IOException{
            long n=0;
            for(int i=0;i<10;i++){
                if(p>=end)throw new EOFException("varint");
                int v=data[p++]&255;
                if(i==9&&(v&254)!=0)throw new IOException("varint overflow");
                n|=(long)(v&127)<<(7*i);
                if((v&128)==0)return n;
            }
            throw new IOException("varint");
        }
        int tag()throws IOException{long t=var();if(t<=0||t>Integer.MAX_VALUE||(t>>>3)==0)throw new IOException("tag");return (int)t;}
        void advance(long count)throws IOException{if(count<0||count>end-p)throw new EOFException("length");p+=(int)count;}
        Wire block()throws IOException{long len=var();int begin=p;advance(len);return new Wire(data,begin,p);}
        String string()throws IOException{Wire w=block();if(w.end-w.p>2048)return "";return new String(data,w.p,w.end-w.p,StandardCharsets.UTF_8);}
        void skip(int t)throws IOException{
            switch(t&7){case 0:var();break;case 1:advance(8);break;case 2:advance(var());break;case 5:advance(4);break;default:throw new IOException("wire type");}
        }
    }
    static String module(String path){
        int k=path.lastIndexOf('/');
        String name=path.substring(k+1);
        if(name.matches("[A-Za-z0-9_.+-]{1,100}\\\\.so(?:\\\\.[0-9]+)?"))return name;
        if(name.equals("source.apk"))return name;
        return "<other>";
    }
    static String frame(Wire w)throws IOException{
        long pc=0;boolean hasPc=false;String path="";
        while(w.more()){
            int t=w.tag();
            if(t==8){pc=w.var();hasPc=true;}else if(t==50)path=w.string();else w.skip(t);
        }
        // Relative PC only; never the actual virtual address.
        return module(path)+" rel_pc="+(hasPc?"0x"+Long.toUnsignedString(pc,16):"unknown");
    }
    static ArrayList<String> thread(Wire w,int expected)throws IOException{
        int id=0;ArrayList<String> frames=new ArrayList<>();
        while(w.more()){
            int t=w.tag();
            if(t==8)id=(int)w.var();else if(t==34){Wire f=w.block();if(frames.size()<24)frames.add(frame(f));}
            else w.skip(t);
        }
        if(id!=expected)throw new IOException("thread id mismatch");
        return frames;
    }
    static String read(InputStream in,int expectedPid)throws IOException{
        ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] b=new byte[8192];
        for(int n;(n=in.read(b))!=-1;){if(n==0)throw new IOException("empty read");if(n>CAP-out.size())throw new IOException("trace exceeds cap");out.write(b,0,n);}
        byte[] raw=out.toByteArray();Wire w=new Wire(raw,0,raw.length);
        int pid=0,tid=0;
        while(w.more()){int t=w.tag();if(t==40)pid=(int)w.var();else if(t==48)tid=(int)w.var();else w.skip(t);}
        if(pid<=0||pid!=expectedPid||tid<=0)throw new IOException("pid or tid mismatch");
        w=new Wire(raw,0,raw.length);ArrayList<String> frames=null;
        while(w.more()){
            int t=w.tag();
            if(t!=130){w.skip(t);continue;}
            Wire entry=w.block(),body=null;int key=0;
            while(entry.more()){int v=entry.tag();if(v==8)key=(int)entry.var();else if(v==18)body=entry.block();else entry.skip(v);}
            if(key==tid&&body!=null){if(frames!=null)throw new IOException("duplicate crash thread");frames=thread(body,tid);}
        }
        if(frames==null||frames.isEmpty())throw new IOException("no crashing-thread frames");
        StringBuilder text=new StringBuilder("crashing tid="+tid+"\\n");
        for(int i=0;i<frames.size();i++)text.append("#").append(i).append(" ").append(frames.get(i)).append("\\n");
        return text.toString();
    }
}
''')
p=out/"build.sh";s=p.read_text().replace("org.bravefrontier.cv32worker","org.bravefrontier.cv33scene").replace("BF_CV32_Integrated_Startup_Test.apk","BF_CV33_Native_Scene_Test.apk").replace("CV32 Independent Integrated Startup","CV33 Independent Native Scene").replace("Signed CV32 co-resident startup candidate; device execution and original transport not established.","Signed CV33 scene/crash candidate; original routing and stability pending.")
p.write_text(s)
print("CV33 original engine and worker unchanged; bounded real scene and own crash summary added.")
