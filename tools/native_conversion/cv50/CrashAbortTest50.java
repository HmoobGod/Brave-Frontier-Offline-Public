package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.charset.StandardCharsets;
final class CrashAbortTest50 {
    static int checks;
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);checks++;}
    static void var(ByteArrayOutputStream b,long v){while((v&~127L)!=0){b.write((int)v&127|128);v>>>=7;}b.write((int)v);}
    static byte[] num(int tag,long v){ByteArrayOutputStream b=new ByteArrayOutputStream();var(b,tag);var(b,v);return b.toByteArray();}
    static byte[] field(int tag,byte[] data){ByteArrayOutputStream b=new ByteArrayOutputStream();var(b,tag);var(b,data.length);b.writeBytes(data);return b.toByteArray();}
    static byte[] join(byte[]... parts){ByteArrayOutputStream b=new ByteArrayOutputStream();for(byte[] p:parts)b.writeBytes(p);return b.toByteArray();}
    static byte[] text(int tag,String s){return field(tag,s.getBytes(StandardCharsets.UTF_8));}
    static byte[] tomb(byte[] extra){return join(num(40,123),num(48,456),extra,field(130,join(num(8,456),field(18,join(num(8,456),field(34,join(num(8,31),text(50,"/private/libgame.so"))))))));}
    static String read(byte[] b,int pid)throws IOException{return CrashStack.read(new ByteArrayInputStream(b),pid);}
    static void reject(byte[] b,int pid){try{read(b,pid);throw new AssertionError("accepted malformed input");}catch(IOException expected){checks++;}}
    public static void main(String[] args)throws Exception{
        String p="JNI DETECTED ERROR IN APPLICATION: ";
        String start=p+"JNI FindClass called with pending exception ";
        eq(CrashStack.abortCategory(""),"UNAVAILABLE");
        eq(CrashStack.abortCategory("secret"),"OTHER_NATIVE_ABORT");
        eq(CrashStack.abortCategory("No pending exception expected: java.lang.SecurityException: private"),"ART_PENDING_EXCEPTION java.lang.SecurityException");
        eq(CrashStack.abortCategory("Throwing new exception 'private' with unexpected pending exception: private"),"ART_UNEXPECTED_PENDING_EXCEPTION");
        eq(CrashStack.abortCategory("JNI ERROR (app bug): local reference table overflow (max=512)"),"JNI_LOCAL_REFERENCE_OVERFLOW");
        eq(read(tomb(text(114,"No pending exception expected: private-secret")),123),"crashing tid=456\nabort category=ART_PENDING_EXCEPTION OTHER_EXCEPTION\n#0 libgame.so rel_pc=0x1f\n");
        eq(CrashStack.abortCategory(start+"'java.lang.ClassNotFoundException' thrown in secret"),"JNI_PENDING_EXCEPTION FindClass java.lang.ClassNotFoundException");
        eq(CrashStack.abortCategory(start+"java.lang.NoSuchMethodError: secret"),"JNI_PENDING_EXCEPTION FindClass java.lang.NoSuchMethodError");
        eq(CrashStack.abortCategory(start+"java.lang.ClassNotFoundExceptionFake: secret"),"JNI_PENDING_EXCEPTION FindClass OTHER_EXCEPTION");
        eq(CrashStack.abortCategory(start+"com.facebook.FacebookSdkNotInitializedException: private"),"JNI_PENDING_EXCEPTION FindClass com.facebook.FacebookSdkNotInitializedException");
        eq(CrashStack.abortCategory(start+"privateException: token"),"JNI_PENDING_EXCEPTION FindClass OTHER_EXCEPTION");
        eq(CrashStack.abortCategory(p+"thread secret using JNIEnv* from thread other"),"JNI_WRONG_THREAD");
        eq(CrashStack.abortCategory(p+"a thread (tid 123) is making JNI calls without being attached"),"JNI_UNATTACHED_THREAD");
        eq(CrashStack.abortCategory(p+"thread secret using JNI after critical get"),"JNI_CRITICAL_REGION");
        eq(CrashStack.abortCategory(p+"local reference table overflow"),"JNI_LOCAL_REFERENCE_OVERFLOW");
        eq(CrashStack.abortCategory(p+"input is not valid Modified UTF-8: private"),"JNI_INVALID_UTF8");
        eq(CrashStack.abortCategory(p+"unrecognized private payload"),"JNI_OTHER");
        String report=read(tomb(text(114,start+"java.lang.NullPointerException: private-secret\n private stack")),123);
        eq(report,"crashing tid=456\nabort category=JNI_PENDING_EXCEPTION FindClass java.lang.NullPointerException\n#0 libgame.so rel_pc=0x1f\n");
        eq(read(tomb(new byte[0]),123).contains("abort category=UNAVAILABLE"),true);
        eq(read(tomb(text(114,start+"java.lang.SecurityException: "+"secret".repeat(2000))),123).contains("JNI_PENDING_EXCEPTION FindClass java.lang.SecurityException"),true);
        reject(tomb(join(text(114,"one"),text(114,"two"))),123);
        reject(tomb(text(114,"private")),124);
        reject(new byte[]{114,127},123);
        eq(CrashStack.abortCategory("No pending exception expected: java.lang.NullPointerException: private"),"ART_PENDING_EXCEPTION java.lang.NullPointerException");
        eq(CrashStack.abortCategory("No pending exception expected: java.lang.NoSuchMethodError\nprivate"),"ART_PENDING_EXCEPTION java.lang.NoSuchMethodError");
        eq(CrashStack.abortCategory("No pending exception expected: java.lang.NullPointerExceptionFake: private"),"ART_PENDING_EXCEPTION OTHER_EXCEPTION");
        eq(CrashStack.abortCategory("No pending exception expected: secret java.lang.SecurityException"),"ART_PENDING_EXCEPTION OTHER_EXCEPTION");
        System.out.println(checks+" crash abort policy/wire checks PASS");
    }
}
