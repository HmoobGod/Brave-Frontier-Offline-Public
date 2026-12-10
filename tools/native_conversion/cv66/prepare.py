#!/usr/bin/env python3
"""CV66: supply the original eight-worker local capability and preserve original results."""
import pathlib, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv65/prepare.py'),str(out)],check=True)
def edit(name,old,new):
    p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
edit('OfflineResourcePolicy.java','MAX_LEASES=4','MAX_LEASES=8')
edit('route.c','configured||leases!=4','configured||leases!=8')
edit('route.c',' * The verified local manager has four leases. This is a transport capability,',' * The local manager now admits eight bounded leases. This is a transport capability,')
edit('route.c','PASS capacity: original native capability uses local eight-worker branch','PASS capacity: original native capability uses verified eight-lease local branch')
edit('route.c','static void *at(void*o,size_t k)',(here/'download_observe.inc').read_text()+'\nstatic void *at(void*o,size_t k)')
edit('route.c',' #undef G',''' G(original_download_success,"_ZN17WrapAsyncFileLoad26connectionDidFinishLoadingEiPKv");
 G(original_download_failure,"_ZN17WrapAsyncFileLoad26connectionDidFailWithErrorEPKc");
 G(original_loader_error,"_ZN10FileLoader7isErrorEv");
 if((void*)original_download_success==(void*)cv66_download_success||(void*)original_download_failure==(void*)cv66_download_failure||(void*)original_loader_error==(void*)cv66_loader_error)return 11;
 if(cv49_bound_slot(game,"_ZN17WrapAsyncFileLoad26connectionDidFinishLoadingEiPKv",game_base,(void*)cv66_download_success)&&cv49_bound_slot(game,"_ZN17WrapAsyncFileLoad26connectionDidFailWithErrorEPKc",game_base,(void*)cv66_download_failure)&&cv49_bound_slot(game,"_ZN10FileLoader7isErrorEv",game_base,(void*)cv66_loader_error))logline("PASS download observation: exact original success, failure and error query relocations bound");
 else logline("NOTE download observation: one or more original relocation observations unavailable; no result substitution");
 #undef G''')
edit('adapter/sg/gumi/util/Cv47LocalDownloadManager.java',' private final LocalLeaseGate gate=', ' private int issued,released;\n private final LocalLeaseGate gate=')
edit('adapter/sg/gumi/util/Cv47LocalDownloadManager.java','synchronized(this){active.add(client);}', 'synchronized(this){active.add(client);issued++;}')
edit('adapter/sg/gumi/util/Cv47LocalDownloadManager.java','finally{gate.release();}}','finally{gate.release();released++;if(released<=8||released%10==0)OfflineResources.leaseReleased(issued,released,active.size());}}')
edit('OfflineResources.java',' private OfflineResources(){}','''    public static void leaseReleased(int issued,int released,int active){
  try{RuntimeSupport.record("OBS download lease: issued="+issued+" released="+released+" active="+active+" (includes preflight)");}catch(RuntimeException ignored){/* Receipt failure must not affect worker retirement. */}
 }
 private OfflineResources(){}''')
# Hash actual files on a single background worker, only on changed size count. No writes.
edit('MstCatalog.java','    // Original GameScene::requestMstFiles passes the flat versioned filename\n    // as the explicit destination; native writeFile appends it to filesDir/.','    // Original native loader defaults to the basename and appends it to filesDir/.')
edit('MstCatalog.java','    public int count(){return entries.size();}', '''    private static String hexDigest(byte[] digest){StringBuilder b=new StringBuilder(64);for(byte v:digest){b.append(Character.forDigit((v&255)>>>4,16));b.append(Character.forDigit(v&15,16));}return b.toString();}
    int countNativeVerifiedFiles(File directory)throws IOException{
        Path base=directory.toPath().toRealPath();int n=0;
        for(Entry e:entries){Path p=base.resolve(e.name);
            if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||Files.size(p)!=e.size)continue;
            try(InputStream in=Files.newInputStream(p,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){
                MessageDigest md=MessageDigest.getInstance("SHA-256");byte[] chunk=new byte[65536];int total=0;
                for(int k;(k=in.read(chunk))!=-1;){if(k==0||k>e.size-total){total=-1;break;}md.update(chunk,0,k);total+=k;}
                if(total==e.size&&hexDigest(md.digest()).equals(e.sha))n++;
            }catch(NoSuchAlgorithmException impossible){throw new IllegalStateException(impossible);}
            catch(IOException changed){/* File changed during native write; do not certify it. */}
        }return n;
    }
    public int count(){return entries.size();}''')
edit('OfflineResourcePolicy.java',' static int nativeSizedMst(java.io.File root)throws IOException',' static int nativeVerifiedMst(java.io.File root)throws IOException{if(mst==null)return 0;return mst.countNativeVerifiedFiles(root);}\n static int nativeSizedMst(java.io.File root)throws IOException')
edit('RuntimeSupport.java','    private static int lastNativeSized=-1;','''    private static int lastNativeSized=-1;
    private static final java.util.concurrent.atomic.AtomicBoolean nativeHashBusy=new java.util.concurrent.atomic.AtomicBoolean();
    private static volatile int lastNativeVerified=-1;\n    private static int lastNativeHashAttempt=-1;
    private static void verifyNativeMstAsync(int observed){
        if(!nativeHashBusy.compareAndSet(false,true))return;
        lastNativeHashAttempt=observed;\n        final File dir=app.getFilesDir();
        Thread t=new Thread(()->{try{
            int n=OfflineResourcePolicy.nativeVerifiedMst(dir);
            if(n!=lastNativeVerified){lastNativeVerified=n;record("OBS native MST: "+n+"/147 SHA256-matched writable files; decode not assumed");}
        }catch(IOException|RuntimeException e){record("NOTE: native MST hash observation unavailable");}
        finally{nativeHashBusy.set(false);}},"bf-native-file-observer");
        t.start();
    }''')
edit('RuntimeSupport.java','if(n!=lastNativeSized){lastNativeSized=n;record("OBS native MST: "+n+"/147 expected-size files in original writable root; decode not assumed");}','if(n!=lastNativeSized){lastNativeSized=n;record("OBS native MST: "+n+"/147 expected-size files in original writable root; decode not assumed");}if(n!=lastNativeHashAttempt)verifyNativeMstAsync(n);')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text().replace('org.bravefrontier.cv65download','org.bravefrontier.cv66loader').replace('65001','66001').replace('CV65.1','CV66.1').replace('CV65 — Original download compatibility','CV66 — Original loader scheduling').replace('START: CV65 original','START: CV66 original').replace('BF Offline CV65 Download','BF Offline CV66 Loader').replace('CV65 Independent Download','CV66 Independent Loader').replace('BF_CV65_Original_Download_Test.apk','BF_CV66_Original_Loader_Test.apk').replace('original download compatibility candidate','original loader scheduling candidate');p.write_text(s)
print('CV66: bounded eight-lease original scheduling, genuine callback observations and writable-file hash verification')
