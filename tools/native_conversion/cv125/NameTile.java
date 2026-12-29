package org.bravefrontier.cv29activity;

import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Typeface;
import java.io.File;

/** Draws a plain tile carrying a summon's name, for banners whose art is in no archive. */
final class NameTile {
    static byte[] png(String label,int width,int height)throws java.io.IOException{
        Bitmap bitmap=Bitmap.createBitmap(width,height,Bitmap.Config.ARGB_8888);
        Canvas canvas=new Canvas(bitmap);
        Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);
        float[] hsv={Math.floorMod(label.hashCode(),360),0.6f,0.35f};
        canvas.drawColor(Color.HSVToColor(hsv));
        paint.setStyle(Paint.Style.STROKE);paint.setStrokeWidth(8);paint.setColor(Color.rgb(214,176,86));
        canvas.drawRect(4,4,width-4,height-4,paint);
        paint.setStyle(Paint.Style.FILL);paint.setColor(Color.WHITE);paint.setTextAlign(Paint.Align.CENTER);
        paint.setTypeface(Typeface.DEFAULT_BOLD);paint.setTextSize(64);
        float wide=paint.measureText(label);
        if(wide>width-60)paint.setTextSize(64*(width-60)/wide);
        canvas.drawText(label,width/2f,height/2f-(paint.ascent()+paint.descent())/2,paint);
        java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();
        boolean ok=bitmap.compress(Bitmap.CompressFormat.PNG,100,out);bitmap.recycle();
        if(!ok)throw new java.io.IOException("name tile");
        return out.toByteArray();
    }
    static void evictCached(File directory,int depth){
        File[] files=directory.listFiles();if(files==null)return;
        for(File file:files){
            if(file.isDirectory()){if(depth>0)evictCached(file,depth-1);}
            else if(StandIns.named(file.getName())>=0)file.delete();
        }
    }
}
