package org.bravefrontier.cv29activity;

import java.io.IOException;
import java.nio.file.*;
import java.nio.file.attribute.FileTime;
import java.util.*;

/** Evict only re-creatable packaged archive copies, never the index or save data. */
final class ArchiveCache {
    static final long LIMIT=384L*1024*1024, RESERVE=16L*1024*1024;
    private final Path root;
    private final long limit;
    ArchiveCache(Path root,long limit)throws IOException {
        if(!root.toRealPath().equals(root)||!Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS)||limit<=0)throw new IOException("cache root");
        this.root=root;this.limit=limit;
    }
    static boolean pack(String name){return name.matches("BF1_[A-Za-z0-9_.-]+_part[0-9]{3}\\.zip");}
    private void checkRoot()throws IOException{if(!root.toRealPath().equals(root))throw new IOException("cache root changed");}
    void touch(Path p)throws IOException{checkRoot();if(!p.getParent().equals(root)||!pack(p.getFileName().toString())||!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS))throw new IOException("cache touch");Files.setLastModifiedTime(p,FileTime.fromMillis(System.currentTimeMillis()));}
    // Caller holds the catalog read lock for acquire + complete member read.
    List<String> reserve(String name,long bytes)throws IOException{
        checkRoot();if(!pack(name)||bytes<=0||bytes>limit)throw new IOException("cache request bounds");
        ArrayList<Path> files=new ArrayList<>();long total=0;
        try(DirectoryStream<Path> stream=Files.newDirectoryStream(root)){
            for(Path p:stream){String n=p.getFileName().toString();if(!pack(n)||!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS))continue;
                if(!p.toRealPath().equals(p))throw new IOException("cache member path");
                total=Math.addExact(total,Files.size(p));if(!n.equals(name))files.add(p);
            }
        }
        Map<Path,FileTime> times=new HashMap<>();for(Path p:files)times.put(p,Files.getLastModifiedTime(p,LinkOption.NOFOLLOW_LINKS));
        files.sort(Comparator.comparing((Path p)->times.get(p)).thenComparing(Path::toString));
        List<String> removed=new ArrayList<>();
        for(Path p:files){if(total<=limit-bytes&&root.toFile().getUsableSpace()>=bytes+RESERVE)break;
            long size=Files.size(p);Files.delete(p);total-=size;removed.add(p.getFileName().toString());}
        if(total>limit-bytes||root.toFile().getUsableSpace()<bytes+RESERVE)throw new IOException("insufficient private archive cache storage");
        return removed;
    }
}
