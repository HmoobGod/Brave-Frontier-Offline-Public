package org.bravefrontier.cv29activity;

/** Main-thread, one-shot launch handoff. A completed preparation may wait for
 * the same live Activity to resume; never starts an engine while backgrounded.
 * No game request, retry, process restart, or save operation is performed here. */
final class ForegroundHandoff {
    private boolean resumed, pending, ready, issued, pausedAfterIssue, destroyed;
    boolean request(){
        if(destroyed||pending||issued)return false;
        pending=true;return true;
    }
    void prepared(){if(!destroyed&&pending&&!issued)ready=true;}
    void resume(boolean rearmAfterReturn){
        if(destroyed)return;
        if(rearmAfterReturn&&issued&&pausedAfterIssue){issued=false;pausedAfterIssue=false;}
        resumed=true;
    }
    void pause(){resumed=false;if(issued)pausedAfterIssue=true;}
    boolean claim(){
        if(destroyed||!resumed||!pending||!ready||issued)return false;
        pending=false;ready=false;issued=true;return true;
    }
    void fail(){if(!destroyed){pending=false;ready=false;issued=false;pausedAfterIssue=false;}}
    void destroy(){destroyed=true;resumed=false;pending=false;ready=false;}
    boolean occupied(){return destroyed||pending||issued;}
    boolean waiting(){return !destroyed&&pending&&ready&&!resumed;}
}
