package org.bravefrontier.cv29activity;

import android.app.Activity;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.FrameLayout;
import java.util.concurrent.atomic.AtomicInteger;

/** A "Craftable Only" switch on the sphere crafting Filter screen; the filtering happens natively. */
public final class CraftableButton {
    private static final AtomicInteger on=new AtomicInteger();
    private static final Handler main=new Handler(Looper.getMainLooper());
    private static volatile Button button;
    private static boolean shown; // render thread only

    static void attach(final Activity activity){
        main.post(()->{
            final Button made=new Button(activity);
            made.setFocusable(false);GameButton.style(made);made.setGravity(Gravity.CENTER);
            made.setIncludeFontPadding(false);made.setPadding(0,0,0,0);
            made.setMinHeight(0);made.setMinimumHeight(0);
            made.setOnClickListener(v->{on.set(on.get()==0?1:0);label(made);});
            label(made);
            made.setVisibility(View.GONE);
            activity.addContentView(made,new FrameLayout.LayoutParams(1,1,Gravity.TOP|Gravity.CENTER_HORIZONTAL));
            button=made;
        });
    }
    private static void label(Button made){
        made.setText(on.get()==0?"Craftable Only: OFF":"Craftable Only: ON");
        made.setTextColor(on.get()==0?0xFFFFFFFF:0xFFFFD84A);
    }
    /** Below the star row, in the game's 640x1136 screen. */
    private static void place(View view){
        View root=(View)view.getParent();
        if(root==null||root.getWidth()==0)return;
        int wide=root.getWidth(),top=Math.max(0,(root.getHeight()-wide*1136/640)/2)+wide*1115/1000;
        int width=wide*50/100,tall=wide*105/1000;
        FrameLayout.LayoutParams at=(FrameLayout.LayoutParams)view.getLayoutParams();
        ((Button)view).setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,wide*0.04f);
        if(at.topMargin!=top||at.width!=width||at.height!=tall){
            at.topMargin=top;at.width=width;at.height=tall;view.setLayoutParams(at);
        }
    }
    /** Render thread: 1 when the switch is on. */
    public static int pending(){return on.get();}
    /** Render thread: whether the sphere crafting filter is on screen. */
    public static void frame(int flags){
        final boolean show=flags!=0;
        final Button view=button;
        if(view==null||show==shown)return;
        shown=show;
        main.post(()->{if(show)place(view);view.setVisibility(show?View.VISIBLE:View.GONE);});
    }
}
