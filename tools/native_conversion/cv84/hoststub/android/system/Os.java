package android.system;
import java.io.*;import java.nio.*;import java.nio.channels.*;import java.nio.file.*;import java.nio.file.attribute.FileTime;import java.util.*;
public class Os {
 private static final Map<FileDescriptor,FileChannel> files=new IdentityHashMap<>();
 private static final Map<FileDescriptor,Path> paths=new IdentityHashMap<>();
 public static void register(FileDescriptor fd,FileChannel ch,Path path){files.put(fd,ch);paths.put(fd,path);}
 public static void unregister(FileDescriptor fd){files.remove(fd);paths.remove(fd);}
 public static StructStat fstat(FileDescriptor fd)throws ErrnoException{try{FileChannel c=files.get(fd);if(c==null)throw new IOException();Map<String,Object> a=Files.readAttributes(paths.get(fd),"unix:dev,ino,lastModifiedTime,ctime");return new StructStat(c.size(),0100000,((Number)a.get("dev")).longValue(),((Number)a.get("ino")).longValue(),((FileTime)a.get("lastModifiedTime")).toMillis()/1000,((FileTime)a.get("ctime")).toMillis()/1000);}catch(IOException ex){throw new ErrnoException("fstat");}}
 public static int pread(FileDescriptor fd,byte[] b,int off,int len,long pos)throws ErrnoException{try{FileChannel c=files.get(fd);if(c==null)throw new IOException();return c.read(ByteBuffer.wrap(b,off,len),pos);}catch(IOException ex){throw new ErrnoException("pread");}}
}
