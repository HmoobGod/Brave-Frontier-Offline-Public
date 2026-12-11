package org.bravefrontier.cv29activity;
import android.content.Context;
import android.content.res.AssetManager;
import java.io.*;
import java.nio.file.*;
import java.nio.file.attribute.FileTime;
import java.util.*;

/** Host-only fixtures for the actual generated CV75 classes. */
public final class RawIntegrationTest {
    static int checks;
    interface Action{void run()throws Exception;}
    static void ck(boolean b){if(!b)throw new AssertionError("check "+checks);checks++;}
    static void reject(Action a)throws Exception{try{a.run();throw new AssertionError("expected IOException");}catch(IOException expected){checks++;}}
    public static void main(String[] args)throws Exception{
        Path w=Files.createTempDirectory("cv75-fixture").toRealPath();
        try{
            Path c=Files.createDirectory(w.resolve("archive"));
            String a="BF1_test_part001.zip",b="BF1_test_part002.zip",d="BF1_test_part003.zip";
            Files.write(c.resolve(a),new byte[8]);Files.write(c.resolve(b),new byte[8]);
            Files.setLastModifiedTime(c.resolve(a),FileTime.fromMillis(100));Files.setLastModifiedTime(c.resolve(b),FileTime.fromMillis(200));
            Files.write(c.resolve("bulk-index.bin"),new byte[10]);Files.write(c.resolve("unrelated.txt"),new byte[]{7});
            Path save=Files.write(w.resolve("save-fixture"),new byte[]{42});Files.createSymbolicLink(c.resolve(d),save);
            ArchiveCache cache=new ArchiveCache(c,20);ck(cache.reserve("BF1_test_part004.zip",8).equals(Collections.singletonList(a)));
            ck(!Files.exists(c.resolve(a)));ck(Files.exists(c.resolve(b)));ck(Files.size(c.resolve("bulk-index.bin"))==10);ck(Files.readAllBytes(c.resolve("unrelated.txt"))[0]==7);ck(Files.readAllBytes(save)[0]==42);ck(Files.isSymbolicLink(c.resolve(d)));
            reject(()->cache.reserve("../save-fixture",1));reject(()->cache.reserve(a,21));reject(()->cache.touch(save));
            Path files=Files.createDirectory(w.resolve("files")),tmp=Files.createDirectory(w.resolve("tmp"));AssetManager assets=new AssetManager();Context ctx=new Context(files.toFile(),tmp.toFile(),assets);
            String member="content/test/a.png";byte[] bytes={1,2,3};Path pack=w.resolve(a);BulkArchiveFixtureTest.zip(pack,member,bytes);
            Path idx=BulkArchiveFixtureTest.index(w.resolve("index"),pack,member,bytes,false);
            Set<String> old=new HashSet<>();for(int i=0;i<4873;i++)old.add("content/old/"+i);
            assets.files.put("offline-bulk/"+a,pack);
            EmbeddedBulkSource src=new EmbeddedBulkSource(ctx);BulkArchiveCatalog catalog=BulkArchiveCatalog.load(idx,BulkArchiveFixtureTest.pin(idx),1,old,src);
            ck(Arrays.equals(catalog.read(4873),bytes));ck(assets.opens==1);ck(Arrays.equals(catalog.read(4873),bytes));ck(assets.opens==1);
            Path wrapped=w.resolve("wrapped.bin");long start=(1L<<31)+15;
            try(java.io.RandomAccessFile f=new java.io.RandomAccessFile(wrapped.toFile(),"rw")){f.seek(start);f.write(Files.readAllBytes(pack));f.write(9);}
            Path stagedPath=files.resolve("cv73-bulk-archives").resolve(a);Files.delete(stagedPath);
            assets.descriptors.put("offline-bulk/"+a,new android.content.res.AssetFileDescriptor(wrapped,start,Files.size(pack)));
            ck(Arrays.equals(catalog.read(4873),bytes));ck(assets.opens==1);ck(!Files.exists(stagedPath));
            ck(Arrays.equals(catalog.read(4873),bytes));ck(assets.opens==1);
            assets.descriptors.put("offline-bulk/"+a,new android.content.res.AssetFileDescriptor(wrapped,start,Files.size(pack)-1));reject(()->catalog.read(4873));ck(!Files.exists(stagedPath));
            // A descriptor claiming an incompatible region uses the pinned staged path, not an integrity bypass.
             assets.descriptors.put("offline-bulk/"+a,new android.content.res.AssetFileDescriptor(wrapped,Long.MAX_VALUE-1,Files.size(pack)));
             ck(Arrays.equals(catalog.read(4873),bytes));ck(assets.opens==2);ck(Files.exists(stagedPath));
             assets.descriptors.remove("offline-bulk/"+a);ck(Arrays.equals(catalog.read(4873),bytes));ck(assets.opens==2);
            Path staged=files.resolve("cv73-bulk-archives").resolve(a);Files.write(staged,new byte[]{9});
            ck(Arrays.equals(catalog.read(4873),bytes));ck(assets.opens==3);
            // Corrupt same-length staged file across process/provider restart; restore from packaged source.
            Path corrupt=w.resolve("corrupt.zip");BulkArchiveFixtureTest.zip(corrupt,member,new byte[]{4,5,6});Files.copy(corrupt,staged,StandardCopyOption.REPLACE_EXISTING);
            EmbeddedBulkSource restarted=new EmbeddedBulkSource(ctx);BulkArchiveCatalog reopened=BulkArchiveCatalog.load(idx,BulkArchiveFixtureTest.pin(idx),1,old,restarted);
            ck(Arrays.equals(reopened.read(4873),bytes));ck(assets.opens==4);
            Files.delete(staged);assets.files.put("offline-bulk/"+a,corrupt);reject(()->reopened.read(4873));ck(!Files.exists(staged));assets.files.put("offline-bulk/"+a,pack);ck(Arrays.equals(reopened.read(4873),bytes));
            // A symlink can never be repaired or followed.
            Files.delete(staged);Files.createSymbolicLink(staged,save);reject(()->reopened.read(4873));ck(Files.readAllBytes(save)[0]==42);
            Path identityRoot=Files.createDirectory(w.resolve("identity"));AccountBinding binding=new AccountBinding(identityRoot);ck(!binding.present());reject(()->OfflineIdentity.loadExisting(identityRoot));
            String identity=OfflineIdentity.loadOrCreate(identityRoot),key=AccountBinding.deviceKey(identity);ck(identity.equals(OfflineIdentity.loadExisting(identityRoot)));ck(key.equals(AccountBinding.hash("device_id:"+identity)));ck(key.length()==64);reject(()->AccountBinding.deviceKey("invalid"));
            binding.publish(key,"AbCd1234");ck(binding.present());binding.verify(key,"AbCd1234");checks++;
            binding.publish(key,"AbCd1234");checks++;reject(()->binding.publish(key,"AbCd1235"));reject(()->binding.verify(AccountBinding.hash("wrong"),"AbCd1234"));
            new AccountBinding(identityRoot).verify(key,"AbCd1234");checks++;ck(Files.readString(identityRoot.resolve("cv75-account-binding-v1")).equals(AccountBinding.hash(key+":AbCd1234")));
            Path game=Files.createDirectory(w.resolve("game"));Files.createDirectory(game.resolve("save"));reject(()->AccountBinding.database(game));Path db=Files.write(game.resolve("save/gme.sqlite"),new byte[100]);ck(AccountBinding.database(game).equals(db));
            Path reports=Files.createDirectory(w.resolve("reports"));SessionHistory history=new SessionHistory(reports);ck(!history.attempted());
            for(String n:SessionHistory.REPORTS)Files.writeString(reports.resolve(n),n);Files.write(reports.resolve("save-fixture"),new byte[]{1});ck(history.attempted());history.preserve();ck(!history.attempted());ck(Files.readAllBytes(reports.resolve("save-fixture"))[0]==1);
            Path first;try(var stream=Files.list(reports.resolve("cv75-session-history"))){first=stream.findFirst().orElseThrow();}
            for(String n:SessionHistory.REPORTS)ck(Files.readString(first.resolve(n)).equals(n));
            Files.writeString(reports.resolve("worker-receipt.txt"),"next");history.preserve();try(var stream=Files.list(reports.resolve("cv75-session-history"))){ck(stream.count()==2);}
            Files.createSymbolicLink(reports.resolve("worker-receipt.txt"),save);reject(()->history.preserve());ck(Files.readAllBytes(save)[0]==42);
            if(args.length==2){Set<String> preserved=new HashSet<>();for(String line:Files.readAllLines(Path.of(args[1])).subList(1,4874))preserved.add(line.split("\t")[1]);BulkArchiveCatalog real=BulkArchiveCatalog.load(Path.of(args[0]).toRealPath(),EmbeddedBulkSource.INDEX_SHA,70780,preserved,p->{throw new IOException("not staged");});ck(real.totalCount()==75653);for(int j=4873;j<75653;j++)ck(real.find(real.name(j))==j);}
            System.out.println("CV77 raw integrated "+checks+" host assertions PASS (no native Android or account reopen runtime proof)");
        }finally{try(var walk=Files.walk(w)){for(Path p:walk.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.deleteIfExists(p);}}
    }
}
