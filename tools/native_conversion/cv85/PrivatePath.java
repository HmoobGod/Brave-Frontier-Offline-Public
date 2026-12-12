package org.bravefrontier.cv29activity;

import java.io.File;
import java.io.IOException;
import java.nio.file.*;

/** Resolve a trusted app-owned parent, never the child whose identity is checked.
 * Android can expose the same application directory as /data/user/0 or /data/data.
 * A child symlink is still rejected, even if it points to another app-owned file. */
final class PrivatePath {
    private PrivatePath(){}
    static Path child(File trustedParent,String name)throws IOException{
        if(name==null||name.isEmpty()||name.equals(".")||name.equals("..")||name.indexOf('/')>=0||name.indexOf('\\')>=0)
            throw new IOException("invalid private child name");
        Path parent=trustedParent.toPath().toRealPath();
        if(!Files.isDirectory(parent,LinkOption.NOFOLLOW_LINKS))throw new IOException("invalid private parent");
        return parent.resolve(name);
    }
    static boolean directory(Path child)throws IOException{
        return Files.isDirectory(child,LinkOption.NOFOLLOW_LINKS)&&child.toRealPath().equals(child);
    }
    static boolean regular(Path child)throws IOException{
        return Files.isRegularFile(child,LinkOption.NOFOLLOW_LINKS)&&child.toRealPath().equals(child);
    }
}
