package org.bravefrontier.cv29activity;
import java.util.concurrent.TimeUnit;
/** Bounded worker-only backpressure. No network, callbacks or completion flags. */
public final class LocalLeaseGate {
 private final int limit,maxWaiters; private final long timeoutNs;
 private int active,waiting;
 public LocalLeaseGate(int limit,int maxWaiters,long timeoutMs){
  if(limit<1||maxWaiters<1||timeoutMs<1||timeoutMs>120000)throw new IllegalArgumentException("lease configuration");
  this.limit=limit;this.maxWaiters=maxWaiters;this.timeoutNs=TimeUnit.MILLISECONDS.toNanos(timeoutMs);
 }
 public synchronized boolean acquire()throws InterruptedException{
  if(Thread.interrupted())throw new InterruptedException("Offline asset worker interrupted");
  if(active<limit&&waiting==0){active++;return false;}
  if(waiting>=maxWaiters)throw new IllegalStateException("Offline asset wait queue full");
  long start=System.nanoTime();waiting++;
  try{
   while(active>=limit){
    long remaining=timeoutNs-(System.nanoTime()-start);
    if(remaining<=0)throw new IllegalStateException("Offline asset lease wait timeout");
    TimeUnit.NANOSECONDS.timedWait(this,remaining);
   }
   if(Thread.interrupted())throw new InterruptedException("Offline asset worker interrupted");
   if(System.nanoTime()-start>=timeoutNs)throw new IllegalStateException("Offline asset lease wait timeout");
   active++;return true;
  }finally{waiting--;notifyAll();}
 }
 public synchronized void release(){
  if(active<=0)throw new IllegalStateException("Offline asset lease underflow");
  active--;notifyAll();
 }
 synchronized int active(){return active;}
 synchronized int waiting(){return waiting;}
}
