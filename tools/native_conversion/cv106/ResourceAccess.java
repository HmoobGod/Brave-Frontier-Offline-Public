package org.bravefrontier.cv29activity;
import android.content.Context;
import java.io.*;
import java.nio.file.*;
/** Only pinned, imported files; original engine and data staging remain unchanged. */
final class ResourceAccess {
    static boolean ready(Context c)throws IOException{return PersistentResources.ready(c.getFilesDir().toPath(),ResourcePins.inventory());}
    static InputStream open(Context c,String asset)throws IOException{return Files.newInputStream(PersistentResources.file(c.getFilesDir().toPath(),ResourcePins.inventory(),asset),LinkOption.NOFOLLOW_LINKS);}
    static Path file(Context c,String asset)throws IOException{return PersistentResources.file(c.getFilesDir().toPath(),ResourcePins.inventory(),asset);}
    static void install(Context c,InputStream in,PersistentResources.Progress p)throws IOException{PersistentResources.install(c.getFilesDir().toPath(),ResourcePins.inventory(),in,ResourcePins.APK_SIZE,ResourcePins.APK_SHA,p);}
}
