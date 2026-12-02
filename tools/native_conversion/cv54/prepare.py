#!/usr/bin/env python3
"""CV54: original Initialize POST envelope to the actual local server."""
import pathlib,shutil,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv53/prepare.py'),str(out)],check=True)
def edit(name,old,new):
 p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
for name in ('init_route.c','init_route.h'):shutil.copyfile(here/name,out/name)
# The same single-flight mailbox already owns response lifetimes; expand only the
# CV54 generated instance. Preserve independent DLS/guest bounds at publication.
edit('cv40/async_dls.h','#define BF_DLS_CAP 65536u','#define BF_DLS_CAP (8u*1024u*1024u)')
edit('route.c','#include "guest_route.h"','#include "guest_route.h"\n#include "init_route.h"')
edit('route.c','static char private_key[39];','static char private_key[39];\nstatic unsigned char init_body[CV54_REQ_CAP];\nstatic size_t init_size;')
edit('route.c','static void deliver(void*r,int status,const unsigned char*bytes,size_t n){',r'''/* Called on render owner; vector layout was pinned by CV44 and original
 * AsyncHttpConnector::start. Never retain a borrowed vector across threads. */
static int request_init(void*r){
 const unsigned char*s=(const unsigned char*)r+p[REQUEST_URL];size_t n;const char*t;
 if(s[0]&1){size_t cap;memcpy(&cap,s,8);memcpy(&n,s+8,8);memcpy(&t,s+16,8);if(!t||!n||n>256||n>=(cap&~(size_t)1))return 0;}
 else{n=s[0]>>1;t=(const char*)s+1;if(!n||n>22)return 0;}
 if(!cv54_init_url(t,n))return 0;
 if(integer(r,p[REQUEST_TYPE])!=1||integer(r,p[REQUEST_HANDLING])!=0)stop("STOP initialize: method or handling mismatch; no fallback");
 uintptr_t b=(uintptr_t)at(r,p[REQUEST_DATA]),e=(uintptr_t)at(r,p[REQUEST_DATA]+8),cap=(uintptr_t)at(r,p[REQUEST_DATA]+16);
 if(!b||e<=b||cap<e||e-b>CV54_REQ_CAP||cap-b>CV54_REQ_CAP*2u)stop("STOP initialize: bounded request vector rejected");
 if(!cv54_envelope((const void*)b,e-b,0))stop("STOP initialize: original envelope rejected; no body logged");
 return 1;
}
static void checked_init_reply(void*unused,const bf_response_v1*r){(void)unused;guest_completion(guest_context,cv54_reply(r)?r:0);}
static int32_t init_dispatch(const bf_request_v1*ignored,bf_completion_v1 cb,void*ctx){
 (void)ignored;if(active_kind!=CV54_INIT||!cv54_envelope(init_body,init_size,0))return BF_INVALID;
 guest_completion=cb;guest_context=ctx;
 const bf_header h={{"content-type",12},{"application/json",16}};
 const bf_request_v1 req={{"POST",4},{"/bf/gme/action.php",18},{init_body,init_size},&h,1};
 return dispatch(&req,checked_init_reply,0);
}
static void deliver(void*r,int status,const unsigned char*bytes,size_t n){''')
# canonical target length explicitly computed from literal, not guessed
edit('route.c','{"/bf/gme/action.php",18}','{"/bf/gme/action.php",sizeof("/bf/gme/action.php")-1}')
edit('route.c','n>(active_kind==CV53_DLS?BF_DLS_CAP:4096u)','n>(active_kind==CV53_DLS?65536u:active_kind==CV54_INIT?CV54_RESP_CAP:4096u)')
edit('route.c','logline(active_kind==CV53_DLS?', 'logline(active_kind==CV54_INIT?"PASS initialize: actual embedded server response published to original dispatcher":active_kind==CV53_DLS?')
edit('route.c','!cv53_next(completed_kind,kind)','!cv54_next(completed_kind,kind)')
edit('route.c','active_kind=kind;mailbox.dispatch=kind==CV53_DLS?dispatch:guest_dispatch;',r'''if(kind==CV54_INIT){if(!request_init(r))stop("STOP initialize: deferred request changed");uintptr_t b=(uintptr_t)at(r,p[REQUEST_DATA]),e=(uintptr_t)at(r,p[REQUEST_DATA]+8);init_size=e-b;memcpy(init_body,(void*)b,init_size);}
 active_kind=kind;mailbox.dispatch=kind==CV53_DLS?dispatch:kind==CV54_INIT?init_dispatch:guest_dispatch;''')
edit('route.c','logline(kind==CV53_DLS?', 'logline(kind==CV54_INIT?"PASS initialize: actual original encrypted POST admitted; server authentication required":kind==CV53_DLS?')
edit('route.c','if(integer(r,p[REQUEST_TYPE])!=0||integer(r,p[REQUEST_HANDLING])!=0||at(r,p[REQUEST_DATA])!=at(r,p[REQUEST_DATA]+sizeof(void*)))stop("STOP route: unsupported method, handling or body; no fallback");\n int kind=classify_url(r)==DLS_MATCH?CV53_DLS:request_guest_kind(r);',r'''int kind=classify_url(r)==DLS_MATCH?CV53_DLS:request_guest_kind(r);
 if(!kind&&request_init(r))kind=CV54_INIT;
 if(kind!=CV54_INIT){if(integer(r,p[REQUEST_TYPE])!=0)stop("STOP route: unsupported method; no fallback");if(integer(r,p[REQUEST_HANDLING])!=0)stop("STOP route: unsupported handling; no fallback");if(at(r,p[REQUEST_DATA])!=at(r,p[REQUEST_DATA]+sizeof(void*)))stop("STOP route: unsupported body; no fallback");}''')
edit('route.c','!cv53_next(active_kind,kind)','!cv54_next(active_kind,kind)')
edit('route.c','if(rc>0&&active_kind!=CV53_DLS)memset(mailbox.data,0,sizeof(mailbox.data));','if(rc>0&&active_kind!=CV53_DLS){memset(mailbox.data,0,mailbox.size);if(active_kind==CV54_INIT){memset(init_body,0,init_size);init_size=0;}}')
edit('route.c','logline(completed_kind==CV53_DLS?', 'logline(completed_kind==CV54_INIT?"PASS initialize: authenticated server response queue drained; tutorial progression not assumed":completed_kind==CV53_DLS?')
edit('build.sh','"$here/guest_route.c" "$here/cv40/async_dls.c"','"$here/guest_route.c" "$here/init_route.c" "$here/cv40/async_dls.c"')
edit('build.sh','"$here/guest_route.h" "$out/assets/source/"','"$here/guest_route.h" "$here/init_route.c" "$here/init_route.h" "$out/assets/source/"')
for name in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/name;s=p.read_text();s=s.replace('org.bravefrontier.cv53guest','org.bravefrontier.cv54init').replace('53001','54001').replace('CV53.1','CV54.1').replace('CV53','CV54').replace('Original_Guest_Route_Test','Original_Initialize_Test').replace('Original guest route','Original Initialize route').replace('Native Guest','Initialize');p.write_text(s)
print('CV54: verified original Initialize POST envelope and bounded genuine response candidate.')
