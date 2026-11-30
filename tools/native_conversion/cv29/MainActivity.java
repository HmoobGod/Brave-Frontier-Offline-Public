package org.bravefrontier.cv29activity;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.widget.*;
import android.view.ViewGroup;
import java.io.InputStream;
import java.util.concurrent.Executors;
import java.util.concurrent.ExecutorService;

public final class MainActivity extends Activity {
    private static final int PICK=29;
    private final ExecutorService executor=Executors.newSingleThreadExecutor();
    private Button importButton,runButton,engineButton;
    private TextView report,status;
    private boolean busy;
    @Override public void onCreate(Bundle b){
        super.onCreate(b);
        LinearLayout layout=new LinearLayout(this);layout.setOrientation(LinearLayout.VERTICAL);layout.setPadding(16,16,16,16);
        TextView title=new TextView(this);title.setText("CV29 — Original Activity test");title.setTextSize(22);layout.addView(title);
        TextView help=new TextView(this);help.setText("Enable airplane mode and turn Wi-Fi off. Import the unchanged bfrevivedV25.apk file (do not install it). This test never opens your existing game or saves.");layout.addView(help);
        status=new TextView(this);layout.addView(status);
        importButton=new Button(this);importButton.setText("Import original V25 APK");layout.addView(importButton);
        runButton=new Button(this);runButton.setText("Launch original Activity");layout.addView(runButton);
        engineButton=new Button(this);engineButton.setText("Launch original Cocos engine Activity");layout.addView(engineButton);
        Button refresh=new Button(this);refresh.setText("Refresh result");layout.addView(refresh);
        ScrollView scroll=new ScrollView(this);report=new TextView(this);report.setTextIsSelectable(true);report.setTextSize(15);scroll.addView(report);
        layout.addView(scroll,new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,0,1));
        setContentView(layout);
        importButton.setOnClickListener(v->{
            try{PrivateInputs.requireOffline(this);Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("*/*");i.addCategory(Intent.CATEGORY_OPENABLE);startActivityForResult(i,PICK);}
            catch(Exception e){status.setText(PrivateInputs.error(e));}
        });
        runButton.setOnClickListener(v->{
            try{
                PrivateInputs.requireOffline(this);
                PrivateInputs.check(!PrivateInputs.receipt(this).exists(),"A test already ran; preserve its result");
                // Non-exported separate process; the original Activity is not registered or impersonated.
                startActivity(new Intent(this,GameEntry.class));
            }catch(Exception e){status.setText(PrivateInputs.error(e));}
        });
        engineButton.setOnClickListener(v->{
            try{PrivateInputs.requireOffline(this);PrivateInputs.check(!PrivateInputs.receipt(this,true).exists(),"Engine already attempted; preserve result");startActivity(new Intent(this,EngineEntry.class));}
            catch(Exception e){status.setText(PrivateInputs.error(e));}
        });
        refresh.setOnClickListener(v->refresh());
    }
    @Override protected void onResume(){super.onResume();if(report!=null)refresh();}
    private void refresh(){
        boolean staged=PrivateInputs.root(this).isDirectory();
        importButton.setEnabled(!busy&&!staged);
        runButton.setEnabled(!busy&&staged&&!PrivateInputs.receipt(this).exists());
        engineButton.setEnabled(!busy&&staged&&!PrivateInputs.receipt(this,true).exists());
        report.setText("FULL ORIGINAL LAUNCHER\n"+PrivateInputs.readReport(this)+"\nORIGINAL COCOS ENGINE ROUTE\n"+PrivateInputs.readReport(this,true));
    }
    @Override protected void onActivityResult(int request,int result,Intent data){
        super.onActivityResult(request,result,data);
        if(request!=PICK||result!=RESULT_OK||data==null||data.getData()==null||busy)return;
        final android.net.Uri uri=data.getData();busy=true;status.setText("Verifying and staging original file…");refresh();
        executor.execute(()->{
            String resultLine;
            try(InputStream in=getContentResolver().openInputStream(uri)){
                PrivateInputs.check(in!=null,"cannot open selected file");
                PrivateInputs.importApk(this,in);
                resultLine="PASS: original APK and all four ARM64 libraries pinned, certificate matched. Ready.";
            }catch(Throwable e){resultLine="FAIL import: "+PrivateInputs.error(e);}
            final String text=resultLine;runOnUiThread(()->{busy=false;status.setText(text);refresh();});
        });
    }
}
