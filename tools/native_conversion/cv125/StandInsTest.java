package org.bravefrontier.cv29activity;
import java.io.*;import java.lang.reflect.*;import java.nio.file.*;import java.util.*;
public final class StandInsTest {
 static int checks;static void yes(boolean b){if(!b)throw new AssertionError("check "+(checks+1));checks++;}
 static final String O="https://bf-offline.invalid";
 static int get(ContentCatalog c,String path){return c.classify("GET",O,O+path,true);}
 public static void main(String[] a)throws Exception{
  Map<String,Integer> ids=new HashMap<>();ids.put("content/gacha/gacha_rare_bg_img.png",0);ids.put("content/_dlcbundle/event_total_token_earned.png",1);
  Constructor<ContentCatalog> k=ContentCatalog.class.getDeclaredConstructor(Path.class,List.class,Map.class);k.setAccessible(true);
  ContentCatalog plain=k.newInstance(Paths.get("."),Collections.nCopies(2,null),ids);
  yes(get(plain,"/content/gacha/tile_smt_bfr1.png")==-1);yes(plain.count()==2);
  ContentCatalog c=plain.withStandIns();yes(c.count()==2+StandIns.COUNT);
  for(String t:new String[]{"chainchronicle","collabmix","smt"}){int named=2+StandIns.named("content/gacha/tile_"+t+"_bfr1.png");yes(named>1);yes(get(c,"/content/gacha/tile_"+t+"_bfr1.png")==named);yes(get(c,"/gacha/tile_"+t+"_bfr1.png")==named);}
 yes(get(c,"/content/gacha/tile_unknown_bfr1.png")==0);
  yes(get(c,"/_dlcbundle/event_total_token_earned1.png")==1);yes(get(c,"/content/gacha/gacha_rare_bg_img.png")==0);
  int jpg=get(c,"/_dlcbundle/MapVillage/MapVillage_320x289.jpg"),png=get(c,"/_dlcbundle/MapVillage/MapVillage_640x384.png");
  yes(jpg==2+StandIns.VILLAGE_JPG);yes(png==2+StandIns.VILLAGE_PNG);
  StandIns.assets=null;yes(c.read(jpg)[0]==(byte)0xff);yes(c.read(png)[0]==(byte)0x89);
  StandIns.assets=n->new ByteArrayInputStream(n.getBytes("US-ASCII"));yes(new String(c.read(jpg),"US-ASCII").equals("MapVillage_320x289.jpg"));
  StandIns.assets=n->{throw new FileNotFoundException(n);};yes(c.read(png)[0]==(byte)0x89);
  yes(get(c,"/content/x/unknown.png")==2+StandIns.BLANK_PNG);yes(get(c,"/content/x/unknown.jpg")==2+StandIns.BLANK_JPG);
  yes(get(c,"/content/x/unknown.csv")==-1);yes(get(c,"/content/x/../y.png")==-1);yes(get(c,"/other/y.png")==-1);
  yes(c.classify("POST",O,O+"/content/x/unknown.png",true)==-1);yes(c.classify("GET",O,"https://example.com/content/x/unknown.png",true)==-1);
  System.out.println("PASS stand-in checks="+checks);
 }
}
