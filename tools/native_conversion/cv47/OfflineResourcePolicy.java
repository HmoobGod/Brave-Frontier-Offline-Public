package org.bravefrontier.cv29activity;
import java.security.MessageDigest;
import java.io.IOException;
/** Fixed, read-only catalog inherited from CV37. No wildcard, remote or query routes. */
public final class OfflineResourcePolicy {
 public static final String ORIGIN="https://bf-offline.invalid";
 private static final String[] PATH={"/content/home/home_new_btn_menu3.png","/content/wallpaper/title_logo20151028.jpg","/mst/Ver1002_B57MJYoF.dat"};
 private static final int[] SIZE={4096,967326,731352};
 private static final String[] PIN={"f9e5dd25cfd9ff64444c0a8ff224fccfd22e3fbe95eb4d4cefb8753761bc164d","26317c9fa8bcaaca3c52d5fa717c19cf849428ae31945eeb84e3972c949e6fae","c742f537867436f6da7f06e8cc1f224b424f0dbc2c155af0c6303359d69d1633"};
 private OfflineResourcePolicy(){}
 public static int classify(String method,String target,String url,boolean clean){
  if(!clean||!"GET".equals(method)||!ORIGIN.equals(target))return -1;
  for(int i=0;i<PATH.length;i++)if((ORIGIN+PATH[i]).equals(url))return i;
  return -1;
 }
 public static String url(int i){return ORIGIN+PATH[i];}
 public static int size(int i){return SIZE[i];}
 public static boolean verified(int i,byte[] b){
  if(i<0||i>=SIZE.length||b==null||b.length!=SIZE[i])return false;
  try{byte[] d=MessageDigest.getInstance("SHA-256").digest(b);StringBuilder s=new StringBuilder(64);for(byte v:d){s.append(Character.forDigit((v&255)>>>4,16));s.append(Character.forDigit(v&15,16));}return PIN[i].equals(s.toString());}
  catch(java.security.NoSuchAlgorithmException e){return false;}
 }
 public static byte[] require(int i,byte[] bytes)throws IOException{if(!verified(i,bytes))throw new IOException("Offline asset integrity failed");return bytes;}
}
