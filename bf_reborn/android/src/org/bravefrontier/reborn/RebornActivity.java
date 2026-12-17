package org.bravefrontier.reborn;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.ValueCallback;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import org.json.JSONObject;

/**
 * Offline Android host for Brave Frontier Reborn (org.bravefrontier.reborn).
 * Loads bundled assets from file:///android_asset/reborn/ with zero network permissions,
 * preserves IndexedDB across restarts/updates, and bridges Android Back navigation.
 */
public final class RebornActivity extends Activity {
    private static final String HOST = "bfreborn.local";
    private WebView webView;
    private static final String HOME = "file:///android_asset/reborn/index.html";
    private static final int RECOVERY_DOCUMENT = 401;
    // The payload stays in process memory; only a suggested filename is
    // passed to Android's system picker. No storage permission is requested.
    private String pendingRecoveryExport;
    private boolean exportingRecovery;


    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(Color.parseColor("#0a1018"));
        root.setFitsSystemWindows(true);

        webView = new WebView(this);
        webView.setBackgroundColor(Color.parseColor("#0a1018"));
        root.addView(webView, new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT));
        setContentView(root);

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(false);
        s.setAllowFileAccessFromFileURLs(false);
        s.setAllowUniversalAccessFromFileURLs(false);

        webView.addJavascriptInterface(new RecoveryBridge(), "RebornRecovery");
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request != null ? request.getUrl() : null;
                return uri == null || !uri.toString().startsWith("file:///android_asset/reborn/");
            }
        });

        if (savedInstanceState == null) {
            webView.loadUrl(HOME);
        } else {
            webView.restoreState(savedInstanceState);
        }
    }

    private final class RecoveryBridge {
        @JavascriptInterface
        public void saveJson(String json) {
            runOnUiThread(() -> {
                // Only the bundled entry page can initiate an owner-confirmed
                // write. No generic path, URI, read or network bridge exists.
                if (webView == null || !HOME.equals(webView.getUrl()) || json == null || json.isEmpty()) return;
                if (exportingRecovery) {
                    recoveryResult("A recovery export is already in progress.");
                    return;
                }
                exportingRecovery = true;
                pendingRecoveryExport = json;
                Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
                intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType("application/json");
                intent.putExtra(Intent.EXTRA_TITLE, "BF_Reborn_Recovery.json");
                try {
                    startActivityForResult(intent, RECOVERY_DOCUMENT);
                } catch (RuntimeException e) {
                    pendingRecoveryExport = null;
                    exportingRecovery = false;
                    recoveryResult("Recovery file picker unavailable. Use View recovery JSON instead.");
                }
            });
        }
    }

    private void recoveryResult(String message) {
        if (webView != null) {
            webView.evaluateJavascript("window.bfRebornRecoveryExportResult && window.bfRebornRecoveryExportResult("
                    + JSONObject.quote(message) + ")", null);
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != RECOVERY_DOCUMENT) return;
        String payload = pendingRecoveryExport;
        pendingRecoveryExport = null;
        Uri uri = data == null ? null : data.getData();
        if (resultCode != RESULT_OK || uri == null || payload == null) {
            exportingRecovery = false;
            recoveryResult("Recovery export canceled or interrupted. No file confirmed.");
            return;
        }
        // The URI comes solely from the user-approved picker result.
        new Thread(() -> {
            boolean ok = false;
            try (OutputStream out = getContentResolver().openOutputStream(uri, "wt")) {
                if (out != null) {
                    out.write(payload.getBytes(StandardCharsets.UTF_8));
                    out.flush();
                    ok = true;
                }
            } catch (Exception e) { ok = false; }
            final boolean success = ok;
            runOnUiThread(() -> {
                exportingRecovery = false;
                recoveryResult(success ? "Recovery JSON saved." : "Recovery export failed. The destination may contain a partial file.");
            });
        }, "reborn-recovery-export").start();
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        if (webView != null) webView.saveState(outState);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (webView == null) { super.onBackPressed(); return; }
        webView.evaluateJavascript(
                "(function(){return typeof window.bfRebornHandleBack==='function'&&window.bfRebornHandleBack();})()",
                new ValueCallback<String>() {
                    @Override public void onReceiveValue(String value) {
                        if (!"true".equals(value)) finish();
                    }
                });
    }

    @Override
    protected void onDestroy() {
        if (webView != null) { webView.removeJavascriptInterface("RebornRecovery"); webView.destroy(); webView = null; }
        super.onDestroy();
    }

    private static boolean isText(String p) {
        return p.endsWith(".html") || p.endsWith(".css") || p.endsWith(".js") || p.endsWith(".json");
    }

    private static String mimeFor(String p) {
        if (p.endsWith(".html")) return "text/html";
        if (p.endsWith(".css")) return "text/css";
        if (p.endsWith(".js")) return "application/javascript";
        if (p.endsWith(".png")) return "image/png";
        if (p.endsWith(".jpg") || p.endsWith(".jpeg")) return "image/jpeg";
        if (p.endsWith(".webp")) return "image/webp";
        return "application/octet-stream";
    }
}
