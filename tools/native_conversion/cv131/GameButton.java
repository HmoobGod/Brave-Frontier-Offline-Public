package org.bravefrontier.cv29activity;

import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.InsetDrawable;
import android.graphics.drawable.LayerDrawable;
import android.graphics.drawable.StateListDrawable;
import android.graphics.Typeface;
import android.widget.Button;

/** Royal blue, gold-edged look for the buttons drawn over the game. Drawn here; no game art. */
final class GameButton {
    static void style(Button button){
        float dp=button.getResources().getDisplayMetrics().density;
        StateListDrawable states=new StateListDrawable();
        states.addState(new int[]{android.R.attr.state_pressed},
            face(dp,0xFF6C8AE8,0xFF3450B8,0xFF243A9C,0xFF3A56C0));
        states.addState(new int[]{},face(dp,0xFF4660C4,0xFF1C2C8C,0xFF0C1664,0xFF1A2C84));
        button.setBackground(new InsetDrawable(states,px(dp,3),px(dp,2),px(dp,3),px(dp,2)));
        button.setStateListAnimator(null); // no grey raised shadow around the edge
        button.setAllCaps(false);
        button.setTextColor(0xFFFFFFFF);
        button.setTypeface(Typeface.DEFAULT_BOLD);
        button.setShadowLayer(dp,0,2*dp,0xFF000000);
    }
    private static int px(float dp,float value){return Math.max(1,Math.round(dp*value));}
    private static GradientDrawable box(float radius,int... colors){
        GradientDrawable shape=new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,colors);
        shape.setCornerRadius(radius);
        return shape;
    }
    /** Dark rim, gold border, dark line, then the blue face. */
    private static Drawable face(float dp,int top,int middle,int low,int bottom){
        LayerDrawable layers=new LayerDrawable(new Drawable[]{
            box(7*dp,0xFF2D1E0A,0xFF2D1E0A),box(6*dp,0xFFECCD7A,0xFFB08A40),
            box(5*dp,0xFF0C0C28,0xFF0C0C28),box(4*dp,top,middle,low,bottom)});
        int[] edge={0,px(dp,1),px(dp,2.5f),px(dp,3.5f)};
        for(int i=1;i<edge.length;i++)layers.setLayerInset(i,edge[i],edge[i],edge[i],edge[i]);
        return layers;
    }
}
