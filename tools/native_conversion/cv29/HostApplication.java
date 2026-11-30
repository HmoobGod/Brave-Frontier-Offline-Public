package org.bravefrontier.cv29activity;
import android.app.Application;
public final class HostApplication extends Application {
    static HostApplication current;
    @Override public void onCreate(){super.onCreate();current=this;}
}
