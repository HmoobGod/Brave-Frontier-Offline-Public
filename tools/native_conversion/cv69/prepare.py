#!/usr/bin/env python3
"""CV69: original DLC archive supplement, exact aliases, safe receipt capacity."""
import pathlib, shutil, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv68/prepare.py'),str(out)],check=True)
def edit(name,old,new,count=1):
    p=out/name;s=p.read_text();assert s.count(old)==count,(name,old,s.count(old));p.write_text(s.replace(old,new))
shutil.copyfile(here/'DlcSupplement.java',out/'DlcSupplement.java')
# Existing content IDs remain stable; only appended exact pinned paths have supplemental storage.
edit('ContentCatalog.java','final String name, sha; final int size;\n        Entry(String n,int s,String h){name=n;size=s;sha=h;}','final String name, sha; final int size; final boolean supplemental;\n        Entry(String n,int s,String h){this(n,s,h,false);}\n        Entry(String n,int s,String h,boolean extra){name=n;size=s;sha=h;supplemental=extra;}')
edit('ContentCatalog.java','// The original scene-priority loader prefixes /_dlcbundle/; only this\n            // exact archived file may also use the root form. No generic alias.','// The original scene-priority loader uses these root groups; exact\n            // catalog lookup below still rejects every unpinned file.')
edit('ContentCatalog.java','if("/_dlcbundle/layout_user_create.csv".equals(path))name=ACCOUNT;','if(path.startsWith("/_dlcbundle/")||path.startsWith("/Randall/"))name="content"+path;')
# Classification still requires an exact existing catalog entry. No basename guessing.
edit('ContentCatalog.java','    public int count(){return entries.size();}', '''    ContentCatalog withDlcSupplement()throws IOException{
        if(entries.size()!=318)throw new IOException("supplement base count");
        Path extra=DlcSupplement.root(root.getParent());
        if(!extra.toRealPath().equals(extra)||!DlcSupplement.ready(root.getParent().toFile()))throw new IOException("supplement unavailable");
        Path catalog=extra.resolve("catalog.tsv");
        if(!catalog.toRealPath().equals(catalog))throw new IOException("supplement catalog path");
        byte[] bytes=bounded(catalog,CATALOG_CAP);
        if(!hash(bytes).equals(DlcSupplement.CATALOG))throw new IOException("supplement catalog integrity");
        String text=new String(bytes,StandardCharsets.US_ASCII);
        if(!text.endsWith("\\n"))throw new IOException("supplement catalog terminator");
        ArrayList<Entry> list=new ArrayList<>(entries);HashMap<String,Integer> map=new HashMap<>(ids);String prior="";
        for(String line:text.substring(0,text.length()-1).split("\\n",-1)){
            String[] row=line.split("\\t",-1);
            if(row.length!=3||!leaf(row[0])||!DlcSupplement.allowed(row[0])||row[0].compareTo(prior)<=0||map.containsKey(row[0])||!row[1].matches("[1-9][0-9]{0,7}")||!row[2].matches("[0-9a-f]{64}"))throw new IOException("supplement catalog row");
            int n=Integer.parseInt(row[1]);if(n>CAP||list.size()>=318+DlcSupplement.FILES)throw new IOException("supplement catalog bounds");
            Path p=extra.resolve(row[0]);if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.toRealPath().equals(p)||Files.size(p)!=n)throw new IOException("supplement file missing or changed");
            map.put(row[0],list.size());list.add(new Entry(row[0],n,row[2],true));prior=row[0];
        }
        if(list.size()!=318+DlcSupplement.FILES)throw new IOException("supplement count");
        return new ContentCatalog(root,list,map);
    }
    public int count(){return entries.size();}''')
edit('ContentCatalog.java','Entry e=entries.get(id);Path p=root.resolve(e.name);','Entry e=entries.get(id);Path p=(e.supplemental?DlcSupplement.root(root.getParent()):root).resolve(e.name);')
edit('OfflineResourcePolicy.java','.withIntroAreas();','.withIntroAreas().withDlcSupplement();')
edit('OfflineResources.java','private static final boolean[] reported=new boolean[551];','private static final java.util.BitSet reported=new java.util.BitSet();')
edit('OfflineResources.java','if(!probe&&!reported[id]){reported[id]=true;','if(!probe&&!reported.get(id)){reported.set(id);')
# Hash safe known path names for both original DLC forms, never log URL or arbitrary string.
edit('OfflineResources.java','pathPins.size()<24','pathPins.size()<1024')
edit('OfflineResources.java','else if(p!=null&&p.startsWith("/content/")){','else if(p!=null&&(p.startsWith("/content/")||p.startsWith("/_dlcbundle/")||p.startsWith("/Randall/"))){')
edit('OfflineResources.java','ContentCatalog.leaf(p.substring(1))','ContentCatalog.leaf(p.startsWith("/content/")?p.substring(1):"content"+p)')
# Keep reports available even if native download errors exceed the old display limit.
edit('PrivateInputs.java','try(FileInputStream in=new FileInputStream(f);ByteArrayOutputStream out=new ByteArrayOutputStream()){\n            byte[] b=new byte[4096];for(int n;(n=in.read(b))!=-1;){if(out.size()+n>65536)return "Report size limit reached";out.write(b,0,n);}\n            return new String(out.toByteArray(),StandardCharsets.UTF_8);','''try(RandomAccessFile in=new RandomAccessFile(f,"r")){
            long size=in.length();int cap=131072;
            if(size<=cap){byte[] b=new byte[(int)size];in.readFully(b);return new String(b,StandardCharsets.UTF_8);}
            byte[] first=new byte[32768],last=new byte[98304];in.readFully(first);in.seek(size-last.length);in.readFully(last);
            return new String(first,StandardCharsets.UTF_8)+"\\n[Middle omitted; latest receipt preserved]\\n"+new String(last,StandardCharsets.UTF_8);''')
