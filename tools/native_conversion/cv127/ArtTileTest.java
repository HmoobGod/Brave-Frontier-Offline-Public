package org.bravefrontier.cv29activity;
import java.lang.reflect.*;import java.nio.file.*;import java.util.*;
/** Host test: each tile gets its own collab picture if present, and falls back when not. */
public final class ArtTileTest {
    static void check(boolean ok,String what){if(!ok)throw new AssertionError(what);}
    public static void main(String[] args)throws Exception{
        Path root=Files.createTempDirectory("cv127").toRealPath();
        byte[] banner="BANNER".getBytes("US-ASCII");
        Files.createDirectories(root.resolve("content/unit/img"));
        Files.write(root.resolve("content/unit/img/unit_ills_full_850265.png"),banner);
        Class<?> entry=Class.forName("org.bravefrontier.cv29activity.ContentCatalog$Entry");
        Constructor<?> make=entry.getDeclaredConstructor(String.class,int.class,String.class);make.setAccessible(true);
        String name="content/unit/img/unit_ills_full_850265.png";
        Map<String,Integer> ids=new HashMap<>();ids.put(name,0);
        Constructor<ContentCatalog> k=ContentCatalog.class.getDeclaredConstructor(Path.class,List.class,Map.class);k.setAccessible(true);
        ContentCatalog c=k.newInstance(root,Collections.singletonList(make.newInstance(name,banner.length,ContentCatalog.hash(banner))),ids).withStandIns();
        StandIns.painter=(label,w,h,art)->(label+" "+(art==null||art.length==0?"plain":art.length+":"+new String(art[0],"US-ASCII"))).getBytes("US-ASCII");
        int chain=1+StandIns.named("content/gacha/tile_chainchronicle_bfr1.png");
        check(new String(c.read(chain),"US-ASCII").equals("Chain Chronicle 1:BANNER"),"art used");
        check(new String(c.read(chain),"US-ASCII").equals("Chain Chronicle 1:BANNER"),"cached lookup");
        check(new String(c.read(1+StandIns.named("x/tile_smt_bfr1.png")),"US-ASCII").equals("Shin Megami Tensei plain"),"absent art");
        check(new String(c.read(1+StandIns.named("x/tile_mha_bfr1.png")),"US-ASCII").equals("My Hero Academia plain"),"no art listed");
        for(int i=1;i<c.count();i++)check(c.read(i).length>0,"slot "+i);
        System.out.println("PASS CV127 art tiles");
    }
}
