#!/usr/bin/env python3
"""CV82: first-run embedded original provisioning, exact V26 pin, manual fallback."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv81/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
(out/'EmbeddedOriginal.java').write_bytes((here/'EmbeddedOriginal.java').read_bytes())
edit('PrivateInputs.java','    static void importApk(Context c,InputStream in)throws Exception{','''    static synchronized void importApk(Context c,InputStream in)throws Exception{importApk(c,in,null);}
    static synchronized void importApk(Context c,InputStream in,OriginalProfile expected)throws Exception{''')
edit('PrivateInputs.java','            copyReadonly(in,apk(stage),-1);','            copyReadonly(in,apk(stage),expected==null?-1:expected.size);')
edit('PrivateInputs.java','            OriginalProfile profile=verifyApk(c,apk(stage));','            OriginalProfile profile=verifyApk(c,apk(stage));\n            check(expected==null||profile==expected,"embedded original profile mismatch");')
edit('MainActivity.java','    private boolean busy;','    private boolean busy,foreground;')
edit('MainActivity.java','Enable airplane mode and turn Wi-Fi off. Import the unchanged V25 (verified fallback) or V26 (experimental) APK file. Base and DLC are bundled; no ZIP imports.','Enable airplane mode and turn Wi-Fi off. Tap Play to prepare the embedded V26 client and game data. No separate original APK or ZIP import is needed in the complete private build. Manual V25/V26 import is available before first setup.')
edit('MainActivity.java','Launch original client (prepare bundled data if needed)','Play original client')
edit('MainActivity.java','                PrivateInputs.check(PrivateInputs.root(this).isDirectory(),"Import original APK first");','                PrivateInputs.check(PrivateInputs.root(this).isDirectory()||EmbeddedOriginal.available(this),"Embedded original unavailable; import an exact V25/V26 APK");')
edit('MainActivity.java','                if(LocalData.ready(this)&&(EmbeddedBulkSource.indexPresent(this)||WorkerEntry.receipt(this).exists()))','                if(PrivateInputs.root(this).isDirectory()&&LocalData.ready(this)&&(EmbeddedBulkSource.indexPresent(this)||WorkerEntry.receipt(this).exists()))')
edit('MainActivity.java','busy=true;status.setText("Preparing embedded base and DLC…");refresh();','busy=true;status.setText("Preparing embedded original client and game data…");refresh();')
edit('MainActivity.java','''                    String line;
                    try{BundledData.prepare(this);line="PASS: bundled data ready. Tap Launch.";}
                    catch(Throwable e){line="FAIL embedded preparation: "+PrivateInputs.error(e);}
                    final String result=line;runOnUiThread(()->{busy=false;status.setText(result);refresh();});''','''                    String line;boolean prepared=false;
                    try{EmbeddedOriginal.prepare(this);BundledData.prepare(this);prepared=true;line="PASS: original and bundled data ready.";}
                    catch(Throwable e){line="FAIL embedded preparation: "+PrivateInputs.error(e);}
                    final String result=line;final boolean launch=prepared;runOnUiThread(()->{
                        busy=false;if(isDestroyed()||isFinishing())return;
                        status.setText(result);refresh();
                        if(launch&&foreground){try{PrivateInputs.requireOffline(this);startActivity(new Intent(this,WorkerEntry.class));}catch(Exception e){status.setText(PrivateInputs.error(e));}}
                    });''')
edit('MainActivity.java','    @Override protected void onResume(){super.onResume();if(report!=null)refresh();}','''    @Override protected void onResume(){super.onResume();foreground=true;if(report!=null)refresh();}
    @Override protected void onPause(){foreground=false;super.onPause();}
    @Override protected void onDestroy(){executor.shutdown();super.onDestroy();}''')
edit('MainActivity.java','        engineButton.setEnabled(!busy&&staged);','''        boolean embedded=false;try{embedded=EmbeddedOriginal.available(this);}catch(IOException e){status.setText(PrivateInputs.error(e));}
        engineButton.setEnabled(!busy&&(staged||embedded));''')
edit('MainActivity.java','import java.io.InputStream;','import java.io.InputStream;\nimport java.io.IOException;')
# Prevent the source-only build from accidentally shipping an original client payload.
edit('build.sh'," assert not any(n.startswith('assets/game_content/') for n in z.namelist())"," assert not any(n.startswith(('assets/game_content/','assets/offline-client/')) for n in z.namelist())")
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text()
 for a,b in [('org.bravefrontier.cv81dbb','org.bravefrontier.cv82embedded'),('81001','82001'),('CV81','CV82')]:s=s.replace(a,b)
 p.write_text(s)
print('CV82: exact embedded V26 first-run preparation and one-tap launch; manual fallback retained')
