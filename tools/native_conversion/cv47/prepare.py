#!/usr/bin/env python3
"""CV47: original AsyncFileLoad/Apache director, exact local assets only."""
import pathlib, subprocess,sys,shutil
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(here.parent/'cv46/prepare.py'),str(out)],check=True)
def edit(file,old,new):
 p=out/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
for name in ('OfflineResourcePolicy.java','OfflineResources.java'):shutil.copyfile(here/name,out/name)
child=out/'adapter/sg/gumi/util';child.mkdir(parents=True,exist_ok=True);shutil.copyfile(here/'Cv47LocalDownloadManager.java',child/'Cv47LocalDownloadManager.java')
subprocess.run([sys.executable,str(here/'stubs.py'),str(out/'compile-stub')],check=True)
edit('AndroidManifest.xml','package="org.bravefrontier.cv46web" android:versionCode="46001" android:versionName="CV46.1"','package="org.bravefrontier.cv47asset" android:versionCode="47001" android:versionName="CV47.1"')
edit('AndroidManifest.xml','BF Offline CV46 Title Web','BF Offline CV47 Title Assets')
edit('MainActivity.java','CV46 — Original title and local web','CV47 — Original title and local assets')
edit('WorkerEntry.java','START: CV46 original + worker process','START: CV47 original + worker process')
edit('LocalWorker.java','    static native byte[] nativeTermsPage() throws java.io.IOException;','    static native byte[] nativeTermsPage() throws java.io.IOException;\n    static native byte[] nativeResource(int id) throws java.io.IOException;')
edit('WorkerEntry.java','            log("PASS: exact actual local community license response and bundled license verified");','            log("PASS: exact actual local community license response and bundled license verified");\n            RuntimeSupport.configureDownloads();\n            log("PASS: actual original Apache client preflight returned verified local artwork; original native callback not assumed");')
edit('RuntimeSupport.java','    static void prepareEngine(HostApplication a,ClassLoader parent)throws Exception{','''    static void configureDownloads()throws Exception{
        PrivateInputs.check(prepared&&!constructed&&LocalWorker.ready(),"local resource setup prerequisites");
        Class<?> original=Class.forName("sg.gumi.util.AsyncFileLoad",true,loader);
        Class<?> manager=Class.forName("sg.gumi.util.HttpConnectionMgr",false,loader);
        Class<?> adapter=Class.forName("sg.gumi.util.Cv47LocalDownloadManager",true,loader);
        PrivateInputs.check(original.getClassLoader()==loader&&manager.getClassLoader()==loader&&adapter.getClassLoader()==loader&&adapter.getSuperclass()==manager,"original resource classloader mismatch");
        java.lang.reflect.Field field=original.getDeclaredField("connMgr");field.setAccessible(true);
        PrivateInputs.check(field.getType()==manager&&java.lang.reflect.Modifier.isStatic(field.getModifiers())&&!java.lang.reflect.Modifier.isFinal(field.getModifiers()),"unexpected original downloader manager field");
        Object previous=field.get(null);
        PrivateInputs.check(previous!=null&&previous.getClass()==manager,"unexpected original manager instance");
        synchronized(previous){
            for(String name:new String[]{"connections","status"}){
                java.lang.reflect.Field list=manager.getDeclaredField(name);list.setAccessible(true);
                Object pool=list.get(previous);
                PrivateInputs.check(pool instanceof java.util.ArrayList&&((java.util.ArrayList<?>)pool).isEmpty(),"original download started too early");
            }
            Object local=adapter.getConstructor().newInstance();
            OfflineResources.enable(original);
            try{adapter.getMethod("prove").invoke(local);}finally{OfflineResources.endPreflight();}
            PrivateInputs.check(field.get(null)==previous,"original resource manager changed during preflight");
            field.set(null,local);
            PrivateInputs.check(field.get(null)==local,"original downloader manager bind failed");
        }
        record("PASS: original AsyncFileLoad bound to scoped local Apache director; genuine GL callback retained");
    }
    static void prepareEngine(HostApplication a,ClassLoader parent)throws Exception{''')
p=out/'worker.cpp';p.write_text(p.read_text()+'\n'+(here/'worker_resource.cpp').read_text())
edit('build.sh','"$here/compile-stub/sg/gumi/bravefrontier/BraveFrontier.java" "$here/compile-stub/org/cocos2dx/lib/"*.java','$(find "$here/compile-stub" -name \'*.java\')')
edit('build.sh','"$here/adapter/org/bravefrontier/cv29adapter/"*.java','$(find "$here/adapter" -name \'*.java\')')
edit('build.sh',"'Lorg/bravefrontier/cv29adapter/NativeRoute;'},adapter","'Lorg/bravefrontier/cv29adapter/NativeRoute;','Lsg/gumi/util/Cv47LocalDownloadManager;','Lsg/gumi/util/Cv47LocalDownloadManager$LocalClient;','Lsg/gumi/util/Cv47LocalDownloadManager$LocalDirector;'},adapter")
p=out/'build.sh';s=p.read_text().replace('BF_CV46_Original_Title_Web_Test.apk','BF_CV47_Original_Title_Asset_Test.apk').replace('org.bravefrontier.cv46web','org.bravefrontier.cv47asset').replace('CV46 Independent Title Web','CV47 Independent Title Assets').replace('Signed CV46 original title and local WebView candidate; device title and Home pending.','Signed CV47 original title and asset candidate; device title and Home pending.');p.write_text(s)
print('CV47: scoped original downloader; exact CV44 data and CV37 catalog; no external fallback.')
