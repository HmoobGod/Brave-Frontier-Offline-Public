package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.MessageDigest;
/** Apply the explicit offline tutorial option only to a fresh, verified staging tree. */
final class TutorialDefaults {
 static final String OLD="94d79bff788d7beff70a722df2b134f1d5e5ffe341fea17d3c8827a41ce1cfa8", NEW="304a87ccd0e536634d52b70ce0ebcf40cbbf14d060b0f063e157c6c5e634e1cf";
 static String hash(byte[] b)throws Exception{StringBuilder s=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(b))s.append(String.format(java.util.Locale.ROOT,"%02x",x&255));return s.toString();}
 static byte[] enable(byte[] b)throws Exception{
  if(b==null||b.length!=1982||!OLD.equals(hash(b)))throw new IOException("unexpected original feature configuration");
  String s=new String(b,StandardCharsets.UTF_8),from="\"tutorial_skip\": 0",to="\"tutorial_skip\": 1";
  int p=s.indexOf(from);if(p<0||p!=s.lastIndexOf(from))throw new IOException("tutorial setting ambiguous");
  byte[] out=(s.substring(0,p)+to+s.substring(p+from.length())).getBytes(StandardCharsets.UTF_8);
  if(!NEW.equals(hash(out)))throw new IOException("tutorial configuration result mismatch");return out;
 }
 static File config(File root)throws IOException{
  File f=new File(root,"system/features.json");if(!f.isFile()||f.length()!=1982||!f.getCanonicalFile().equals(new File(root.getCanonicalFile(),"system/features.json")))throw new IOException("invalid feature configuration path");return f;
 }
 static void stage(File root)throws Exception{
  File f=config(root);byte[] b=enable(Files.readAllBytes(f.toPath()));
  // Staging tree has not been published or opened by the server; failed import discards it.
  try(FileOutputStream o=new FileOutputStream(f)){o.write(b);o.getFD().sync();}verify(root);
 }
 static void verify(File root)throws Exception{if(!NEW.equals(hash(Files.readAllBytes(config(root).toPath()))))throw new IOException("tutorial configuration changed");}
}
