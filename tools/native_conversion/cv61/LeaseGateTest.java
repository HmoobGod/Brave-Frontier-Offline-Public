package org.bravefrontier.cv29activity;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
public final class LeaseGateTest {
 static int checks;
 static void require(boolean b,String m){if(!b)throw new AssertionError(m);checks++;}
 static void waitCount(LocalLeaseGate g,int n)throws Exception{long end=System.nanoTime()+TimeUnit.SECONDS.toNanos(3);while(g.waiting()!=n&&System.nanoTime()<end)Thread.sleep(1);require(g.waiting()==n,"wait count "+n);}
 public static void main(String[] args)throws Exception{
  LocalLeaseGate g=new LocalLeaseGate(4,16,5000);ExecutorService ex=Executors.newFixedThreadPool(12);
  try{
   for(int i=0;i<4;i++)require(!g.acquire(),"initial admission");
   Future<Boolean> a=ex.submit(()->{boolean w=g.acquire();g.release();return w;});
   Future<Boolean> b=ex.submit(()->{boolean w=g.acquire();g.release();return w;});
   waitCount(g,2);require(!a.isDone()&&!b.isDone(),"two queues wait rather than fail");require(g.active()==4,"cap while waiting");
   g.release();require(a.get(3,TimeUnit.SECONDS)&&b.get(3,TimeUnit.SECONDS),"both workers eventually admitted");
   for(int i=0;i<3;i++)g.release();require(g.active()==0&&g.waiting()==0,"drained");
   AtomicInteger current=new AtomicInteger(),peak=new AtomicInteger(),count=new AtomicInteger();
   CountDownLatch start=new CountDownLatch(1);Future<?>[] jobs=new Future<?>[12];
   for(int i=0;i<jobs.length;i++)jobs[i]=ex.submit(()->{start.await();for(int k=0;k<200;k++){g.acquire();try{int v=current.incrementAndGet();peak.accumulateAndGet(v,Math::max);if(v>4)throw new AssertionError("cap exceeded");Thread.yield();count.incrementAndGet();}finally{current.decrementAndGet();g.release();}}return null;});
   start.countDown();for(Future<?> job:jobs)job.get(10,TimeUnit.SECONDS);require(count.get()==2400,"all jobs delivered");require(peak.get()<=4,"stress cap");require(g.active()==0&&g.waiting()==0,"stress drain");
   LocalLeaseGate limited=new LocalLeaseGate(1,1,3000);limited.acquire();AtomicBoolean interrupted=new AtomicBoolean();Thread t=new Thread(()->{try{limited.acquire();throw new AssertionError("interrupted worker admitted");}catch(InterruptedException expected){interrupted.set(true);}});t.start();waitCount(limited,1);
   try{limited.acquire();throw new AssertionError("queue limit ignored");}catch(IllegalStateException e){require(e.getMessage().contains("queue full"),"queue bounded");}
   t.interrupt();t.join(3000);require(!t.isAlive()&&interrupted.get(),"interrupt terminates");require(limited.active()==1&&limited.waiting()==0,"interrupt no leak");limited.release();require(!limited.acquire(),"reuse after interrupt");limited.release();
   LocalLeaseGate timeout=new LocalLeaseGate(1,2,100);timeout.acquire();try{timeout.acquire();throw new AssertionError("timeout ignored");}catch(IllegalStateException e){require(e.getMessage().contains("timeout"),"bounded timeout");}require(timeout.active()==1&&timeout.waiting()==0,"timeout no leak");timeout.release();
   try{timeout.release();throw new AssertionError("underflow ignored");}catch(IllegalStateException expected){require(timeout.active()==0,"underflow guarded");}
   System.out.println("PASS "+checks+" focused lease checks, 2400 concurrent acquire/release cycles; no Android/native execution");
  }finally{ex.shutdownNow();}
 }
}
