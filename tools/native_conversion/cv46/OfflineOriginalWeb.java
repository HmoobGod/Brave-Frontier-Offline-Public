package org.bravefrontier.cv29activity;
import android.app.Activity;
import android.content.Context;
import android.os.Looper;
import android.webkit.*;
import java.io.*;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.atomic.AtomicBoolean;
/** Original BFWebView container and manual native UI; local-only document transport.
 * Cloud SDKs, external intents, JS bridges and automatic consent remain disabled. */
final class OfflineOriginalWeb {
    private static volatile OfflineOriginalWeb prepared;
    private final byte[] notice,license;
    private OfflineOriginalWeb(byte[] notice,byte[] license){this.notice=notice;this.license=license;}
    static synchronized void prepare(Context host,byte[] upstream)throws Exception{
        PrivateInputs.check(prepared==null,"offline web content already prepared");
        byte[] raw;
        try(InputStream in=host.getAssets().open("notices/LICENSE")){
            ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] b=new byte[4096];
            for(int n;(n=in.read(b))!=-1;){PrivateInputs.check(out.size()+n<=34523,"bundled license size");out.write(b,0,n);}raw=out.toByteArray();
        }
        prepared=new OfflineOriginalWeb(OfflineWebPolicy.notice(upstream),OfflineWebPolicy.license(raw));
    }
    static void install(Activity a,ClassLoader loader)throws Exception{
        OfflineOriginalWeb documents=prepared;
        PrivateInputs.check(documents!=null&&Looper.myLooper()==Looper.getMainLooper(),"offline web initialization prerequisites");
        Class<?> cocos=Class.forName("org.cocos2dx.lib.Cocos2dxActivity",false,loader);
        Class<?> original=Class.forName("sg.gumi.bravefrontier.webview.BFWebView",true,loader);
        PrivateInputs.check(original.getClassLoader()==loader&&cocos.isInstance(a),"original web loader or Activity mismatch");
        Object instance=original.getMethod("getInstance").invoke(null);
        Field viewField=original.getDeclaredField("webView");viewField.setAccessible(true);
        PrivateInputs.check(viewField.getType()==WebView.class&&viewField.get(instance)==null,"original WebView already exists");
        original.getMethod("initialize",cocos).invoke(null,a);
        Object result=viewField.get(instance);
        PrivateInputs.check(result instanceof WebView&&Boolean.TRUE.equals(original.getMethod("isWebViewAvailable").invoke(null)),"original WebView unavailable");
        WebView view=(WebView)result;
        PrivateInputs.check(view.getContext()==a,"original WebView not owned by trial Activity");
        WebSettings settings=view.getSettings();
        settings.setJavaScriptEnabled(false);view.removeJavascriptInterface("bfJsInterface");settings.setAllowFileAccess(false);settings.setAllowContentAccess(false);
        settings.setBlockNetworkLoads(true);settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        view.setWebViewClient(new LocalClient(documents));
        PrivateInputs.check(settings.getBlockNetworkLoads()&&!settings.getJavaScriptEnabled()&&!settings.getAllowFileAccess()&&!settings.getAllowContentAccess(),"offline WebView isolation not established");
        RuntimeSupport.record("PASS: genuine original BFWebView initialized; local license documents only; manual native UI retained");
    }
    private static final class LocalClient extends WebViewClient {
        private final OfflineOriginalWeb data;
        private final AtomicBoolean served=new AtomicBoolean(), blocked=new AtomicBoolean();
        LocalClient(OfflineOriginalWeb data){this.data=data;}
        private void blocked(){if(blocked.compareAndSet(false,true))RuntimeSupport.record("BLOCK web: unsupported document request; no URL logged or network fallback");}
        @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){
            boolean allow=OfflineWebPolicy.navigable(OfflineWebPolicy.classify(r.getUrl().toString(),r.getMethod(),r.isForMainFrame()));if(!allow)blocked();return !allow;
        }
        @Override public boolean shouldOverrideUrlLoading(WebView v,String u){boolean allow=OfflineWebPolicy.navigable(OfflineWebPolicy.classify(u,"GET",true));if(!allow)blocked();return !allow;}
        @Override public WebResourceResponse shouldInterceptRequest(WebView view,WebResourceRequest req){
            return response(OfflineWebPolicy.classify(req.getUrl().toString(),req.getMethod(),req.isForMainFrame()));
        }
        @Override public WebResourceResponse shouldInterceptRequest(WebView v,String u){
            // Legacy overload lacks method and main-frame provenance: deny except about:blank.
            return response("about:blank".equals(u)?OfflineWebPolicy.Route.BLANK:OfflineWebPolicy.Route.REJECT);
        }
        private WebResourceResponse response(OfflineWebPolicy.Route route){
            if(route==OfflineWebPolicy.Route.TERMS){if(served.compareAndSet(false,true))RuntimeSupport.record("PASS web: actual local community license notice delivered; consent not assumed");return reply("text/html",200,"OK",data.notice);}
            if(route==OfflineWebPolicy.Route.LICENSE)return reply("text/plain",200,"OK",data.license);
            if(route==OfflineWebPolicy.Route.BLANK)return reply("text/html",200,"OK",new byte[0]);
            blocked();return reply("text/plain",403,"Offline route unavailable","This page is not available in the offline trial.".getBytes(StandardCharsets.UTF_8));
        }
        private WebResourceResponse reply(String mime,int status,String reason,byte[] body){
            Map<String,String> headers=new HashMap<>();headers.put("Cache-Control","no-store");headers.put("Content-Security-Policy","default-src 'none'; base-uri 'none'; form-action 'none'");headers.put("X-Content-Type-Options","nosniff");
            return new WebResourceResponse(mime,"UTF-8",status,reason,Collections.unmodifiableMap(headers),new ByteArrayInputStream(body));
        }
    }
}
