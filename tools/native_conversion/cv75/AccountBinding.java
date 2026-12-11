package org.bravefrontier.cv29activity;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;

/** Installation-local account continuity receipt; never contains a session token or raw ID. */
final class AccountBinding {
    private static final String NAME="cv75-account-binding-v1";
    private final Path file;
    AccountBinding(Path root)throws IOException {
        if(!root.toRealPath().equals(root)||!Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS))throw new IOException("account binding root");
        file=root.resolve(NAME);
    }
    boolean present(){return Files.exists(file,LinkOption.NOFOLLOW_LINKS);}
    static String hash(String s){try{byte[] b=MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.US_ASCII));StringBuilder r=new StringBuilder(64);for(byte x:b){r.append(Character.forDigit((x&255)>>>4,16));r.append(Character.forDigit(x&15,16));}return r.toString();}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    static String deviceKey(String identity)throws IOException{if(!OfflineIdentity.valid(identity))throw new IOException("invalid local identity");return hash("device_id:"+identity);}
    private static String value(String key,String user)throws IOException{if(key==null||!key.matches("[0-9a-f]{64}")||user==null||!user.matches("[A-Za-z0-9]{8}"))throw new IOException("invalid local account result");return hash(key+":"+user);}
    void verify(String key,String user)throws IOException{
        if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||Files.size(file)!=64)throw new IOException("local account binding missing or invalid");
        byte[] got=Files.readAllBytes(file);if(!MessageDigest.isEqual(got,value(key,user).getBytes(StandardCharsets.US_ASCII)))throw new IOException("local account continuity mismatch");
    }
    void publish(String key,String user)throws IOException{
        if(present()){verify(key,user);return;}
        Path tmp=Files.createTempFile(file.getParent(),".account-binding-",".tmp");
        try{try(FileChannel out=FileChannel.open(tmp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ByteBuffer data=ByteBuffer.wrap(value(key,user).getBytes(StandardCharsets.US_ASCII));while(data.hasRemaining())out.write(data);out.force(true);}Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE);verify(key,user);}finally{Files.deleteIfExists(tmp);}
    }
    static Path database(Path root)throws IOException{
        Path p=root.resolve("save/gme.sqlite");if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.toRealPath().equals(p)||Files.size(p)<100)throw new IOException("existing local database missing or invalid");return p;
    }
}
