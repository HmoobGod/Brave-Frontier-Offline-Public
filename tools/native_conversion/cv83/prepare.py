#!/usr/bin/env python3
"""CV83: retain first-run and worker readiness across foreground transitions."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv82/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
(out/'ForegroundHandoff.java').write_bytes((here/'ForegroundHandoff.java').read_bytes())
edit('MainActivity.java','    private boolean busy,foreground;','    private boolean busy;\n    private final ForegroundHandoff play=new ForegroundHandoff();')
edit('MainActivity.java','''            if(busy)return;
            try{
                PrivateInputs.requireOffline(this);
                PrivateInputs.check(PrivateInputs.root(this).isDirectory()||EmbeddedOriginal.available(this),"Embedded original unavailable; import an exact V25/V26 APK");
                if(PrivateInputs.root(this).isDirectory()&&LocalData.ready(this)&&(EmbeddedBulkSource.indexPresent(this)||WorkerEntry.receipt(this).exists())){startActivity(new Intent(this,WorkerEntry.class));return;}''','''            if(busy||play.occupied())return;
            try{
                PrivateInputs.requireOffline(this);
                PrivateInputs.check(PrivateInputs.root(this).isDirectory()||EmbeddedOriginal.available(this),"Embedded original unavailable; import an exact V25/V26 APK");
                if(!play.request())return;
                if(PrivateInputs.root(this).isDirectory()&&LocalData.ready(this)&&(EmbeddedBulkSource.indexPresent(this)||WorkerEntry.receipt(this).exists())){play.prepared();launchPrepared();refresh();return;}''')
edit('MainActivity.java','''                        if(launch&&foreground){try{PrivateInputs.requireOffline(this);startActivity(new Intent(this,WorkerEntry.class));}catch(Exception e){status.setText(PrivateInputs.error(e));}}
                    });
                });
            }catch(Exception e){status.setText(PrivateInputs.error(e));}''','''                        if(launch){play.prepared();launchPrepared();if(play.waiting())status.setText("Original and game data ready. Launch will continue when this screen returns to foreground.");}
                        else play.fail();
                        refresh();
                    });
                });
            }catch(Exception e){busy=false;play.fail();status.setText(PrivateInputs.error(e));refresh();}''')
edit('MainActivity.java','''    @Override protected void onResume(){super.onResume();foreground=true;if(report!=null)refresh();}
    @Override protected void onPause(){foreground=false;super.onPause();}
    @Override protected void onDestroy(){executor.shutdown();super.onDestroy();}''','''    private void launchPrepared(){
        if(isDestroyed()||isFinishing()||!play.claim())return;
        try{PrivateInputs.requireOffline(this);startActivity(new Intent(this,WorkerEntry.class));}
        catch(Exception e){play.fail();status.setText(PrivateInputs.error(e));}
    }
    @Override protected void onResume(){super.onResume();play.resume(true);launchPrepared();if(report!=null)refresh();}
    @Override protected void onPause(){play.pause();super.onPause();}
    @Override protected void onDestroy(){play.destroy();executor.shutdown();super.onDestroy();}''')
edit('MainActivity.java','importButton.setOnClickListener(v->{\n            try{','importButton.setOnClickListener(v->{\n            if(busy||play.occupied())return;\n            try{')
edit('MainActivity.java','importButton.setEnabled(!busy&&!staged);','importButton.setEnabled(!busy&&!play.occupied()&&!staged);')
edit('MainActivity.java','engineButton.setEnabled(!busy&&(staged||embedded));','engineButton.setEnabled(!busy&&!play.occupied()&&(staged||embedded));')
edit('MainActivity.java','if(request!=PICK||result!=RESULT_OK||data==null||data.getData()==null||busy)return;','if(request!=PICK||result!=RESULT_OK||data==null||data.getData()==null||busy||play.occupied())return;')
edit('MainActivity.java','runOnUiThread(()->{busy=false;status.setText(text);refresh();});','runOnUiThread(()->{busy=false;if(isDestroyed()||isFinishing())return;status.setText(text);refresh();});')
edit('MainActivity.java','runOnUiThread(()->{busy=false;refresh();status.setText(result);});','runOnUiThread(()->{busy=false;if(isDestroyed()||isFinishing())return;refresh();status.setText(result);});')
edit('WorkerEntry.java','    private volatile boolean foreground;\n    private boolean launched;','    private final ForegroundHandoff handoff=new ForegroundHandoff();')
edit('WorkerEntry.java','            new Thread(()->runWorker(),"cv32-worker-start").start();','            PrivateInputs.check(handoff.request(),"worker handoff already requested");\n            new Thread(()->runWorker(),"cv32-worker-start").start();')
edit('WorkerEntry.java','''    @Override protected void onResume(){super.onResume();foreground=true;}
    @Override protected void onPause(){foreground=false;super.onPause();}''','''    @Override protected void onResume(){super.onResume();handoff.resume(false);launchPrepared();}
    @Override protected void onPause(){handoff.pause();super.onPause();}
    @Override protected void onDestroy(){handoff.destroy();super.onDestroy();}
    private void launchPrepared(){
        if(isFinishing()||isDestroyed()||!handoff.claim())return;
        try{
            PrivateInputs.requireOffline(this);
            PrivateInputs.check(LocalWorker.ready(),"worker no longer ready");
            RuntimeSupport.configureRoute();
            log("START: actual original Activity with scoped original DLS and guest admission");
            startActivity(new Intent(this,EngineEntry.class));finish();
        }catch(Throwable e){try{log("FAIL Activity admission: "+PrivateInputs.error(e));}catch(IOException ignored){}}
    }''')
edit('WorkerEntry.java','''                try{
                    PrivateInputs.requireOffline(this);
                    PrivateInputs.check(foreground&&!isFinishing()&&!isDestroyed()&&!launched,"foreground lost; preserve result");
                    PrivateInputs.check(LocalWorker.ready(),"worker no longer ready");
                    RuntimeSupport.configureRoute();
                    launched=true;
                    log("START: actual original Activity with scoped original DLS and guest admission");
                    startActivity(new Intent(this,EngineEntry.class));finish();
                }catch(Throwable e){try{log("FAIL Activity admission: "+PrivateInputs.error(e));}catch(IOException ignored){}}''','''                if(isDestroyed()||isFinishing())return;
                handoff.prepared();
                if(handoff.waiting())try{log("READY: original preparation complete; waiting for foreground Activity");}catch(IOException ignored){}
                launchPrepared();''')
# Match the worker's existing rotation handling for the setup Activity. No broad config masking.
edit('AndroidManifest.xml','android:name="org.bravefrontier.cv29activity.MainActivity" android:exported="true"','android:name="org.bravefrontier.cv29activity.MainActivity" android:exported="true" android:configChanges="orientation|screenSize|keyboardHidden"')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text()
 for a,b in [('org.bravefrontier.cv82embedded','org.bravefrontier.cv83handoff'),('82001','83001'),('CV82','CV83')]:s=s.replace(a,b)
 p.write_text(s)
print('CV83: foreground-deferred single-flight first-run and original engine handoffs; no restart or save mutation')
