#!/usr/bin/env python3
"""CV34: actual launcher instance, real host identity, offline Cocos lifecycle."""
import pathlib,sys,subprocess
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(here.parent/'cv33/prepare.py'),str(out)],check=True)
def edit(name,old,new):
 p=out/name;s=p.read_text();assert s.count(old)==1,(name,old);p.write_text(s.replace(old,new))
edit('AndroidManifest.xml','package="org.bravefrontier.cv33scene" android:versionCode="33001" android:versionName="CV33.1"','package="org.bravefrontier.cv34launcher" android:versionCode="34001" android:versionName="CV34.1"')
edit('AndroidManifest.xml','android:minSdkVersion="30"','android:minSdkVersion="33"')
edit('AndroidManifest.xml','BF Offline CV33 Native Scene','BF Offline CV34 Launcher Context')
edit('MainActivity.java','CV33 — Original native scene','CV34 — Original launcher context')
edit('WorkerEntry.java','START: CV33 original + worker process','START: CV34 original + worker process')
edit('RuntimeSupport.java','original Cocos engine Activity (not full game launcher)','actual original launcher type; offline Cocos lifecycle (no cloud launcher setup)')
edit('RuntimeSupport.java','Class<?> expected=engine?Class.forName("org.cocos2dx.lib.Cocos2dxActivity",false,loader):originalClass;','Class<?> expected=originalClass;')
edit('RuntimeSupport.java','''            // The legacy launcher singleton is not fabricated in this engine-only route.
            Object launcher=originalClass.getMethod("getActivity").invoke(null);
            PrivateInputs.check(launcher==null,"unexpected original launcher singleton");
            record("NOTE: original full launcher singleton absent; no fake service or identity");''','''            // Bind the actual framework-created subclass, not a fabricated Activity.
            LauncherContext.bind(originalClass,a,actual,a.getPackageName());
            record("PASS: actual original launcher reference bound; original getBundleName returns real host package");
            Object version=originalClass.getMethod("getBundleVersion").invoke(null);
            String hostVersion=a.getPackageManager().getPackageInfo(a.getPackageName(),0).versionName;
            PrivateInputs.check(hostVersion!=null&&!hostVersion.isEmpty()&&hostVersion.equals(version),"original getBundleVersion differs from real host version");
            record("PASS: original bundle version uses real host metadata (not original package impersonation)");
            Object build=originalClass.getMethod("getBuildNo").invoke(null);
            PrivateInputs.check(build instanceof String&&!((String)build).isEmpty(),"original resource build number unavailable");
            record("PASS: original build number resource readable");
            // Cloud integrations remain absent; no initialized flags or service responses fabricated.
            record("NOTE: offline Cocos lifecycle; Firebase/GMS, billing and tracking not initialized");''')
edit('RuntimeSupport.java','    public static void initReturned(){','''    private static OfflineLifecycle lifecycle;
    public static void prepareOfflineLifecycle(Activity a){
        try{
            PrivateInputs.requireOffline(a);
            Class<?> base=Class.forName("sg.gumi.bravefrontier.BaseGameActivity",false,loader);
            Class<?> cocos=Class.forName("org.cocos2dx.lib.Cocos2dxActivity",false,loader);
            PrivateInputs.check(originalClass.getSuperclass()==base&&base.getSuperclass()==cocos&&originalClass.isInstance(a),"unexpected original launcher hierarchy");
            lifecycle=new OfflineLifecycle(base,cocos,a);
            // Resolve the entire route before any original Activity lifecycle begins.
            lifecycle.resolve("onCreate",android.os.Bundle.class);
            for(String phase:new String[]{"onStart","onResume","onPause","onStop","onDestroy","onBackPressed"})lifecycle.resolve(phase);
            lifecycle.resolve("onSaveInstanceState",android.os.Bundle.class);
            lifecycle.resolve("onActivityResult",int.class,int.class,android.content.Intent.class);
            lifecycle.resolve("onNewIntent",android.content.Intent.class);
            record("PASS: genuine Cocos lifecycle handles resolved using public Android API 33+");
        }catch(Exception e){throw new IllegalStateException("offline lifecycle unavailable",e);}
    }
    public static void localLifecycle(String phase,Object...args){
        try{
            if(lifecycle==null)throw new IllegalStateException("offline lifecycle not prepared");
            lifecycle.call(phase,args);
        }catch(RuntimeException|Error e){failed(phase,e);throw e;}
        catch(Throwable e){failed(phase,e);throw new IllegalStateException(phase,e);}
    }
    public static void finishLocalCreate(Activity a,android.os.Bundle state){
        try{
            java.lang.reflect.Method check=originalClass.getDeclaredMethod("checkLoadedLibraries");
            check.setAccessible(true);check.invoke(a);
            java.lang.reflect.Field saved=originalClass.getField("savedInstanceState");
            PrivateInputs.check(saved.getType()==android.os.Bundle.class,"unexpected saved state field");
            saved.set(a,state);
            PrivateInputs.check(originalClass.getMethod("getActivity").invoke(null)==a,"actual launcher binding changed");
            a.setVolumeControlStream(android.media.AudioManager.STREAM_MUSIC);
            record("PASS: original loaded-library check and real launcher state retained");
        }catch(Exception e){throw new IllegalStateException("local launcher setup failed",e);}
    }
    public static void initReturned(){''')
