#!/usr/bin/env python3
"""Generate independent CV30 renderer adapter from the exact CV29 source."""
import pathlib, shutil, sys
source=pathlib.Path(__file__).resolve().parents[1]/"cv29"
out=pathlib.Path(sys.argv[1]).resolve()
assert not out.exists()
shutil.copytree(source,out)
def edit(name, old, new):
    p=out/name
    s=p.read_text()
    assert s.count(old)==1, (name,old)
    p.write_text(s.replace(old,new))
def put(name,s):
    p=out/name
    assert not p.exists()
    p.write_text(s)
edit("AndroidManifest.xml",'package="org.bravefrontier.cv29activity" android:versionCode="29002" android:versionName="CV29.2"','package="org.bravefrontier.cv30renderer" android:versionCode="30001" android:versionName="CV30.1"')
p=out/"AndroidManifest.xml"
s=p.read_text().replace('android:name=".','android:name="org.bravefrontier.cv29activity.').replace('android:appComponentFactory=".','android:appComponentFactory="org.bravefrontier.cv29activity.').replace("BF Offline CV29 Activity Test","BF Offline CV30 Renderer Test")
p.write_text(s)
edit("MainActivity.java","CV29 — Original Activity test","CV30 — Original native renderer test")
edit("MainActivity.java",'runButton.setEnabled(!busy&&staged&&!PrivateInputs.receipt(this).exists());','runButton.setEnabled(false);runButton.setVisibility(android.view.View.GONE);')
edit("MainActivity.java",'Launch original Cocos engine Activity','Launch original renderer once')
edit("MainActivity.java",'report.setText("FULL ORIGINAL LAUNCHER\\n"+PrivateInputs.readReport(this)+"\\nORIGINAL COCOS ENGINE ROUTE\\n"+PrivateInputs.readReport(this,true));','report.setText("ORIGINAL COCOS RENDERER ROUTE\\n"+PrivateInputs.readReport(this,true));')
edit("RuntimeSupport.java","public static void record(String s)","public static synchronized void record(String s)")
edit("RuntimeSupport.java",'record("PASS: original initializer in Activity class loader");','record("PASS: original initializer in Activity class loader");')
p=out/"RuntimeSupport.java"
s=p.read_text()
start=s.index("    public static void afterCreate(Activity a){")
s=s[:start]+'''    private static volatile boolean selected, initReturned, firstFrameReturned;
    private static boolean resumed, finished, copying;
    private static int epoch, attempts;
    private static long deadline;
    private static Object expectedRenderer;
    public static void prepareRenderer(Activity a,Object renderer) {
        try {
            Class<?> cocos=Class.forName("org.cocos2dx.lib.Cocos2dxActivity",false,loader);
            Class<?> type=Class.forName("org.cocos2dx.lib.Cocos2dxRenderer",false,loader);
            Class<?> helper=Class.forName("org.cocos2dx.lib.Cocos2dxHelper",false,loader);
            PrivateInputs.check(Boolean.TRUE.equals(helper.getMethod("isNativeLibraryLoaded").invoke(null)),"native library flag false");
            PrivateInputs.check(renderer.getClass().getSuperclass()==type,"unexpected renderer superclass");
            // Genuine launcher JNI context initializer, with the actual separate Activity
            // and no deep link. No original native method is invoked directly.
            PrivateInputs.check(a.getIntent()!=null&&a.getIntent().getData()==null,"unexpected launch URI");
            Class<?> jni=Class.forName("sg.gumi.bravefrontier.BraveFrontierJNI",true,loader);
            jni.getMethod("initialize",cocos).invoke(null,a);
            record("PASS: original JNI Java Activity context initializer returned");
            cocos.getMethod("setCustomCocos2dxRenderer",type).invoke(a,renderer);
            expectedRenderer=renderer;
            record("PASS: original custom renderer setter returned before Cocos onCreate");
        } catch(Exception e){throw new IllegalStateException("renderer preparation failed",e);}
    }
    public static void initReturned(){initReturned=true;record("PASS: original onSurfaceCreated/nativeInit returned");}
    public static void frameReturned(){firstFrameReturned=true;record("PASS: original onDrawFrame/nativeRender returned");}
    public static void afterCreate(Activity a){
        originalCreated=true;
        record("PASS: original Activity onCreate returned");
        if(!engine)return;
        try {
            Class<?> cocos=Class.forName("org.cocos2dx.lib.Cocos2dxActivity",false,loader);
            Object view=cocos.getMethod("getGLView").invoke(a);
            PrivateInputs.check(view!=null&&view.getClass().getName().equals("org.cocos2dx.lib.Cocos2dxGLSurfaceView"),"original GL view absent");
            java.lang.reflect.Field f=view.getClass().getDeclaredField("mCocos2dxRenderer");
            f.setAccessible(true);
            Object actual=f.get(view);
            record("Renderer selected: "+(actual==null?"null":actual.getClass().getName()));
            PrivateInputs.check(actual==expectedRenderer,"original selector did not install expected renderer");
            selected=true;
            record("PASS: original GL view selected exact callback adapter");
        }catch(Exception e){failed("renderer selection",e);throw new IllegalStateException(e);}
    }
    public static void resumed(Activity a){
        record("PASS: original onResume returned");
        if(!engine||!originalCreated||finished)return;
        resumed=true;attempts=0;deadline=android.os.SystemClock.uptimeMillis()+20000;
        int ticket=++epoch;main.post(()->observe(a,ticket));
    }
    public static void paused(){resumed=false;++epoch;record("PASS: original onPause returned");}
    private static SurfaceView findOriginalSurface(View v){
        if(v instanceof SurfaceView&&v.getClass().getName().equals("org.cocos2dx.lib.Cocos2dxGLSurfaceView"))return (SurfaceView)v;
        if(v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++){SurfaceView s=findOriginalSurface(g.getChildAt(i));if(s!=null)return s;}}
        return null;
    }
    private static boolean active(Activity a,int ticket){
        return resumed&&!finished&&ticket==epoch&&!a.isFinishing()&&!a.isDestroyed();
    }
    private static void again(Activity a,int ticket){main.postDelayed(()->observe(a,ticket),500);}
    private static void observe(Activity a,int ticket){
        if(!active(a,ticket))return;
        if(android.os.SystemClock.uptimeMillis()>=deadline||attempts>=40){
            finished=true;record("INCOMPLETE: frame deadline; selected="+selected+" nativeInitReturned="+initReturned+" nativeRenderReturned="+firstFrameReturned+" copyAttempts="+attempts);return;
        }
        if(copying){again(a,ticket);return;}
        SurfaceView s=findOriginalSurface(a.getWindow().getDecorView());
        if(s==null||!s.getHolder().getSurface().isValid()||s.getWidth()==0||s.getHeight()==0){again(a,ticket);return;}
        if(attempts++==0)record("PASS: original Cocos surface valid "+s.getWidth()+"x"+s.getHeight());
        Bitmap b=Bitmap.createBitmap(64,64,Bitmap.Config.ARGB_8888);
        copying=true;
        try {
            PixelCopy.request(s,b,result->{
                copying=false;
                try {
                    if(!active(a,ticket))return;
                    if(result!=PixelCopy.SUCCESS){
                        if(attempts==1||attempts%10==0)record("PixelCopy code "+result+" attempt "+attempts);
                        if(result==PixelCopy.ERROR_SOURCE_NO_DATA||result==PixelCopy.ERROR_TIMEOUT||result==PixelCopy.ERROR_SOURCE_INVALID){again(a,ticket);return;}
                        finished=true;record("INCOMPLETE: nonretryable PixelCopy error "+result);return;
                    }
                    int[] px=new int[4096];b.getPixels(px,0,64,0,0,64,64);
                    int different=0;for(int pixel:px)if(pixel!=px[0])different++;
                    record("PASS: real surface buffer copied; nonuniform pixels="+different+"/4096");
                    if(selected&&initReturned&&firstFrameReturned){
                        finished=true;
                        record("COMPLETE: original renderer callback and actual surface buffer evidence; Home and gameplay NOT established");
                        Toast.makeText(a,"CV30 renderer result saved. Screenshot then Back.",Toast.LENGTH_LONG).show();
                    }else{again(a,ticket);}
                }finally{b.recycle();}
            },main);
        }catch(RuntimeException e){
            copying=false;b.recycle();failed("PixelCopy request",e);again(a,ticket);
        }
    }
}
'''
p.write_text(s)
edit("adapter/org/bravefrontier/cv29adapter/EngineActivity.java","RuntimeSupport.beforeCreate(this);","RuntimeSupport.beforeCreate(this);\n        RuntimeSupport.prepareRenderer(this,new ObservedRenderer());")
put("adapter/org/bravefrontier/cv29adapter/ObservedRenderer.java",'''package org.bravefrontier.cv29adapter;
import javax.microedition.khronos.opengles.GL10;
import javax.microedition.khronos.egl.EGLConfig;
import org.bravefrontier.cv29activity.RuntimeSupport;
/** Uses the original engine renderer; never draws a replacement frame. */
public final class ObservedRenderer extends org.cocos2dx.lib.Cocos2dxRenderer {
    private int returnedFrames;
    private int width,height;
    @Override public void setScreenWidthAndHeight(int w,int h){
        super.setScreenWidthAndHeight(w,h);width=w;height=h;
    }
    @Override public void onSurfaceCreated(GL10 gl,EGLConfig config){
        returnedFrames=0;
        RuntimeSupport.record("START: original onSurfaceCreated/nativeInit size="+width+"x"+height);
        try{super.onSurfaceCreated(gl,config);}
        catch(RuntimeException|Error t){RuntimeSupport.failed("original nativeInit",t);throw t;}
        RuntimeSupport.initReturned();
    }
    @Override public void onSurfaceChanged(GL10 gl,int w,int h){
        super.onSurfaceChanged(gl,w,h);
        RuntimeSupport.record("PASS: original onSurfaceChanged "+w+"x"+h);
    }
    @Override public void onDrawFrame(GL10 gl){
        if(returnedFrames==0)RuntimeSupport.record("START: original onDrawFrame/nativeRender");
        try{super.onDrawFrame(gl);}
        catch(RuntimeException|Error t){RuntimeSupport.failed("original nativeRender",t);throw t;}
        if(++returnedFrames==1)RuntimeSupport.frameReturned();
        if(returnedFrames==60)RuntimeSupport.record("PASS: 60 original frame callbacks returned");
    }
}
''')
put("compile-stub/org/cocos2dx/lib/Cocos2dxRenderer.java",'''package org.cocos2dx.lib;
/** Compile-only signatures, never packaged. */
public class Cocos2dxRenderer implements android.opengl.GLSurfaceView.Renderer {
 public void setScreenWidthAndHeight(int w,int h){}
 public void onSurfaceCreated(javax.microedition.khronos.opengles.GL10 gl,javax.microedition.khronos.egl.EGLConfig c){}
 public void onSurfaceChanged(javax.microedition.khronos.opengles.GL10 gl,int w,int h){}
 public void onDrawFrame(javax.microedition.khronos.opengles.GL10 gl){}
}
''')
edit("build.sh",'"$here/compile-stub/org/cocos2dx/lib/Cocos2dxActivity.java"','"$here/compile-stub/org/cocos2dx/lib/"*.java')
edit("build.sh","'Lorg/bravefrontier/cv29adapter/EngineActivity;'}","'Lorg/bravefrontier/cv29adapter/EngineActivity;','Lorg/bravefrontier/cv29adapter/ObservedRenderer;'}")
edit("build.sh","package: name='org.bravefrontier.cv29activity'","package: name='org.bravefrontier.cv30renderer'")
p=out/"build.sh";s=p.read_text().replace("BF_CV29_Original_Activity_Test.apk","BF_CV30_Original_Renderer_Test.apk").replace("CN=CV29 Independent Activity Diagnostic","CN=CV30 Independent Renderer Diagnostic");p.write_text(s)
print("CV30 independent source generated from CV29; original APK not needed for build.")
