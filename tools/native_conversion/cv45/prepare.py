#!/usr/bin/env python3
"""CV45 local logged-out SDK dependency and genuine JNI preferences preflight."""
import pathlib, subprocess, sys, shutil
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable,str(here.parent/'cv44/prepare.py'),str(out)],check=True)
def edit(file,old,new):
 p=out/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
shutil.copyfile(here/'OfflineLocalSession.java',out/'OfflineLocalSession.java')
edit('AndroidManifest.xml','package="org.bravefrontier.cv44route" android:versionCode="44001" android:versionName="CV44.1"','package="org.bravefrontier.cv45title" android:versionCode="45001" android:versionName="CV45.1"')
edit('AndroidManifest.xml','BF Offline CV44 Native DLS Route','BF Offline CV45 Title JNI')
edit('MainActivity.java','CV44 — Original startup request route','CV45 — Original title JNI compatibility')
edit('WorkerEntry.java','START: CV44 original + worker process','START: CV45 original + worker process')
# Keep exact CV44 data and route plan, including their import label.
edit('RuntimeSupport.java','            // Cloud integrations remain absent; no initialized flags or service responses fabricated.','''            // Exact original preference read against the separate host sandbox. No writes.
            android.content.SharedPreferences prefs=actual.getSharedPreferences("gamedata",Context.MODE_PRIVATE);
            PrivateInputs.check(!prefs.contains(OfflineLocalSession.ABSENT),"unexpected preflight key");
            Object read=jni.getMethod("getSharedPrefString",String.class).invoke(null,OfflineLocalSession.ABSENT);
            PrivateInputs.check("".equals(read)&&!prefs.contains(OfflineLocalSession.ABSENT),"original private preference read mismatch");
            record("PASS: original Java preference getter reads private host default without writes");
            PrivateInputs.check(OfflineLocalSession.prepare(loader,actual,Context.class,android.content.SharedPreferences.class),"local session setup failed");
            record("PASS: exact original SDK-not-initialized exception reproduced and local logged-out manager initialized; original login status false; cloud SDK remains uninitialized");
            // Cloud integrations remain absent; no initialized flags or service responses fabricated.''')
edit('adapter/org/bravefrontier/cv29adapter/NativeRoute.java','    public static native void arm();','    public static native void arm();\n    public static native int verifyPreferences();')
edit('adapter/org/bravefrontier/cv29adapter/ObservedRenderer.java','        NativeRoute.arm();','''        NativeRoute.arm();
        if(NativeRoute.verifyPreferences()!=0)throw new IllegalStateException("original JNI preference preflight failed");
        RuntimeSupport.record("PASS: actual render-owner JNI original preference class and getter resolved");''')
p=out/'route.c';s=p.read_text();s+='''\n/* Exact original preference JNI lookup in the same child classloader, before nativeInit.
 * Never clear a pending exception or substitute a Java result. */
JNIEXPORT jint JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_verifyPreferences(JNIEnv*e,jclass k){
 (void)k;
 if((*e)->ExceptionCheck(e))return 1;
 jclass c=(*e)->FindClass(e,"sg/gumi/bravefrontier/BraveFrontierJNI");
 if(!c||(*e)->ExceptionCheck(e))return 2;
 jmethodID m=(*e)->GetStaticMethodID(e,c,"getSharedPrefString","(Ljava/lang/String;)Ljava/lang/String;");
 if(!m||(*e)->ExceptionCheck(e)){(*e)->DeleteLocalRef(e,c);return 3;}
 (*e)->DeleteLocalRef(e,c);return 0;
}\n''';p.write_text(s)
p=out/'build.sh';s=p.read_text().replace('BF_CV44_Original_DLS_Route_Test.apk','BF_CV45_Original_Title_JNI_Test.apk').replace('org.bravefrontier.cv44route','org.bravefrontier.cv45title').replace('CV44 Independent DLS Route','CV45 Independent Title JNI').replace('Signed CV44 corrected DLS route candidate; actual callback and Home pending.','Signed CV45 title JNI compatibility candidate; device title and Home pending.');p.write_text(s)
print('CV45 uses unchanged CV44 private data and route plan; original SDK cloud initialization remains disabled.')
