package org.bravefrontier.cv29activity;
import java.io.*;import java.security.*;import java.util.*;import android.content.Context;
final class PrivateInputs {
 static void check(boolean b,String s)throws IOException{if(!b)throw new IOException(s);}
 static void requireOffline(Context c)throws IOException{check(c.offline,"offline required");}
 static File receipt(Context c,boolean e){return new File(c.getFilesDir(),"engine-receipt.txt");}
 static String sha(File f)throws Exception{MessageDigest d=MessageDigest.getInstance("SHA-256");try(InputStream in=new FileInputStream(f)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)d.update(b,0,n);}return HexFormat.of().formatHex(d.digest());}
}
