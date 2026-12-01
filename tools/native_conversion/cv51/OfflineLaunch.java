package org.bravefrontier.cv29activity;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.os.Looper;
import java.nio.charset.StandardCharsets;
/** Never dispatch an external Intent. Actual verified documents only, or visible denial. */
public final class OfflineLaunch {
    private static AlertDialog active;
    private OfflineLaunch(){}
    public static void handle(Activity owner,Intent intent){
        OfflineLaunchPolicy.Caller caller=OfflineLaunchPolicy.caller(Thread.currentThread().getStackTrace());
        boolean simple=intent!=null&&intent.getComponent()==null&&intent.getPackage()==null&&intent.getSelector()==null&&intent.getClipData()==null&&intent.getExtras()==null&&intent.getType()==null&&intent.getFlags()==0&&(intent.getCategories()==null||intent.getCategories().isEmpty());
        String action=intent==null?null:intent.getAction();
        OfflineLaunchPolicy.Route route=OfflineLaunchPolicy.decide(caller,action,intent==null?null:intent.getDataString(),simple);
        RuntimeSupport.record("LOCAL launch: caller="+caller+" route="+route);
        // No external dispatch and no success/result callback; show the actual local outcome.
        Runnable show=()->{try{present(owner,route);}catch(android.view.WindowManager.BadTokenException e){active=null;RuntimeSupport.record("BLOCK launch: local window unavailable; no external dispatch");}};
        if(Looper.myLooper()==Looper.getMainLooper())show.run();else owner.runOnUiThread(show);
    }
    private static void present(Activity owner,OfflineLaunchPolicy.Route route){
        if(owner.isFinishing()||owner.isDestroyed()){RuntimeSupport.record("BLOCK launch: owner unavailable");return;}
        if(active!=null&&active.isShowing()){RuntimeSupport.record("BLOCK launch: existing local dialog");return;}
        byte[] data=OfflineOriginalWeb.launchDocument(route);
        if(data==null){
            active=new AlertDialog.Builder(owner).setTitle("Unavailable offline").setMessage("This action requires an external app or service. It has not been opened. No permissions or agreement have been accepted.").setPositiveButton("Close",null).create();
            active.setOnDismissListener(d->active=null);
            active.show();RuntimeSupport.record("BLOCK launch: external action denied; local notice shown");return;
        }
        // Use plain text for both verified documents: never interpret links or script.
        android.widget.TextView text=new android.widget.TextView(owner);text.setPadding(24,24,24,24);text.setTextIsSelectable(true);
        if(route==OfflineLaunchPolicy.Route.LOCAL_NOTICE){text.setText(android.text.Html.fromHtml(new String(data,StandardCharsets.UTF_8),android.text.Html.FROM_HTML_MODE_LEGACY).toString());}else{text.setText(new String(data,StandardCharsets.UTF_8));}
        android.widget.ScrollView scroll=new android.widget.ScrollView(owner);scroll.addView(text);
        active=new AlertDialog.Builder(owner).setTitle(route==OfflineLaunchPolicy.Route.LOCAL_NOTICE?"Community offline-server notice":"Bundled community license").setView(scroll).setPositiveButton("Close",null).create();
        active.setOnDismissListener(d->active=null);active.show();RuntimeSupport.record("PASS launch: verified local document displayed; no consent or external dispatch");
    }
}
