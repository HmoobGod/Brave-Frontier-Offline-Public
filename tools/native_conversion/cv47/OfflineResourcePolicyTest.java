package org.bravefrontier.cv29activity;
import java.nio.file.*;
public class OfflineResourcePolicyTest {
 static int n;static void check(boolean ok){if(!ok)throw new AssertionError("resource check "+(n+1));n++;}
 public static void main(String[] args)throws Exception{
  String origin=OfflineResourcePolicy.ORIGIN;
  for(int i=0;i<3;i++){
   String url=OfflineResourcePolicy.url(i);check(OfflineResourcePolicy.classify("GET",origin,url,true)==i);
   check(OfflineResourcePolicy.classify("POST",origin,url,true)==-1);check(OfflineResourcePolicy.classify("GET",origin,url,false)==-1);
   check(OfflineResourcePolicy.classify("GET",origin,url+"?x=y",true)==-1);check(OfflineResourcePolicy.classify("GET",origin,url+"#x",true)==-1);
   check(OfflineResourcePolicy.classify("GET",origin+":443",url,true)==-1);check(OfflineResourcePolicy.classify("GET","http://bf-offline.invalid",url,true)==-1);
   check(OfflineResourcePolicy.classify("GET",origin,url.replace("bf-offline.invalid","external.invalid"),true)==-1);
   check(!OfflineResourcePolicy.verified(i,null));check(!OfflineResourcePolicy.verified(i,new byte[OfflineResourcePolicy.size(i)]));
   if(args.length==1){byte[] b=Files.readAllBytes(Paths.get(args[0],"game_content"+url.substring(origin.length())));check(OfflineResourcePolicy.verified(i,b));b[0]^=1;check(!OfflineResourcePolicy.verified(i,b));}
  }
  check(OfflineResourcePolicy.classify("GET",origin,origin+"/missing",true)==-1);check(OfflineResourcePolicy.classify(null,null,null,true)==-1);check(!OfflineResourcePolicy.verified(-1,new byte[0]));check(!OfflineResourcePolicy.verified(3,new byte[0]));
  try{OfflineResourcePolicy.require(0,new byte[0]);throw new AssertionError();}catch(java.io.IOException e){n++;}
  System.out.println("CV47 resource policy: "+n+" PASS");
 }
}
