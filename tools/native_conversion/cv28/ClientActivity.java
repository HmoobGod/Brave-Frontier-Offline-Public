package org.bravefrontier.cv28client;

import android.app.Activity;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.widget.*;
import dalvik.system.DexClassLoader;
import java.io.*;
import java.lang.reflect.Method;

public final class ClientActivity extends Activity {
    private TextView report;
    private static ClassLoader retainedLoader;
    private static native int nativeBridgeCheck();
    @Override public void onCreate(Bundle b){
        super.onCreate(b);
        ScrollView scroll=new ScrollView(this);report=new TextView(this);report.setTextSize(16);report.setPadding(16,16,16,16);report.setTextIsSelectable(true);scroll.addView(report);setContentView(scroll);
        report.setText("CV28 original client test\n");
        new Handler(Looper.getMainLooper()).post(()->runOnce());
    }
    private void line(String s)throws IOException{PrivateInputs.stage(this,s);report.append(s+"\n");}
    private static boolean mapped(File f)throws Exception{
        String path=f.getCanonicalPath();
        try(BufferedReader in=new BufferedReader(new FileReader("/proc/self/maps"))){
            for(String l;(l=in.readLine())!=null;){
                String[] a=l.trim().split("\\s+",6);
                if(a.length==6&&a[1].contains("x")&&a[5].startsWith("/")&&new File(a[5]).getCanonicalPath().equals(path))return true;
            }
        }return false;
    }
    private void runOnce(){
        try{
            PrivateInputs.requireOffline(this);
            PrivateInputs.check(PrivateInputs.receipt(this).createNewFile(),"test already attempted; preserve receipt");
            line("START: original client initializer, separate process, no INTERNET permission");
            File root=PrivateInputs.root(this);PrivateInputs.verify(this,root);
            line("PASS: exact unchanged V25 APK, signer, four original ARM64 libraries");
            File codeDir=new File(getCodeCacheDir(),"cv28-original");
            PrivateInputs.check(codeDir.isDirectory()||codeDir.mkdir(),"code cache unavailable");
            DexClassLoader loader=new DexClassLoader(PrivateInputs.apk(root).getAbsolutePath(),codeDir.getAbsolutePath(),PrivateInputs.libs(root).getAbsolutePath(),getClassLoader());
            retainedLoader=loader;
            Class<?> cls=Class.forName("sg.gumi.bravefrontier.BraveFrontier",false,loader);
            PrivateInputs.check(cls.getClassLoader()==loader&&Activity.class.isAssignableFrom(cls),"original class not resolved through private loader");
            Class<?> helper=Class.forName("org.cocos2dx.lib.Cocos2dxHelper",false,loader);
            PrivateInputs.check(helper.getClassLoader()==loader,"original helper loader mismatch");
            Method flag=helper.getMethod("isNativeLibraryLoaded");
            line("PASS: original launcher class and Cocos helper resolved without initialization");
            line("START: actual original Java static initializer / System.loadLibrary");
            Class.forName(cls.getName(),true,loader);
            line("PASS: original launcher static initializer returned");
            boolean originalFlag=Boolean.TRUE.equals(flag.invoke(null));
            boolean originalMap=mapped(new File(PrivateInputs.libs(root),"libgame.so"));
            line("Original native-loaded flag: "+originalFlag+"; exact original libgame mapped: "+originalMap);
            PrivateInputs.check(originalFlag&&originalMap,"original native initialization did not pass (no fallback or forced flag)");
            line("PASS: original native-library initialization and native APK-path check");
            line("START: load existing embedded server bridge in same process");
            System.loadLibrary("cv28observer");
            PrivateInputs.check(nativeBridgeCheck()==0,"bridge JNI / ABI / cold state check failed");
            File appLib=new File(getApplicationInfo().nativeLibraryDir);
            boolean serverMap=mapped(new File(appLib,"libofflinemod.so"));
            boolean bridgeMap=mapped(new File(appLib,"libbfbridge.so"));
            PrivateInputs.check(serverMap&&bridgeMap&&mapped(new File(PrivateInputs.libs(root),"libgame.so")),"co-resident library map check failed");
            line("PASS: original libgame and exact embedded server/bridge mapped together");
            boolean old=mapped(new File(PrivateInputs.libs(root),"libc++_shared.so"));
            boolean newer=mapped(new File(appLib,"libc++_shared.so"));
            line("Original C++ runtime mapped: "+old+"; embedded runtime mapped: "+newer);
            if(old&&newer)line("PASS: both C++ runtime files mapped (not full symbol-binding proof)");
            line("COMPLETE: original initializer + co-resident bridge diagnostic passed");
            line("Original Activity onCreate, original renderer, requests and Home NOT executed.");
        }catch(Throwable t){
            String s="FAIL: "+PrivateInputs.error(t);
            try{line(s);line("Stop; screenshot this report. Do not retry or clear data.");}catch(Exception e){report.append(s+"\n");}
        }
    }
}
