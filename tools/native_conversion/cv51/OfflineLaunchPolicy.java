package org.bravefrontier.cv29activity;
/** Fixed offline decisions. No URL, intent extras or arbitrary caller names are logged. */
final class OfflineLaunchPolicy {
    enum Caller { ORIGINAL_URL, WEB_APPLICATION, WEB_BROWSER, APP_SETTINGS, LEGACY_SETTINGS, VIDEO, STORE, WEB_MAIL, UNKNOWN }
    enum Route { LOCAL_NOTICE, LOCAL_LICENSE, DENIED }
    static Caller caller(StackTraceElement[] trace) {
        for (StackTraceElement f : trace) {
            String c=f.getClassName(),m=f.getMethodName();
            if(c.equals("sg.gumi.bravefrontier.BraveFrontier")&&m.equals("openURL"))return Caller.ORIGINAL_URL;
            if(c.equals("sg.gumi.bravefrontier.BraveFrontier")&&m.equals("goToAppSettings"))return Caller.APP_SETTINGS;
            if(c.equals("sg.gumi.bravefrontier.BraveFrontier$4")&&m.equals("onClick"))return Caller.LEGACY_SETTINGS;
            if(c.equals("sg.gumi.bravefrontier.BraveFrontierJNI$8")&&m.equals("run"))return Caller.VIDEO;
            if(c.equals("sg.gumi.bravefrontier.BraveFrontierJNI$7$1")&&m.equals("onClick"))return Caller.STORE;
            if(c.equals("sg.gumi.bravefrontier.webview.BFWebView")&&m.equals("launchNewApplication"))return Caller.WEB_APPLICATION;
            if(c.equals("sg.gumi.bravefrontier.webview.BFWebView")&&m.equals("launchNewBrowser"))return Caller.WEB_BROWSER;
            if(c.equals("sg.gumi.bravefrontier.webview.BFWebViewClient")&&m.equals("shouldOverrideUrlLoading"))return Caller.WEB_MAIL;
        }
        return Caller.UNKNOWN;
    }
    static Route decide(Caller c,String action,String uri,boolean simple){
        if(!simple||!"android.intent.action.VIEW".equals(action)||!(c==Caller.ORIGINAL_URL||c==Caller.WEB_APPLICATION||c==Caller.WEB_BROWSER))return Route.DENIED;
        if(OfflineWebPolicy.TERMS.equals(uri))return Route.LOCAL_NOTICE;
        if(OfflineWebPolicy.LICENSE.equals(uri))return Route.LOCAL_LICENSE;
        return Route.DENIED;
    }
}
