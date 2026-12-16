package org.bravefrontier.cv29activity;
/** Main-thread lifecycle gate: backgrounding and configuration changes are not exits. */
public final class RetirementGate {
 private boolean paused,stopped,requested;
 public void resumed(){paused=false;stopped=false;}
 public void paused(){paused=true;}
 public void stopped(){stopped=paused;}
 public boolean request(boolean finishing,boolean changing,boolean routeIdle){
  if(requested||!paused||!stopped||!finishing||changing||!routeIdle)return false;
  requested=true;return true;
 }
 public static boolean mayExit(boolean engineProcess,boolean serverStopped,boolean workerReturned){
  return engineProcess&&serverStopped&&workerReturned;
 }
}
