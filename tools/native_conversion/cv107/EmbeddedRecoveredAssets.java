package org.bravefrontier.cv29activity;
import android.content.Context;
import java.io.*;
import java.util.Arrays;
/** Manifest comes only from the signed application; optional pack remains in private files across updates. */
final class EmbeddedRecoveredAssets {
    static RecoveredAssets open(Context c)throws IOException{
        String[] children=c.getAssets().list("offline-extra");boolean manifest=children!=null&&Arrays.asList(children).contains("recovered.tsv"),pack=children!=null&&Arrays.asList(children).contains("recovered.zip");
        if(!manifest){if(pack)throw new IOException("recovered manifest missing");return null;}
        byte[] bytes;try(InputStream in=c.getAssets().open("offline-extra/recovered.tsv")){ByteArrayOutputStream b=new ByteArrayOutputStream();byte[] block=new byte[4096];for(int n;(n=in.read(block))!=-1;){if(b.size()+n>RecoveredAssets.MAX_MANIFEST)throw new IOException("recovered manifest limit");b.write(block,0,n);}bytes=b.toByteArray();}
        try(InputStream in=pack?c.getAssets().open("offline-extra/recovered.zip"):null){return RecoveredAssets.open(c.getFilesDir().toPath(),bytes,in);}
    }
}
