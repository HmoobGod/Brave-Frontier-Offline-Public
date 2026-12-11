package org.bravefrontier.cv29activity;

import java.io.IOException;
import java.nio.file.*;
import java.util.UUID;

/** Preserve diagnostic evidence for each admitted fresh engine process; no save writes. */
final class SessionHistory {
    static final String[] REPORTS={"worker-receipt.txt","engine-receipt.txt","route-receipt.txt","cv33-process.txt","native-crash-summary.txt","original-scene-0.png","original-scene-1.png","original-scene-2.png"};
    private final Path root;
    SessionHistory(Path p)throws IOException{root=p.toRealPath();if(!root.equals(p)||!Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS))throw new IOException("history root");}
    boolean attempted(){for(String n:REPORTS)if(Files.exists(root.resolve(n),LinkOption.NOFOLLOW_LINKS))return true;return false;}
    void preserve()throws IOException{
        if(!attempted())return;
        for(String n:REPORTS){Path p=root.resolve(n);if(Files.exists(p,LinkOption.NOFOLLOW_LINKS)&&(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.toRealPath().equals(p)))throw new IOException("invalid prior report");}
        Path history=root.resolve("cv75-session-history");if(!Files.exists(history,LinkOption.NOFOLLOW_LINKS))Files.createDirectory(history);
        if(!Files.isDirectory(history,LinkOption.NOFOLLOW_LINKS)||!history.toRealPath().equals(history))throw new IOException("history path");
        Path attempt=Files.createDirectory(history.resolve(UUID.randomUUID().toString()));
        for(String n:REPORTS){Path p=root.resolve(n);if(Files.exists(p,LinkOption.NOFOLLOW_LINKS))Files.move(p,attempt.resolve(n),StandardCopyOption.ATOMIC_MOVE);}
    }
}
