package org.bravefrontier.cv29activity;

import android.app.Activity;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import java.util.concurrent.atomic.AtomicInteger;

/** Three buttons shown only on the fusion ingredient screen; the picking happens natively. */
public final class AutoFusionBar {
    private static final AtomicInteger request=new AtomicInteger();
    private static final Handler main=new Handler(Looper.getMainLooper());
    private static volatile View bar;
    private static boolean shown; // render thread only

    static void attach(final Activity activity){
        main.post(()->{
            LinearLayout row=new LinearLayout(activity);
            String[] labels={"Auto Imp","Auto Frog","Auto EXP"};
            for(int i=0;i<labels.length;i++){
                final int kind=i+1;
                Button button=new Button(activity);button.setText(labels[i]);button.setAllCaps(false);
                button.setFocusable(false);button.setOnClickListener(v->request.set(kind));
                row.addView(button);
            }
            row.setVisibility(View.GONE);
            FrameLayout.LayoutParams place=new FrameLayout.LayoutParams(FrameLayout.LayoutParams.WRAP_CONTENT,
                FrameLayout.LayoutParams.WRAP_CONTENT,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
            // The letterbox strip above the game's header.
            place.topMargin=activity.getResources().getDisplayMetrics().heightPixels*5/100;
            activity.addContentView(row,place);
            bar=row;
        });
    }
    /** Render thread: the button waiting to be handled, 0 for none. */
    public static int pending(){return request.get();}
    /** Render thread: what the native side reported for this frame. */
    public static void frame(int sent,int flags){
        if((flags&2)!=0)request.compareAndSet(sent,0);
        final boolean show=(flags&1)!=0;
        if(!show)request.set(0);
        final View view=bar;
        if(view==null||show==shown)return;
        shown=show;
        main.post(()->view.setVisibility(show?View.VISIBLE:View.GONE));
    }
}
