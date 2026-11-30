package org.bravefrontier.cv29activity;
import android.app.Activity;
import android.app.AppComponentFactory;
import android.content.Intent;
import android.os.Bundle;
import android.widget.TextView;
public final class GameFactory extends AppComponentFactory {
    @Override public Activity instantiateActivity(ClassLoader cl,String name,Intent intent)
        throws InstantiationException,IllegalAccessException,ClassNotFoundException {
        if(!name.equals(GameEntry.class.getName())&&!name.equals(EngineEntry.class.getName()))return super.instantiateActivity(cl,name,intent);
        try{return RuntimeSupport.create(HostApplication.current,cl,name.equals(EngineEntry.class.getName()));}
        catch(Throwable t){RuntimeSupport.record("FAIL factory: "+PrivateInputs.error(t));return new Failure();}
    }
    public static final class Failure extends Activity {
        @Override protected void onCreate(Bundle b){super.onCreate(b);TextView v=new TextView(this);v.setText(PrivateInputs.readReport(this,android.app.Application.getProcessName().endsWith(":engine")));v.setTextIsSelectable(true);setContentView(v);}
    }
}
