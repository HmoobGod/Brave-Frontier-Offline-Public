package org.bravefrontier.cv74probe;
import android.app.Activity;
import android.os.Bundle;
import android.content.res.AssetFileDescriptor;
import android.util.Log;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
/** Public synthetic data only. No engine, private assets, networking or user data. */
public final class LargeAssetProbe extends Activity {
 private static final String TAG="CV74LargeAsset";
 private void check(String name,String expected,boolean late)throws Exception{
  byte[] want=expected.getBytes(StandardCharsets.US_ASCII);
  try(AssetFileDescriptor fd=getAssets().openFd(name)){
   long start=fd.getStartOffset();if(fd.getLength()!=want.length||(start>=2147483648L)!=late)throw new Exception("descriptor range "+name+" "+start+" "+fd.getLength());
   try(InputStream in=fd.createInputStream()){checkBytes(in,want);}
   Log.i(TAG,"descriptor PASS "+name+" offset="+start+" length="+fd.getLength());
  }
  try(InputStream in=getAssets().open(name)){checkBytes(in,want);}
 }
 private void checkBytes(InputStream in,byte[] want)throws Exception{byte[] got=new byte[want.length];int pos=0;while(pos<got.length){int n=in.read(got,pos,got.length-pos);if(n<=0)throw new Exception("truncated");pos+=n;}if(!Arrays.equals(got,want)||in.read()!=-1)throw new Exception("bytes mismatch");}
 @Override public void onCreate(Bundle b){super.onCreate(b);try{check("probe/early.bin","CV74-EARLY",false);check("probe/late.bin","CV74-LATE",true);Log.i(TAG,"PASS installed single large APK, exact early and late assets");}catch(Throwable e){Log.e(TAG,"FAIL large APK asset access",e);}finish();}
}
