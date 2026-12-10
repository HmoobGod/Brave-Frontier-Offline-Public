#!/usr/bin/env python3
"""CV65: allow original signed decimal cache tag on the exact pinned title art only."""
import pathlib, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv64/prepare.py'),str(out)],check=True)
def edit(name,old,new):
    p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
edit('ContentCatalog.java','    private static boolean origin(URI u,boolean resource)', '''    // Original WrapAsyncFileLoad::getFullpath appends the signed decimal F_CDN
    // version, which is zero when the version entry has not been initialized.
    // Only this one exact known asset accepts a different cache tag. All bytes
    // remain selected by the immutable private catalog and checked by read().
    private static final String TITLE_PATH="/content/wallpaper/title_logo20151028.jpg";
    static boolean cacheQuery(String path,String raw){
        if(cacheQuery(raw))return true;
        if(!TITLE_PATH.equals(path)||raw==null||!raw.matches("v=(?:0|-?[1-9][0-9]{0,9})"))return false;
        try{Integer.parseInt(raw.substring(2));return true;}catch(NumberFormatException e){return false;}
    }
    private static boolean origin(URI u,boolean resource)''')
edit('ContentCatalog.java','resource?cacheQuery(u.getRawQuery()):','resource?cacheQuery(u.getRawPath(),u.getRawQuery()):')
edit('OfflineResources.java','ContentCatalog.cacheQuery(u.getRawQuery())','ContentCatalog.cacheQuery(p,u.getRawQuery())')
edit('MstCatalog.java','    public int count(){return entries.size();}', '''    // Original GameScene::requestMstFiles passes the flat versioned filename
    // as the explicit destination; native writeFile appends it to filesDir/.
    // Observe only exact regular files; never create, decode or mark complete.
    int countNativeSizedFiles(File directory)throws IOException{
        Path base=directory.toPath().toRealPath();int n=0;
        for(Entry e:entries){Path p=base.resolve(e.name);
            if(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)==e.size)n++;
        }return n;
    }
    public int count(){return entries.size();}''')
edit('OfflineResourcePolicy.java',' static int mstCount(){',' static int nativeSizedMst(java.io.File root)throws IOException{if(mst==null)return 0;return mst.countNativeSizedFiles(root);}\n static int mstCount(){')
edit('RuntimeSupport.java','    public static void initReturned(){','''    private static int lastNativeSized=-1;
    private static boolean nativeFileObservationFailed;
    public static void observeNativeMst(){
        if(app==null||!localDownloadsBound||nativeFileObservationFailed)return;
        // Main thread only; no file IO on the original GL callback thread.
        main.post(()->{try{
            int n=OfflineResourcePolicy.nativeSizedMst(app.getFilesDir());
            if(n!=lastNativeSized){lastNativeSized=n;record("OBS native MST: "+n+"/147 expected-size files in original writable root; decode not assumed");}
        }catch(IOException|RuntimeException e){nativeFileObservationFailed=true;record("NOTE: native MST file observation unavailable");}});
    }
    public static void initReturned(){''')
edit('adapter/org/bravefrontier/cv29adapter/ObservedRenderer.java','        if(returnedFrames==60||returnedFrames==300||returnedFrames==600)','        if(returnedFrames==1||returnedFrames%120==0)RuntimeSupport.observeNativeMst();\n        if(returnedFrames==60||returnedFrames==300||returnedFrames==600)')
edit('RuntimeSupport.java','    public static void paused(){resumed=false;','    public static void paused(){observeNativeMst();resumed=false;')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text().replace('org.bravefrontier.cv64account','org.bravefrontier.cv65download').replace('64001','65001').replace('CV64.1','CV65.1').replace('CV64 — Original account refresh','CV65 — Original download compatibility').replace('START: CV64 original','START: CV65 original').replace('BF Offline CV64 Account','BF Offline CV65 Download').replace('CV64 Independent Account','CV65 Independent Download').replace('BF_CV64_Original_Account_Test.apk','BF_CV65_Original_Download_Test.apk').replace('original account refresh candidate','original download compatibility candidate');p.write_text(s)
print('CV65: exact pinned wallpaper cache compatibility; observe actual native MST file sizes without changes to original writes')
