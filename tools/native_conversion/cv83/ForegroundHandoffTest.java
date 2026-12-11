package org.bravefrontier.cv29activity;

/** Real gate, synthetic lifecycle events. Not Android activity or native gameplay proof. */
public final class ForegroundHandoffTest {
    static int checks;
    static void ck(boolean x){if(!x)throw new AssertionError("handoff check "+checks);checks++;}
    static void foreground(boolean launcher){
        ForegroundHandoff g=new ForegroundHandoff();g.resume(launcher);
        ck(!g.claim());ck(g.request());ck(!g.request());ck(g.occupied());ck(!g.claim());
        g.prepared();ck(!g.waiting());ck(g.claim());ck(!g.claim());g.prepared();ck(!g.claim());
        g.resume(launcher);ck(!g.request());g.pause();ck(!g.claim());g.resume(launcher);
        ck(g.request()==launcher);ck(!g.claim());
        if(launcher){g.prepared();ck(g.claim());ck(!g.claim());}
    }
    static void background(boolean launcher){
        ForegroundHandoff g=new ForegroundHandoff();g.resume(launcher);ck(g.request());g.pause();
        g.prepared();ck(g.waiting());ck(g.occupied());ck(!g.claim());ck(!g.request());
        g.pause();g.prepared();ck(!g.claim());g.resume(launcher);ck(!g.waiting());ck(g.claim());ck(!g.claim());
    }
    static void readyBeforeResume(boolean launcher){
        ForegroundHandoff g=new ForegroundHandoff();ck(g.request());g.prepared();ck(g.waiting());ck(!g.claim());
        g.resume(launcher);ck(g.claim());ck(!g.claim());
    }
    static void failure(){
        ForegroundHandoff g=new ForegroundHandoff();g.resume(true);ck(g.request());g.fail();ck(!g.occupied());
        g.prepared();ck(!g.claim());ck(g.request());g.prepared();ck(g.claim());g.fail();ck(!g.occupied());ck(!g.claim());
        ck(g.request());g.pause();g.fail();g.resume(true);ck(!g.claim());ck(g.request());g.prepared();ck(g.claim());
    }
    static void destroyed(boolean ready){
        ForegroundHandoff g=new ForegroundHandoff();g.resume(true);ck(g.request());g.pause();if(ready)g.prepared();g.destroy();
        g.prepared();g.resume(true);g.fail();ck(!g.waiting());ck(!g.request());ck(!g.claim());ck(g.occupied());
    }
    static void returnNoRepeat(){
        ForegroundHandoff g=new ForegroundHandoff();g.resume(true);ck(g.request());g.prepared();ck(g.claim());g.pause();g.resume(true);
        ck(!g.claim());g.prepared();ck(!g.claim());ck(!g.occupied());ck(g.request());ck(!g.claim());g.prepared();ck(g.claim());
    }
    public static void main(String[]args){
        foreground(true);foreground(false);background(true);background(false);readyBeforeResume(true);readyBeforeResume(false);
        failure();destroyed(false);destroyed(true);returnNoRepeat();
        System.out.println("CV83 "+checks+" host lifecycle handoff assertions PASS (no Android runtime proof)");
    }
}
