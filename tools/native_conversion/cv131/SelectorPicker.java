package org.bravefrontier.cv29activity;

import android.app.Activity;
import android.app.AlertDialog;
import android.graphics.drawable.Drawable;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.TextView;
import android.widget.Toast;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicBoolean;

/** Selector tickets on the home screen. The game's server writes the list and hands out the unit
 * when the game next asks for event news; asking at once makes the unit arrive at once. */
public final class SelectorPicker {
    private static final String[] TYPES={"Lord","Anima","Breaker","Guardian","Oracle"};
    private static final Handler main=new Handler(Looper.getMainLooper());
    private static final AtomicBoolean refresh=new AtomicBoolean();
    private static volatile Activity host;
    private static boolean shown; // render thread only
    private static Button button; // main thread only
    private static boolean busy;  // main thread only

    private static final class Ticket {
        final int id,cost; final String title;
        final List<Integer> units=new ArrayList<>();
        final List<String> names=new ArrayList<>();
        Ticket(int id,String title,int cost){this.id=id;this.title=title;this.cost=cost;}
    }
    private interface Done { void run(boolean arrived); }

    static void attach(Activity activity){host=activity;}

    /** Render thread, every frame. */
    static void frame(GoList.Check check){
        final boolean home=check.open(-3);
        if(refresh.getAndSet(false))check.open(-4);
        if(home!=shown){
            shown=home;
            main.post(()->show(home));
        }
    }

    private static File file(String name){return new File(LocalData.root(host),"save/"+name);}
    private static void say(String text){Toast.makeText(host,text,Toast.LENGTH_LONG).show();}

    private static void show(boolean home){
        Activity activity=host;
        if(activity==null||activity.isFinishing())return;
        if(button==null){
            if(!home)return;
            int wide=activity.getResources().getDisplayMetrics().widthPixels;
            button=new Button(activity);
            button.setText("Selector");
            button.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,wide*0.032f);
            button.setPadding(0,0,0,0);
            button.setMinWidth(0);button.setMinimumWidth(0);
            button.setMinHeight(0);button.setMinimumHeight(0);
            GameButton.style(button);
            button.setOnClickListener(view->open());
            FrameLayout.LayoutParams place=new FrameLayout.LayoutParams(wide*22/100,wide*72/1000,
                Gravity.CENTER_VERTICAL|Gravity.LEFT);
            place.leftMargin=wide/100;
            activity.addContentView(button,place);
        }
        button.setVisibility(home?View.VISIBLE:View.GONE);
    }

    /** Waits for the server to write the file again. */
    private static void await(final File wanted,final int tries,final Done done){
        main.postDelayed(()->{
            if(wanted.isFile())done.run(true);
            else if(tries>0)await(wanted,tries-1,done);
            else done.run(false);
        },250);
    }

    private static void open(){
        if(busy||host==null||host.isFinishing())return;
        busy=true;
        final File list=file("cv131_selectors.tsv");
        list.delete();
        refresh.set(true);
        await(list,40,arrived->{
            busy=false;
            if(!arrived){say("The list did not arrive. Stay on the home screen and try again.");return;}
            try{tickets(read(list));}
            catch(IOException|RuntimeException broken){say("The list could not be read");}
        });
    }

    private static Map<Integer,Ticket> read(File list)throws IOException{
        Map<Integer,Ticket> found=new LinkedHashMap<>();
        try(BufferedReader in=new BufferedReader(new InputStreamReader(new FileInputStream(list),StandardCharsets.UTF_8))){
            for(String line;(line=in.readLine())!=null;){
                String[] part=line.split("\t",-1);
                if(part.length!=5)continue;
                int id=Integer.parseInt(part[0]);
                Ticket ticket=found.get(id);
                if(ticket==null){ticket=new Ticket(id,part[1],Integer.parseInt(part[2]));found.put(id,ticket);}
                ticket.units.add(Integer.parseInt(part[3]));
                ticket.names.add(part[4]);
            }
        }
        return found;
    }

    private static AlertDialog.Builder box(String title){
        return new AlertDialog.Builder(host,android.R.style.Theme_DeviceDefault_Dialog_Alert)
            .setTitle(title).setNegativeButton("Close",null);
    }

    private static void tickets(Map<Integer,Ticket> found){
        final List<Ticket> all=new ArrayList<>(found.values());
        if(all.isEmpty()){say("No selector tickets left");return;}
        CharSequence[] lines=new CharSequence[all.size()];
        for(int i=0;i<lines.length;i++){
            Ticket ticket=all.get(i);
            lines[i]=ticket.title+(ticket.cost>0?" ("+ticket.cost+" gems)":"");
        }
        box("Pick a selector").setItems(lines,(dialog,which)->units(all.get(which))).show();
    }

    private static void units(final Ticket ticket){
        AlertDialog.Builder box=box(ticket.title);
        box.setAdapter(new ArrayAdapter<String>(box.getContext(),android.R.layout.select_dialog_item,
                android.R.id.text1,ticket.names){
            @Override public View getView(int position,View old,ViewGroup parent){
                TextView view=(TextView)super.getView(position,old,parent);
                Drawable face=GoList.face(getContext(),ticket.units.get(position));
                view.setCompoundDrawables(face,null,null,null);
                view.setCompoundDrawablePadding((int)(10*getContext().getResources().getDisplayMetrics().density));
                return view;
            }
        },(dialog,which)->type(ticket,which));
        box.show();
    }

    private static void type(final Ticket ticket,final int which){
        box(ticket.names.get(which)+": which type?")
            .setItems(TYPES,(dialog,type)->confirm(ticket,which,type+1)).show();
    }

    private static void confirm(final Ticket ticket,final int which,final int type){
        box("Get "+ticket.names.get(which)+"?")
            .setMessage(TYPES[type-1]+" type. "+(ticket.cost>0?"Costs "+ticket.cost+" gems, once only.":"Uses one ticket."))
            .setPositiveButton("Get it",(dialog,button)->pick(ticket,which,type)).show();
    }

    private static void pick(Ticket ticket,int which,int type){
        if(busy)return;
        final File request=file("cv131_pick.txt"),result=file("cv131_pick_result.txt");
        final String name=ticket.names.get(which);
        result.delete();
        try(FileOutputStream out=new FileOutputStream(request)){
            out.write((ticket.id+" "+ticket.units.get(which)+" "+type+"\n").getBytes(StandardCharsets.US_ASCII));
        }catch(IOException failed){say("Could not save your pick");return;}
        busy=true;
        refresh.set(true);
        await(result,40,arrived->{
            busy=false;
            if(!arrived){
                request.delete(); // never hand it out by surprise later
                say("No answer from the game. Stay on the home screen and try again.");
                return;
            }
            String answer="";
            try(BufferedReader in=new BufferedReader(new InputStreamReader(new FileInputStream(result),StandardCharsets.UTF_8))){
                answer=String.valueOf(in.readLine());
            }catch(IOException unreadable){answer="";}
            if(answer.startsWith("ok"))say(name+" joined your units!");
            else say(answer.startsWith("no\t")?answer.substring(3):"Pick not confirmed. Check your units.");
        });
    }
}
