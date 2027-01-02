package org.bravefrontier.cv29activity;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.drawable.BitmapDrawable;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.Drawable;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.TextView;
import android.os.Handler;
import android.os.Looper;
import android.text.SpannableStringBuilder;
import android.text.Spanned;
import android.text.style.ForegroundColorSpan;
import android.text.style.RelativeSizeSpan;
import android.util.JsonReader;
import android.widget.Toast;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;

/** "How to get" list for a tapped material, built from the quest data already on the phone. */
public final class GoList {
    /** Answers about quests from the game itself; called on the render thread. */
    public interface Check {
        boolean open(int mission);
        /** "area newline dungeon" in UTF-8, or null when the quest cannot be opened. */
        byte[] place(int mission);
    }

    private static final int KEEP=300,SHOW=30;
    private static final Handler main=new Handler(Looper.getMainLooper());
    private static final AtomicInteger request=new AtomicInteger();
    private static volatile Activity host;
    private static volatile Map<Integer,List<Row>> index;
    private static volatile int wanted;
    private static volatile String state;
    private static boolean told,artTold; // render thread only

    private static final class Row implements Comparable<Row> {
        final int mission; final String quest,monster; final double chance;
        int unit; // the monster's unit, for its picture
        String area="",dungeon=""; // filled on the render thread when the row is shown
        Row(int mission,String quest,String monster,double chance){
            this.mission=mission;this.quest=quest;this.monster=monster;this.chance=chance;
        }
        @Override public int compareTo(Row other){
            int better=Double.compare(other.chance,chance);
            return better!=0?better:Integer.compare(mission,other.mission);
        }
    }

    static void attach(final Activity activity){
        host=activity;
        final File file=new File(activity.getFilesDir(),"cv32-local-root/archive/mission.json");
        Thread reader=new Thread(()->{
            try{
                Map<Integer,List<Row>> built=read(file);
                index=built;
                state="ready, "+built.size()+" materials";
            }catch(Throwable problem){
                android.util.Log.w("GoList","quest data not read",problem);
                state="quest data not read: "+problem.getClass().getSimpleName();
            }
        },"go-list");
        reader.setPriority(Thread.MIN_PRIORITY);
        reader.start();
    }

    public static int pending(){
        if(!restored&&host!=null){
            restored=true;
            android.content.SharedPreferences saved=repeats(host);
            if(saved.contains("count"))return -((saved.getBoolean("on",false)?3000:2000)+saved.getInt("count",1));
        }
        return request.getAndSet(0);
    }
    private static boolean restored; // render thread only
    private static android.view.View quick; // main thread only

    private static android.content.SharedPreferences repeats(Activity activity){
        return activity.getSharedPreferences("quest-repeat",Activity.MODE_PRIVATE);
    }
    /** Quest Repeat news from the game: screen shown, repeat on or off, settings to keep. */
    private static void repeat(final int event,final int data){
        main.post(()->{
            Activity activity=host;
            if(activity==null||activity.isFinishing())return;
            if(event==1)quickButtons(activity,data!=0);
            else if(event==2){
                final int awake=android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON;
                if(data!=0)activity.getWindow().addFlags(awake);
                else activity.getWindow().clearFlags(awake);
                dimmer(activity,data!=0);
            }else repeats(activity).edit().putBoolean("on",(data&0x1000)!=0).putInt("count",data&0xfff).apply();
        });
    }
    private static final long DIM_AFTER=30000;
    private static android.view.View touches; // main thread only
    private static final Runnable dim=()->brightness(0.02f);

