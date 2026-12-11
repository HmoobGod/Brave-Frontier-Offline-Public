package org.bravefrontier.cv29activity;

import android.content.Context;
import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;

/** Private, lazy, atomic staging from packaged Android assets. No network or save paths. */
final class EmbeddedBulkSource implements BulkArchiveCatalog.PackSource {
    static final String INDEX_SHA="f4ea35cdbc78adb92c1a876aa91f70c5aebef178b0f36f220cd6c791899d6075";
    static final long INDEX_SIZE=7105226L;
    static final int ADDED=70780;
    static final String PREFIX="offline-bulk/";
    private final Context context;
    private final Path root;
    private final Map<String,String> verified=new HashMap<>();
    EmbeddedBulkSource(Context c)throws IOException {
        context=c;
        Path parent=c.getFilesDir().toPath().toRealPath();
        root=parent.resolve("cv73-bulk-archives");
        if(!Files.exists(root,LinkOption.NOFOLLOW_LINKS)) Files.createDirectories(root);
        if(!Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS)||!root.toRealPath().equals(root))throw new IOException("bulk private root");
    }
    private static MessageDigest digest(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private static String hex(byte[] a){StringBuilder b=new StringBuilder(64);for(byte x:a){b.append(Character.forDigit((x&255)>>>4,16));b.append(Character.forDigit(x&15,16));}return b.toString();}
    private static void check(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
    private static String hash(Path p)throws IOException{MessageDigest h=digest();try(InputStream in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;){if(n>0)h.update(b,0,n);}}return hex(h.digest());}
    private synchronized Path stage(String name,long size,String sha)throws IOException {
        check(name.equals("bulk-index.bin")||name.matches("BF1_[A-Za-z0-9_.-]+_part[0-9]{3}\\.zip"),"bulk asset name");
        check(root.toRealPath().equals(root),"bulk root changed");
        Path out=root.resolve(name);
        if(Files.exists(out,LinkOption.NOFOLLOW_LINKS)){
            check(Files.isRegularFile(out,LinkOption.NOFOLLOW_LINKS)&&out.toRealPath().equals(out)&&Files.size(out)==size,"bulk staged file invalid");
            if(!sha.equals(verified.get(name))) {check(hash(out).equals(sha),"bulk staged SHA mismatch");verified.put(name,sha);}
            return out;
        }
        check(root.toFile().getUsableSpace()>=size+16L*1024*1024,"insufficient private storage for bulk asset");
        Path tmp=Files.createTempFile(root,".stage-",".tmp");
        try{
            MessageDigest h=digest();long total=0;
            try(InputStream in=context.getAssets().open(PREFIX+name);FileOutputStream os=new FileOutputStream(tmp.toFile())){
                byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;){if(n==0)continue;total+=n;check(total<=size,"bulk asset length exceeded");h.update(b,0,n);os.write(b,0,n);}os.getFD().sync();
            }
            check(total==size&&hex(h.digest()).equals(sha),"bulk packaged asset integrity");
            check(!Files.exists(out,LinkOption.NOFOLLOW_LINKS),"bulk publication collision");
            // Single engine process; stage is synchronized and the directory is app-private.
            Files.move(tmp,out,StandardCopyOption.ATOMIC_MOVE);
            verified.put(name,sha);return out;
        }finally{Files.deleteIfExists(tmp);}
    }
    static boolean indexPresent(Context c){
        Path p=c.getFilesDir().toPath().resolve("cv73-bulk-archives/bulk-index.bin");
        try{return Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)==INDEX_SIZE;}catch(IOException e){return false;}
    }
    Path index()throws IOException{return stage("bulk-index.bin",INDEX_SIZE,INDEX_SHA);}
    @Override public Path acquire(BulkArchiveCatalog.Pack p)throws IOException{return stage(p.name,p.size,p.sha256());}
}
