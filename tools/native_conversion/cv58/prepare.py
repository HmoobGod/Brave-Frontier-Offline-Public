#!/usr/bin/env python3
"""CV58: source-verified original empty-query startup GET compatibility."""
import pathlib,shutil,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv57/prepare.py'),str(out)],check=True)
def edit(name,old,new):
 p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
shutil.copyfile(here/'startup_get.h',out/'startup_get.h')
p=out/'init_route.c';p.write_text(p.read_text()+'\n'+(here/'startup_get.inc').read_text())
edit('route.c','#include "tutorial_route.h"','#include "tutorial_route.h"\n#include "startup_get.h"')
edit('route.c','static int active_kind,completed_kind,deferred_kind,title_reported;','static int active_kind,completed_kind,deferred_kind,title_reported,time_seen;')
edit('route.c','static int request_feature(void*r){','static int request_public_get(void*r){')
edit('route.c','return cv57_feature_url(t,n);}','return cv58_startup_get(t,n);}')
edit('route.c','static const char*game_msg(int kind,int phase){','''static void checked_time_reply(void*unused,const bf_response_v1*r){(void)unused;guest_completion(guest_context,cv58_time_reply(r)?r:0);}
static int32_t time_dispatch(const bf_request_v1*ignored,bf_completion_v1 cb,void*ctx){(void)ignored;if(active_kind!=CV58_TIME)return BF_INVALID;guest_completion=cb;guest_context=ctx;const bf_request_v1 req={{"GET",3},{"/bf/gme/action/getServerTime.php",sizeof("/bf/gme/action/getServerTime.php")-1},{0,0},0,0};return dispatch(&req,checked_time_reply,0);}
static const char*request_rejection(void*r){const unsigned char*s=(const unsigned char*)r+p[REQUEST_URL];size_t n;const char*t;if(s[0]&1){size_t cap;memcpy(&cap,s,8);memcpy(&n,s+8,8);memcpy(&t,s+16,8);if(!t||!n||n>8192||n>=(cap&~(size_t)1))return cv58_rejection(0,0);}else{n=s[0]>>1;t=(const char*)s+1;if(!n||n>22)return cv58_rejection(0,0);}return cv58_rejection(t,n);}
static const char*game_msg(int kind,int phase){if(kind==CV58_TIME)return phase==0?"PASS startup: original server-time GET admitted":phase==1?"PASS startup: actual embedded server-time response published":"PASS startup: original server-time response queue drained";''')
edit('route.c','!cv57_next(completed_kind,kind)','!cv58_next(completed_kind,kind,time_seen)')
edit('route.c','active_kind=kind;mailbox.dispatch=kind==CV53_DLS?dispatch:cv57_game(kind)?init_dispatch:kind==CV57_FEATURE?feature_dispatch:guest_dispatch;','active_kind=kind;if(kind==CV58_TIME)time_seen=1;mailbox.dispatch=kind==CV53_DLS?dispatch:cv57_game(kind)?init_dispatch:kind==CV57_FEATURE?feature_dispatch:kind==CV58_TIME?time_dispatch:guest_dispatch;')
edit('route.c','if(!kind&&request_feature(r))kind=CV57_FEATURE;','if(!kind)kind=request_public_get(r);')
edit('route.c','if(!kind)stop("STOP route: unsupported original request; no network fallback");','if(!kind)stop(request_rejection(r));')
edit('route.c','!cv57_next(active_kind,kind)','!cv58_next(active_kind==CV58_TIME?completed_kind:active_kind,kind,time_seen)')
edit('route.c','completed_kind=active_kind;__atomic_store_n(&published,2','if(active_kind!=CV58_TIME)completed_kind=active_kind;__atomic_store_n(&published,2')
edit('route.c','logline(completed_kind>=CV57_FEATURE?game_msg(completed_kind,2):','logline(active_kind==CV58_TIME?game_msg(active_kind,2):completed_kind>=CV57_FEATURE?game_msg(completed_kind,2):')
edit('build.sh','"$here/tutorial_route.h" "$out/assets/source/"','"$here/tutorial_route.h" "$here/startup_get.h" "$out/assets/source/"')
# Distinguish policy/shape failure from absent catalog family; no actual URI logged.
edit('OfflineResources.java','public static synchronized void denied(int kind){','''public static synchronized void rejectedAsset(String method,String target,String url,boolean clean){
  denied(2);
  String category="invalid URI or origin";
  if(!clean||!"GET".equals(method))category="method or headers";
  else try{java.net.URI u=new java.net.URI(url),t=new java.net.URI(target);
    if("bf-offline.invalid".equals(u.getHost())&&"bf-offline.invalid".equals(t.getHost())&&u.getRawUserInfo()==null&&u.getRawFragment()==null){
      String p=u.getRawPath();
      if(p!=null&&p.startsWith("/mst/"))category="MST path or query";
      else if(p!=null&&p.startsWith("/content/"))category="content asset outside catalog or URL shape";
      else category="other local asset path";
    }
  }catch(Exception ignored){}
  if(denials.add("class:"+category))RuntimeSupport.record("STOP asset class: "+category+"; no raw URL logged");
 }
 public static synchronized void denied(int kind){''')
edit('adapter/sg/gumi/util/Cv47LocalDownloadManager.java','if(id<0){OfflineResources.denied(2);throw new IOException("Offline asset route rejected");}','if(id<0){OfflineResources.rejectedAsset(r.getMethod(),target.toURI(),r.getURI()==null?null:r.getURI().toString(),!r.isAborted()&&headers!=null&&headers.length==0&&!(r instanceof HttpEntityEnclosingRequest));throw new IOException("Offline asset route rejected");}')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text();s=s.replace('org.bravefrontier.cv57tutorial','org.bravefrontier.cv58startup').replace('57001','58001').replace('CV57.1','CV58.1').replace('CV57','CV58').replace('Original_Tutorial_Skip_Test','Original_Startup_GET_Test').replace('Original tutorial skip','Original startup GET').replace('Independent tutorial skip','Independent startup GET');s=s.replace('original guest route candidate; device title readiness, client session and Home pending.','original startup GET candidate; native tutorial skip and Home pending.');p.write_text(s)
print('CV58: exact original empty-query feature/time GET compatibility; server state and original callbacks preserved.')
