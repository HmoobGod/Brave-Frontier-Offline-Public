package android.system;
import java.io.*;import java.nio.*;import java.nio.channels.*;import java.util.*;
public class Os {
 private static final Map<FileDescriptor,FileChannel> files=new IdentityHashMap<>();
 public static void register(FileDescriptor fd,FileChannel ch){files.put(fd,ch);}
 public static void unregister(FileDescriptor fd){files.remove(fd);}
 public static StructStat fstat(FileDescriptor fd)throws ErrnoException{try{FileChannel c=files.get(fd);if(c==null)throw new IOException();return new StructStat(c.size(),0100000);}catch(IOException ex){throw new ErrnoException("fstat");}}
 public static int pread(FileDescriptor fd,byte[] b,int off,int len,long pos)throws ErrnoException{try{FileChannel c=files.get(fd);if(c==null)throw new IOException();return c.read(ByteBuffer.wrap(b,off,len),pos);}catch(IOException ex){throw new ErrnoException("pread");}}
}
