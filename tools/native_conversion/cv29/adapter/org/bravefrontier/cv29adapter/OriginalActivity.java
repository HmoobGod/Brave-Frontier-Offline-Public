package org.bravefrontier.cv29adapter;
import android.content.Context;
import android.content.pm.ApplicationInfo;
import android.os.Bundle;
import org.bravefrontier.cv29activity.RuntimeSupport;
public final class OriginalActivity extends sg.gumi.bravefrontier.BraveFrontier {
    @Override protected void attachBaseContext(Context base){super.attachBaseContext(base);RuntimeSupport.attach(base);}
    @Override public ApplicationInfo getApplicationInfo(){return RuntimeSupport.sourceInfo(super.getApplicationInfo());}
    @Override public String getPackageCodePath(){return RuntimeSupport.originalPath();}
    @Override public String getPackageResourcePath(){return RuntimeSupport.originalPath();}
    @Override public void setContentView(android.view.View view){super.setContentView(view);RuntimeSupport.record("PASS: original Activity setContentView returned");}
    @Override protected void onCreate(Bundle state){
        RuntimeSupport.beforeCreate(this);
        try{super.onCreate(state);}catch(RuntimeException|Error t){RuntimeSupport.failed("original onCreate",t);throw t;}
        RuntimeSupport.afterCreate(this);
    }
    @Override public void onResume(){try{super.onResume();}catch(RuntimeException|Error t){RuntimeSupport.failed("original onResume",t);throw t;}RuntimeSupport.resumed(this);}
    @Override public void onPause(){try{super.onPause();}catch(RuntimeException|Error t){RuntimeSupport.failed("original onPause",t);throw t;}RuntimeSupport.paused();}
}
