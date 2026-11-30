#!/usr/bin/env python3
"""CV42: first live-client scoped DLS route candidate; no original binary edits."""
import pathlib, subprocess, sys, shutil
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(here.parent/'cv35/prepare.py'),str(out)],check=True)
def edit(file,old,new):
 p=out/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
for src,dst in [('route.c','route.c'),('NativeRoute.java','adapter/org/bravefrontier/cv29adapter/NativeRoute.java')]:shutil.copyfile(here/src,out/dst)
for folder,files in [('cv40',['async_dls.c','async_dls.h']),('cv41',['native_queue.c','native_queue.h'])]:
 (out/folder).mkdir();
 for file in files:shutil.copyfile(here.parent/folder/file,out/folder/file)
edit('AndroidManifest.xml','package="org.bravefrontier.cv35launcher" android:versionCode="35001" android:versionName="CV35.1"','package="org.bravefrontier.cv42route" android:versionCode="42001" android:versionName="CV42.1"')
edit('AndroidManifest.xml','BF Offline CV35 Launcher Lifecycle','BF Offline CV42 Native DLS Route')
edit('MainActivity.java','CV35 — Original launcher lifecycle','CV42 — Original startup request route')
edit('MainActivity.java','Import CV27 private data ZIP','Import CV42 private data ZIP')
edit('MainActivity.java','Start local server + original renderer once','Start original client + offline DLS route once')
edit('MainActivity.java','PASS: exact CV27 data staged in new CV32 sandbox.','PASS: exact CV42 data and private route plan staged.')
edit('MainActivity.java','+exitEvidence()+','+"\\nORIGINAL REQUEST ROUTE\\n"+RuntimeSupport.routeReport(this)+exitEvidence()+')
edit('LocalData.java','8ad54dfaf30f4a6f59edbead0771ed13e5ff14d84d3857ce7888a1791039347c','ab7b294d59cdedc860a00fccc4932c7fbe436572ede8a7f7cf9473278e57c16f')
edit('LocalData.java','SIZE=9065535L, UNPACKED=141875017L','SIZE=9065746L, UNPACKED=141875223L')
edit('LocalData.java','COUNT=151','COUNT=152')
edit('WorkerEntry.java','START: CV35 original + worker process','START: CV42 original + worker process')
edit('WorkerEntry.java','START: actual original Activity with co-resident worker; original transport not connected','START: actual original Activity with scoped original DLS admission')
edit('WorkerEntry.java','                    launched=true;','                    RuntimeSupport.configureRoute();\n                    launched=true;')
edit('LocalWorker.java','    private static native int nativeCheck();','    private static native int nativeCheck();\n    private static native long nativeDispatchAddress();\n    static long dispatchAddress()throws IOException {if(!ready())throw new IOException("worker not ready");return nativeDispatchAddress();}')
edit('LocalWorker.java','throws IOException {if(!ready())throw new IOException','throws java.io.IOException {if(!ready())throw new java.io.IOException')
edit('worker.cpp','static JavaVM* vm=nullptr;','extern "C" JNIEXPORT jlong JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeDispatchAddress(JNIEnv*,jclass){return bf_state_v1()==2?static_cast<jlong>(reinterpret_cast<uintptr_t>(&bf_dispatch_v1)):0;}\nstatic JavaVM* vm=nullptr;')
edit('RuntimeSupport.java','    private static boolean prepared, constructed;','''    private static boolean prepared, constructed;
    private static Class<?> routeClass;
    static File routeFile(Context c){return new File(c.getFilesDir(),"route-receipt.txt");}
    static String routeReport(Context c){File f=routeFile(c);try{if(!f.isFile())return "No route attempt.";if(f.length()>65536)return "Route report limit";return new String(java.nio.file.Files.readAllBytes(f.toPath()),java.nio.charset.StandardCharsets.UTF_8);}catch(Exception e){return "Route report unavailable";}}
    static void configureRoute()throws Exception{
        File root=PrivateInputs.root(app), plan=new File(LocalData.root(app),"system/cv42-route.bin");
        PrivateInputs.check(plan.length()==206&&"67e17b90029ffb4d3fb38055f4c4435d2af28f982f69973339653c550800f53b".equals(PrivateInputs.sha(plan)),"private route plan mismatch");
        long fn=LocalWorker.dispatchAddress();PrivateInputs.check(fn!=0,"local bridge pointer unavailable");
        int rc=(Integer)routeClass.getMethod("configure",String.class,String.class,byte[].class,long.class,String.class).invoke(null,new File(PrivateInputs.libs(root),"libgame.so").getCanonicalPath(),new File(PrivateInputs.libs(root),"libc++_shared.so").getCanonicalPath(),java.nio.file.Files.readAllBytes(plan.toPath()),fn,routeFile(app).getAbsolutePath());
        PrivateInputs.check(rc==0,"route binding or ABI rejected: "+rc);
        record("PASS: original send binding and exact route plan admitted before Activity");
    }''')
