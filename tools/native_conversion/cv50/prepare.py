#!/usr/bin/env python3
"""CV50 constructor-only original local GameService. No cloud initialization."""
import pathlib,shutil,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv49/prepare.py'),str(out)],check=True)
def edit(file,old,new):
    p=out/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
shutil.copyfile(here/'OfflineGameService.java',out/'OfflineGameService.java')
edit('RuntimeSupport.java','            // Cloud integrations remain absent; no initialized flags or service responses fabricated.','''            PrivateInputs.check(Looper.myLooper()==Looper.getMainLooper(),"original service construction must use main thread");
            PrivateInputs.check(OfflineGameService.prepare(loader,a,Activity.class,actual),"local original game service setup failed");
            record("PASS: original constructor-only GameService bound; original null-tracker callbacks returned; Google sign-in and analytics remain uninitialized");
            // Cloud integrations remain absent; no initialized flags or service responses fabricated.''')
edit('CrashStack.java','    // AOSP Tombstone.abort_message = field 14. Only fixed categories leave this method.','''    // AOSP Throwable::Dump starts with the exception class; emit only allowlisted types.
    static String artPendingType(String detail){
        for(String name:new String[]{"java.lang.ClassNotFoundException","java.lang.NoClassDefFoundError","java.lang.NoSuchMethodError","java.lang.UnsatisfiedLinkError","java.lang.NullPointerException","java.lang.IllegalStateException","java.lang.SecurityException","java.lang.ClassCastException","java.lang.OutOfMemoryError","java.lang.ExceptionInInitializerError","java.lang.IllegalArgumentException","android.content.res.Resources$NotFoundException","com.facebook.FacebookSdkNotInitializedException"}){
            if(detail.equals(name)||(detail.startsWith(name)&&detail.length()>name.length()&&" :\\t\\n\\r".indexOf(detail.charAt(name.length()))>=0))return name;
        }
        return "OTHER_EXCEPTION";
    }
    // AOSP Tombstone.abort_message = field 14. Only fixed categories leave this method.''')
edit('CrashStack.java','if(message.startsWith("No pending exception expected: "))return "ART_PENDING_EXCEPTION";','''if(message.startsWith("No pending exception expected: "))return "ART_PENDING_EXCEPTION "+artPendingType(message.substring("No pending exception expected: ".length()));''')
edit('AndroidManifest.xml','package="org.bravefrontier.cv49local" android:versionCode="49001" android:versionName="CV49.1"','package="org.bravefrontier.cv50service" android:versionCode="50001" android:versionName="CV50.1"')
edit('AndroidManifest.xml','BF Offline CV49 Local FileLoader','BF Offline CV50 Local GameService')
edit('MainActivity.java','CV49 — Original local FileLoader','CV50 — Original local GameService')
edit('WorkerEntry.java','START: CV49 original + worker process','START: CV50 original + worker process')
p=out/'build.sh';s=p.read_text()
for old,new in {'BF_CV49_Original_Local_FileLoader_Test.apk':'BF_CV50_Original_Local_GameService_Test.apk','org.bravefrontier.cv49local':'org.bravefrontier.cv50service','CV49 Independent Local FileLoader':'CV50 Independent Local GameService','Signed CV49 local FileLoader candidate; device root correction, title and Home pending.':'Signed CV50 local original GameService candidate; Android title and Home pending.'}.items():
    assert old in s,old;s=s.replace(old,new)
p.write_text(s)
print('CV50: original constructor-only local GameService, no cloud setup.')
