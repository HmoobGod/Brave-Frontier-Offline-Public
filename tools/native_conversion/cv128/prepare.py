#!/usr/bin/env python3
"""CV128: Auto EXP also picks the six Crystals; buttons sit higher, clear of the header."""
import pathlib
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(here.parent / "cv127/prepare.py"), str(out), sys.argv[2]], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

edit("cv127_auto.inc", "cv127_ids[3][6]", "cv127_ids[3][12]")
edit("cv127_auto.inc", '"50204", "60134"}, /* EXP gods */',
     '"50204", "60134", /* EXP gods */\n     "10344", "20334", "30324", "40324", "50364", "60334"}, /* Crystals */')
edit("cv127_auto.inc", "i < 6 && cv127_ids[k][i]", "i < 12 && cv127_ids[k][i]")
# Buttons sit in the gap between the game's header and its title bar. The game view is 640x1136, centred.
edit("AutoFusionBar.java", "main.post(()->view.setVisibility(show?View.VISIBLE:View.GONE));",
     "main.post(()->{if(show)place(view);view.setVisibility(show?View.VISIBLE:View.GONE);});")
edit("AutoFusionBar.java", "    /** Render thread: the button waiting", """    private static void place(View view){
        View root=(View)view.getParent();
        if(root==null||root.getWidth()==0)return;
        int wide=root.getWidth(),top=Math.max(0,(root.getHeight()-wide*1136/640)/2)+wide*255/1000,tall=wide*72/1000;
        LinearLayout row=(LinearLayout)view;
        for(int i=0;i<row.getChildCount();i++){
            Button button=(Button)row.getChildAt(i);
            button.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,wide*0.032f);
            button.setMinHeight(0);button.setMinimumHeight(0);button.setPadding(tall/3,0,tall/3,0);
            android.view.ViewGroup.LayoutParams size=button.getLayoutParams();
            if(size.height!=tall){size.height=tall;button.setLayoutParams(size);}
        }
        FrameLayout.LayoutParams at=(FrameLayout.LayoutParams)row.getLayoutParams();
        if(at.topMargin!=top){at.topMargin=top;row.setLayoutParams(at);}
    }
    /** Render thread: the button waiting""")
# Summon tiles stand their units on the game's own loading-screen magic circle.
edit("NameTile.java", "        paint.setStyle(Paint.Style.STROKE);", """        if(height>200&&StandIns.assets!=null){
            try(java.io.InputStream in=StandIns.assets.open("download_bg.png")){
                Bitmap back=android.graphics.BitmapFactory.decodeStream(in);
                if(back!=null){
                    // Source rows are chosen so the circle (row 800) lands under the units' feet.
                    float scale=width/640f;
                    int from=Math.max(0,Math.round(800-(height-140)/scale)),to=Math.min(back.getHeight(),from+Math.round(height/scale));
                    canvas.drawBitmap(back,new android.graphics.Rect(0,from,back.getWidth(),to),
                        new android.graphics.RectF(0,0,width,height),new Paint(Paint.FILTER_BITMAP_FLAG));
                    back.recycle();
                }
            }catch(java.io.IOException missing){/* keep the plain colour */}
        }
        paint.setStyle(Paint.Style.STROKE);""")

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV127" in s, name
    p.write_text(s.replace("CV127", "CV128").replace("127001", "128001"))
print("CV128 client generated")
