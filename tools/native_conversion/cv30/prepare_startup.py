#!/usr/bin/env python3
"""CV31: original application context and original SDK compatibility, separate host."""
import pathlib, subprocess, sys
out=pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(pathlib.Path(__file__).resolve().parent/"prepare.py"),str(out)],check=True)
def edit(file,old,new):
 p=out/file;s=p.read_text()
 assert s.count(old)==1,(file,old)
 p.write_text(s.replace(old,new))
edit("AndroidManifest.xml",'package="org.bravefrontier.cv30renderer" android:versionCode="30001" android:versionName="CV30.1"','package="org.bravefrontier.cv31startup" android:versionCode="31001" android:versionName="CV31.1"')
# Match exact original V25 target SDK 30 for legacy framework behavior. No permissions.
edit("AndroidManifest.xml",'android:targetSdkVersion="34"','android:targetSdkVersion="30"')
edit("AndroidManifest.xml","BF Offline CV30 Renderer Test","BF Offline CV31 Startup Test")
edit("MainActivity.java","CV30 — Original native renderer test","CV31 — Original native startup test")
edit("MainActivity.java",r'report.setText("ORIGINAL COCOS RENDERER ROUTE\n"+PrivateInputs.readReport(this,true));',r'report.setText("ORIGINAL COCOS STARTUP ROUTE\n"+PrivateInputs.readReport(this,true)+exitEvidence());')
edit("MainActivity.java","    @Override protected void onActivityResult",'''    private String exitEvidence(){
        java.io.File receipt=PrivateInputs.receipt(this,true);
        if(!receipt.exists())return "";
        android.app.ActivityManager am=getSystemService(android.app.ActivityManager.class);
        if(am==null)return "";
        StringBuilder report=new StringBuilder("\\nOWN ENGINE PROCESS EXIT HISTORY\\n");
        try{
            for(android.app.ApplicationExitInfo e:am.getHistoricalProcessExitReasons(getPackageName(),0,12)){
                if(!e.getProcessName().equals(getPackageName()+":engine"))continue;
                report.append("reason=").append(e.getReason()).append(" status=").append(e.getStatus())
                  .append(" timestamp=").append(e.getTimestamp()).append("\\n");
            }
        }catch(RuntimeException ex){report.append("Exit history unavailable: ").append(ex.getClass().getSimpleName()).append("\\n");}
        return report.toString();
    }
    @Override protected void onActivityResult''')
edit("RuntimeSupport.java",'jni.getMethod("initialize",cocos).invoke(null,a);','''jni.getMethod("initialize",cocos).invoke(null,a);
            // The original launcher assigns its actual Application context in onCreate.
            // Engine-only route omits that assignment. Bind only the real host context;
            // no synthetic BraveFrontier Activity, signer, package, identity or service.
            Context actual=a.getApplicationContext();
            PrivateInputs.check(actual==app&&actual.getPackageName().equals(a.getPackageName()),"host application context mismatch");
            java.lang.reflect.Field contextField=originalClass.getDeclaredField("context");
            PrivateInputs.check(contextField.getType()==Context.class&&java.lang.reflect.Modifier.isStatic(contextField.getModifiers()),"unexpected original context field");
            contextField.setAccessible(true);
            Object previous=contextField.get(null);
            PrivateInputs.check(previous==null||previous==actual,"unexpected pre-existing context");
            contextField.set(null,actual);
            PrivateInputs.check(originalClass.getMethod("getAppContext").invoke(null)==actual,"original application context did not bind");
            record("PASS: original application context bound to real private offline host");
            Object writable=jni.getMethod("getWritablePath").invoke(null);
            File hostFiles=actual.getFilesDir().getCanonicalFile();
            File actualFiles=new File((String)writable).getCanonicalFile();
            PrivateInputs.check(hostFiles.equals(actualFiles)&&hostFiles.isDirectory()&&hostFiles.canWrite(),"original writable path not private host");
            record("PASS: original JNI writable path resolves to own private files");
            // The legacy launcher singleton is not fabricated in this engine-only route.
            Object launcher=originalClass.getMethod("getActivity").invoke(null);
            PrivateInputs.check(launcher==null,"unexpected original launcher singleton");
            record("NOTE: original full launcher singleton absent; no fake service or identity");''')
edit("RuntimeSupport.java",'public static void paused(){resumed=false;++epoch;record("PASS: original onPause returned");}','''public static void paused(){resumed=false;++epoch;record("PASS: original onPause returned; selected="+selected+" nativeInitReturned="+initReturned+" nativeRenderReturned="+firstFrameReturned+" copyAttempts="+attempts); }''')
edit("RuntimeSupport.java",'resumed=true;attempts=0;deadline=android.os.SystemClock.uptimeMillis()+20000;','resumed=true;attempts=0;deadline=android.os.SystemClock.uptimeMillis()+30000;')
edit("RuntimeSupport.java",'attempts>=40','attempts>=60')
edit("RuntimeSupport.java",'CV30 renderer result saved.','CV31 renderer result saved.')
p=out/"build.sh";s=p.read_text().replace("org.bravefrontier.cv30renderer","org.bravefrontier.cv31startup").replace("BF_CV30_Original_Renderer_Test.apk","BF_CV31_Original_Startup_Test.apk").replace("CV30 Independent Renderer Diagnostic","CV31 Independent Startup Diagnostic")
s=s.replace('grep -F "native-code:', 'grep -F "targetSdkVersion:\\x2730\\x27" "$out/delivery/badging.txt"\ngrep -F "native-code:'.replace('\\x27',"'"))
p.write_text(s)
print("CV31 separate startup generated; original V25 target 30, no permissions, real host context only.")
