package android.content;
import android.content.res.AssetManager;
import java.io.File;
public final class Context {
    private final File files,backup;private final AssetManager assets;
    public Context(File f,File b,AssetManager a){files=f;backup=b;assets=a;}
    public File getFilesDir(){return files;}public File getNoBackupFilesDir(){return backup;}public AssetManager getAssets(){return assets;}
}
