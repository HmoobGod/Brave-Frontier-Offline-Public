#!/usr/bin/env python3
"""CV62 exact archived account layout admission; preserve CV61 worker behavior."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv61/prepare.py'),str(out)],check=True)
def edit(n,old,new):
 p=out/n;s=p.read_text();assert s.count(old)==1,(n,old,s.count(old));p.write_text(s.replace(old,new))
edit('LocalData.java','97666c1f2823f35c3c09afda2edc7d8c3753643d50c83633bf7868f6843c075f','a27d27181a149b88b3bc273aa3041fa78b856c9e5beb33b5c2c8ec4550c3ad6b')
edit('LocalData.java','SIZE=94961949L, UNPACKED=271881287L','SIZE=94962247L, UNPACKED=271881451L')
edit('LocalData.java','COUNT=699','COUNT=700')
edit('ContentCatalog.java','    public int count(){return entries.size();}', '''    // Append exactly one archived account scene resource without renumbering CV60 IDs.
    private static final String ACCOUNT="content/_dlcbundle/layout_user_create.csv";
    private static final String ACCOUNT_PIN="ea6450552bec2f77c1f3b5f03365bc0346ded25cd7a933c564fe712fcc95f633";
    ContentCatalog withAccountLayout()throws IOException{
        if(ids.containsKey(ACCOUNT)||entries.size()!=297)throw new IOException("account layout catalog state");
        Path p=root.resolve(ACCOUNT);
        if(!p.toRealPath().equals(p))throw new IOException("account layout path");
        byte[] b=bounded(p,164);
        if(b.length!=164||!hash(b).equals(ACCOUNT_PIN))throw new IOException("account layout integrity");
        ArrayList<Entry> list=new ArrayList<>(entries);HashMap<String,Integer> map=new HashMap<>(ids);
        map.put(ACCOUNT,list.size());list.add(new Entry(ACCOUNT,164,ACCOUNT_PIN));
        return new ContentCatalog(root,list,map);
    }
    public int count(){return entries.size();}''')
edit('ContentCatalog.java','if(!path.startsWith("/content/"))return -1;String name=path.substring(1);if(!leaf(name))return -1;', '''// The original scene-priority loader prefixes /_dlcbundle/; only this
            // exact archived file may also use the root form. No generic alias.
            String name;
            if("/_dlcbundle/layout_user_create.csv".equals(path))name=ACCOUNT;
            else if(path.startsWith("/content/"))name=path.substring(1);
            else return -1;
            if(!leaf(name))return -1;''')
edit('OfflineResourcePolicy.java','content=ContentCatalog.load(root,"37d0877267e4c74ae6a44d05bd13bbd800594bffb6dc3cb734eb330e8469c1c8",297);','content=ContentCatalog.load(root,"37d0877267e4c74ae6a44d05bd13bbd800594bffb6dc3cb734eb330e8469c1c8",297).withAccountLayout();')
edit('OfflineResources.java','new boolean[550]','new boolean[551]')
edit('RuntimeSupport.java','PASS content: 297 original artwork and UI paths admitted from pinned private catalog','PASS content: 298 original content paths admitted including pinned account layout; native acceptance not assumed')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text().replace('org.bravefrontier.cv61lease','org.bravefrontier.cv62account').replace('61001','62001').replace('CV61.1','CV62.1').replace('CV61 — Native download backpressure','CV62 — Original account layout').replace('START: CV61 original','START: CV62 original').replace('CV61 Independent DLC','CV62 Independent Account').replace('BF_CV61_Original_Lease_Test.apk','BF_CV62_Original_Account_Test.apk').replace('CV60 private content data ZIP','CV62 private account data ZIP').replace('exact CV60 data','exact CV62 data').replace('BF Offline CV60 DLC','BF Offline CV62 Account').replace('bounded worker lease candidate','original account layout candidate');p.write_text(s)
print('CV62: exact account layout admission; original CV60 entries and CV61 worker policy retained')
