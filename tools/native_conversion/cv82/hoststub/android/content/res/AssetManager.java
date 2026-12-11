package android.content.res;
import java.io.*;
public final class AssetManager {
    public byte[] payload; public int opens,closes; public boolean broken;
    public InputStream open(String name)throws IOException{
        if(!name.equals("offline-client/original-v26.apk"))throw new AssertionError(name);
        opens++;if(broken)throw new IOException("fixture I/O failure");
        if(payload==null)throw new FileNotFoundException(name);
        return new ByteArrayInputStream(payload){public void close(){closes++;}};
    }
}
