package org.bravefrontier.cv29activity;

import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;

/** App-private immutable resource generation; never operates on the save or cache roots. */
final class PersistentResources {
    static final String DIR="cv106-resources-v1";
    static final class Pin {
        final String name, sha; final long size;
        Pin(String n,long s,String h){name=n;size=s;sha=h;}
        String leaf(){return name.substring(name.lastIndexOf('/')+1);}
    }
    static final class Inventory {
        final Map<String,Pin> pins=new LinkedHashMap<>(); final long total; final String generation;
        Inventory(Pin[] entries,String generation)throws IOException{
            require(generation.matches("[a-f0-9]{64}"),"generation identity");this.generation=generation;
            Set<String> leaves=new HashSet<>();long sum=0;
            for(Pin p:entries){require(p.name.matches("assets/offline-(bulk|packs|client)/[A-Za-z0-9_.-]+")&&!p.leaf().equals(".")&&!p.leaf().equals("..")&&p.size>0&&p.sha.matches("[a-f0-9]{64}")&&leaves.add(p.leaf())&&pins.put(p.name,p)==null,"invalid resource pin");sum=Math.addExact(sum,p.size);}
            total=sum;
        }
    }
    interface Progress {void onProgress(int completed,int total);}
    private static void require(boolean b,String message)throws IOException{if(!b)throw new IOException(message);}
    private static MessageDigest digest(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte x:b){s.append(Character.forDigit((x&255)>>>4,16));s.append(Character.forDigit(x&15,16));}return s.toString();}
    private static boolean exists(Path p){return Files.exists(p,LinkOption.NOFOLLOW_LINKS);}
    private static Path root(Path parent)throws IOException{Path p=parent.toRealPath();require(Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS),"private parent");return p.resolve(DIR);}
    private static void directory(Path p)throws IOException{require(Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)&&p.toRealPath().equals(p),"invalid resource directory");}
    private static void regular(Path p,long size)throws IOException{require(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&p.toRealPath().equals(p)&&Files.size(p)==size,"resource path/size: "+p.getFileName());}
    static boolean ready(Path parent,Inventory inv)throws IOException{
        Path r=root(parent);if(!exists(r))return false;directory(r);Path m=r.resolve(".complete");regular(m,64);require(inv.generation.equals(new String(Files.readAllBytes(m),java.nio.charset.StandardCharsets.US_ASCII)),"resource generation mismatch");
        for(Pin p:inv.pins.values())regular(r.resolve(p.leaf()),p.size);return true;
    }
    static Path file(Path parent,Inventory inv,String asset)throws IOException{
        Pin p=inv.pins.get("assets/"+asset);require(p!=null,"resource not pinned");Path r=root(parent);directory(r);Path m=r.resolve(".complete");regular(m,64);require(inv.generation.equals(new String(Files.readAllBytes(m),java.nio.charset.StandardCharsets.US_ASCII)),"resource generation mismatch");Path f=r.resolve(p.leaf());regular(f,p.size);return f;
    }
    private static void removeStage(Path stage)throws IOException{
        if(!exists(stage))return;directory(stage);
        try(DirectoryStream<Path> entries=Files.newDirectoryStream(stage)){for(Path p:entries){require(!Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS),"unexpected staging directory");Files.delete(p);}}
        Files.delete(stage);
    }
    /** Consume exact pinned CV104 archive; stream payloads once, no full APK copy, no ZIP path extraction. */
    static synchronized void install(Path parent,Inventory inv,InputStream source,long archiveSize,String archiveSha,Progress progress)throws IOException{
        Path r=root(parent);if(ready(parent,inv))return;
        Path stage=r.resolveSibling(DIR+".staging");removeStage(stage);
        require(parent.toFile().getUsableSpace()>=Math.addExact(inv.total,64L*1024*1024),"not enough space for offline resources");
        Files.createDirectory(stage);
        MessageDigest archiveHash=digest();Set<String> seen=new HashSet<>(),done=new HashSet<>();byte[] buf=new byte[65536];long ignored=0;
        try{
            CountingInput counted=new CountingInput(source,archiveSize);DigestInputStream hashed=new DigestInputStream(counted,archiveHash);
            try(ZipInputStream zip=new ZipInputStream(hashed)){
                for(ZipEntry e;(e=zip.getNextEntry())!=null;){
                    require(seen.size()<4096&&seen.add(e.getName()),"duplicate/excess archive entries");Pin pin=inv.pins.get(e.getName());
                    if(pin==null){for(int n;(n=zip.read(buf))!=-1;){ignored+=n;require(ignored<=256L*1024*1024,"unexpected shell size");}}
                    else{
                        require(!e.isDirectory()&&(e.getSize()<0||e.getSize()==pin.size),"wrong payload length");Path dst=stage.resolve(pin.leaf());MessageDigest sha=digest();long size=0;
                        try(FileOutputStream out=new FileOutputStream(dst.toFile())){for(int n;(n=zip.read(buf))!=-1;){size+=n;require(size<=pin.size,"payload length exceeded");sha.update(buf,0,n);out.write(buf,0,n);}out.getFD().sync();}
                        require(size==pin.size&&hex(sha.digest()).equals(pin.sha),"payload checksum: "+pin.leaf());require(dst.toFile().setReadOnly(),"resource seal");done.add(pin.name);progress.onProgress(done.size(),inv.pins.size());
                    }
                    zip.closeEntry();
                }
                // ZIP reader stops at the signing block/central directory; hash every remaining byte.
                while(hashed.read(buf)!=-1){}
                require(counted.count==archiveSize&&hex(archiveHash.digest()).equals(archiveSha),"source APK checksum mismatch");
            }
            require(done.equals(inv.pins.keySet()),"missing resources");
            try(FileOutputStream m=new FileOutputStream(stage.resolve(".complete").toFile())){m.write(inv.generation.getBytes(java.nio.charset.StandardCharsets.US_ASCII));m.getFD().sync();}
            require(!exists(r),"resource publication collision");Files.move(stage,r,StandardCopyOption.ATOMIC_MOVE);
            require(ready(parent,inv),"resource publication failed");
        }finally{removeStage(stage);}
    }
    private static final class CountingInput extends FilterInputStream{
        long count; final long limit;CountingInput(InputStream in,long n){super(in);limit=n;}
        private void add(int n)throws IOException{if(n>0){count+=n;require(count<=limit,"source APK too large");}}
        @Override public int read()throws IOException{int b=in.read();if(b>=0)add(1);return b;}
        @Override public int read(byte[] b,int off,int len)throws IOException{int n=in.read(b,off,len);add(n);return n;}
    }
}
