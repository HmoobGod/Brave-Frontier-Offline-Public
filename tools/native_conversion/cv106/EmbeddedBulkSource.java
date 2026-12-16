package org.bravefrontier.cv29activity;
import android.content.Context;
import java.io.*;
import java.nio.file.*;
/** Reuse verified pack reader directly on permanent files, never the evictable archive cache. */
final class EmbeddedBulkSource implements BulkArchiveCatalog.PackSource {
    static final String INDEX_SHA="d0125b1b271d91567652430411f446381b7f05ea190d45ec4e5d23cb4243d502";
    static final long INDEX_SIZE=7387099L;
    static final int ADDED=70780;
    static final String PREFIX="offline-bulk/";
    private final Context context;
    private final BulkArchiveCatalog.LocalPackSource local;
    EmbeddedBulkSource(Context c)throws IOException{
        context=c;
        if(!ResourceAccess.ready(c))throw new IOException("persistent resources not ready");
        local=new BulkArchiveCatalog.LocalPackSource(ResourceAccess.file(c,PREFIX+"bulk-index.bin").getParent());
    }
    static boolean indexPresent(Context c){try{return ResourceAccess.ready(c);}catch(IOException e){return false;}}
    Path index()throws IOException{return ResourceAccess.file(context,PREFIX+"bulk-index.bin");}
    @Override public Path acquire(BulkArchiveCatalog.Pack p)throws IOException{
        ResourceAccess.file(context,PREFIX+p.name);
        return local.acquire(p);
    }
}