edit('RuntimeSupport.java','PrivateInputs.libs(root).getAbsolutePath(),parent);','PrivateInputs.libs(root).getAbsolutePath()+File.pathSeparator+app.getApplicationInfo().nativeLibraryDir,parent);')
edit('RuntimeSupport.java','        originalClass=Class.forName("sg.gumi.bravefrontier.BraveFrontier",true,loader);','''        routeClass=Class.forName("org.bravefrontier.cv29adapter.NativeRoute",true,loader);
        PrivateInputs.check(routeClass.getClassLoader()==loader,"native route not in original classloader");
        routeClass.getMethod("load",String.class,String.class).invoke(null,new File(app.getApplicationInfo().nativeLibraryDir,"libcv42route.so").getCanonicalPath(),routeFile(app).getAbsolutePath());
        record("PASS: route library loaded from original child classloader before native game");
        originalClass=Class.forName("sg.gumi.bravefrontier.BraveFrontier",true,loader);''')
edit('adapter/org/bravefrontier/cv29adapter/ObservedRenderer.java','        returnedFrames=0;','        NativeRoute.arm();\n        returnedFrames=0;')
edit('adapter/org/bravefrontier/cv29adapter/ObservedRenderer.java','        try{super.onDrawFrame(gl);}','        NativeRoute.pump();\n        try{super.onDrawFrame(gl);}')
edit('adapter/org/bravefrontier/cv29adapter/ObservedRenderer.java','        if(++returnedFrames==1)','        NativeRoute.afterFrame();\n        if(++returnedFrames==1)')
edit('adapter/org/bravefrontier/cv29adapter/EngineActivity.java','RuntimeSupport.record("START: original onDestroy");RuntimeSupport.localLifecycle','RuntimeSupport.record("START: original onDestroy");NativeRoute.retire();RuntimeSupport.localLifecycle')
p=out/'build.sh';s=p.read_text().replace('BF_CV35_Launcher_Lifecycle_Test.apk','BF_CV42_Original_DLS_Route_Test.apk').replace('org.bravefrontier.cv35launcher','org.bravefrontier.cv42route').replace('CV35 Independent Launcher Lifecycle','CV42 Independent DLS Route').replace('Signed CV35 inherited lifecycle correction; device validation and original routing pending.','Signed CV42 scoped original DLS route candidate; original app execution and Home pending.')
needle='mkdir -p "$out/assets/notices"';assert s.count(needle)==1
s=s.replace(needle,'''"$ndk/bin/aarch64-linux-android30-clang" -D_GNU_SOURCE -shared -fPIC -fvisibility=hidden -std=c11 -O2 -Wall -Wextra -Werror -Wl,-z,defs,-z,global,-Bsymbolic-functions,-z,max-page-size=16384 -I"$here/cv14" -I"$here/cv40" -I"$here/cv41" "$here/route.c" "$here/cv40/async_dls.c" "$here/cv41/native_queue.c" -ldl -o "$out/lib/arm64-v8a/libcv42route.so"
"$ndk/bin/llvm-readelf" -d -Ws "$out/lib/arm64-v8a/libcv42route.so" > "$out/delivery/route-elf.txt"
grep -q '(FLAGS_1).*GLOBAL' "$out/delivery/route-elf.txt"
grep -q '_ZN7cocos2d9extension12CCHttpClient4sendEPNS0_13CCHttpRequestE' "$out/delivery/route-elf.txt"
cp "$here/route.c" "$out/assets/source/"
cp -a "$here/cv40" "$here/cv41" "$out/assets/source/"
'''+needle)
s=s.replace("'Lorg/bravefrontier/cv29adapter/ObservedRenderer;'}","'Lorg/bravefrontier/cv29adapter/ObservedRenderer;','Lorg/bravefrontier/cv29adapter/NativeRoute;'}")
s=s.replace("'libcv32worker.so','libbfbridge.so'","'libcv32worker.so','libcv42route.so','libbfbridge.so'")
p.write_text(s)
print('CV42 independent Android route prepared; private data and original imported only on device.')
