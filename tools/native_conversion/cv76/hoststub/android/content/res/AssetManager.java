package android.content.res;
import java.io.*;import java.nio.file.*;import java.util.*;
public class AssetManager {public final Map<String,Path> files=new HashMap<>();public int opens; public final Map<String,AssetFileDescriptor> descriptors=new HashMap<>();public AssetFileDescriptor openFd(String s)throws IOException{AssetFileDescriptor d=descriptors.get(s);if(d==null)throw new FileNotFoundException(s);return d;}public InputStream open(String s)throws IOException{opens++;Path p=files.get(s);if(p==null)throw new FileNotFoundException(s);return Files.newInputStream(p);}}
