#!/usr/bin/env python3
"""CV48: fixed-category own-process JNI abort evidence; preserve original execution."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv47/prepare.py'),str(out)],check=True)
def edit(file,old,new):
    p=out/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
edit('CrashStack.java','No raw registers, memory, log messages, absolute addresses or full paths are retained.', 'No raw registers, memory, log messages, abort text, absolute addresses or full paths are retained.')
edit('CrashStack.java','    static String read(InputStream in,int expectedPid)throws IOException{', '''    // AOSP Tombstone.abort_message = field 14. Only fixed categories leave this method.
    static String abortCategory(String message){
        final String prefix="JNI DETECTED ERROR IN APPLICATION: ";
        if(message.isEmpty())return "UNAVAILABLE";
        if(!message.startsWith(prefix))return "OTHER_NATIVE_ABORT";
        String body=message.substring(prefix.length());
        int newline=body.indexOf('\\n');
        String line=newline<0?body:body.substring(0,newline);
        for(String api:new String[]{"FindClass","GetStaticMethodID","GetMethodID","CallStaticObjectMethod","CallStaticVoidMethod","CallObjectMethod","NewStringUTF","GetStringUTFChars"}){
            String start="JNI "+api+" called with pending exception ";
            if(line.startsWith(start)){
                String detail=line.substring(start.length());
                if(detail.startsWith("'"))detail=detail.substring(1);
                String kind="OTHER_EXCEPTION";
                for(String name:new String[]{"java.lang.ClassNotFoundException","java.lang.NoClassDefFoundError","java.lang.NoSuchMethodError","java.lang.UnsatisfiedLinkError","java.lang.NullPointerException","java.lang.IllegalStateException","java.lang.SecurityException","java.lang.ClassCastException","java.lang.OutOfMemoryError","java.lang.ExceptionInInitializerError","com.facebook.FacebookSdkNotInitializedException"}){
                    if(detail.equals(name)||(detail.startsWith(name)&&detail.length()>name.length()&&" :'\\t".indexOf(detail.charAt(name.length()))>=0)){kind=name;break;}
                }
                return "JNI_PENDING_EXCEPTION "+api+" "+kind;
            }
        }
        if(line.startsWith("thread ")&&line.contains(" using JNIEnv* from thread "))return "JNI_WRONG_THREAD";
        if(line.startsWith("a thread ")&&line.contains(" is making JNI calls without being attached"))return "JNI_UNATTACHED_THREAD";
        if(line.startsWith("thread ")&&line.contains(" using JNI after critical get"))return "JNI_CRITICAL_REGION";
        if(line.startsWith("local reference table overflow"))return "JNI_LOCAL_REFERENCE_OVERFLOW";
        if(line.startsWith("input is not valid Modified UTF-8"))return "JNI_INVALID_UTF8";
        return "JNI_OTHER";
    }
    static String read(InputStream in,int expectedPid)throws IOException{''')
edit('CrashStack.java','        int pid=0,tid=0;\n        while(w.more()){int t=w.tag();if(t==40)pid=(int)w.var();else if(t==48)tid=(int)w.var();else w.skip(t);}', '''        int pid=0,tid=0;String abort="UNAVAILABLE";boolean seenAbort=false;
        while(w.more()){
            int t=w.tag();
            if(t==40)pid=(int)w.var();else if(t==48)tid=(int)w.var();
            else if(t==114){
                if(seenAbort)throw new IOException("duplicate abort field");seenAbort=true;
                Wire field=w.block();int n=Math.min(field.end-field.p,8192);
                abort=abortCategory(new String(field.data,field.p,n,StandardCharsets.UTF_8));
            }else w.skip(t);
        }''')
edit('CrashStack.java','        StringBuilder text=new StringBuilder("crashing tid="+tid+"\\n");','        StringBuilder text=new StringBuilder("crashing tid="+tid+"\\nabort category="+abort+"\\n");')
edit('AndroidManifest.xml','package="org.bravefrontier.cv47asset" android:versionCode="47001" android:versionName="CV47.1"','package="org.bravefrontier.cv48jni" android:versionCode="48001" android:versionName="CV48.1"')
edit('AndroidManifest.xml','BF Offline CV47 Title Assets','BF Offline CV48 JNI Evidence')
edit('MainActivity.java','CV47 — Original title and local assets','CV48 — Original resource-loader JNI evidence')
edit('WorkerEntry.java','START: CV47 original + worker process','START: CV48 original + worker process')
p=out/'build.sh';s=p.read_text();replacements={'BF_CV47_Original_Title_Asset_Test.apk':'BF_CV48_Original_JNI_Evidence_Test.apk','org.bravefrontier.cv47asset':'org.bravefrontier.cv48jni','CV47 Independent Title Assets':'CV48 Independent JNI Evidence','Signed CV47 original title and asset candidate; device title and Home pending.':'Signed CV48 original JNI evidence candidate; root cause, title and Home pending.'}
for old,new in replacements.items():
    assert old in s,old;s=s.replace(old,new)
p.write_text(s)
print('CV48: fixed-category tombstone evidence; original execution unchanged.')
