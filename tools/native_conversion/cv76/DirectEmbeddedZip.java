package org.bravefrontier.cv29activity;
import android.content.Context;
import android.content.res.AssetFileDescriptor;
import java.io.*;
import java.nio.channels.FileChannel;
import java.util.*;

/** Direct reads of immutable, stored APK asset slices; null only when openFd is unavailable. */
final class DirectEmbeddedZip {
    private final Context context;
    private final Map<String,SliceZip> directories=new LinkedHashMap<String,SliceZip>(8,0.75f,true){
        @Override protected boolean removeEldestEntry(Map.Entry<String,SliceZip> e){return size()>4;}
    };
    DirectEmbeddedZip(Context c){context=c;}
    synchronized byte[] read(BulkArchiveCatalog.Pack pack,String name,int size)throws IOException{
        AssetFileDescriptor fd;
        try{fd=context.getAssets().openFd(EmbeddedBulkSource.PREFIX+pack.name);}catch(FileNotFoundException e){return null;}
        try(AssetFileDescriptor descriptor=fd;FileInputStream stream=descriptor.createInputStream()){
            long start=descriptor.getStartOffset(),length=descriptor.getDeclaredLength();
            if(length!=pack.size)throw new IOException("embedded ZIP asset length mismatch");
            FileChannel channel=stream.getChannel();String key=pack.name+":"+pack.sha256()+":"+start+":"+length;
            SliceZip zip=directories.get(key);if(zip==null){zip=SliceZip.open(channel,start,length,pack.sha256());directories.put(key,zip);}
            return zip.read(channel,start,length,name,size);
        }
    }
}
