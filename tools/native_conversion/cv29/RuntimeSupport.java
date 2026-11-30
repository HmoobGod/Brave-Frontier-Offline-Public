package org.bravefrontier.cv29activity;

import android.app.Activity;
import android.content.Context;
import android.content.pm.ApplicationInfo;
import android.content.res.Resources;
import android.content.res.loader.ResourcesLoader;
import android.content.res.loader.ResourcesProvider;
import android.os.ParcelFileDescriptor;
import android.os.Handler;
import android.os.Looper;
import android.view.SurfaceView;
import android.view.View;
import android.view.ViewGroup;
import android.view.PixelCopy;
import android.graphics.Bitmap;
import android.widget.Toast;
import dalvik.system.DexClassLoader;
import java.io.*;
import java.lang.reflect.Method;
import java.security.MessageDigest;

public final class RuntimeSupport {
    private static HostApplication app;
    private static File original;
    private static ResourcesLoader resources;
    private static ClassLoader loader;
    private static Class<?> originalClass;
    private static boolean originalCreated,engine;
    private static final Handler main=new Handler(Looper.getMainLooper());
    public static void record(String s){
        if(app==null)app=HostApplication.current;
        if(app!=null)try{PrivateInputs.stage(app,engine,s);}catch(IOException e){throw new IllegalStateException("cannot preserve diagnostic receipt",e);}
    }
    static Activity create(HostApplication a,ClassLoader parent,boolean engineMode)throws Exception{
        app=a;engine=engineMode;PrivateInputs.check(app!=null,"host Application missing");PrivateInputs.requireOffline(app);
        PrivateInputs.check(PrivateInputs.receipt(app,engine).createNewFile(),"test already attempted; preserve receipt");
        record("START: "+(engine?"original Cocos engine Activity (not full game launcher)":"full original launcher Activity")+"; host identity; no INTERNET");
        File root=PrivateInputs.root(app);PrivateInputs.verify(app,root);original=PrivateInputs.apk(root);
        record("PASS: unchanged original APK and native library pins");
        File shim=new File(app.getCodeCacheDir(),engine?"cv29-engine-adapter.dex":"cv29-adapter.dex");
        PrivateInputs.check(!shim.exists(),"unexpected existing adapter");
        try(InputStream in=app.getAssets().open("cv29-adapter.dex")){
            ByteArrayOutputStream bytes=new ByteArrayOutputStream();byte[] b=new byte[8192];
            for(int n;(n=in.read(b))!=-1;){PrivateInputs.check(bytes.size()+n<=131072,"adapter size limit");bytes.write(b,0,n);}
            byte[] payload=bytes.toByteArray();PrivateInputs.copyReadonly(new ByteArrayInputStream(payload),shim,payload.length);
        }
        resources=new ResourcesLoader();
        try(ParcelFileDescriptor fd=ParcelFileDescriptor.open(original,ParcelFileDescriptor.MODE_READ_ONLY)){
            resources.addProvider(ResourcesProvider.loadFromApk(fd));
        }
        attachResources(app.getResources());
        loader=new DexClassLoader(original.getAbsolutePath()+File.pathSeparator+shim.getAbsolutePath(),app.getCodeCacheDir().getAbsolutePath(),PrivateInputs.libs(root).getAbsolutePath(),parent);
        originalClass=Class.forName("sg.gumi.bravefrontier.BraveFrontier",true,loader);
        Class<?> helper=Class.forName("org.cocos2dx.lib.Cocos2dxHelper",false,loader);
        PrivateInputs.check(originalClass.getClassLoader()==loader&&Boolean.TRUE.equals(helper.getMethod("isNativeLibraryLoaded").invoke(null)),"original initializer failed");
        record("PASS: original initializer in Activity class loader");
        Class<?> expected=engine?Class.forName("org.cocos2dx.lib.Cocos2dxActivity",false,loader):originalClass;
        Class<?> adapter=Class.forName(engine?"org.bravefrontier.cv29adapter.EngineActivity":"org.bravefrontier.cv29adapter.OriginalActivity",true,loader);
        PrivateInputs.check(adapter.getSuperclass()==expected,"original superclass mismatch");
        Activity activity=(Activity)adapter.getDeclaredConstructor().newInstance();
        record("PASS: actual "+expected.getName()+" constructor returned");
        return activity;
    }
    public static void attachResources(Resources res){
        res.addLoaders(resources); // public, idempotent API; no hidden getLoaders call
        try(InputStream in=res.getAssets().open("104BattleEffectThunderAdd.sam")){
            MessageDigest d=MessageDigest.getInstance("SHA-256");byte[] b=new byte[4096];int total=0;
            for(int n;(n=in.read(b))!=-1;){total+=n;if(total>1451)throw new IOException("asset size mismatch");d.update(b,0,n);}
            PrivateInputs.check(total==1451&&"a43361c38d49ebbb9a7abfa73cc06a9bd7e0c36a1116fa90f20bc607363e0af7".equals(PrivateInputs.hex(d.digest())),"original asset mismatch");
        }catch(Exception e){throw new IllegalStateException("original resource provider failed",e);}
    }
    public static void attach(Context base){attachResources(base.getResources());record("PASS: original APK assets byte-exact via Android ResourcesLoader");}
    public static ApplicationInfo sourceInfo(ApplicationInfo host){
        ApplicationInfo copy=new ApplicationInfo(host);
        // Only resource/code archive paths change. Package, UID, signer, dataDir,
        // nativeLibraryDir, flags and permission identity remain the diagnostic host.
        copy.sourceDir=original.getAbsolutePath();copy.publicSourceDir=copy.sourceDir;
        return copy;
    }
    public static String originalPath(){return original.getAbsolutePath();}
    public static void beforeCreate(Activity a){
        record("START: "+(engine?"original Cocos2dxActivity.onCreate":"original BraveFrontier.onCreate")+" (real framework Activity)");
        try{PrivateInputs.requireOffline(a);}catch(Exception e){throw new IllegalStateException(e);}
        attachResources(a.getResources());
        // Preserve the failure before Android process teardown; no crash suppression.
        Thread.UncaughtExceptionHandler prior=Thread.getDefaultUncaughtExceptionHandler();
        Thread.setDefaultUncaughtExceptionHandler((thread,error)->{
            try{record("FAIL uncaught: "+PrivateInputs.error(error));}finally{if(prior!=null)prior.uncaughtException(thread,error);else android.os.Process.killProcess(android.os.Process.myPid());}
        });
    }
    public static void failed(String phase,Throwable t){record("FAIL "+phase+": "+PrivateInputs.error(t));}
    public static void afterCreate(Activity a){
        originalCreated=true;record("PASS: "+(engine?"original Cocos2dxActivity.onCreate":"original BraveFrontier.onCreate")+" returned");
        observeSurface(a,"after-create",0);
    }
    public static void resumed(Activity a){record("PASS: original onResume returned");if(originalCreated)observeSurface(a,"after-resume",0);}
    public static void paused(){record("PASS: original onPause returned");}
    private static boolean pixelStarted;
    private static SurfaceView findOriginalSurface(View v){
        if(v instanceof SurfaceView&&v.getClass().getName().equals("org.cocos2dx.lib.Cocos2dxGLSurfaceView"))return (SurfaceView)v;
        if(v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++){SurfaceView s=findOriginalSurface(g.getChildAt(i));if(s!=null)return s;}}
        return null;
    }
    private static void observeSurface(Activity a,String reason,int attempt){
        main.postDelayed(()->{
            if(pixelStarted||a.isFinishing()||a.isDestroyed())return;
            SurfaceView s=findOriginalSurface(a.getWindow().getDecorView());
            if(s==null||!s.getHolder().getSurface().isValid()||s.getWidth()==0||s.getHeight()==0){
                if(attempt<20)observeSurface(a,reason,attempt+1);else record("INCOMPLETE: original Cocos surface unavailable");return;
            }
            pixelStarted=true;record("PASS: original Cocos2dxGLSurfaceView attached, surface valid "+s.getWidth()+"x"+s.getHeight());
            Bitmap b=Bitmap.createBitmap(64,64,Bitmap.Config.ARGB_8888);
            PixelCopy.request(s,b,result->{
                try{
                    if(result!=PixelCopy.SUCCESS){record("INCOMPLETE: original surface PixelCopy code "+result);return;}
                    int[] px=new int[4096];b.getPixels(px,0,64,0,0,64,64);
                    int first=px[0],different=0;for(int p:px)if(p!=first)different++;
                    record("PASS: actual original surface buffer copied; pixels differing from first="+different+"/4096");
                    record("COMPLETE: Activity/surface probe only; no integrated native requests or Home claim");
                    Toast.makeText(a,"CV29 surface result saved. Screenshot game, then Back to report.",Toast.LENGTH_LONG).show();
                }finally{b.recycle();}
            },main);
        },500);
    }
}
