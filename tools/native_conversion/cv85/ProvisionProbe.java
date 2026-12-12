package org.bravefrontier.cv29activity;

import android.app.Activity;
import android.content.Context;
import android.content.res.loader.ResourcesLoader;
import android.content.res.loader.ResourcesProvider;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.os.Bundle;
import android.os.ParcelFileDescriptor;
import android.util.Log;
import android.widget.TextView;
import dalvik.system.DexClassLoader;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;

/** Public synthetic runtime fixture. No original game code, game data or actual account. */
public final class ProvisionProbe extends Activity {
    static final String TAG="CV85Provision";
    static final String USER="AbCd1234";
    static void check(boolean ok,String message)throws IOException{if(!ok)throw new IOException(message);}
    private TextView view;
    @Override public void onCreate(Bundle state){super.onCreate(state);view=new TextView(this);view.setText("Synthetic provisioning probe");setContentView(view);boolean reopen=getIntent().getBooleanExtra("reopen",false);new Thread(()->runProbe(reopen),"fixture-provision").start();}
    private void runProbe(boolean reopen){try{
        PrivateInputs.requireOffline(this);
        try(android.content.res.AssetFileDescriptor fd=getAssets().openFd(EmbeddedOriginal.ASSET)){
            check(fd.getStartOffset()>Integer.MAX_VALUE,"fixture not beyond 2 GiB");
            check(fd.getDeclaredLength()==OriginalProfile.V26.size,"fixture declared length");
            Log.i(TAG,"PASS late embedded APK offset="+fd.getStartOffset()+" bytes="+fd.getDeclaredLength());
        }
        check(EmbeddedOriginal.available(this),"embedded APK unavailable");
        File root=PrivateInputs.root(this);
        check(root.exists()==reopen,"unexpected initial provision state");
        Log.i(TAG,"OBS trusted root alias="+!root.toPath().toAbsolutePath().normalize().equals(getFilesDir().toPath().toRealPath().resolve(root.getName()))+" (synthetic app only)");
        EmbeddedOriginal.prepare(this);
        PrivateInputs.verify(this,root);
        check(!PrivateInputs.apk(root).canWrite(),"imported APK not sealed");
        // Exercise the real Android resource loader and read-only DEX class loader, not the native game.
        ResourcesLoader resources=new ResourcesLoader();
        try(ParcelFileDescriptor fd=ParcelFileDescriptor.open(PrivateInputs.apk(root),ParcelFileDescriptor.MODE_READ_ONLY)){
            resources.addProvider(ResourcesProvider.loadFromApk(fd));
        }
        getResources().addLoaders(resources);
        try(InputStream input=getAssets().open("cv85-child-marker.txt")){
            byte[] b=new byte[64];int n=input.read(b);check(n>0&&"CV85 synthetic resource".equals(new String(b,0,n,StandardCharsets.US_ASCII)),"resource loader mismatch");check(input.read()==-1,"fixture resource trailing bytes");
        }
        ClassLoader loader=new DexClassLoader(PrivateInputs.apk(root).getAbsolutePath(),getCodeCacheDir().getAbsolutePath(),PrivateInputs.libs(root).getAbsolutePath(),getClassLoader());
        Class<?> marker=Class.forName("org.bravefrontier.cv85fixture.ChildMarker",true,loader);
        check(marker.getClassLoader()==loader&&"CV85 synthetic DEX".equals(marker.getMethod("value").invoke(null)),"child class loader mismatch");
        Log.i(TAG,"PASS actual Android package archive signature, read-only import, resources and DEX loader");
        Path noBackup=getNoBackupFilesDir().toPath().toRealPath();
        AccountBinding binding=new AccountBinding(noBackup);
        Path data=LocalData.root(this).toPath();
        check(binding.present()==reopen,"unexpected account binding");
        if(!reopen){
            String identity=OfflineIdentity.loadOrCreate(noBackup);
            check(OfflineIdentity.valid(identity),"local identity invalid");
            Path save=Files.createDirectories(data.resolve("save"));
            try(SQLiteDatabase db=SQLiteDatabase.openOrCreateDatabase(save.resolve("gme.sqlite").toFile(),null)){
                db.execSQL("CREATE TABLE gumi_live_users (id TEXT PRIMARY KEY, device_key TEXT UNIQUE NOT NULL)");
                db.execSQL("CREATE TABLE fixture_progress (quest INTEGER NOT NULL)");
                db.execSQL("INSERT INTO gumi_live_users VALUES (?,?)",new Object[]{USER,AccountBinding.deviceKey(identity)});
                db.execSQL("INSERT INTO fixture_progress VALUES (7)");
            }
            binding.publish(AccountBinding.deviceKey(identity),USER);
            Files.write(getFilesDir().toPath().resolve("fixture-identity-hash"),AccountBinding.hash(identity).getBytes(StandardCharsets.US_ASCII),StandardOpenOption.CREATE_NEW);
            Log.i(TAG,"PASS FIRST_RUN synthetic local identity and SQLite fixture committed");
        }else{
            String identity=OfflineIdentity.loadExisting(noBackup);
            check(AccountBinding.hash(identity).equals(new String(Files.readAllBytes(getFilesDir().toPath().resolve("fixture-identity-hash")),StandardCharsets.US_ASCII)),"identity changed after force-stop");
            Path dbPath=AccountBinding.database(data.toRealPath());
            String key=AccountBinding.deviceKey(identity);
            try(SQLiteDatabase db=SQLiteDatabase.openDatabase(dbPath.toString(),null,SQLiteDatabase.OPEN_READONLY);
                Cursor row=db.rawQuery("SELECT id FROM gumi_live_users WHERE device_key=? LIMIT 2",new String[]{key});
                Cursor progress=db.rawQuery("SELECT quest FROM fixture_progress",null)){
                check(row.moveToFirst(),"missing fixture account");binding.verify(key,row.getString(0));check(!row.moveToNext(),"ambiguous fixture account");
                check(progress.moveToFirst()&&progress.getInt(0)==7&&!progress.moveToNext(),"fixture progress changed");
            }
            // Existing local data prevents silent replacement if staged original goes missing.
            Path old=root.toPath(), held=old.resolveSibling("fixture-held-original");
            Files.move(old,held,StandardCopyOption.ATOMIC_MOVE);
            try{boolean refused=false;try{EmbeddedOriginal.prepare(this);}catch(IOException e){refused=e.getMessage().contains("Existing local data or attempt");}check(refused&&!Files.exists(old),"missing-original protection failed");}
            finally{Files.move(held,old,StandardCopyOption.ATOMIC_MOVE);}
            // A direct child symlink must remain blocked after alias normalization.
            Files.move(old,held,StandardCopyOption.ATOMIC_MOVE);
            try{
                Files.createSymbolicLink(old,held);
                boolean refused=false;try{EmbeddedOriginal.prepare(this);}catch(IOException e){refused=e.getMessage().contains("invalid existing original root");}
                check(refused&&Files.isSymbolicLink(old),"child symlink admitted");
            }finally{Files.deleteIfExists(old);Files.move(held,old,StandardCopyOption.ATOMIC_MOVE);}
            // Same helper used by RuntimeSupport for existing read-only adapter DEX.
            Path code=PrivatePath.child(getCodeCacheDir(),"cv85-marker.dex");Files.write(code,new byte[]{7},StandardOpenOption.CREATE_NEW);
            check(PrivatePath.regular(code),"code-cache regular child rejected");Files.delete(code);
            Log.i(TAG,"PASS canonical app parent aliases and direct child symlink rejection");
            PrivateInputs.verify(this,root);
            Log.i(TAG,"PASS COLD_REOPEN exact local identity, read-only SQLite binding and fixture progress; missing-original replacement denied");
        }
        runOnUiThread(()->view.setText("Synthetic Android probe PASS"));
    }catch(Throwable e){Log.e(TAG,"FAIL synthetic Android probe",e);runOnUiThread(()->view.setText("Synthetic Android probe FAIL"));}}
}
// Only these path helpers are fixture substitutes. No game worker is started.
final class LocalData {static File root(Context c){return new File(c.getFilesDir(),"cv32-local-root");}}
final class WorkerEntry {static File receipt(Context c){return new File(c.getFilesDir(),"worker-receipt.txt");}}