edit('RuntimeSupport.java','PASS content: 318 original content paths admitted including pinned account layout and early areas; native acceptance not assumed','PASS content: 1245 original content paths admitted including full archived DLC and Randall; native acceptance not assumed')
# Verify genuine original packaged layout and separately delivered DLC layout bytes before engine launch.
edit('RuntimeSupport.java','attachResources(app.getResources());','''attachResources(app.getResources());
        try(InputStream in=app.getResources().getAssets().open("layout_home2.csv")){
            ByteArrayOutputStream bytes=new ByteArrayOutputStream();LocalData.copy(in,bytes,881);
            PrivateInputs.check(bytes.size()==881&&"b1c7043a9d250aec1a77e3949c06a03f77c4eb80b4ee15e4c3686433961e895c".equals(PrivateInputs.sha(bytes.toByteArray())),"original Home layout resource mismatch");
        }
        record("PASS Home layout: exact packaged CSV readable via ResourcesLoader; native parser not assumed");''')
edit('RuntimeSupport.java','    private static boolean nativeFileObservationFailed;','''    private static boolean nativeFileObservationFailed;
    private static boolean homeLayoutObserved;
    private static void observeHomeLayout(){
        if(homeLayoutObserved)return;
        try{File f=new File(app.getFilesDir(),"layout_home2.csv");
            if(f.isFile()&&f.getCanonicalFile().equals(f.getAbsoluteFile())&&f.length()==881){
                String sha=PrivateInputs.sha(f);
                if("7bcaa5d269b163a800f5870646f4a22a480c3b1f2d5841b168f83bccf1adc15e".equals(sha)||"b1c7043a9d250aec1a77e3949c06a03f77c4eb80b4ee15e4c3686433961e895c".equals(sha)){
                    homeLayoutObserved=true;record("OBS Home layout: original writable CSV SHA256 matched; native lookup not assumed");
                }
            }
        }catch(Exception ignored){/* Observation cannot alter original callback. */}
    }''')
edit('RuntimeSupport.java','main.post(()->{try{','main.post(()->{try{observeHomeLayout();')
# Two independent imports; no re-pack/download of the 99.78 MB base necessary.
edit('LocalData.java','static boolean ready(Context c){return root(c).isDirectory()&&new File(root(c),".cv27-ready").isFile();}','''static boolean baseReady(Context c){return root(c).isDirectory()&&new File(root(c),".cv27-ready").isFile();}
    static boolean ready(Context c){return baseReady(c)&&DlcSupplement.ready(root(c));}
    static void stageSupplement(Context c,InputStream in)throws Exception{
        PrivateInputs.requireOffline(c);check(baseReady(c)&&!WorkerEntry.receipt(c).exists()&&!PrivateInputs.receipt(c,true).exists(),"base not ready or engine already attempted");
        DlcSupplement.stage(root(c),c.getCacheDir(),in);
    }''')
edit('MainActivity.java','dataButton,sceneButton,crashButton;','dataButton,sceneButton,crashButton,supplementButton;')
edit('MainActivity.java','        engineButton=new Button(this);','''        supplementButton=new Button(this);supplementButton.setText("Import CV69 DLC supplement ZIP");layout.addView(supplementButton);
        supplementButton.setOnClickListener(v->{
            try{PrivateInputs.requireOffline(this);Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("*/*");i.addCategory(Intent.CATEGORY_OPENABLE);startActivityForResult(i,33);}
            catch(Exception e){status.setText(PrivateInputs.error(e));}
        });
        engineButton=new Button(this);''')
edit('MainActivity.java','        engineButton.setEnabled(!busy&&staged&&LocalData.ready(this)&&!attempted);','''        supplementButton.setEnabled(!busy&&!attempted&&LocalData.baseReady(this)&&!LocalData.ready(this));
        engineButton.setEnabled(!busy&&staged&&LocalData.ready(this)&&!attempted);''')
edit('MainActivity.java','if(request==32&&result==RESULT_OK','if((request==32||request==33)&&result==RESULT_OK')
edit('MainActivity.java','                    LocalData.stage(this,in);\n                    resultLine="PASS: exact CV67 data and private route plan staged.";','''                    if(request==33){LocalData.stageSupplement(this,in);resultLine="PASS: exact CV69 DLC supplement staged.";}
                    else{LocalData.stage(this,in);resultLine="PASS: exact CV67 base staged. Import CV69 DLC supplement next.";}''')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text().replace('org.bravefrontier.cv68quest','org.bravefrontier.cv69dlc').replace('68001','69001').replace('CV68.1','CV69.1').replace('CV68 — Original quest preparation','CV69 — Original DLC and Home').replace('START: CV68 original','START: CV69 original').replace('BF Offline CV68 Quest','BF Offline CV69 DLC').replace('CV68 Independent Quest','CV69 Independent DLC').replace('BF_CV68_Original_Quest_Test.apk','BF_CV69_Original_DLC_Test.apk').replace('original quest preparation candidate','original DLC and Home candidate');p.write_text(s)
print('CV69: original DLC supplement and exact path admission, no progress flags modified')
