package org.bravefrontier.cv29activity;

/** Host test: names map to distinct slots and unknown pictures keep the earlier behaviour. */
public final class NameTileTest {
    static void check(boolean ok,String what){if(!ok)throw new AssertionError(what);}
    public static void main(String[] args)throws Exception{
        int a=StandIns.named("content/gacha/tile_collabmix_bfr1.png"),b=StandIns.named("content/gacha/tile_smt_bfr1.png");
        check(a>=0&&b>=0&&a!=b,"distinct tiles");
        check(StandIns.named("content/gacha/gacha_bg_smt_bfr1.png")==b+1,"background slot");
        check(StandIns.named("content/gacha/gacha_rare_bg_img.png")<0,"real art untouched");
        check(StandIns.named("content/gacha/tile_unknown_bfr1.png")<0,"unknown tile");
        StandIns.painter=(label,w,h,art)->(label+" "+w+"x"+h).getBytes("US-ASCII");
        check(new String(StandIns.read(a),"US-ASCII").equals("Collab Mix 600x440"),"label");
        check(new String(StandIns.read(StandIns.slot("x/tile_divine_summon_bfr1.png")),"US-ASCII").endsWith("600x150"),"band");
        for(int i=0;i<StandIns.COUNT;i++)check(StandIns.read(i).length>0,"slot "+i);
        System.out.println("PASS CV126 name tiles");
    }
}
