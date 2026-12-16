package org.bravefrontier.cv29activity;
public final class RetirementGateTest {
 private static int checks;
 private static void check(boolean b){checks++;if(!b)throw new AssertionError("check "+checks);}
 public static void main(String[] args)throws Exception{
  RetirementGate g=new RetirementGate();check(!g.request(true,false,true));
  g.stopped();check(!g.request(true,false,true));g.paused();check(!g.request(true,false,true));g.stopped();
  check(!g.request(false,false,true));check(!g.request(true,true,true));check(!g.request(true,false,false));
  g.resumed();check(!g.request(true,false,true));g.paused();g.stopped();check(g.request(true,false,true));check(!g.request(true,false,true));
  for(int i=0;i<8;i++)check(RetirementGate.mayExit((i&1)!=0,(i&2)!=0,(i&4)!=0)==(i==7));
  LocalLeaseGate leases=new LocalLeaseGate(1,2,1000);check(!leases.acquire());check(!leases.sealIdle());leases.release();check(leases.sealIdle());
  try{leases.acquire();throw new AssertionError("sealed acquire");}catch(IllegalStateException expected){checks++;}
  check(!leases.sealIdle());
  LocalLeaseGate waiting=new LocalLeaseGate(1,2,1000);waiting.acquire();
  Thread t=new Thread(()->{try{waiting.acquire();waiting.release();}catch(InterruptedException e){throw new AssertionError(e);}});t.start();
  long end=System.nanoTime()+500000000L;while(waiting.waiting()==0&&System.nanoTime()<end)Thread.yield();
  check(waiting.waiting()==1);check(!waiting.sealIdle());waiting.release();t.join(2000);check(!t.isAlive());check(waiting.sealIdle());
  System.out.println("CV109 lifecycle and lease checks="+checks+" PASS");
 }
}
