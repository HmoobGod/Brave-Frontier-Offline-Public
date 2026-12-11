package android.content.res;
import java.io.*;
import java.nio.file.Path;
public final class AssetFileDescriptor implements Closeable {
 private final Path path;private final long start,length;
 public AssetFileDescriptor(Path p,long s,long l){path=p;start=s;length=l;}
 public long getStartOffset(){return start;}
 public long getDeclaredLength(){return length;}
 public FileInputStream createInputStream()throws IOException{return new FileInputStream(path.toFile());}
 public void close(){}
}
