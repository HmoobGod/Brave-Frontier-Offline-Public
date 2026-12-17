package org.bravefrontier.cv29activity;

import android.app.Activity;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import org.json.JSONObject;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

/**
 * In-app offline Box QoL Activity inside org.bravefrontier.offlinenative.
 * Operates directly on the player's real save/gme.sqlite with zero network access.
 */
public final class BoxQolActivity extends Activity {
    private static final String HOST = "bfqol.local";
    private WebView webView;
    private BoxQolStore store;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        store = new BoxQolStore(new File(PrivateInputs.root(this), "save/gme.sqlite"));

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(Color.parseColor("#11151c"));
        root.setFitsSystemWindows(true);

        webView = new WebView(this);
        webView.setBackgroundColor(Color.parseColor("#11151c"));
        root.addView(webView, new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT));
        setContentView(root);

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(false);
        s.setDatabaseEnabled(false);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setBlockNetworkLoads(true);
        s.setBlockNetworkImage(true);

        webView.addJavascriptInterface(new Bridge(), "BoxQolBridge");
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                return uri == null || !HOST.equalsIgnoreCase(uri.getHost());
            }

            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (uri == null || !"https".equalsIgnoreCase(uri.getScheme()) || !HOST.equalsIgnoreCase(uri.getHost())) {
                    return new WebResourceResponse("text/plain", "UTF-8", 403, "Forbidden", null,
                            new ByteArrayInputStream(new byte[0]));
                }
                String path = uri.getPath();
                if (path == null || path.isEmpty() || "/".equals(path) || "/box_qol.html".equals(path)) {
                    try {
                        InputStream in = getAssets().open("box_qol.html");
                        Map<String, String> h = new HashMap<String, String>();
                        h.put("Cache-Control", "no-store");
                        return new WebResourceResponse("text/html", "UTF-8", 200, "OK", h, in);
                    } catch (IOException e) {
                        return new WebResourceResponse("text/plain", "UTF-8", 404, "Not Found", null,
                                new ByteArrayInputStream("Missing box_qol.html".getBytes(StandardCharsets.UTF_8)));
                    }
                }
                return new WebResourceResponse("text/plain", "UTF-8", 404, "Not Found", null,
                        new ByteArrayInputStream(new byte[0]));
            }
        });

        webView.loadUrl("https://" + HOST + "/box_qol.html");
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (webView == null) { super.onBackPressed(); return; }
        webView.evaluateJavascript(
                "(function(){return typeof window.bfQolHandleBack==='function'&&window.bfQolHandleBack();})()",
                new ValueCallback<String>() {
                    @Override public void onReceiveValue(String value) {
                        if (!"true".equals(value)) finish();
                    }
                });
    }

    @Override
    protected void onDestroy() {
        if (webView != null) { webView.destroy(); webView = null; }
        super.onDestroy();
    }

    private static String okJson(Object data) {
        try {
            JSONObject r = new JSONObject();
            r.put("ok", true);
            r.put("data", data);
            return r.toString();
        } catch (Exception e) {
            return "{\"ok\":false,\"error\":\"Serialization error\"}";
        }
    }

    private static String errJson(Throwable t) {
        try {
            JSONObject r = new JSONObject();
            r.put("ok", false);
            r.put("error", t.getMessage() != null ? t.getMessage() : t.getClass().getSimpleName());
            return r.toString();
        } catch (Exception e) {
            return "{\"ok\":false,\"error\":\"Operation failed\"}";
        }
    }

    private final class Bridge {
        @JavascriptInterface public String loadBox() {
            try { return okJson(store.snapshotJson()); } catch (Throwable t) { return errJson(t); }
        }
        @JavascriptInterface public String toggleFavorite(String unitId) {
            try { store.toggleFavorite(Long.parseLong(unitId)); return okJson(store.snapshotJson()); }
            catch (Throwable t) { return errJson(t); }
        }
        @JavascriptInterface public String previewFusion(String targetId, int qty) {
            try { return okJson(store.previewFusionJson(Long.parseLong(targetId), qty)); }
            catch (Throwable t) { return errJson(t); }
        }
        @JavascriptInterface public String commitFusion(String targetId, int qty, String idsJson) {
            try { store.commitFusion(Long.parseLong(targetId), qty, idsJson); return okJson(store.snapshotJson()); }
            catch (Throwable t) { return errJson(t); }
        }
        @JavascriptInterface public String previewEnhance(String targetId, String mode) {
            try { return okJson(store.previewEnhanceJson(Long.parseLong(targetId), mode)); }
            catch (Throwable t) { return errJson(t); }
        }
        @JavascriptInterface public String commitEnhance(String targetId, String mode, String idsJson) {
            try { store.commitEnhance(Long.parseLong(targetId), mode, idsJson); return okJson(store.snapshotJson()); }
            catch (Throwable t) { return errJson(t); }
        }
        @JavascriptInterface public void closeBox() {
            runOnUiThread(new Runnable() { @Override public void run() { finish(); } });
        }
    }
}
