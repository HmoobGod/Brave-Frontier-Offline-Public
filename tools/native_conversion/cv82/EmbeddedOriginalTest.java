package org.bravefrontier.cv29activity;
import android.content.Context;
import android.content.res.AssetManager;
import java.io.*;
import java.nio.file.*;
import java.util.*;

/** Host policy fixtures; import/signature checking mocked, not Android runtime proof. */
public final class EmbeddedOriginalTest {
    static int checks;
    interface Action{void run()throws Exception;}
    static void ck(boolean b){if(!b)throw new AssertionError("check "+checks);checks++;}
    static void reject(Action a)throws Exception{try{a.run();throw new AssertionError("expected failure");}catch(IOException expected){checks++;}}
    static Context ctx(Path p,AssetManager a)throws IOException{Files.createDirectories(p);return new Context(Files.createDirectory(p.resolve("files")).toFile(),Files.createDirectory(p.resolve("backup")).toFile(),a);}
    public static void main(String[] args)throws Exception{
        Path w=Files.createTempDirectory("cv82-fixtures").toRealPath();
        try{
            AssetManager a=new AssetManager();Context c=ctx(w.resolve("fresh"),a);
            ck(!EmbeddedOriginal.available(c));reject(()->EmbeddedOriginal.prepare(c));ck(!PrivateInputs.root(c).exists());
            a.broken=true;reject(()->EmbeddedOriginal.available(c));a.broken=false;
            a.payload=new byte[]{26};ck(EmbeddedOriginal.available(c));ck(a.closes==1);
            EmbeddedOriginal.prepare(c);ck(PrivateInputs.imports==1);ck(PrivateInputs.expected==OriginalProfile.V26);ck(PrivateInputs.root(c).isDirectory());ck(a.closes==2);
            a.payload=null;EmbeddedOriginal.prepare(c);ck(PrivateInputs.imports==1);ck(PrivateInputs.verifies==2);
            PrivateInputs.valid=false;reject(()->EmbeddedOriginal.prepare(c));ck(PrivateInputs.imports==1);PrivateInputs.valid=true;
            Context manual=ctx(w.resolve("manual"),new AssetManager());Files.createDirectory(PrivateInputs.root(manual).toPath());EmbeddedOriginal.prepare(manual);ck(PrivateInputs.imports==1);
            for(String name:new String[]{"client-receipt.txt","engine-receipt.txt","worker-receipt.txt","route-receipt.txt","cv33-process.txt","original-scene-0.png","cv32-local-root"}){
                AssetManager x=new AssetManager();x.payload=new byte[]{26};Context y=ctx(w.resolve(name),x);Path data=Path.of(y.getFilesDir().getPath(),name);Files.write(data,new byte[]{7});
                reject(()->EmbeddedOriginal.prepare(y));ck(PrivateInputs.imports==1);ck(x.opens==0);ck(Files.readAllBytes(data)[0]==7);
            }
            AssetManager boundAssets=new AssetManager();boundAssets.payload=new byte[]{26};Context bound=ctx(w.resolve("bound"),boundAssets);
            new AccountBinding(bound.getNoBackupFilesDir().toPath()).publish(AccountBinding.hash("device"),"AbCd1234");reject(()->EmbeddedOriginal.prepare(bound));ck(boundAssets.opens==0);
            AssetManager corrupt=new AssetManager();corrupt.payload=new byte[]{25};Context bad=ctx(w.resolve("bad"),corrupt);reject(()->EmbeddedOriginal.prepare(bad));ck(!PrivateInputs.root(bad).exists());ck(corrupt.closes==1);
            corrupt.payload=new byte[]{26};PrivateInputs.offline=false;reject(()->EmbeddedOriginal.prepare(bad));ck(corrupt.opens==1);PrivateInputs.offline=true;
            Path target=Files.createDirectory(w.resolve("target"));Files.createSymbolicLink(PrivateInputs.root(bad).toPath(),target);reject(()->EmbeddedOriginal.prepare(bad));ck(Files.isSymbolicLink(PrivateInputs.root(bad).toPath()));
            System.out.println("CV82 "+checks+" host provisioning-policy assertions PASS (mock import, no Android runtime proof)");
        }finally{try(var walk=Files.walk(w)){for(Path p:walk.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.deleteIfExists(p);}}
    }
}
final class PrivateInputs {
    static int imports,verifies;static boolean offline=true,valid=true;static OriginalProfile expected;
    static File root(Context c){return new File(c.getFilesDir(),"original-client");}
    static File receipt(Context c){return receipt(c,false);}static File receipt(Context c,boolean engine){return new File(c.getFilesDir(),engine?"engine-receipt.txt":"client-receipt.txt");}
    static void check(boolean b,String msg)throws IOException{if(!b)throw new IOException(msg);}
    static void requireOffline(Context c)throws IOException{check(offline,"offline fixture");}
    static void verify(Context c,File f)throws IOException{verifies++;check(valid&&f.isDirectory(),"fixture verification");}
    static void importApk(Context c,InputStream in,OriginalProfile p)throws IOException{imports++;expected=p;check(p==OriginalProfile.V26&&in.read()==26&&in.read()==-1,"fixture exact profile");Files.createDirectory(root(c).toPath());}
}
final class LocalData {static File root(Context c){return new File(c.getFilesDir(),"cv32-local-root");}}
final class WorkerEntry {static File receipt(Context c){return new File(c.getFilesDir(),"worker-receipt.txt");}}
