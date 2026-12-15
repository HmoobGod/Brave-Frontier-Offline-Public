package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
/** Separate fresh-install offline profile. Preserve original resource pack, saves, and all summon mechanics. */
final class OfflineArtworkProfile {
 static final String BANNER="mst/banner_info_mst.json", GACHA="archive/gacha.json";
 static final String BOLD="d9790989e3f7043575935bc944f97a9299a78e0d3cdcf7a0ca04ff5975d62862", BNEW="690fb6aff647f49da778816600e6ec086cb08567fbe76cab5c35a65f67333bfa", GOLD="0e4a79d2cae030987b9e65b73d836c2675463cf832d48bf30d6a7112a4842748", GNEW="ace1b5d18abb9fd77dc4b9bcc4b81e9445c9ec067bd8d326fcc9ff9ac713b337";
 private static final int[][] BANNER_EDITS={{2889,4631}};
 private static final int[][] GACHA_EDITS={{98504,98527},{102880,102901},{103942,103963},{104719,104746},{105964,105992},{106737,106761},{107539,107571},{108598,108625},{183622,183652}};
 private static final byte[] DEFAULT_ART="gacha_rare_bg_img.png".getBytes(StandardCharsets.US_ASCII);
 static String hash(byte[] b)throws IOException{try{StringBuilder s=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(b))s.append(String.format(java.util.Locale.ROOT,"%02x",x&255));return s.toString();}catch(java.security.NoSuchAlgorithmException e){throw new IOException(e);}}
 private static byte[] transform(byte[] in,String old,String wanted,int[][] edits,byte[] replacement)throws IOException{
  if(in==null||!hash(in).equals(old))throw new IOException("offline artwork source pin");
  ByteArrayOutputStream out=new ByteArrayOutputStream();int cursor=0;
  for(int[] e:edits){if(e[0]<cursor||e[1]<=e[0]||e[1]>in.length)throw new IOException("offline artwork edit bounds");out.write(in,cursor,e[0]-cursor);out.write(replacement,0,replacement.length);cursor=e[1];}
  out.write(in,cursor,in.length-cursor);byte[] result=out.toByteArray();if(!hash(result).equals(wanted))throw new IOException("offline artwork result pin");return result;
 }
 static byte[] banners(byte[] in)throws IOException{return transform(in,BOLD,BNEW,BANNER_EDITS,new byte[0]);}
 static byte[] gacha(byte[] in)throws IOException{return transform(in,GOLD,GNEW,GACHA_EDITS,DEFAULT_ART);}
 private static File file(File root,String path)throws IOException{File f=new File(root.getCanonicalFile(),path);if(!Files.isRegularFile(f.toPath(),LinkOption.NOFOLLOW_LINKS)||!f.getCanonicalFile().equals(f)||f.length()<=0||f.length()>1024*1024)throw new IOException("offline artwork path");return f;}
 private static void write(File f,byte[] bytes)throws IOException{try(FileOutputStream o=new FileOutputStream(f)){o.write(bytes);o.getFD().sync();}}
 static void stage(File root)throws IOException{
  if(new File(root,"save").exists()||new File(root,".cv27-ready").exists())throw new IOException("offline artwork profile requires unpublished fresh staging");
  File b=file(root,BANNER),g=file(root,GACHA);byte[] nb=banners(Files.readAllBytes(b.toPath())),ng=gacha(Files.readAllBytes(g.toPath()));
  write(b,nb);write(g,ng);verify(root);
 }
 static void verify(File root)throws IOException{if(!hash(Files.readAllBytes(file(root,BANNER).toPath())).equals(BNEW)||!hash(Files.readAllBytes(file(root,GACHA).toPath())).equals(GNEW))throw new IOException("offline artwork profile changed");}
}
