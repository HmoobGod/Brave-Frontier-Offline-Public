package org.bravefrontier.cv29activity;
import java.nio.file.*;
import java.io.*;
import java.util.Arrays;
final class TutorialDefaultsTest{
 static int checks;static void ck(boolean b){if(!b)throw new AssertionError();checks++;}
 interface Attempt{void run()throws Exception;}
 static void reject(Attempt a)throws Exception{try{a.run();throw new AssertionError("accepted invalid data");}catch(IOException expected){checks++;}}
 public static void main(String[] args)throws Exception{
  reject(()->TutorialDefaults.enable(null));reject(()->TutorialDefaults.enable(new byte[1982]));reject(()->TutorialDefaults.enable(new byte[0]));
  Path root=Files.createTempDirectory("cv57");try{reject(()->TutorialDefaults.verify(root.toFile()));reject(()->TutorialDefaults.stage(root.toFile()));Files.createDirectories(root.resolve("system"));Path f=root.resolve("system/features.json");Files.write(f,new byte[1982]);reject(()->TutorialDefaults.stage(root.toFile()));reject(()->TutorialDefaults.verify(root.toFile()));
  if(args.length==1){byte[] original=Files.readAllBytes(Paths.get(args[0]));byte[] updated=TutorialDefaults.enable(original);ck(original.length==updated.length);int diff=0;for(int i=0;i<original.length;i++)if(original[i]!=updated[i]){diff++;ck(original[i]=='0'&&updated[i]=='1');}ck(diff==1);ck(TutorialDefaults.OLD.equals(TutorialDefaults.hash(original)));ck(TutorialDefaults.NEW.equals(TutorialDefaults.hash(updated)));reject(()->TutorialDefaults.enable(updated));Files.write(f,original);TutorialDefaults.stage(root.toFile());ck(Arrays.equals(updated,Files.readAllBytes(f)));TutorialDefaults.verify(root.toFile());checks++;reject(()->TutorialDefaults.stage(root.toFile()));byte[] tampered=updated.clone();tampered[0]=' ';Files.write(f,tampered);reject(()->TutorialDefaults.verify(root.toFile()));}
  }finally{Files.deleteIfExists(root.resolve("system/features.json"));Files.deleteIfExists(root.resolve("system"));Files.deleteIfExists(root);}System.out.println(checks+" tutorial setting checks PASS");
 }
}
