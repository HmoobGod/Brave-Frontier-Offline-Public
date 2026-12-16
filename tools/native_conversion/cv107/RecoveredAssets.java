package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;

/** Private signed-APK manifest admits only exact original member names. No ZIP extraction or remote access. */
final class RecoveredAssets {
    static final int MAX_PACK=32*1024*1024, MAX_MEMBER=16*1024*1024, MAX_MANIFEST=256*1024, MAX_COUNT=4096;
    static final long MAX_EXPANDED=128L*1024*1024;
    private final Path pack; private final List<Pin> rows; private final Map<String,Integer> ids;
    private static final class Pin {final String name,sha;final int size;Pin(String n,int s,String h){name=n;size=s;sha=h;}}
    private static final class Manifest {String sha;long size;List<Pin> rows=new ArrayList<>();}
    private RecoveredAssets(Path p,List<Pin> r){pack=p;rows=Collections.unmodifiableList(new ArrayList<>(r));Map<String,Integer> m=new HashMap<>();for(int i=0;i<r.size();i++)m.put(r.get(i).name,i);ids=Collections.unmodifiableMap(m);}
    private static void require(boolean ok,String why)throws IOException{if(!ok)throw new IOException(why);}
    private static MessageDigest digest(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte x:b){s.append(Character.forDigit((x&255)>>>4,16));s.append(Character.forDigit(x&15,16));}return s.toString();}
    static String hash(byte[] b){return hex(digest().digest(b));}
    static boolean safeName(String n){return n!=null&&n.length()<=200&&n.matches("content/(?:[A-Za-z0-9_.()~!-]+/)*[A-Za-z0-9_.()~!-]+")&&!Arrays.asList(n.split("/")).contains(".")&&!Arrays.asList(n.split("/")).contains("..")&&!n.startsWith("content/sgtext/");}
    private static Manifest parse(byte[] bytes)throws IOException{
        require(bytes!=null&&bytes.length>0&&bytes.length<=MAX_MANIFEST,"recovered manifest length");
        for(byte b:bytes)require(b==10||b==9||b>=32&&b<127,"recovered manifest ASCII");
        String text=new String(bytes,StandardCharsets.US_ASCII);require(text.endsWith("\n"),"recovered manifest terminator");String[] lines=text.substring(0,text.length()-1).split("\n",-1);String[] head=lines[0].split("\t",-1);
        require(head.length==4&&head[0].equals("CV107-R1")&&head[1].matches("[a-f0-9]{64}")&&head[2].matches("[1-9][0-9]{0,8}")&&head[3].matches("[1-9][0-9]{0,3}"),"recovered manifest header");
        Manifest m=new Manifest();m.sha=head[1];m.size=Long.parseLong(head[2]);int count=Integer.parseInt(head[3]);require(m.size<=MAX_PACK&&count<=MAX_COUNT&&lines.length==count+1,"recovered manifest bounds");String prior="";long expanded=0;
        for(int i=1;i<lines.length;i++){String[] r=lines[i].split("\t",-1);require(r.length==3&&safeName(r[0])&&r[0].compareTo(prior)>0&&r[1].matches("[1-9][0-9]{0,7}")&&r[2].matches("[a-f0-9]{64}"),"recovered manifest row");int size=Integer.parseInt(r[1]);expanded+=size;require(size<=MAX_MEMBER&&expanded<=MAX_EXPANDED,"recovered expanded bounds");m.rows.add(new Pin(r[0],size,r[2]));prior=r[0];}return m;
    }
    private static byte[] member(ZipFile z,Pin p)throws IOException{
        ZipEntry e=z.getEntry(p.name);require(e!=null&&!e.isDirectory()&&e.getSize()==p.size,"recovered member size");byte[] result=new byte[p.size];
        try(InputStream in=z.getInputStream(e)){int pos=0;while(pos<result.length){int n=in.read(result,pos,result.length-pos);require(n>0,"recovered member truncated");pos+=n;}require(in.read()==-1,"recovered member grew");}require(hash(result).equals(p.sha),"recovered member SHA");return result;
    }
    private static void verify(Path p,Manifest m)throws IOException{
        require(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&p.toRealPath().equals(p)&&Files.size(p)==m.size,"recovered pack path/size");MessageDigest d=digest();
        try(InputStream in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)d.update(b,0,n);}require(hex(d.digest()).equals(m.sha),"recovered pack SHA");
        try(ZipFile z=new ZipFile(p.toFile())){Set<String> names=new HashSet<>();Enumeration<? extends ZipEntry> entries=z.entries();while(entries.hasMoreElements()){ZipEntry e=entries.nextElement();require(!e.isDirectory()&&names.add(e.getName())&&names.size()<=m.rows.size(),"recovered pack members");}require(names.size()==m.rows.size(),"recovered pack count");for(Pin r:m.rows){require(names.contains(r.name),"recovered member absent");member(z,r);}}
    }
    static synchronized RecoveredAssets open(Path files,byte[] manifest,InputStream source)throws IOException{
        Manifest m=parse(manifest);Path root=files.toRealPath();require(Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS),"recovered private root");Path p=root.resolve("cv107-recovered-"+m.sha+".zip");
        if(!Files.exists(p,LinkOption.NOFOLLOW_LINKS)){
            require(source!=null,"recovered pack not installed");Path t=Files.createTempFile(root,"cv107-stage-",".tmp");try{long total=0;byte[] b=new byte[65536];try(FileOutputStream out=new FileOutputStream(t.toFile())){for(int n;(n=source.read(b))!=-1;){total+=n;require(total<=m.size,"recovered pack length");out.write(b,0,n);}out.getFD().sync();}require(total==m.size,"recovered pack truncated");verify(t,m);require(t.toFile().setReadOnly(),"recovered pack seal");require(!Files.exists(p,LinkOption.NOFOLLOW_LINKS),"recovered publication collision");Files.move(t,p,StandardCopyOption.ATOMIC_MOVE);}finally{Files.deleteIfExists(t);}
        }
        verify(p,m);return new RecoveredAssets(p,m.rows);
    }
    int count(){return rows.size();}String name(int id){return rows.get(id).name;}int find(String name){Integer n=ids.get(name);return n==null?-1:n;}
    byte[] read(int id)throws IOException{require(id>=0&&id<rows.size()&&Files.isRegularFile(pack,LinkOption.NOFOLLOW_LINKS)&&pack.toRealPath().equals(pack),"recovered content ID/path");try(ZipFile z=new ZipFile(pack.toFile())){return member(z,rows.get(id));}}
}
