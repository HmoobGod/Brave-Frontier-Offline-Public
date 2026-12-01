package org.bravefrontier.cv29activity;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
public final class OfflineWebPolicyTest {
 static int checks;
 static void check(boolean b){if(!b)throw new AssertionError("check "+(checks+1));checks++;}
 static void rejected(String url,String method,boolean main){check(OfflineWebPolicy.classify(url,method,main)==OfflineWebPolicy.Route.REJECT);}
 public static void main(String[] args)throws Exception{
  String t=OfflineWebPolicy.TERMS,l=OfflineWebPolicy.LICENSE;
  check(OfflineWebPolicy.classify(t,"GET",true)==OfflineWebPolicy.Route.TERMS);
  check(OfflineWebPolicy.classify(l,"GET",true)==OfflineWebPolicy.Route.LICENSE);
  check(OfflineWebPolicy.classify("about:blank","GET",true)==OfflineWebPolicy.Route.BLANK);
  for(String u:new String[]{null,"https://example.invalid/bf/web/terms.htm",t+"?secret=x",t+"#x",t+"/",t.replace("https:","http:"),t.replace("bf-offline.invalid","bf-offline.invalid.example.invalid"),t.replace("bf-offline.invalid","user@bf-offline.invalid"),t.replace("/bf/web/","/bf/../web/"),t.replace("terms.htm","%74erms.htm"),"file:///etc/passwd","content://private","mailto:example@example.invalid","bfcall://accepted","javascript:alert(1)","data:text/html,hello"})rejected(u,"GET",true);
  rejected(t,"POST",true);rejected(t,"GET",false);rejected(l,"GET",false);rejected(t,"HEAD",true);rejected(t,null,true);
  byte[] raw=Files.readAllBytes(Paths.get(args[0]));
  String result=new String(OfflineWebPolicy.notice(raw),StandardCharsets.UTF_8);
  check(result.contains("Brave Frontier Offline Mod"));check(result.contains("Community offline-server license notice"));check(result.contains("not the original publisher"));check(result.contains(l));check(!result.contains("https://github.com/"));check(!result.contains("bfcall:"));
  for(byte[] bad:new byte[][]{null,new byte[0],new byte[322]}){try{OfflineWebPolicy.notice(bad);throw new AssertionError("notice accepted");}catch(IllegalArgumentException ok){checks++;}}
  byte[] corrupt=raw.clone();corrupt[0]^=1;try{OfflineWebPolicy.notice(corrupt);throw new AssertionError("corrupt notice");}catch(IllegalArgumentException ok){checks++;}
  byte[] license=Files.readAllBytes(Paths.get(args[1]));byte[] copy=OfflineWebPolicy.license(license);check(copy!=license&&java.util.Arrays.equals(copy,license));
  copy[0]^=1;try{OfflineWebPolicy.license(copy);throw new AssertionError("corrupt license");}catch(IllegalArgumentException ok){checks++;}
  System.out.println("PASS: "+checks+" local WebView document policy checks");
 }
}
