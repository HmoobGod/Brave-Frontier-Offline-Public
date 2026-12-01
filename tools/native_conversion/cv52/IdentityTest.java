package org.bravefrontier.cv29activity;
import java.nio.file.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;

public final class IdentityTest {
    private static int checks;
    static void check(boolean b){if(!b)throw new AssertionError("check "+(checks+1));checks++;}
    interface Op {void run()throws Exception;}
    static void reject(Op op)throws Exception{try{op.run();throw new AssertionError("accepted invalid input");}catch(IOException expected){checks++;}}
    static final String NAME="cv52-local-identity-v1";
    public static void main(String[] args)throws Exception{
        if(args.length==2&&args[0].equals("child")){System.out.print(OfflineIdentity.loadOrCreate(Paths.get(args[1])));return;}
        Path root=Files.createTempDirectory("cv52-test-");
        try{
            Path first=Files.createDirectory(root.resolve("first")),second=Files.createDirectory(root.resolve("second"));
            String one=OfflineIdentity.loadOrCreate(first),two=OfflineIdentity.loadOrCreate(second);
            check(OfflineIdentity.valid(one));check(OfflineIdentity.valid(two));check(!one.equals(two));
            check(one.equals(OfflineIdentity.loadOrCreate(first)));check(Files.size(first.resolve(NAME))==38);
            check(Files.getPosixFilePermissions(first.resolve(NAME)).equals(java.nio.file.attribute.PosixFilePermissions.fromString("rw-------")));
            Process p=new ProcessBuilder(Paths.get(System.getProperty("java.home"),"bin","java").toString(),"-cp",System.getProperty("java.class.path"),IdentityTest.class.getName(),"child",first.toString()).start();
            check(one.equals(new String(p.getInputStream().readAllBytes(),StandardCharsets.US_ASCII)));check(p.waitFor()==0);
            Path race=Files.createDirectory(root.resolve("race"));ExecutorService pool=Executors.newFixedThreadPool(6);
            try{List<Future<String>> results=new ArrayList<>();for(int i=0;i<12;i++)results.add(pool.submit(()->OfflineIdentity.loadOrCreate(race)));String expected=results.get(0).get();for(Future<String> result:results)check(expected.equals(result.get()));}finally{pool.shutdownNow();}
            Path cross=Files.createDirectory(root.resolve("cross"));List<Process> children=new ArrayList<>();for(int i=0;i<4;i++)children.add(new ProcessBuilder(Paths.get(System.getProperty("java.home"),"bin","java").toString(),"-cp",System.getProperty("java.class.path"),IdentityTest.class.getName(),"child",cross.toString()).start());
            String got=OfflineIdentity.loadOrCreate(cross);for(Process child:children){check(got.equals(new String(child.getInputStream().readAllBytes(),StandardCharsets.US_ASCII)));check(child.waitFor()==0);}
            for(String invalid:new String[]{"","wrong","local-00000000000000000000000000000000","local-ABCDEFGHIJKLMNOPQRSTUVWXYZ123456","local-0123456789abcdef0123456789abcdef\n","local-0123456789abcdef0123456789abcde/"}){check(!OfflineIdentity.valid(invalid));Files.writeString(second.resolve(NAME),invalid);reject(()->OfflineIdentity.loadOrCreate(second));check(Files.readString(second.resolve(NAME)).equals(invalid));}
            check(!OfflineIdentity.valid(null));
            Path symlink=Files.createDirectory(root.resolve("symlink"));Files.createSymbolicLink(symlink.resolve(NAME),first.resolve(NAME));reject(()->OfflineIdentity.loadOrCreate(symlink));check(one.equals(Files.readString(first.resolve(NAME))));
            Files.delete(symlink.resolve(NAME));Files.delete(symlink.resolve(NAME+".lock"));Files.createSymbolicLink(symlink.resolve(NAME+".lock"),first.resolve(NAME));reject(()->OfflineIdentity.loadOrCreate(symlink));
            reject(()->OfflineIdentity.loadOrCreate(root.resolve("absent")));
            String user="Ab123xyz",token="0123456789abcdef0123456789abcdef";
            check(GuestPolicy.accept("successful","0",user,token));
            for(Object status:new Object[]{null,"error","Success",true})check(!GuestPolicy.accept(status,"0",user,token));
            for(Object code:new Object[]{null,"1",0,"00"})check(!GuestPolicy.accept("successful",code,user,token));
            for(Object bad:new Object[]{null,"","short","123456789","bad/user",12345678})check(!GuestPolicy.accept("successful","0",bad,token));
            for(Object bad:new Object[]{null,"",token.toUpperCase(Locale.ROOT),token.substring(1),token+"a",false})check(!GuestPolicy.accept("successful","0",user,bad));
            System.out.println(checks+" local identity and guest contract checks PASS");
        }finally{try(java.util.stream.Stream<Path> paths=Files.walk(root)){for(Path f:paths.sorted(Comparator.reverseOrder()).toArray(Path[]::new))Files.delete(f);}}
    }
}
