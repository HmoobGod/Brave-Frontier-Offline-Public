#!/usr/bin/env python3
"""CV75: bounded re-creatable archive staging over exact CV73 source."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv73/prepare.py'),str(out)],check=True)
def edit(name,a,b):
    p=out/name;s=p.read_text();assert s.count(a)==1,(name,a,s.count(a));p.write_text(s.replace(a,b))
(out/'ArchiveCache.java').write_bytes((here/'ArchiveCache.java').read_bytes())
edit('BulkArchiveCatalog.java','public byte[] read(int id)throws IOException{','public synchronized byte[] read(int id)throws IOException{')
edit('EmbeddedBulkSource.java','    private final Map<String,String> verified=new HashMap<>();','    private final Map<String,String> verified=new HashMap<>();\n    private final ArchiveCache cache;')
edit('EmbeddedBulkSource.java','throw new IOException("bulk private root");','throw new IOException("bulk private root");\n        cache=new ArchiveCache(root,ArchiveCache.LIMIT);')
edit('EmbeddedBulkSource.java','''            check(Files.isRegularFile(out,LinkOption.NOFOLLOW_LINKS)&&out.toRealPath().equals(out)&&Files.size(out)==size,"bulk staged file invalid");
            if(!sha.equals(verified.get(name))) {check(hash(out).equals(sha),"bulk staged SHA mismatch");verified.put(name,sha);}
            return out;''','''            check(Files.isRegularFile(out,LinkOption.NOFOLLOW_LINKS)&&out.toRealPath().equals(out),"bulk staged file invalid");
            if(Files.size(out)==size&&(sha.equals(verified.get(name))||hash(out).equals(sha))){
                verified.put(name,sha);if(ArchiveCache.pack(name))cache.touch(out);return out;
            }
            // Only a derived packaged file in the dedicated cache root is removed.
            // Index remains pinned; a wrong original packaged asset still fails closed.
            Files.delete(out);verified.remove(name);''')
edit('EmbeddedBulkSource.java','        check(root.toFile().getUsableSpace()>=size+16L*1024*1024,"insufficient private storage for bulk asset");','''        if(ArchiveCache.pack(name))for(String evicted:cache.reserve(name,size))verified.remove(evicted);
        else check(root.toFile().getUsableSpace()>=size+ArchiveCache.RESERVE,"insufficient private storage for bulk asset");''')
edit('EmbeddedBulkSource.java','verified.put(name,sha);return out;','verified.put(name,sha);if(ArchiveCache.pack(name))cache.touch(out);return out;')
# New app identity: a separate test installation, never an upgrade over the prior signed build.
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p=out/n;s=p.read_text()
    for a,b in [('org.bravefrontier.cv73bulk','org.bravefrontier.cv75cache'),('73001','75001'),('CV73.1','CV75'),('START: CV73 original','START: CV75 original'),('CV73 — Bulk offline setup','CV75 — Bulk offline setup'),('BF Offline CV73 Bulk','BF Offline CV75 Bulk'),('CV73 Independent Bulk','CV75 Independent Bulk'),('CV73_source_only_aligned.apk','CV75_source_only_aligned.apk'),('BF_CV73_Source_Only.apk','BF_CV75_Source_Only.apk')]:s=s.replace(a,b)
    p.write_text(s)
print('CV75 bounded archive cache; existing catalog and native routes preserved')
for n in ('AccountBinding.java','SessionHistory.java'):(out/n).write_bytes((here/n).read_bytes())
edit('OfflineIdentity.java','    // The caller supplies the host', '''    static String loadExisting(Path directory)throws IOException{
        if(!Files.isDirectory(directory,LinkOption.NOFOLLOW_LINKS))throw new IOException("Private identity directory unavailable");
        return read(directory.resolve(NAME));
    }
    // The caller supplies the host''')
edit('LocalData.java','static void requireFresh(Context c)throws Exception{','static void requirePrepared(Context c,boolean reopen)throws Exception{')
edit('LocalData.java','String[] files=new File(root,"save").list();check(files!=null&&files.length==0,"save root not fresh; do not overwrite");','''File save=new File(root,"save");check(save.isDirectory()&&save.getCanonicalFile().equals(save),"invalid private save root");
        String[] files=save.list();check(files!=null&&(reopen||files.length==0),"unbound prior save; do not overwrite");
        if(reopen)AccountBinding.database(root.toPath());''')
# No other caller is changed: CV75 uses the worker entry; preserve an explicit fresh-only helper for other code.
edit('LocalData.java','    static void requirePrepared(Context c,boolean reopen)throws Exception{','    static void requireFresh(Context c)throws Exception{requirePrepared(c,false);}\n    static void requirePrepared(Context c,boolean reopen)throws Exception{')
edit('WorkerEntry.java','    private boolean launched;','    private boolean launched;\n    private static boolean entered;\n    private boolean reopening;')
edit('WorkerEntry.java','''        try{
            PrivateInputs.requireOffline(this);''','''        if(entered){view.setText("Engine already used in this process. Fully close the app before reopening the same local account.");return;}
        entered=true;
        try{
            PrivateInputs.requireOffline(this);''')
edit('WorkerEntry.java','            LocalData.requireFresh(this);','''            SessionHistory history=new SessionHistory(getFilesDir().toPath().toRealPath());
            AccountBinding binding=new AccountBinding(getNoBackupFilesDir().toPath().toRealPath());
            reopening=binding.present();
            PrivateInputs.check(reopening||!history.attempted(),"Prior attempt has no verified account binding; preserve all saves");
            LocalData.requirePrepared(this,reopening);
            if(reopening){OfflineIdentity.loadExisting(getNoBackupFilesDir().toPath());history.preserve();}''')
edit('WorkerEntry.java','OfflineGuest.initialize(this,this::log)','OfflineGuest.initialize(this,this::log,reopening)')
# Keep same original account, prove database mapping before calling the real guest endpoint again.
edit('OfflineGuest.java','static synchronized void initialize(Context context, Reporter report)throws Exception{','static synchronized void initialize(Context context, Reporter report,boolean reopening)throws Exception{')
edit('OfflineGuest.java','String identity=OfflineIdentity.loadOrCreate(context.getNoBackupFilesDir().toPath());','''AccountBinding binding=new AccountBinding(context.getNoBackupFilesDir().toPath().toRealPath());
        if(binding.present()!=reopening)throw new IOException("local account admission changed");
        String identity=reopening?OfflineIdentity.loadExisting(context.getNoBackupFilesDir().toPath()):OfflineIdentity.loadOrCreate(context.getNoBackupFilesDir().toPath());
        String key=AccountBinding.deviceKey(identity);
        if(reopening){
            java.nio.file.Path db=AccountBinding.database(LocalData.root(context).toPath().toRealPath());
            try(android.database.sqlite.SQLiteDatabase sql=android.database.sqlite.SQLiteDatabase.openDatabase(db.toString(),null,android.database.sqlite.SQLiteDatabase.OPEN_READONLY);
                android.database.Cursor row=sql.rawQuery("SELECT id FROM gumi_live_users WHERE device_key=? LIMIT 2",new String[]{key})){
                if(!row.moveToFirst())throw new IOException("local account database binding missing");
                binding.verify(key,row.getString(0));if(row.moveToNext())throw new IOException("ambiguous local account database binding");
            }
        }''')
edit('OfflineGuest.java','''            preparedIdentity=identity;''','''            binding.publish(key,r.getString("game_user_id"));
            java.io.FileDescriptor accountDir=android.system.Os.open(context.getNoBackupFilesDir().getAbsolutePath(),android.system.OsConstants.O_RDONLY|android.system.OsConstants.O_CLOEXEC,0);
            try{android.system.Os.fsync(accountDir);}finally{android.system.Os.close(accountDir);}
            preparedIdentity=identity;
            if(reopening)report.record("PASS continuity: existing private database and original local account binding matched; new session issued");''')
# Reuse only a byte-exact read-only adapter; no re-import of original APK.
edit('RuntimeSupport.java','        PrivateInputs.check(!shim.exists(),"unexpected existing adapter");\n','')
edit('RuntimeSupport.java','byte[] payload=bytes.toByteArray();PrivateInputs.copyReadonly(new ByteArrayInputStream(payload),shim,payload.length);','''byte[] payload=bytes.toByteArray();
            if(shim.exists())PrivateInputs.check(engine&&shim.isFile()&&!shim.canWrite()&&shim.getCanonicalFile().equals(shim.getAbsoluteFile())&&shim.length()==payload.length&&PrivateInputs.sha(shim).equals(PrivateInputs.sha(payload)),"existing adapter pin mismatch");
            else PrivateInputs.copyReadonly(new ByteArrayInputStream(payload),shim,payload.length);''')
edit('MainActivity.java','PrivateInputs.requireOffline(this);PrivateInputs.check(!PrivateInputs.receipt(this,true).exists()&&!WorkerEntry.receipt(this).exists(),"Engine already attempted; preserve result");','PrivateInputs.requireOffline(this);')
edit('MainActivity.java','if(LocalData.ready(this)&&EmbeddedBulkSource.indexPresent(this))','if(LocalData.ready(this)&&(EmbeddedBulkSource.indexPresent(this)||WorkerEntry.receipt(this).exists()))')
edit('MainActivity.java','engineButton.setEnabled(!busy&&staged&&!attempted);','engineButton.setEnabled(!busy&&staged);')
edit('MainActivity.java','This test creates a disposable local guest account in this app only.','This build creates or reopens its own local account. After closing the engine, fully close the app before reopening. Prior unbound saves are preserved, not reset.')
print('CV75 source: existing local account admission, pinned database mapping, prior report preservation; fresh engine process required')
