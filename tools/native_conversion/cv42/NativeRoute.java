package org.bravefrontier.cv29adapter;
/** Loaded by the same child classloader as the unchanged original client. */
public final class NativeRoute {
    public static void load(String lib,String report){System.load(lib);if(openReport(report)!=0)throw new IllegalStateException("route report unavailable");}
    private static native int openReport(String report);
    public static native int configure(String game,String runtime,byte[] plan,long dispatch,String report);
    public static native void arm();
    public static native void pump();
    public static native void afterFrame();
    public static native void retire();
}
