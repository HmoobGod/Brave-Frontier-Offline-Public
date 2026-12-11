package org.bravefrontier.cv29activity;
import java.io.*;
import java.util.*;
/** Exact source profiles, no broad APK or library admission. V26 remains experimental. */
final class OriginalProfile {
    final String name,sha; final long size; final String[] libs,pins; final long[] sizes;
    private OriginalProfile(String n,String h,long z,String[] l,long[] s,String[] p){name=n;sha=h;size=z;libs=l;sizes=s;pins=p;}
    static final OriginalProfile V25=new OriginalProfile("V25","59c1ee8ce4ec23029885e14071ff8c6896566537c20e01e97ff8422485fad27c",55251111L,
      new String[]{"libc++_shared.so","libcrashlytics.so","libgame.so","libgcore.so"},new long[]{919888,383064,42564848,21904},new String[]{"ca8a1118abdd5316828fe895543062494b9c0225b8b861534447e708e16bbdde","d6a2732c2383a44c5eb0398ba9ce95dca751be6cb2b78ff647055fa1517e2654","2eab8e305f720ef7e3262d96c179fc02b7718e7d0a1c09b20c0f2c5a05b5b314","c7becffad2d93306f51538731c4db0ac576973434df86a76211591be89dcc627"});
    static final OriginalProfile V26=new OriginalProfile("V26 (experimental)","017ac0f4c72149925c1fc6bc3ec8440563fc6e4e49c740ad528904d35f4c26ae",58541414L,
      new String[]{"libc++_shared.so","libcrashlytics.so","libgame.so","libgcore.so","libbfskin.so","libbfwb.so"},new long[]{919888,383064,42564848,21928,30032,98560},new String[]{"ca8a1118abdd5316828fe895543062494b9c0225b8b861534447e708e16bbdde","d6a2732c2383a44c5eb0398ba9ce95dca751be6cb2b78ff647055fa1517e2654","eafeb26df38f19ab76810c2ae7fd14017ff2f2aed4de1b6c59fe39d80bb270df","338e80bc1d92e6545115a78d4aff1b4ad564cbd250cec0859d1d26ed2dee1853","faabed224021e3806fec1169737e394310b2c5aa350332085ba8ad25fc04fb1e","161b814cb862f1ea3e169dc86eacd0bca6cc69276ab32c549007699318afe4fd"});
    static final long MAX_SIZE=Math.max(V25.size,V26.size);
    static OriginalProfile exact(long size,String sha)throws IOException{
      for(OriginalProfile p:new OriginalProfile[]{V25,V26})if(p.size==size&&p.sha.equals(sha))return p;
      throw new IOException("Original APK not an exact supported V25/V26 file");
    }
    void verifyLibraryNames(Set<String> entries)throws IOException{
      Set<String> actual=new HashSet<>();String prefix="lib/arm64-v8a/";
      for(String n:entries)if(n.startsWith(prefix)&&n.endsWith(".so"))actual.add(n.substring(prefix.length()));
      if(!actual.equals(new HashSet<>(Arrays.asList(libs))))throw new IOException("Original ARM64 library set mismatch");
    }
}
