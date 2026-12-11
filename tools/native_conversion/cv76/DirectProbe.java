package org.bravefrontier.cv29activity;
import android.app.Activity;
import android.os.Bundle;
import android.content.res.AssetFileDescriptor;
import android.util.Log;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
/** Synthetic runtime proof only; the exact reader used by CV76. */
public final class DirectProbe extends Activity {
 private static final String TAG="CV76Direct";
 @Override public void onCreate(Bundle b){super.onCreate(b);try{
  String pin;try(InputStream in=getAssets().open("probe/pin.txt")){byte[] h=new byte[64];int p=0;while(p<h.length){int n=in.read(h,p,h.length-p);if(n<=0)throw new IOException("pin truncated");p+=n;}if(in.read()!=-1)throw new IOException("pin length");pin=new String(h,StandardCharsets.US_ASCII);}
  try(AssetFileDescriptor fd=getAssets().openFd("probe/late.zip");FileInputStream stream=fd.createInputStream()){
   long start=fd.getStartOffset(),len=fd.getDeclaredLength();if(start<=2147483648L)throw new IOException("not a large offset");SliceZip z=SliceZip.open(stream.getChannel(),start,len,pin);
   byte[] expected="CV76-STORED".getBytes(StandardCharsets.US_ASCII);if(!Arrays.equals(expected,z.read(stream.getChannel(),start,len,"content/test/stored.bin",expected.length)))throw new IOException("stored mismatch");
   byte[] deflated=new byte[200000];Arrays.fill(deflated,(byte)71);if(!Arrays.equals(deflated,z.read(stream.getChannel(),start,len,"content/test/deflated.bin",deflated.length)))throw new IOException("deflate mismatch");
   Log.i(TAG,"PASS direct stored and deflated archive members at APK offset "+start+"; synthetic Android only");
  }
 }catch(Throwable t){Log.e(TAG,"FAIL direct ZIP",t);}finish();}
}
