package android.content;
import java.io.*;import android.content.res.AssetManager;
public class Context {private final File f,c;private final AssetManager a;public boolean offline=true;public Context(File f,File c,AssetManager a){this.f=f;this.c=c;this.a=a;}public File getFilesDir(){return f;}public File getCacheDir(){return c;}public AssetManager getAssets(){return a;}}
