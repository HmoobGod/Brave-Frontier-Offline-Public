#!/usr/bin/env python3
"""CV35: fix Android declared-method lookup for inherited lifecycle callbacks."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(here.parent/"cv34/prepare.py"),str(out)],check=True)
def edit(file,old,new):
 p=out/file;s=p.read_text()
 assert s.count(old)==1,(file,old)
 p.write_text(s.replace(old,new))
edit("AndroidManifest.xml",'package="org.bravefrontier.cv34launcher" android:versionCode="34001" android:versionName="CV34.1"','package="org.bravefrontier.cv35launcher" android:versionCode="35001" android:versionName="CV35.1"')
edit("AndroidManifest.xml","BF Offline CV34 Launcher Context","BF Offline CV35 Launcher Lifecycle")
edit("MainActivity.java","CV34 — Original launcher context","CV35 — Original launcher lifecycle")
edit("WorkerEntry.java","START: CV34 original + worker process","START: CV35 original + worker process")
edit("OfflineLifecycle.java","import java.util.HashMap;","import java.util.HashMap;\nimport java.lang.reflect.Method;\nimport java.lang.reflect.Modifier;")
edit("OfflineLifecycle.java",'''    void resolve(String phase,Class<?>...params)throws ReflectiveOperationException{
        if(handles.containsKey(phase))throw new IllegalArgumentException("duplicate phase");
        MethodHandle h=lookup.findSpecial(engine,phase,MethodType.methodType(void.class,params),caller).bindTo(receiver);
        handles.put(phase,h);
    }''','''    // Android findSpecial uses getDeclaredMethod, unlike desktop JVM resolution.
    // Start at the engine, never at the cloud launcher or its subclass.
    static Method declaration(Class<?> engine,String phase,Class<?>...params)throws ReflectiveOperationException{
        for(Class<?> c=engine;c!=null;c=c.getSuperclass()){
            Method m;
            try{m=c.getDeclaredMethod(phase,params);}
            catch(NoSuchMethodException absent){continue;}
            int mod=m.getModifiers();
            if(m.getReturnType()!=void.class||Modifier.isStatic(mod)||Modifier.isPrivate(mod)||Modifier.isAbstract(mod))
                throw new IllegalAccessException("unexpected lifecycle declaration "+c.getName()+"."+phase);
            return m;
        }
        throw new NoSuchMethodException(engine.getName()+"."+phase);
    }
    Class<?> resolve(String phase,Class<?>...params)throws ReflectiveOperationException{
        if(handles.containsKey(phase))throw new IllegalArgumentException("duplicate phase");
        Class<?> declared=declaration(engine,phase,params).getDeclaringClass();
        MethodHandle h=lookup.findSpecial(declared,phase,MethodType.methodType(void.class,params),caller).bindTo(receiver);
        handles.put(phase,h);
        return declared;
    }''')
edit("RuntimeSupport.java",'''            lifecycle.resolve("onCreate",android.os.Bundle.class);
            for(String phase:new String[]{"onStart","onResume","onPause","onStop","onDestroy","onBackPressed"})lifecycle.resolve(phase);
            lifecycle.resolve("onSaveInstanceState",android.os.Bundle.class);
            lifecycle.resolve("onActivityResult",int.class,int.class,android.content.Intent.class);
            lifecycle.resolve("onNewIntent",android.content.Intent.class);
            record("PASS: genuine Cocos lifecycle handles resolved using public Android API 33+");''','''            // Exact V25 DEX declares only these three in Cocos; all seven others
            // inherit Android Activity. Keep declarations explicit and fail closed.
            resolvePhase(cocos,"onCreate",android.os.Bundle.class);
            resolvePhase(cocos,"onResume");
            resolvePhase(cocos,"onPause");
            for(String phase:new String[]{"onStart","onStop","onDestroy","onBackPressed"})resolvePhase(Activity.class,phase);
            resolvePhase(Activity.class,"onSaveInstanceState",android.os.Bundle.class);
            resolvePhase(Activity.class,"onActivityResult",int.class,int.class,android.content.Intent.class);
            resolvePhase(Activity.class,"onNewIntent",android.content.Intent.class);
            record("PASS: genuine Cocos and inherited Android lifecycle handles resolved using public Android API 33+");''')
# Seven inherited callbacks: start/stop/destroy/back/save/result/newIntent.
edit("RuntimeSupport.java","    public static void localLifecycle(String phase,Object...args){",'''    private static void resolvePhase(Class<?> expected,String phase,Class<?>...params)throws Exception{
        Class<?> owner=lifecycle.resolve(phase,params);
        PrivateInputs.check(owner==expected,"unexpected lifecycle owner "+phase+" "+owner.getName());
        record("PASS: lifecycle "+phase+" declared by "+owner.getName());
    }
    public static void localLifecycle(String phase,Object...args){''')
p=out/"build.sh";s=p.read_text().replace("org.bravefrontier.cv34launcher","org.bravefrontier.cv35launcher").replace("BF_CV34_Launcher_Context_Test.apk","BF_CV35_Launcher_Lifecycle_Test.apk").replace("CV34 Independent Launcher Context","CV35 Independent Launcher Lifecycle").replace("Signed CV34 launcher-context candidate; physical crash correction and routing pending.","Signed CV35 inherited lifecycle correction; device validation and original routing pending.")
p.write_text(s)
print("CV35 resolves original Cocos and inherited Android callbacks on actual declarations.")
