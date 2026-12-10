#!/usr/bin/env python3
"""CV67: original intro art and source-backed starter deck/Home routes."""
import pathlib, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv66/prepare.py'),str(out)],check=True)
def edit(name,old,new,count=1):
    p=out/name;s=p.read_text();assert s.count(old)==count,(name,old,s.count(old));p.write_text(s.replace(old,new))
# Keep the entire previous catalog and IDs. Append only a private, pinned area catalog.
edit('ContentCatalog.java','    public int count(){return entries.size();}', '''    ContentCatalog withIntroAreas()throws IOException{
        if(entries.size()!=298)throw new IOException("intro area catalog state");
        Path catalog=root.getParent().resolve("system/cv67-area.tsv");
        if(!catalog.toRealPath().equals(catalog))throw new IOException("area catalog path");
        byte[] body=bounded(catalog,CATALOG_CAP);
        if(!hash(body).equals("9000fc8fef989544877ea758464012ba62f97dce0899d9b95ba784e87fdb88ed"))throw new IOException("area catalog integrity");
        String text=new String(body,StandardCharsets.US_ASCII);
        if(!text.endsWith("\\n"))throw new IOException("area catalog terminator");
        ArrayList<Entry> list=new ArrayList<>(entries);HashMap<String,Integer> map=new HashMap<>(ids);String prior="";
        for(String line:text.substring(0,text.length()-1).split("\\n",-1)){
            String[] row=line.split("\\t",-1);
            if(row.length!=3||!leaf(row[0])||!row[0].startsWith("content/area/")||row[0].compareTo(prior)<=0||map.containsKey(row[0])||!row[1].matches("[1-9][0-9]{0,7}")||!row[2].matches("[0-9a-f]{64}"))throw new IOException("area catalog row");
            int n=Integer.parseInt(row[1]);if(n>CAP||list.size()>=318)throw new IOException("area catalog bounds");
            Path p=root.resolve(row[0]);if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.toRealPath().equals(p)||Files.size(p)!=n)throw new IOException("area file missing or changed");
            map.put(row[0],list.size());list.add(new Entry(row[0],n,row[2]));prior=row[0];
        }
        if(list.size()!=318)throw new IOException("area catalog count");
        return new ContentCatalog(root,list,map);
    }
    public int count(){return entries.size();}''')
edit('OfflineResourcePolicy.java','.withAccountLayout();','.withAccountLayout().withIntroAreas();')
edit('RuntimeSupport.java','PASS content: 298 original content paths admitted including pinned account layout; native acceptance not assumed','PASS content: 318 original content paths admitted including pinned account layout and early areas; native acceptance not assumed')
edit('LocalData.java','a27d27181a149b88b3bc273aa3041fa78b856c9e5beb33b5c2c8ec4550c3ad6b','c79ddecc011032ae488fe1ba55946692bde8256dfd31a5d12e066f125589a06a')
edit('LocalData.java','SIZE=94962247L, UNPACKED=271881451L','SIZE=99781680L, UNPACKED=276723042L')
edit('LocalData.java','COUNT=700','COUNT=721')
# Generated source-only routes. Source-confirmed deck edit and HomeScene2 requests.
(out/'home_route.h').write_text((here/'home_route.h').read_text())
edit('init_route.c','#include "account_route.h"','#include "account_route.h"\n#include "home_route.h"')
edit('init_route.c','case CV64_CONTROL:return "uYF93Mhc";default:', 'case CV64_CONTROL:return "uYF93Mhc";case CV67_DECK:return "m2Ve9PkJ";case CV67_HOME:return "NiYWKdzs";case CV67_UPDATE:return "RUV94Dqz";case CV67_EVENT:return "rCB7ZI8x";case CV67_NOTICE:return "68pTQAJv";case CV67_ARENA:return "Zw3WIoWu";case CV67_CAMPAIGN:return "5fc8bf2c";default:')
edit('init_route.c','kind==CV64_CONTROL?"zn2k8Zox":0','kind==CV64_CONTROL?"zn2k8Zox":kind==CV67_DECK?"IGN1o5VY":kind==CV67_UPDATE?"U76S3c5Q":kind==CV67_EVENT?"UEt5bqp4":kind==CV67_NOTICE?"68pTQAJv":0')
edit('init_route.c','CV64_USER,CV64_LIGHT,CV64_BADGE,CV64_CONTROL};','CV64_USER,CV64_LIGHT,CV64_BADGE,CV64_CONTROL,CV67_DECK,CV67_HOME,CV67_UPDATE,CV67_EVENT,CV67_NOTICE,CV67_ARENA,CV67_CAMPAIGN};')
with (out/'init_route.c').open('a') as f:f.write('\n'+(here/'home_route.inc').read_text())
edit('route.c','#include "account_route.h"','#include "account_route.h"\n#include "home_route.h"')
edit('route.c','cv64_next(completed_kind,kind,time_seen,maintenance_seen,daily_seen)','cv67_next(completed_kind,kind,time_seen,maintenance_seen,daily_seen)')
edit('route.c','cv64_next(cv63_aux(active_kind)?completed_kind:active_kind,kind,time_seen,maintenance_seen,daily_seen)','cv67_next(cv63_aux(active_kind)?completed_kind:active_kind,kind,time_seen,maintenance_seen,daily_seen)')
edit('route.c','static const char*game_msg(int kind,int phase){','''static const char*game_msg(int kind,int phase){
 if(kind>=CV67_DECK&&kind<=CV67_CAMPAIGN)return phase==0?"PASS home preparation: original authenticated game POST admitted":phase==1?"PASS home preparation: genuine embedded response published":"PASS home preparation: original response queue drained; native scene not assumed";''')
# Record only public, source-known group labels; no account IDs, URLs, ciphertext or arbitrary strings.
edit('route.c','int daily=cv63_daily_request(t,n,(const void*)b,e-b);return daily?daily:cv57_game_kind(t,n,(const void*)b,e-b);','''int daily=cv63_daily_request(t,n,(const void*)b,e-b);int k=daily?daily:cv57_game_kind(t,n,(const void*)b,e-b);
 if(!k){const char*hint=cv67_rejected_group((const void*)b,e-b);if(hint)logline(hint);}
 return k;''')
edit('route.c','active_kind=kind;if(kind==CV58_TIME)','active_kind=kind;if(cv57_game(kind)){const char*label=cv67_kind_label(kind);if(label)logline(label);}if(kind==CV58_TIME)')
edit('route.c','STOP route: unsupported method; no fallback','STOP route: unadmitted POST or unsupported method; no fallback')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text().replace('org.bravefrontier.cv66loader','org.bravefrontier.cv67intro').replace('66001','67001').replace('CV66.1','CV67.1').replace('CV66 — Original loader scheduling','CV67 — Original intro and Home preparation').replace('START: CV66 original','START: CV67 original').replace('BF Offline CV66 Loader','BF Offline CV67 Intro').replace('CV66 Independent Loader','CV67 Independent Intro').replace('BF_CV66_Original_Loader_Test.apk','BF_CV67_Original_Intro_Test.apk').replace('original loader scheduling candidate','original intro and Home preparation candidate').replace('CV62 private account data ZIP','CV67 private intro data ZIP').replace('exact CV62 data','exact CV67 data')
 if n=='build.sh':
  anchor='"$here/account_route.h"';assert s.count(anchor)==1;s=s.replace(anchor,anchor+' "$here/home_route.h"')
 p.write_text(s)
print('CV67: append exact early area artwork; original starter party and Home request routing')
