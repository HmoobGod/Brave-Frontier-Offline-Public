package org.bravefrontier.cv29activity;

import android.content.Context;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.provider.Settings;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.*;

final class PrivateInputs {
    static final String APK_SHA="59c1ee8ce4ec23029885e14071ff8c6896566537c20e01e97ff8422485fad27c";
    static final long APK_SIZE=55251111L;
    static final String CERT_SHA="d1cb1c24bb5bcff5abfad348cf159a8ef1bdc6ee069ff5f7d9c82f9d2a0f4383";
    static final String[] LIBS={"libc++_shared.so","libcrashlytics.so","libgame.so","libgcore.so"};
    static final long[] SIZES={919888,383064,42564848,21904};
    static final String[] PINS={
        "ca8a1118abdd5316828fe895543062494b9c0225b8b861534447e708e16bbdde",
        "d6a2732c2383a44c5eb0398ba9ce95dca751be6cb2b78ff647055fa1517e2654",
        "2eab8e305f720ef7e3262d96c179fc02b7718e7d0a1c09b20c0f2c5a05b5b314",
        "c7becffad2d93306f51538731c4db0ac576973434df86a76211591be89dcc627"};
    static File root(Context c){return new File(c.getFilesDir(),"original-v25");}
    static File apk(File root){return new File(root,"source.apk");}
    static File libs(File root){return new File(root,"arm64");}
    static File receipt(Context c){return receipt(c,false);}
    static File receipt(Context c,boolean engine){return new File(c.getFilesDir(),engine?"engine-receipt.txt":"client-receipt.txt");}
    static void check(boolean b,String message)throws IOException{if(!b)throw new IOException(message);}
    static String hex(byte[] bytes){StringBuilder s=new StringBuilder();for(byte x:bytes)s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();}
    static String sha(byte[] b)throws Exception{return hex(MessageDigest.getInstance("SHA-256").digest(b));}
    static String sha(File f)throws Exception{
        MessageDigest d=MessageDigest.getInstance("SHA-256");
        try(InputStream in=new FileInputStream(f)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)d.update(b,0,n);}
        return hex(d.digest());
    }
    static void requireOffline(Context c)throws Exception{
        check(c.checkSelfPermission(android.Manifest.permission.INTERNET)!=PackageManager.PERMISSION_GRANTED,"INTERNET permission unexpectedly granted");
        check(Settings.Global.getInt(c.getContentResolver(),Settings.Global.AIRPLANE_MODE_ON,0)==1,"enable airplane mode and switch Wi-Fi off first");
    }
    static void verifyApk(Context c,File f)throws Exception{
        check(f.isFile()&&f.length()==APK_SIZE&&APK_SHA.equals(sha(f)),"V25 APK hash or size mismatch");
        PackageInfo pi=c.getPackageManager().getPackageArchiveInfo(f.getAbsolutePath(),PackageManager.GET_SIGNING_CERTIFICATES);
        check(pi!=null&&"sg.gumi.bravefrontier".equals(pi.packageName)&&pi.getLongVersionCode()==11014182L,"original package/version not recognized");
        check(pi.signingInfo!=null,"original signer unavailable; do not bypass");
        Signature[] sig=pi.signingInfo.getApkContentsSigners();
        check(sig!=null&&sig.length==1&&CERT_SHA.equals(sha(sig[0].toByteArray())),"original certificate mismatch");
    }
    static void verify(Context c,File r)throws Exception{
        check(r.isDirectory()&&new File(r,"ready").isFile(),"original archive not staged");
        verifyApk(c,apk(r));check(!apk(r).canWrite(),"APK must be read-only");
        for(int i=0;i<LIBS.length;i++){
            File f=new File(libs(r),LIBS[i]);
            check(f.isFile()&&!f.canWrite()&&f.length()==SIZES[i]&&PINS[i].equals(sha(f)),"original library pin or read-only check failed: "+LIBS[i]);
        }
    }
    static void copyReadonly(InputStream in,File f,long expected)throws Exception{
        check(f.createNewFile(),"destination already exists");
        try(FileOutputStream out=new FileOutputStream(f)){
            // Android 14 dynamic-code rule: make file read-only before writing through the open descriptor.
            check(f.setReadOnly(),"cannot seal imported file");
            byte[] b=new byte[65536];long total=0;
            for(int n;(n=in.read(b))!=-1;){total+=n;check(total<=expected,"file too large");out.write(b,0,n);}
            check(total==expected,"file size mismatch");out.getFD().sync();
        }
    }
    static void importApk(Context c,InputStream in)throws Exception{
        requireOffline(c);
        File r=root(c);check(!r.exists(),"original already staged");
        check(c.getFilesDir().getUsableSpace()>200L*1024*1024,"need 200 MB free storage");
        File stage=new File(c.getFilesDir(),"cv29-stage-"+UUID.randomUUID());
        check(stage.mkdir(),"staging creation failed");
        try{
            copyReadonly(in,apk(stage),APK_SIZE);
            verifyApk(c,apk(stage));
            check(libs(stage).mkdir(),"native directory creation failed");
            try(ZipFile z=new ZipFile(apk(stage))){
                Set<String> seen=new HashSet<>();
                Enumeration<? extends ZipEntry> entries=z.entries();
                while(entries.hasMoreElements())check(seen.add(entries.nextElement().getName()),"duplicate original ZIP entry");
                for(int i=0;i<LIBS.length;i++){
                    ZipEntry e=z.getEntry("lib/arm64-v8a/"+LIBS[i]);check(e!=null&&!e.isDirectory()&&e.getSize()==SIZES[i],"missing original ARM64 library");
                    try(InputStream lib=z.getInputStream(e)){copyReadonly(lib,new File(libs(stage),LIBS[i]),SIZES[i]);}
                }
            }
            check(new File(stage,"ready").createNewFile(),"ready marker creation failed");
            verify(c,stage);
            check(!r.exists()&&stage.renameTo(r),"private staging publication failed");
        }finally{
            if(stage.exists())deleteOwn(stage);
        }
    }
    private static void deleteOwn(File f){
        if(f.isDirectory()){File[] children=f.listFiles();if(children!=null)for(File x:children)deleteOwn(x);}
        f.delete();
    }
    static void stage(Context c,String line)throws IOException{stage(c,false,line);}
    static void stage(Context c,boolean engine,String line)throws IOException{
        try(FileOutputStream out=new FileOutputStream(receipt(c,engine),true)){
            out.write((line+"\n").getBytes(StandardCharsets.UTF_8));out.getFD().sync();
        }
    }
    static String readReport(Context c){return readReport(c,false);}
    static String readReport(Context c,boolean engine){
        File f=receipt(c,engine);if(!f.isFile())return "No original-client run yet.";
        try(FileInputStream in=new FileInputStream(f);ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] b=new byte[4096];for(int n;(n=in.read(b))!=-1;){if(out.size()+n>65536)return "Report size limit reached";out.write(b,0,n);}
            return new String(out.toByteArray(),StandardCharsets.UTF_8);
        }catch(IOException e){return "Cannot read report";}
    }
    static String error(Throwable t){
        Throwable e=t;while(e.getCause()!=null&&e.getCause()!=e)e=e.getCause();
        String m=e.getMessage();if(m==null)m="";
        m=m.replace('\n',' ').replace('\r',' ');
        return e.getClass().getSimpleName()+": "+m.substring(0,Math.min(m.length(),300));
    }
}