    /** -1 hands the screen back to the phone's own brightness. */
    private static void brightness(float level){
        Activity activity=host;
        if(activity==null||activity.isFinishing())return;
        android.view.WindowManager.LayoutParams window=activity.getWindow().getAttributes();
        window.screenBrightness=level;
        activity.getWindow().setAttributes(window);
    }
    /** While repeating, dim after half a minute untouched; a touch brings the light back. */
    private static void dimmer(Activity activity,boolean on){
        main.removeCallbacks(dim);
        brightness(-1f);
        if(touches!=null){
            ((android.view.ViewGroup)touches.getParent()).removeView(touches);
            touches=null;
        }
        if(!on)return;
        touches=new android.view.View(activity);
        touches.setOnTouchListener((view,event)->{
            main.removeCallbacks(dim);
            brightness(-1f);
            main.postDelayed(dim,DIM_AFTER);
            return false; // the touch still reaches the game
        });
        activity.addContentView(touches,new android.widget.FrameLayout.LayoutParams(-1,-1));
        main.postDelayed(dim,DIM_AFTER);
    }
    /** A row of run counts under the Quest Repeat settings. */
    private static void quickButtons(Activity activity,boolean show){
        if(quick!=null){
            ((android.view.ViewGroup)quick.getParent()).removeView(quick);
            quick=null;
        }
        if(!show)return;
        android.widget.LinearLayout row=new android.widget.LinearLayout(activity);
        row.setGravity(android.view.Gravity.CENTER);
        // The same size as the Auto fusion buttons.
        final int wide=activity.getResources().getDisplayMetrics().widthPixels,tall=wide*72/1000;
        for(final int count:new int[]{10,50,100,300}){
            android.widget.Button button=new android.widget.Button(activity);
            button.setText(count+"x");
            GameButton.style(button);
            button.setOnClickListener(view->request.set(-(1000+count)));
            button.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,wide*0.032f);
            button.setIncludeFontPadding(false);
            button.setMinWidth(0);button.setMinimumWidth(0);button.setMinHeight(0);button.setMinimumHeight(0);
            button.setPadding(0,0,0,0);
            android.widget.LinearLayout.LayoutParams room=new android.widget.LinearLayout.LayoutParams(wide*22/100,tall);
            room.leftMargin=room.rightMargin=wide/100;
            row.addView(button,room);
        }
        android.widget.FrameLayout.LayoutParams place=new android.widget.FrameLayout.LayoutParams(
            -1,-2,android.view.Gravity.BOTTOM);
        place.bottomMargin=wide*4/100; // in the middle of the black strip under the game
        activity.addContentView(row,place);
        row.bringToFront(); // above the dimmer's touch watcher
        quick=row;
    }

    /** Render thread: tapped is a unit id, minus an item id, or 0. */
    public static void frame(int tapped,Check check){
        final String now=state;
        if(!told&&now!=null){
            told=true;
            boolean hooked=check.open(-1); // quiet unless something is wrong
            if(!hooked||!now.startsWith("ready"))say("How to get "+(hooked?now:"taps are not hooked"));
        }
        if(!artTold&&check.open(-2)){
            artTold=true;
            say("Multi Summon picture not found in game files");
        }
        if((tapped&0xff000000)==0x40000000){
            repeat((tapped>>16)&0xff,tapped&0xffff);
            tapped=0;
        }
        if(tapped!=0)wanted=tapped;
        final Map<Integer,List<Row>> ready=index;
        if(wanted==0||ready==null)return;
        final List<Row> all=ready.get(wanted);
        wanted=0;
        if(all==null)return; // nothing drops it (Legend Stone, for one): the game's popup is enough
        try{
            list(all,check);
        }catch(Throwable problem){
            android.util.Log.w("GoList","list not built",problem);
            say("How to get failed: "+problem);
        }
    }
    private static void list(List<Row> all,Check check){
        final List<Row> open=new ArrayList<>(),locked=new ArrayList<>();
        for(Row row:all){
            if(open.size()>=SHOW&&locked.size()>=SHOW)break;
            final byte[] place=check.place(row.mission);
            if(place==null)continue;
            final String[] names=new String(place,StandardCharsets.UTF_8).split("\n",-1);
            if(names.length<3)continue;
            row.area=names[0];
            row.dungeon=names[1];
            final List<Row> into=names[2].equals("1")?open:locked;
            if(into.size()<SHOW)into.add(row);
        }
        if(open.isEmpty()&&locked.isEmpty()){
            return;
        }
        // Both lists are already in highest-drop order.
        main.post(()->show(open,locked,open.isEmpty()));
    }

    private static void say(final String text){
        main.post(()->{
            Activity activity=host;
            if(activity!=null&&!activity.isFinishing())Toast.makeText(activity,text,Toast.LENGTH_LONG).show();
        });
    }

    private static AlertDialog open_; // one list at a time, never stacked
    /** One list at a time: green rows open their quest, red rows only say they are locked. */
    private static void show(final List<Row> open,final List<Row> locked,final boolean showLocked){
        Activity activity=host;
        if(activity==null||activity.isFinishing())return;
        final List<Row> rows=showLocked?locked:open;
        final int color=showLocked?0xFFFF7B72:0xFF5EE07A;
        CharSequence[] lines=new CharSequence[rows.size()];
        for(int i=0;i<lines.length;i++){
            Row row=rows.get(i);
            String place=row.dungeon.isEmpty()||row.dungeon.equals(row.area)?row.area:
                row.area.isEmpty()?row.dungeon:row.area+" > "+row.dungeon;
            SpannableStringBuilder line=new SpannableStringBuilder();
            span(line,(showLocked?"\uD83D\uDD12 ":"")+String.format(Locale.US,"%.1f%%",row.chance*100)
                +"  "+row.quest,new ForegroundColorSpan(color));
            span(line,"\n"+(place.isEmpty()?"":place+"\n")+row.monster,new RelativeSizeSpan(0.8f));
            lines[i]=line;
        }
        AlertDialog.Builder box=new AlertDialog.Builder(activity,android.R.style.Theme_DeviceDefault_Dialog_Alert)
            .setTitle((showLocked?"Locked":"Unlocked")+" ("+rows.size()+")")
            .setNegativeButton("Close",null);
        box.setAdapter(new ArrayAdapter<CharSequence>(box.getContext(),android.R.layout.select_dialog_item,android.R.id.text1,lines){
            @Override public View getView(int position,View old,ViewGroup parent){
                TextView view=(TextView)super.getView(position,old,parent);
                Drawable face=face(getContext(),rows.get(position).unit);
                view.setCompoundDrawables(face,null,null,null);
                view.setCompoundDrawablePadding((int)(10*getContext().getResources().getDisplayMetrics().density));
                return view;
            }
        },(dialog,which)->{
            if(showLocked)say("Quest not unlocked yet");
            else{request.set(rows.get(which).mission);dialog.dismiss();}
        });
        final List<Row> other=showLocked?open:locked;
        if(!other.isEmpty())box.setNeutralButton((showLocked?"Show unlocked (":"Show locked (")+other.size()+")",
            (dialog,which)->show(open,locked,!showLocked));
        if(open_!=null)open_.dismiss();
        open_=box.show();
    }
    private static final Map<Integer,Bitmap> faces=new HashMap<>(); // main thread only
    /** The monster's unit picture from the game's own files; an empty space when there is none. */
    static Drawable face(Context context,int unit){
        int side=(int)(48*context.getResources().getDisplayMetrics().density);
        Bitmap picture=faces.get(unit);
        if(picture==null&&unit>0&&!faces.containsKey(unit)){
            byte[] bytes=OfflineResourcePolicy.picture("unit_ills_thum_"+unit+".png");
            if(bytes==null&&StandIns.assets!=null)try(java.io.InputStream in=StandIns.assets.open("unit_ills_thum_"+unit+".png")){
                picture=BitmapFactory.decodeStream(in);
            }catch(IOException missing){picture=null;}
            if(bytes==null&&picture==null)bytes=OfflineResourcePolicy.picture("unit_ills_full_"+unit+".png");
            if(bytes!=null)picture=BitmapFactory.decodeByteArray(bytes,0,bytes.length);
            if(picture!=null){ // keep only a small copy
                float scale=side/(float)Math.max(picture.getWidth(),picture.getHeight());
                if(scale<1)picture=Bitmap.createScaledBitmap(picture,Math.max(1,Math.round(picture.getWidth()*scale)),
                    Math.max(1,Math.round(picture.getHeight()*scale)),true);
            }
            faces.put(unit,picture);
        }
        Drawable face=picture==null?new ColorDrawable(0):new BitmapDrawable(context.getResources(),picture);
        int wide=side,tall=side;
        if(picture!=null){ // keep the picture's shape
            int long_=Math.max(picture.getWidth(),picture.getHeight());
            wide=side*picture.getWidth()/long_;tall=side*picture.getHeight()/long_;
        }
        face.setBounds((side-wide)/2,0,(side-wide)/2+wide,tall);
        return face;
    }
    private static void span(SpannableStringBuilder line,String text,Object style){
        int from=line.length();
        line.append(text);
        line.setSpan(style,from,line.length(),Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
    }

    /** Key: unit id, or minus the item id. Chance: at least one drop in one run of the quest. */
    /** "item mission" pairs for materials that drop at 8% from a quest's boss; filled by prepare.py. */
    private static final String RARE="@RARE@";
    private static String boss; // loader thread only: first monster of the latest stage
    private static int bossFace;
    private static boolean first;
    private static final Map<Integer,List<Integer>> rare=new HashMap<>();

    private static Map<Integer,List<Row>> read(File file)throws IOException{
        rare.clear();
        for(String pair:RARE.split(",")){
            String[] ids=pair.split(" ");
            if(ids.length!=2)continue;
            int mission=Integer.parseInt(ids[1]);
            if(!rare.containsKey(mission))rare.put(mission,new ArrayList<>());
            rare.get(mission).add(Integer.parseInt(ids[0]));
        }
        Map<Integer,List<Row>> found=new HashMap<>();
        try(JsonReader in=new JsonReader(new InputStreamReader(new FileInputStream(file),StandardCharsets.UTF_8))){
            in.setLenient(true);
            in.beginArray();
            while(in.hasNext())quest(in,found);
            in.endArray();
        }
        for(List<Row> rows:found.values())trim(rows);
        return found;
    }
    private static void trim(List<Row> rows){
        Collections.sort(rows);
        while(rows.size()>KEEP)rows.remove(rows.size()-1);
    }
    private static void quest(JsonReader in,Map<Integer,List<Row>> found)throws IOException{
        int id=0;String name="";
        Map<Integer,Double> miss=new HashMap<>();
        Map<Integer,String> who=new HashMap<>();
        Map<Integer,Integer> looks=new HashMap<>();
        in.beginObject();
        while(in.hasNext()){
            String key=in.nextName();
            if(key.equals("id"))id=in.nextInt();
            else if(key.equals("name"))name=in.nextString();
            else if(key.equals("stages")){
                in.beginArray();
                while(in.hasNext()){
                    in.beginObject();
                    while(in.hasNext()){
                        if(in.nextName().equals("battle_monsters")){
                            in.beginArray();
                            first=true;
                            while(in.hasNext())monster(in,miss,who,looks);
                            in.endArray();
                        }else in.skipValue();
                    }
                    in.endObject();
                }
                in.endArray();
            }else in.skipValue();
        }
        in.endObject();
        if(rare.containsKey(id))for(int item:rare.get(id))add(miss,who,looks,-item,0.08,boss,bossFace);
        for(Map.Entry<Integer,Double> drop:miss.entrySet()){
            List<Row> rows=found.get(drop.getKey());
            if(rows==null){rows=new ArrayList<>();found.put(drop.getKey(),rows);}
            Row row=new Row(id,name,who.get(drop.getKey()),1-drop.getValue());
            Integer look=looks.get(drop.getKey());
            row.unit=look==null?0:look;
            rows.add(row);
            if(rows.size()>KEEP*3)trim(rows);
        }
    }
    private static void monster(JsonReader in,Map<Integer,Double> miss,Map<Integer,String> who,
                                Map<Integer,Integer> looks)throws IOException{
        String name="";int unit=0,face=0;double unitChance=0,chest=0,total=0;
        List<int[]> items=new ArrayList<>();
        in.beginObject();
        while(in.hasNext()){
            String key=in.nextName();
            if(key.equals("name"))name=in.nextString();
            else if(key.equals("unit_id"))face=number(in);
            else if(key.equals("unit_drop_id"))unit=number(in);
            else if(key.equals("unit_drop_chance"))unitChance=number(in)/100.0;
            else if(key.equals("treasure_chest_chance"))chest=number(in)/100.0;
            else if(key.equals("treasure_drops")){
                in.beginArray();
                while(in.hasNext()){
                    int weight=0,item=0;
                    in.beginObject();
                    while(in.hasNext()){
                        String field=in.nextName();
                        if(field.equals("weight"))weight=number(in);
                        else if(field.equals("target_id"))item=number(in);
                        else in.skipValue();
                    }
                    in.endObject();
                    total+=weight;
                    if(item>0&&weight>0)items.add(new int[]{item,weight});
                }
                in.endArray();
            }else in.skipValue();
        }
        in.endObject();
        if(first){boss=name;bossFace=face;first=false;}
        add(miss,who,looks,unit,unitChance,name,face);
        for(int[] item:items)add(miss,who,looks,-item[0],chest*item[1]/total,name,face);
    }
    private static void add(Map<Integer,Double> miss,Map<Integer,String> who,Map<Integer,Integer> looks,
                            int key,double chance,String name,int face){
        if(key==0||chance<=0)return;
        Double before=miss.get(key);
        miss.put(key,(before==null?1:before)*(1-Math.min(1,chance)));
        if(!who.containsKey(key)){who.put(key,name);looks.put(key,face);}
    }
    /** A whole number, whether written as a number or as text; 0 for anything else. */
    private static int number(JsonReader in)throws IOException{
        String text=in.nextString();
        try{return (int)Double.parseDouble(text);}catch(NumberFormatException other){return 0;}
    }
}
