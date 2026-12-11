package android.content.res;
import java.io.*;
import java.nio.file.Path;
import android.system.Os;
public final class AssetFileDescriptor implements Closeable {
 private final Path path;private final long start,length;private FileInputStream raw;
 public AssetFileDescriptor(Path p,long s,long l){path=p;start=s;length=l;}
 public long getStartOffset(){return start;}
 public long getDeclaredLength(){return length;}
 public FileInputStream createInputStream()throws IOException{return new FileInputStream(path.toFile());}
 public FileDescriptor getFileDescriptor(){try{if(raw==null){raw=new FileInputStream(path.toFile());Os.register(raw.getFD(),raw.getChannel(),path);}return raw.getFD();}catch(IOException e){throw new IllegalStateException(e);}}
 public void close()throws IOException{if(raw!=null){Os.unregister(raw.getFD());raw.close();raw=null;}}
}
