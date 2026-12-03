package org.bravefrontier.cv29activity;

import java.io.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.*;

/** Immutable exact-name catalog, loaded only from the pinned private pack. */
public final class ContentCatalog {
    private static final int CAP=16*1024*1024, CATALOG_CAP=128*1024;
    private static final String HOST="bf-offline.invalid";
    private final Path root;
    private final List<Entry> entries;
    private final Map<String,Integer> ids;
    private static final class Entry {
        final String name, sha; final int size;
        Entry(String n,int s,String h){name=n;size=s;sha=h;}
    }
    private ContentCatalog(Path root,List<Entry> entries,Map<String,Integer> ids){this.root=root;this.entries=Collections.unmodifiableList(entries);this.ids=Collections.unmodifiableMap(ids);}
    static String hash(byte[] data){
        try {byte[] h=MessageDigest.getInstance("SHA-256").digest(data);StringBuilder b=new StringBuilder(64);for(byte v:h){b.append(Character.forDigit((v&255)>>>4,16));b.append(Character.forDigit(v&15,16));}return b.toString();}
        catch(NoSuchAlgorithmException e){throw new IllegalStateException(e);}
    }
    static boolean leaf(String s){return s!=null&&s.length()<=200&&s.matches("content/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+")&&!Arrays.asList(s.split("/")).contains(".")&&!Arrays.asList(s.split("/")).contains("..")&&!s.startsWith("content/sgtext/");}
    public static ContentCatalog load(File pack,String expected,int count)throws IOException {
        if(count<1||count>512||expected==null||!expected.matches("[0-9a-f]{64}"))throw new IOException("content catalog configuration");
        Path base=pack.toPath().toRealPath();
        Path file=base.resolve("system/cv60-content.tsv");
        Path root=base.resolve("game_content");
        if(!Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS)||!root.toRealPath().equals(root)||!file.toRealPath().equals(file))throw new IOException("content catalog path");
        byte[] body=bounded(file,CATALOG_CAP);
        if(!hash(body).equals(expected))throw new IOException("content catalog integrity");
        String text=new String(body,StandardCharsets.US_ASCII);
        if(!text.endsWith("\n"))throw new IOException("content catalog terminator");
        ArrayList<Entry> list=new ArrayList<>();HashMap<String,Integer> map=new HashMap<>();
        String prior="";
        for(String line:text.substring(0,text.length()-1).split("\n",-1)){
            String[] row=line.split("\t",-1);
            if(row.length!=3||!leaf(row[0])||row[0].compareTo(prior)<=0||!row[1].matches("[1-9][0-9]{0,7}")||!row[2].matches("[0-9a-f]{64}"))throw new IOException("content catalog row");
            int n=Integer.parseInt(row[1]);if(n>CAP||list.size()>=count)throw new IOException("content catalog bounds");
            Path p=root.resolve(row[0]);if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.toRealPath().equals(p)||Files.size(p)!=n)throw new IOException("content catalog file missing or changed");
            map.put(row[0],list.size());list.add(new Entry(row[0],n,row[2]));prior=row[0];
        }
        if(list.size()!=count)throw new IOException("content catalog count");
        return new ContentCatalog(root,list,map);
    }
    private static byte[] bounded(Path p,int cap)throws IOException{
        if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS))throw new IOException("content file unavailable");
        long size=Files.size(p);if(size<=0||size>cap)throw new IOException("content file bounds");
        byte[] b=new byte[(int)size];
        try(InputStream in=Files.newInputStream(p,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){
            int pos=0;while(pos<b.length){int n=in.read(b,pos,b.length-pos);if(n<=0)throw new IOException("content file truncated");pos+=n;}
            if(in.read()!=-1)throw new IOException("content file grew");
        }return b;
    }
    // Cache tag comes from the exact private pack's F_CDN version row.
    // It is never forwarded, and never changes the selected immutable bytes.
    public static final String CDN_QUERY="v=132";
    static boolean cacheQuery(String raw){return raw==null||CDN_QUERY.equals(raw);}
    private static boolean origin(URI u,boolean resource){String s=u.getScheme();return ("http".equals(s)||"https".equals(s))&&HOST.equals(u.getHost())&&u.getRawUserInfo()==null&&(resource?cacheQuery(u.getRawQuery()):u.getRawQuery()==null)&&u.getRawFragment()==null&&(u.getPort()==-1||u.getPort()==("http".equals(s)?80:443))&&(u.getRawAuthority().equals(HOST)||u.getRawAuthority().equals(HOST+":"+u.getPort()));}
    public int classify(String method,String target,String url,boolean clean){
        if(!clean||!"GET".equals(method)||target==null||url==null||target.length()>64||url.length()>256)return -1;
        try{URI t=new URI(target),u=new URI(url);if(!origin(t,false)||!origin(u,true)||!t.getScheme().equals(u.getScheme())||!"".equals(t.getRawPath()))return -1;
            String path=u.getRawPath();if(path==null)return -1;
            if(!path.startsWith("/content/"))return -1;String name=path.substring(1);if(!leaf(name))return -1;
            Integer id=ids.get(name);return id==null?-1:id;
        }catch(java.net.URISyntaxException|IllegalArgumentException e){return -1;}
    }
    public int count(){return entries.size();}
    public byte[] read(int id)throws IOException{
        if(id<0||id>=entries.size())throw new IOException("content index");Entry e=entries.get(id);Path p=root.resolve(e.name);
        if(!p.toRealPath().equals(p))throw new IOException("content path changed");
        byte[] b=bounded(p,e.size);if(b.length!=e.size||!hash(b).equals(e.sha))throw new IOException("content data integrity");return b;
    }
}
