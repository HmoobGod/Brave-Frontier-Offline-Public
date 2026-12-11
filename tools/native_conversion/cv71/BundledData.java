package org.bravefrontier.cv29activity;
import android.content.Context;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
/** Reuse exact CV67/CV70 staging. No owner file picker, network, or save overwrite. */
final class BundledData {
    static final String BASE="offline-packs/base.zip", DLC="offline-packs/dlc.zip";
    static synchronized void prepare(Context c)throws Exception{
        PrivateInputs.requireOffline(c);
        PrivateInputs.check(!WorkerEntry.receipt(c).exists()&&!PrivateInputs.receipt(c,true).exists(),"Prior engine attempt; preserve saves and report");
        File root=LocalData.root(c);
        if(!root.exists()){
            try(InputStream in=c.getAssets().open(BASE)){LocalData.stage(c,in);}
        }
        File marker=new File(root,".cv27-ready");
        PrivateInputs.check(marker.isFile()&&marker.length()==64&&LocalData.SHA.equals(new String(Files.readAllBytes(marker.toPath()),StandardCharsets.US_ASCII)),"Invalid base marker; no overwrite");
        if(!DlcSupplement.ready(root)){
            try(InputStream in=c.getAssets().open(DLC)){LocalData.stageSupplement(c,in);}
        }
        PrivateInputs.check(LocalData.ready(c),"Embedded preparation incomplete");
    }
}
