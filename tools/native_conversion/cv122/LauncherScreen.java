package org.bravefrontier.cv29activity;

import android.app.Activity;
import android.content.ContentValues;
import android.net.Uri;
import android.provider.MediaStore;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.*;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.function.Supplier;

/** Version at the top, Play in the middle, Save log under it. */
final class LauncherScreen {
    private static final long DELAY_MS=2000;
    final View view;
    private final Activity activity;
    private final Button play;
    private final TextView status,hint;
    private final Supplier<String> report;
    private final String version;
    private final Runnable start;
    LauncherScreen(Activity a,String version,Button importButton,Button play,TextView status,Supplier<String> report){
        this.activity=a;this.version=version;this.play=play;this.status=status;this.report=report;
        int pad=Math.round(24*a.getResources().getDisplayMetrics().density);
        FrameLayout root=new FrameLayout(a);root.setFitsSystemWindows(true);root.setPadding(pad,pad,pad,pad);
        TextView title=new TextView(a);title.setText(version);title.setTextSize(28);title.setGravity(Gravity.CENTER_HORIZONTAL);
        root.addView(title,new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,ViewGroup.LayoutParams.WRAP_CONTENT,Gravity.TOP));
        play.setText("Play");play.setTextSize(24);
        root.addView(move(play),new FrameLayout.LayoutParams(pad*9,pad*3,Gravity.CENTER));
        // The lower half holds everything else, so Play stays exactly centred.
        LinearLayout lower=new LinearLayout(a);lower.setOrientation(LinearLayout.VERTICAL);lower.setGravity(Gravity.CENTER_HORIZONTAL);
        lower.setPadding(0,pad*2,0,0);
        Button save=new Button(a);save.setText("Save log");save.setOnClickListener(v->save());
        lower.addView(save,new LinearLayout.LayoutParams(pad*9,ViewGroup.LayoutParams.WRAP_CONTENT));
        lower.addView(move(importButton),new LinearLayout.LayoutParams(pad*9,ViewGroup.LayoutParams.WRAP_CONTENT));
        hint=new TextView(a);hint.setGravity(Gravity.CENTER_HORIZONTAL);lower.addView(hint);
        status.setGravity(Gravity.CENTER_HORIZONTAL);lower.addView(move(status));
        LinearLayout halves=new LinearLayout(a);halves.setOrientation(LinearLayout.VERTICAL);
        halves.addView(new View(a),new LinearLayout.LayoutParams(1,0,1));
        halves.addView(lower,new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,0,1));
        root.addView(halves,0,new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,ViewGroup.LayoutParams.MATCH_PARENT));
        view=root;
        start=()->{hint.setText("");if(!activity.isFinishing()&&!activity.isDestroyed()&&play.isEnabled())play.performClick();};
    }
    private static View move(View v){((ViewGroup)v.getParent()).removeView(v);return v;}
    void autoStart(){
        if(!play.isEnabled())return;
        hint.setText("Starting in 2 seconds. Touch to stay here.");play.postDelayed(start,DELAY_MS);
    }
    void cancel(){play.removeCallbacks(start);hint.setText("");}
    private void save(){
        String name="BF_"+version+"_log_"+new java.text.SimpleDateFormat("yyyyMMdd_HHmmss",java.util.Locale.ROOT).format(new java.util.Date())+".txt";
        status.setText("Saving log…");
        new Thread(()->{
            String crash;
            try{crash=SceneEvidence.collectCrash(activity);}catch(Throwable e){crash="Crash record unavailable: "+e.getClass().getSimpleName();}
            final String found=crash;
            activity.runOnUiThread(()->write(name,found));
        }).start();
    }
    private void write(String name,String crash){
        ContentValues row=new ContentValues();
        row.put(MediaStore.MediaColumns.DISPLAY_NAME,name);
        row.put(MediaStore.MediaColumns.MIME_TYPE,"text/plain");
        try{
            Uri uri=activity.getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI,row);
            if(uri==null)throw new java.io.IOException("no download entry");
            try(OutputStream out=activity.getContentResolver().openOutputStream(uri)){
                if(out==null)throw new java.io.IOException("no download stream");
                out.write((version+"\n\nCRASH RECORD\n"+crash+"\n\n"+SceneEvidence.readCrashSummary(activity)+"\n\n"+report.get()).getBytes(StandardCharsets.UTF_8));
            }
            status.setText("Saved to Downloads: "+name);
        }catch(Exception e){status.setText("Could not save the log: "+e.getClass().getSimpleName());}
    }
}
