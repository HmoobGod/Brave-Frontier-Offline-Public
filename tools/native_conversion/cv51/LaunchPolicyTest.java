package org.bravefrontier.cv29activity;
public final class LaunchPolicyTest {
    private static int checks;
    private static void check(boolean ok){if(!ok)throw new AssertionError("check "+checks);checks++;}
    static StackTraceElement f(String c,String m){return new StackTraceElement(c,m,"ignored",1);}
    public static void main(String[] args){
        String action="android.intent.action.VIEW";
        for(OfflineLaunchPolicy.Caller c:OfflineLaunchPolicy.Caller.values()){
            boolean browser=c==OfflineLaunchPolicy.Caller.ORIGINAL_URL||c==OfflineLaunchPolicy.Caller.WEB_APPLICATION||c==OfflineLaunchPolicy.Caller.WEB_BROWSER;
            check(OfflineLaunchPolicy.decide(c,action,OfflineWebPolicy.TERMS,true)==(browser?OfflineLaunchPolicy.Route.LOCAL_NOTICE:OfflineLaunchPolicy.Route.DENIED));
            check(OfflineLaunchPolicy.decide(c,action,OfflineWebPolicy.LICENSE,true)==(browser?OfflineLaunchPolicy.Route.LOCAL_LICENSE:OfflineLaunchPolicy.Route.DENIED));
            check(OfflineLaunchPolicy.decide(c,action,"https://example.invalid/",true)==OfflineLaunchPolicy.Route.DENIED);
            check(OfflineLaunchPolicy.decide(c,action,OfflineWebPolicy.LICENSE,false)==OfflineLaunchPolicy.Route.DENIED);
            check(OfflineLaunchPolicy.decide(c,"android.intent.action.SEND",OfflineWebPolicy.LICENSE,true)==OfflineLaunchPolicy.Route.DENIED);
            check(OfflineLaunchPolicy.decide(c,action,OfflineWebPolicy.LICENSE+"?x=1",true)==OfflineLaunchPolicy.Route.DENIED);
        }
        String base="sg.gumi.bravefrontier.";
        check(OfflineLaunchPolicy.caller(new StackTraceElement[]{f(base+"BraveFrontier","goToAppSettings")})==OfflineLaunchPolicy.Caller.APP_SETTINGS);
        check(OfflineLaunchPolicy.caller(new StackTraceElement[]{f(base+"BraveFrontier$4","onClick")})==OfflineLaunchPolicy.Caller.LEGACY_SETTINGS);
        check(OfflineLaunchPolicy.caller(new StackTraceElement[]{f(base+"BraveFrontierJNI$8","run")})==OfflineLaunchPolicy.Caller.VIDEO);
        check(OfflineLaunchPolicy.caller(new StackTraceElement[]{f(base+"BraveFrontierJNI$7$1","onClick")})==OfflineLaunchPolicy.Caller.STORE);
        check(OfflineLaunchPolicy.caller(new StackTraceElement[]{f(base+"webview.BFWebView","launchNewApplication")})==OfflineLaunchPolicy.Caller.WEB_APPLICATION);
        check(OfflineLaunchPolicy.caller(new StackTraceElement[]{f(base+"webview.BFWebView","launchNewBrowser")})==OfflineLaunchPolicy.Caller.WEB_BROWSER);
        check(OfflineLaunchPolicy.caller(new StackTraceElement[]{f(base+"BraveFrontier","openURL")})==OfflineLaunchPolicy.Caller.ORIGINAL_URL);
        check(OfflineLaunchPolicy.caller(new StackTraceElement[]{f(base+"webview.BFWebViewClient","shouldOverrideUrlLoading")})==OfflineLaunchPolicy.Caller.WEB_MAIL);
        check(OfflineLaunchPolicy.caller(new StackTraceElement[]{f("other.BraveFrontier","openURL")})==OfflineLaunchPolicy.Caller.UNKNOWN);
        check(OfflineLaunchPolicy.decide(OfflineLaunchPolicy.Caller.ORIGINAL_URL,action,null,true)==OfflineLaunchPolicy.Route.DENIED);
        System.out.println(checks+" launch policy checks PASS");
    }
}