edit('RuntimeSupport.java','record("PASS: original Activity onCreate returned");','record("PASS: original Cocos onCreate returned on actual launcher instance (cloud setup omitted)");')
# Do not invoke BaseGameActivity or BraveFrontier lifecycle cloud hooks; genuine Cocos callbacks only.
p=out/'adapter/org/bravefrontier/cv29adapter/EngineActivity.java'
s=p.read_text().replace('extends org.cocos2dx.lib.Cocos2dxActivity','extends sg.gumi.bravefrontier.BraveFrontier')
s=s.replace('RuntimeSupport.prepareRenderer(this,new ObservedRenderer());','RuntimeSupport.prepareOfflineLifecycle(this);\n        RuntimeSupport.prepareRenderer(this,new ObservedRenderer());')
s=s.replace('try{super.onCreate(state);}','try{RuntimeSupport.localLifecycle("onCreate",(Object)state);RuntimeSupport.finishLocalCreate(this,state);}')
for phase in ('onResume','onPause','onStop','onDestroy'):
 s=s.replace('super.'+phase+'();','RuntimeSupport.localLifecycle("'+phase+'");')
s=s.replace('    @Override protected void onStop()', '''    @Override protected void onStart(){RuntimeSupport.localLifecycle("onStart");}
    @Override public void onBackPressed(){RuntimeSupport.localLifecycle("onBackPressed");}
    @Override protected void onSaveInstanceState(Bundle state){RuntimeSupport.localLifecycle("onSaveInstanceState",(Object)state);}
    @Override public void onActivityResult(int request,int result,android.content.Intent data){RuntimeSupport.localLifecycle("onActivityResult",request,result,data);}
    @Override protected void onNewIntent(android.content.Intent intent){
        if(intent!=null&&intent.getData()!=null)throw new IllegalStateException("external URI not admitted in offline route");
        RuntimeSupport.localLifecycle("onNewIntent",intent);
    }
    @Override protected void onStop()''')
p.write_text(s)
(out/'LauncherContext.java').write_text('''package org.bravefrontier.cv29activity;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
/** Exact original launcher binding; no replacement class, package or service. */
final class LauncherContext {
    static void bind(Class<?> type,Object activity,Object context,String realPackage)throws Exception{
        if(activity==null||context==null||realPackage==null||realPackage.isEmpty()||!type.isInstance(activity))throw new IllegalArgumentException("actual launcher required");
        Field f=type.getDeclaredField("act");
        if(f.getType()!=type||!Modifier.isStatic(f.getModifiers()))throw new IllegalStateException("launcher field mismatch");
        f.setAccessible(true);
        Object old=f.get(null);
        if(old!=null&&old!=activity)throw new IllegalStateException("other launcher present");
        if(type.getMethod("getAppContext").invoke(null)!=context)throw new IllegalStateException("context mismatch");
        f.set(null,activity);
        if(type.getMethod("getActivity").invoke(null)!=activity||!realPackage.equals(type.getMethod("getBundleName").invoke(null)))throw new IllegalStateException("launcher identity mismatch");
    }
}
''')
(out/'OfflineLifecycle.java').write_text('''package org.bravefrontier.cv29activity;
import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.util.HashMap;
/** Invokes the original engine ancestor as the original immediate subclass would.
 * Public Android API 33+; no hidden Android APIs or rewritten proprietary bytecode.
 * The omitted launcher/cloud hooks are explicitly not initialized.
 */
final class OfflineLifecycle {
    private final Class<?> caller,engine;
    private final Object receiver;
    private final MethodHandles.Lookup lookup;
    private final HashMap<String,MethodHandle> handles=new HashMap<>();
    OfflineLifecycle(Class<?> caller,Class<?> engine,Object receiver)throws IllegalAccessException{
        if(caller.getSuperclass()!=engine||!caller.isInstance(receiver))throw new IllegalArgumentException("unexpected hierarchy");
        this.caller=caller;this.engine=engine;this.receiver=receiver;
        lookup=MethodHandles.privateLookupIn(caller,MethodHandles.lookup());
    }
    void resolve(String phase,Class<?>...params)throws ReflectiveOperationException{
        if(handles.containsKey(phase))throw new IllegalArgumentException("duplicate phase");
        MethodHandle h=lookup.findSpecial(engine,phase,MethodType.methodType(void.class,params),caller).bindTo(receiver);
        handles.put(phase,h);
    }
    void call(String phase,Object...args)throws Throwable{
        MethodHandle h=handles.get(phase);
        if(h==null)throw new IllegalArgumentException("unresolved phase");
        h.invokeWithArguments(args);
    }
}
''')
p=out/'build.sh';s=p.read_text().replace('org.bravefrontier.cv33scene','org.bravefrontier.cv34launcher').replace('BF_CV33_Native_Scene_Test.apk','BF_CV34_Launcher_Context_Test.apk').replace('CV33 Independent Native Scene','CV34 Independent Launcher Context').replace('Signed CV33 scene/crash candidate; original routing and stability pending.','Signed CV34 launcher-context candidate; physical crash correction and routing pending.').replace('--min-api 30','--min-api 33')
s=s.replace('grep -F "targetSdkVersion:', 'grep -F "sdkVersion:\'33\'" "$out/delivery/badging.txt"\ngrep -F "targetSdkVersion:')
p.write_text(s)
print('CV34 genuine launcher instance + original offline Cocos lifecycle; no fake service or identity.')
