package org.bravefrontier.cv29activity;

import android.content.Context;
import java.io.*;
import java.nio.file.*;

/** First-run provisioning of the exact private V26 asset. No network, no installed-app access. */
final class EmbeddedOriginal {
    static final String ASSET="offline-client/original-v26.apk";
    private static boolean exists(File f){return Files.exists(f.toPath(),LinkOption.NOFOLLOW_LINKS);}
    static boolean available(Context c)throws IOException {
        try(InputStream in=c.getAssets().open(ASSET)){return true;}
        catch(FileNotFoundException absent){return false;}
    }
    static synchronized void prepare(Context c)throws Exception {
        PrivateInputs.requireOffline(c);
        File original=PrivateInputs.root(c);
        if(exists(original)){
            PrivateInputs.check(Files.isDirectory(original.toPath(),LinkOption.NOFOLLOW_LINKS)
                &&original.toPath().toRealPath().equals(original.toPath()),"invalid existing original root");
            PrivateInputs.verify(c,original);return;
        }
        // A missing original in a previously provisioned installation is not a fresh install.
        PrivateInputs.check(!exists(LocalData.root(c))&&!exists(PrivateInputs.receipt(c))
            &&!exists(PrivateInputs.receipt(c,true))&&!exists(WorkerEntry.receipt(c))
            &&!new SessionHistory(c.getFilesDir().toPath().toRealPath()).attempted()
            &&!new AccountBinding(c.getNoBackupFilesDir().toPath().toRealPath()).present(),
            "Existing local data or attempt; preserve and recover original client manually");
        try(InputStream in=c.getAssets().open(ASSET)){
            PrivateInputs.importApk(c,in,OriginalProfile.V26);
        }
        PrivateInputs.verify(c,original);
    }
}
