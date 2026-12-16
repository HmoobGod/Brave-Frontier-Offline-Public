#!/usr/bin/env python3
"""Run the generated production permission gate verbatim in a host fixture."""
import pathlib,re,subprocess,sys,tempfile
root=pathlib.Path(sys.argv[1]);s=(root/'PrivateInputs.java').read_text()
m=re.search(r'    static void requireOffline\(Context c\)throws Exception\{\n.*?\n    \}',s,re.S);assert m
assert not re.search(r'AIRPLANE_MODE|airplane mode|Settings\.Global',s,re.I)
assert 'android.permission.INTERNET' not in (root/'AndroidManifest.xml').read_text()
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td);(p/'android').mkdir()
 (p/'android/Manifest.java').write_text('package android; public class Manifest { public static class permission { public static final String INTERNET="internet", ACCESS_NETWORK_STATE="state"; }}')
 (p/'PermissionFixture.java').write_text('''import java.io.IOException;
class PackageManager { static final int PERMISSION_GRANTED=0; }
class Context {
 final boolean internet,networkState,airplane,wifi,mobile;
 Context(boolean i,boolean n,boolean a,boolean w,boolean m){internet=i;networkState=n;airplane=a;wifi=w;mobile=m;}
 int checkSelfPermission(String perm){if(perm.equals("internet"))return internet?0:-1;if(perm.equals("state"))return networkState?0:-1;throw new AssertionError(perm);}
}
public class PermissionFixture {
 static void check(boolean b,String msg)throws IOException{if(!b)throw new IOException(msg);}
'''+m.group()+'''
 public static void main(String[] args)throws Exception {
  int checks=0;
  for(int i=0;i<32;i++){
   Context c=new Context((i&1)!=0,(i&2)!=0,(i&4)!=0,(i&8)!=0,(i&16)!=0);
   boolean accepted=true;
   try{requireOffline(c);}catch(IOException expected){accepted=false;}
   if(accepted!=(!c.internet&&c.networkState))throw new AssertionError("permission fixture "+i);
   checks++;
  }
  System.out.println("PASS CV113 exact launcher permission gate checks="+checks+" (host fixture, not Android radio test)");
 }
}''')
 subprocess.run(['javac',str(p/'android/Manifest.java'),str(p/'PermissionFixture.java')],check=True)
 subprocess.run(['java','-cp',str(p),'PermissionFixture'],check=True)
