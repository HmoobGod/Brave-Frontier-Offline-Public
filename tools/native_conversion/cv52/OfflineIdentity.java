package org.bravefrontier.cv29activity;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.SecureRandom;

/** Installation-local guest key, never an Android, phone or advertising identifier. */
final class OfflineIdentity {
    private static final int LENGTH=38;
    private static final String NAME="cv52-local-identity-v1";
    private static final String HEX="0123456789abcdef";
    private OfflineIdentity(){}
    static boolean valid(String id){
        if(id==null||id.length()!=LENGTH||!id.startsWith("local-"))return false;
        boolean nonzero=false;
        for(int i=6;i<LENGTH;i++){char c=id.charAt(i);if(HEX.indexOf(c)<0)return false;nonzero|=c!='0';}
        return nonzero;
    }
    private static String generate(){
        SecureRandom rng=new SecureRandom();byte[] random=new byte[16];
        do{rng.nextBytes(random);}while(allZero(random));
        StringBuilder result=new StringBuilder("local-");
        for(byte b:random){result.append(HEX.charAt((b>>>4)&15));result.append(HEX.charAt(b&15));}
        java.util.Arrays.fill(random,(byte)0);
        return result.toString();
    }
    private static boolean allZero(byte[] b){int v=0;for(byte x:b)v|=x;return v==0;}
    private static String read(Path file)throws IOException{
        if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||Files.size(file)!=LENGTH)throw new IOException("Invalid private identity file");
        ByteBuffer b=ByteBuffer.allocate(LENGTH+1);
        try(FileChannel in=FileChannel.open(file,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){
            while(b.hasRemaining()&&in.read(b)>0){}
        }
        if(b.position()!=LENGTH)throw new IOException("Invalid private identity length");
        String id=new String(b.array(),0,LENGTH,StandardCharsets.US_ASCII);
        if(!valid(id))throw new IOException("Invalid private identity format");
        return id;
    }
    // The caller supplies the host's own no-backup directory. No original saves are read.
    static synchronized String loadOrCreate(Path directory)throws IOException{
        if(!Files.isDirectory(directory,LinkOption.NOFOLLOW_LINKS))throw new IOException("Private identity directory unavailable");
        Path file=directory.resolve(NAME), lock=directory.resolve(NAME+".lock");
        if(Files.exists(lock,LinkOption.NOFOLLOW_LINKS)&&!Files.isRegularFile(lock,LinkOption.NOFOLLOW_LINKS))throw new IOException("Invalid identity lock");
        try(FileChannel gate=FileChannel.open(lock,StandardOpenOption.CREATE,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);FileLock held=gate.lock()){
            if(!held.isValid())throw new IOException("Identity lock unavailable");
            if(Files.exists(file,LinkOption.NOFOLLOW_LINKS))return read(file);
            String id=generate();
            Path temp=Files.createTempFile(directory,NAME+"-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
            try{
                try(FileChannel out=FileChannel.open(temp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){
                    ByteBuffer data=ByteBuffer.wrap(id.getBytes(StandardCharsets.US_ASCII));while(data.hasRemaining())out.write(data);out.force(true);
                }
                Files.move(temp,file,StandardCopyOption.ATOMIC_MOVE);
                String verified=read(file);if(!id.equals(verified))throw new IOException("Identity publication mismatch");
                return verified;
            }finally{Files.deleteIfExists(temp);}
        }
    }
}
