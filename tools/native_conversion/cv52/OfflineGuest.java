package org.bravefrontier.cv29activity;
import android.content.Context;
import android.os.Looper;
import org.json.JSONObject;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

/** A genuine disposable local guest account, not an original-client login result. */
final class OfflineGuest {
    private OfflineGuest(){}
    private static boolean attempted;
    interface Reporter { void record(String line)throws IOException; }
    // Deliberately do not persist or print the session token. The original client has
    // not yet requested its own session. This host trial must not pretend otherwise.
    static synchronized void initialize(Context context, Reporter report)throws Exception{
        if(attempted||Looper.myLooper()==Looper.getMainLooper()||!LocalWorker.ready())throw new IOException("Guest initialization not admitted");
        attempted=true;
        PrivateInputs.requireOffline(context);
        String identity=OfflineIdentity.loadOrCreate(context.getNoBackupFilesDir().toPath());
        if(!OfflineIdentity.valid(identity)||!identity.equals(OfflineIdentity.loadOrCreate(context.getNoBackupFilesDir().toPath())))throw new IOException("Local identity reload failed");
        // Seal directory metadata before issuing the first account mutation.
        java.io.FileDescriptor dir=android.system.Os.open(context.getNoBackupFilesDir().getAbsolutePath(),android.system.OsConstants.O_RDONLY|android.system.OsConstants.O_CLOEXEC,0);
        try{
            if(!android.system.OsConstants.S_ISDIR(android.system.Os.fstat(dir).st_mode))throw new IOException("Private identity root is not a directory");
            android.system.Os.fsync(dir);
        }finally{android.system.Os.close(dir);}
        report.record("PASS identity: private random installation key created or reloaded; no phone or advertising identifier read");
        byte[] bytes=LocalWorker.nativeGuestLogin(identity);
        if(bytes==null||bytes.length==0||bytes.length>4096)throw new IOException("Guest response unavailable");
        try{
            JSONObject r=new JSONObject(new String(bytes,StandardCharsets.UTF_8));
            if(r.length()!=4||!GuestPolicy.accept(r.opt("status"),r.opt("status_no"),r.opt("game_user_id"),r.opt("token")))throw new IOException("Guest response contract rejected");
            report.record("PASS guest: embedded community server issued actual local account and session; original client login not established");
        }catch(org.json.JSONException e){throw new IOException("Guest response invalid");}
        finally{Arrays.fill(bytes,(byte)0);}
    }
}
