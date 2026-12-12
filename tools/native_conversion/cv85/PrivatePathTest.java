package org.bravefrontier.cv29activity;
import java.io.*;
import java.nio.file.*;
import java.util.Comparator;
public final class PrivatePathTest {
    static int checks;
    static void ck(boolean ok){if(!ok)throw new AssertionError("path assertion "+checks);checks++;}
    static void reject(File parent,String name)throws Exception{try{PrivatePath.child(parent,name);throw new AssertionError("bad child accepted");}catch(IOException e){checks++;}}
    public static void main(String[] args)throws Exception{
        Path work=Files.createTempDirectory("cv85paths").toRealPath();
        try{
            Path real=Files.createDirectory(work.resolve("real")),alias=Files.createSymbolicLink(work.resolve("alias"),real);
            Path original=Files.createDirectory(real.resolve("original-client")),adapter=Files.write(real.resolve("adapter.dex"),new byte[]{1,2,3});
            ck(PrivatePath.child(alias.toFile(),"original-client").equals(original));ck(PrivatePath.directory(original));
            ck(PrivatePath.child(alias.toFile(),"adapter.dex").equals(adapter));ck(PrivatePath.regular(adapter));
            ck(!PrivatePath.regular(original));ck(!PrivatePath.directory(adapter));
            Path link=Files.createSymbolicLink(real.resolve("redirect"),original);ck(!PrivatePath.directory(PrivatePath.child(alias.toFile(),"redirect")));
            Path fileLink=Files.createSymbolicLink(real.resolve("redirect.dex"),adapter);ck(!PrivatePath.regular(PrivatePath.child(alias.toFile(),"redirect.dex")));
            Path missing=PrivatePath.child(alias.toFile(),"missing");ck(!PrivatePath.regular(missing)&&!PrivatePath.directory(missing));
            ck(Files.isSymbolicLink(link)&&Files.isSymbolicLink(fileLink));
            for(String n:new String[]{"",".","..","../outside","sub/file","/absolute","a\\b"})reject(alias.toFile(),n);
            reject(adapter.toFile(),"file");reject(work.resolve("not-present").toFile(),"file");
            ck(Files.readAllBytes(adapter)[0]==1);ck(Files.isDirectory(original));
            System.out.println("CV85 "+checks+" trusted-parent alias and child-symlink assertions PASS");
        }finally{try(java.util.stream.Stream<Path> paths=Files.walk(work)){for(Path p:paths.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.deleteIfExists(p);}}
    }
}
