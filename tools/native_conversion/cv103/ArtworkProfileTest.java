package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.file.*;
import java.util.Arrays;
public final class ArtworkProfileTest {
 static int count;
 static void ck(boolean v){count++;if(!v)throw new AssertionError("assertion "+count);}
 interface Trial {void run()throws Exception;}
 static void refuses(Trial t)throws Exception{try{t.run();throw new AssertionError("unexpected admission");}catch(IOException expected){count++;}}
 public static void main(String[] args)throws Exception{
  refuses(()->OfflineArtworkProfile.banners(new byte[0]));refuses(()->OfflineArtworkProfile.gacha(new byte[0]));
  Path root=Files.createTempDirectory("cv103-artwork-");Path b=root.resolve(OfflineArtworkProfile.BANNER),g=root.resolve(OfflineArtworkProfile.GACHA);
  Files.createDirectories(b.getParent());Files.createDirectories(g.getParent());
  try{
   Files.write(b,new byte[]{1});Files.write(g,new byte[]{2});refuses(()->OfflineArtworkProfile.stage(root.toFile()));ck(Arrays.equals(Files.readAllBytes(b),new byte[]{1}));ck(Arrays.equals(Files.readAllBytes(g),new byte[]{2}));
   if(args.length==1){Path fixture=Paths.get(args[0]);byte[] oldb=Files.readAllBytes(fixture.resolve("banner.before.json")),oldg=Files.readAllBytes(fixture.resolve("gacha.before.json"));
    Files.write(b,oldb);Files.write(g,oldg);Files.createDirectory(root.resolve("save"));refuses(()->OfflineArtworkProfile.stage(root.toFile()));ck(Arrays.equals(Files.readAllBytes(b),oldb));ck(Arrays.equals(Files.readAllBytes(g),oldg));Files.delete(root.resolve("save"));
    OfflineArtworkProfile.stage(root.toFile());ck(Arrays.equals(Files.readAllBytes(b),Files.readAllBytes(fixture.resolve("banner.after.json"))));ck(Arrays.equals(Files.readAllBytes(g),Files.readAllBytes(fixture.resolve("gacha.after.json"))));OfflineArtworkProfile.verify(root.toFile());count++;
    refuses(()->OfflineArtworkProfile.stage(root.toFile()));Files.write(g,new byte[]{3});refuses(()->OfflineArtworkProfile.verify(root.toFile()));
   }
  }finally{Files.deleteIfExists(b);Files.deleteIfExists(g);Files.deleteIfExists(b.getParent());Files.deleteIfExists(g.getParent());Files.deleteIfExists(root);}
  System.out.println("CV103 artwork profile: "+count+" assertions PASS");
 }
}
