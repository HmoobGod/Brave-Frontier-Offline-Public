package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
public final class MstCatalogTest56 {
 static int checks;
 static void ck(boolean b){checks++;if(!b)throw new AssertionError("check "+checks);}
 interface Trial {void run()throws IOException;}
 static void rejects(Trial r){try{r.run();throw new AssertionError("accepted invalid input");}catch(IOException expected){checks++;}}
 static final String ORIGIN="https://bf-offline.invalid";
 static void cleanup(Path p)throws IOException{try(java.util.stream.Stream<Path>s=Files.walk(p)){for(Path a:s.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.delete(a);}}
 public static void main(String[] args)throws Exception{
 Path base=Files.createTempDirectory("cv55-catalog-");try{
 Path d=Files.createDirectories(base.resolve("game_content/mst")),sys=Files.createDirectories(base.resolve("system"));Path list=sys.resolve("cv55-mst.tsv");
 String a="Ver1002_abc.dat",b="Ver10_xyz_1.dat";
 byte[] first={1,2,3},second={4,5};Files.write(d.resolve(a),first);Files.write(d.resolve(b),second);
 String rows=a+"\t3\t"+MstCatalog.hash(first)+"\n"+b+"\t2\t"+MstCatalog.hash(second)+"\n"; // lexical order a before b
 byte[] body=rows.getBytes(StandardCharsets.US_ASCII);Files.write(list,body);String hash=MstCatalog.hash(body);
 MstCatalog c=MstCatalog.load(base.toFile(),hash,2);ck(c.count()==2);
 ck(c.classify("GET",ORIGIN,ORIGIN+"/mst/"+a,true)==0);ck(c.classify("GET",ORIGIN,ORIGIN+"/mst/"+b,true)==1);
 ck(c.classify("GET","http://bf-offline.invalid","http://bf-offline.invalid/mst/"+a,true)==0);
 ck(c.classify("GET",ORIGIN+":443",ORIGIN+"/mst/"+a,true)==0);
 ck(c.classify("GET",ORIGIN,ORIGIN+":443/mst/"+a,true)==0);
 ck(Arrays.equals(first,c.read(0)));ck(Arrays.equals(second,c.read(1)));
 ck(c.classify("GET",ORIGIN,ORIGIN+"/mst/"+a+"?v=132",true)==0);
 ck(c.classify("GET",ORIGIN,ORIGIN+"/mst/"+b+"?v=132",true)==1);
 ck(c.classify("GET",ORIGIN+":443",ORIGIN+":443/mst/"+a+"?v=132",true)==0);
 ck(c.classify("GET","http://bf-offline.invalid","http://bf-offline.invalid/mst/"+a+"?v=132",true)==0);
 for(String q:new String[]{"v=","v=0","v=133","v=0132","v=-1","v=2147483648","V=132","%76=132","v=%31%33%32","v=132&v=132","v=132&x=1","v=132;","v=132#x","v=132%00","v=132?x=1"})ck(c.classify("GET",ORIGIN,ORIGIN+"/mst/"+a+"?"+q,true)==-1);
 ck(c.classify("GET",ORIGIN+"?v=132",ORIGIN+"/mst/"+a+"?v=132",true)==-1);
 ck(c.classify("GET",ORIGIN,ORIGIN+"/mst/"+a+"?v=132",false)==-1);
 ck(c.classify("POST",ORIGIN,ORIGIN+"/mst/"+a+"?v=132",true)==-1);
 ck(c.classify("GET",ORIGIN,"https://evil.invalid/mst/"+a+"?v=132",true)==-1);
 ck(c.classify("GET",ORIGIN,ORIGIN+"/mst/Ver999_missing.dat?v=132",true)==-1);
 ck(c.classify("GET",ORIGIN,ORIGIN+"/mst/../mst/"+a+"?v=132",true)==-1);
 for(String url:new String[]{ORIGIN+"/mst/Ver999_missing.dat",ORIGIN+"/mst/../mst/"+a,ORIGIN+"/mst/%56"+a.substring(1),ORIGIN+"/mst/"+a+"?x=1",ORIGIN+"/mst/"+a+"#x",ORIGIN+"/content/"+a,ORIGIN+"/mst//"+a,"https://evil.invalid/mst/"+a,"https://bf-offline.invalid.evil.invalid/mst/"+a,"https://evil@bf-offline.invalid/mst/"+a,ORIGIN+":8443/mst/"+a,"file:///mst/"+a,"http://bf-offline.invalid/mst/"+a,"/mst/"+a})ck(c.classify("GET",ORIGIN,url,true)==-1);
 for(String target:new String[]{null,"https://evil.invalid",ORIGIN+"/",ORIGIN+"?x=1",ORIGIN+":444",ORIGIN+"#x","http://bf-offline.invalid"})ck(c.classify("GET",target,ORIGIN+"/mst/"+a,true)==-1);
 ck(c.classify("POST",ORIGIN,ORIGIN+"/mst/"+a,true)==-1);ck(c.classify("GET",ORIGIN,ORIGIN+"/mst/"+a,false)==-1);
 rejects(()->c.read(-1));rejects(()->c.read(2));rejects(()->MstCatalog.load(base.toFile(),"0".repeat(64),2));rejects(()->MstCatalog.load(base.toFile(),hash,1));rejects(()->MstCatalog.load(base.toFile(),hash,3));
 Files.write(d.resolve(a),new byte[]{9,9,9});rejects(()->c.read(0));Files.write(d.resolve(a),first);
 Files.write(d.resolve(a),new byte[]{1,2});rejects(()->c.read(0));rejects(()->MstCatalog.load(base.toFile(),hash,2));Files.write(d.resolve(a),first);
 Files.delete(d.resolve(a));rejects(()->c.read(0));rejects(()->MstCatalog.load(base.toFile(),hash,2));Files.createSymbolicLink(d.resolve(a),d.resolve(b));rejects(()->c.read(0));rejects(()->MstCatalog.load(base.toFile(),hash,2));Files.delete(d.resolve(a));Files.write(d.resolve(a),first);
 for(String bad:new String[]{rows+rows,rows.replace(a,"../"+a),rows.replace("\t3\t","\t99999999\t"),rows.substring(0,rows.length()-1),rows.replace("\t3\t","\t03\t"),rows.replace("\t3\t","\t0\t")}){byte[] v=bad.getBytes(StandardCharsets.US_ASCII);Files.write(list,v);rejects(()->MstCatalog.load(base.toFile(),MstCatalog.hash(v),2));}
 System.out.println("PASS CV56 catalog fixture checks: "+checks);
 }finally{cleanup(base);}
 if(args.length==1){File root=new File(args[0]);MstCatalog c=MstCatalog.load(root,"d748e0b00896bc9b84a44e008568271dce6c39f10fe405b22566c3d158d52276",147);int files=0;long bytes=0;for(String line:Files.readAllLines(root.toPath().resolve("system/cv55-mst.tsv"),StandardCharsets.US_ASCII)){String name=line.split("\t")[0];int id=c.classify("GET",ORIGIN,ORIGIN+"/mst/"+name,true);ck(id>=0);ck(c.classify("GET",ORIGIN,ORIGIN+"/mst/"+name+"?v=132",true)==id);byte[] data=c.read(id);ck(MstCatalog.hash(data).equals(line.split("\t")[2]));files++;bytes+=data.length;}ck(files==147&&bytes==92136160L);System.out.println("PASS CV56 actual original catalog: "+files+" files, "+bytes+" bytes, all exact SHA-256");}
 }
}
