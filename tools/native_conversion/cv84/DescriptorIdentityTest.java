package org.bravefrontier.cv29activity;
import android.content.Context;
import android.content.res.AssetManager;
import android.content.res.AssetFileDescriptor;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;

/** Host descriptor fixture: changed inode must trigger a new full archive SHA. */
public final class DescriptorIdentityTest {
    static int checks;
    static void ck(boolean b){if(!b)throw new AssertionError("descriptor check "+checks);checks++;}
    public static void main(String[] args)throws Exception{
        Path root=Files.createTempDirectory("cv84-identity").toRealPath();
        try{
            Path files=Files.createDirectory(root.resolve("files")),cache=Files.createDirectory(root.resolve("cache"));
            String name="BF1_test_part001.zip",entry="content/test/a.png";
            byte[] bytes={1,2,3};Path pack=root.resolve(name);
            try(ZipOutputStream z=new ZipOutputStream(Files.newOutputStream(pack))){z.setComment("A");z.putNextEntry(new ZipEntry(entry));z.write(bytes);z.closeEntry();}
            Path idx=BulkArchiveFixtureTest.index(root.resolve("index"),pack,entry,bytes,false);
            Set<String> old=new HashSet<>();for(int i=0;i<4873;i++)old.add("content/old/"+i);
            AssetManager assets=new AssetManager();Context c=new Context(files.toFile(),cache.toFile(),assets);
            String asset="offline-bulk/"+name;long size=Files.size(pack),offset=(1L<<31)+11;
            Path good=root.resolve("good.bin"),bad=root.resolve("bad.bin");
            byte[] raw=Files.readAllBytes(pack);try(RandomAccessFile out=new RandomAccessFile(good.toFile(),"rw")){out.seek(offset);out.write(raw);}
            raw[raw.length-1]='B';try(RandomAccessFile out=new RandomAccessFile(bad.toFile(),"rw")){out.seek(offset);out.write(raw);}
            ck(Files.size(good)==Files.size(bad));
            assets.descriptors.put(asset,new AssetFileDescriptor(good,offset,size));
            EmbeddedBulkSource source=new EmbeddedBulkSource(c);BulkArchiveCatalog catalog=BulkArchiveCatalog.load(idx,BulkArchiveFixtureTest.pin(idx),1,old,source);
            ck(Arrays.equals(bytes,catalog.read(4873)));ck(Arrays.equals(bytes,catalog.read(4873)));ck(assets.opens==0);
            assets.descriptors.put(asset,new AssetFileDescriptor(bad,offset,size));
            try{catalog.read(4873);throw new AssertionError("changed backing file accepted");}catch(IOException e){ck(e.getMessage().contains("SHA mismatch"));}
            ck(assets.opens==0);ck(!Files.exists(files.resolve("cv73-bulk-archives").resolve(name)));
            assets.descriptors.put(asset,new AssetFileDescriptor(good,offset,size));ck(Arrays.equals(bytes,catalog.read(4873)));ck(assets.opens==0);
            System.out.println("CV84 "+checks+" backing descriptor assertions PASS");
        }finally{try(var walk=Files.walk(root)){for(Path p:walk.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.deleteIfExists(p);}}
    }
}
