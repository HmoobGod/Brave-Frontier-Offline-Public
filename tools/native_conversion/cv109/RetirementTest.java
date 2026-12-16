package org.bravefrontier.cv29activity;
import java.util.concurrent.*;
public final class RetirementTest {
    static int checks;
    static void check(boolean b){if(!b)throw new AssertionError("check "+checks);checks++;}
    static void denied(LocalLeaseGate g)throws Exception{try{g.acquire();throw new AssertionError("retired admission");}catch(IllegalStateException expected){checks++;}}
    public static void main(String[] args)throws Exception{
        LocalLeaseGate idle=new LocalLeaseGate(1,1,5000);
        check(idle.retireIfIdle());check(idle.retireIfIdle());denied(idle);
        LocalLeaseGate busy=new LocalLeaseGate(1,2,5000);
        check(!busy.acquire());check(!busy.retireIfIdle());check(busy.active()==1);
        ExecutorService executor=Executors.newSingleThreadExecutor();
        try{
            Future<Boolean> result=executor.submit(()->{boolean waited=busy.acquire();busy.release();return waited;});
            long end=System.nanoTime()+TimeUnit.SECONDS.toNanos(2);
            while(busy.waiting()==0&&System.nanoTime()<end)Thread.yield();
            check(busy.waiting()==1);check(!busy.retireIfIdle());busy.release();
            check(result.get(2,TimeUnit.SECONDS));check(busy.active()==0&&busy.waiting()==0);
            check(busy.retireIfIdle());denied(busy);
        }finally{executor.shutdownNow();}
        for(int i=0;i<100;i++){
            LocalLeaseGate g=new LocalLeaseGate(1,1,5000);
            ExecutorService threads=Executors.newFixedThreadPool(2);
            CountDownLatch start=new CountDownLatch(1),decision=new CountDownLatch(1);
            try{
                Future<Boolean> acquired=threads.submit(()->{start.await();try{g.acquire();decision.await();g.release();return true;}catch(IllegalStateException rejected){return false;}});
                Future<Boolean> retired=threads.submit(()->{start.await();boolean r=g.retireIfIdle();decision.countDown();return r;});
                start.countDown();boolean r=retired.get(2,TimeUnit.SECONDS),a=acquired.get(2,TimeUnit.SECONDS);
                check(r!=a);check(g.active()==0&&g.waiting()==0);check(g.retireIfIdle());denied(g);
            }finally{decision.countDown();threads.shutdownNow();}
        }
        System.out.println("CV109 lease retirement: "+checks+" checks PASS");
    }
}
