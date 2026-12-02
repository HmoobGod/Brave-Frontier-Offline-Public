#!/usr/bin/env python3
"""CV57: enable genuine native tutorial skip feature and route original onboarding actions."""
import pathlib,shutil,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv56/prepare.py'),str(out)],check=True)
def edit(name,old,new):
 p=out/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
for n in ('TutorialDefaults.java','tutorial_route.h'):shutil.copyfile(here/n,out/n)
edit('LocalData.java','check(seen.size()==COUNT&&total==UNPACKED,"coverage mismatch");','check(seen.size()==COUNT&&total==UNPACKED,"coverage mismatch");\n            TutorialDefaults.stage(temp);')
edit('LocalData.java','"pack marker mismatch");','"pack marker mismatch");\n        TutorialDefaults.verify(root);')
edit('WorkerEntry.java','LocalData.requireFresh(this);','LocalData.requireFresh(this);')
edit('WorkerEntry.java','log("PASS: exact original client initializer before embedded worker");','log("PASS: exact original client initializer before embedded worker");\n            log("PASS tutorial: verified private server tutorial_skip enabled; original account creation and consent unchanged");')
edit('init_route.c','#include <string.h>','#include <string.h>\n#include <stdio.h>')
edit('init_route.c','static int header(struct cursor*c,int response)','static int header(struct cursor*c,int response,const char*id)')
edit('init_route.c','eq(v,vn,"MfZyu1q9")','eq(v,vn,id)')
edit('init_route.c','int cv54_envelope(const void*p,size_t n,int response)','static int cv57_envelope_id(const void*p,size_t n,int response,const char*id)')
edit('init_route.c','header(&c,response)','header(&c,response,id)')
edit('init_route.c','int cv54_reply(const bf_response_v1*r)','int cv54_envelope(const void*p,size_t n,int response){return cv57_envelope_id(p,n,response,"MfZyu1q9");}\nint cv54_reply(const bf_response_v1*r)')
p=out/'init_route.c';p.write_text(p.read_text()+'\n'+(here/'tutorial_route.inc').read_text())
edit('route.c','#include "init_route.h"','#include "init_route.h"\n#include "tutorial_route.h"')
edit('route.c','static int request_init(void*r){','static int request_game(void*r){')
edit('route.c','if(!cv54_init_url(t,n))return 0;','if(integer(r,p[REQUEST_TYPE])!=1)return 0;')
edit('route.c','if(!cv54_envelope((const void*)b,e-b,0))stop("STOP initialize: original envelope rejected; no body logged");\n return 1;','return cv57_game_kind(t,n,(const void*)b,e-b);')
edit('route.c','static void checked_init_reply(void*unused,const bf_response_v1*r){(void)unused;guest_completion(guest_context,cv54_reply(r)?r:0);}', '''static void checked_init_reply(void*unused,const bf_response_v1*r){(void)unused;guest_completion(guest_context,cv57_game_reply(active_kind,r)?r:0);}
static int request_feature(void*r){const unsigned char*s=(const unsigned char*)r+p[REQUEST_URL];size_t n;const char*t;if(s[0]&1){size_t cap;memcpy(&cap,s,8);memcpy(&n,s+8,8);memcpy(&t,s+16,8);if(!t||!n||n>256||n>=(cap&~(size_t)1))return 0;}else{n=s[0]>>1;t=(const char*)s+1;if(!n||n>22)return 0;}return cv57_feature_url(t,n);}
static void checked_feature_reply(void*unused,const bf_response_v1*r){(void)unused;guest_completion(guest_context,cv57_feature_reply(r)?r:0);}
static int32_t feature_dispatch(const bf_request_v1*ignored,bf_completion_v1 cb,void*ctx){(void)ignored;if(active_kind!=CV57_FEATURE)return BF_INVALID;guest_completion=cb;guest_context=ctx;const bf_request_v1 req={{"GET",3},{"/bf/gme/featureCheck.php",sizeof("/bf/gme/featureCheck.php")-1},{0,0},0,0};return dispatch(&req,checked_feature_reply,0);}
static const char*game_msg(int kind,int phase){if(kind==CV57_FEATURE)return phase==0?"PASS tutorial: original feature GET admitted":phase==1?"PASS tutorial: actual embedded feature response with tutorial_skip=1 published":"PASS tutorial: original feature response queue drained; skip choice not assumed";return phase==0?"PASS tutorial: original onboarding POST admitted":phase==1?"PASS tutorial: actual embedded onboarding response published":"PASS tutorial: original onboarding response queue drained; Home not assumed";}''')
# Existing fixture calls init_dispatch directly, so preserve validation of the stored body.
edit('route.c','if(active_kind!=CV54_INIT||!cv54_envelope(init_body,init_size,0))return BF_INVALID;','if(!cv57_game(active_kind)||cv57_game_kind("https://bf-offline.invalid/bf/gme/action.php",sizeof("https://bf-offline.invalid/bf/gme/action.php")-1,init_body,init_size)!=active_kind)return BF_INVALID;')
edit('route.c','active_kind==CV54_INIT?CV54_RESP_CAP:4096u','cv57_game(active_kind)?CV54_RESP_CAP:4096u')
edit('route.c','logline(active_kind==CV54_INIT?"PASS initialize: actual embedded server response published to original dispatcher"','logline(active_kind>=CV57_FEATURE?game_msg(active_kind,1):active_kind==CV54_INIT?"PASS initialize: actual embedded server response published to original dispatcher"')
edit('route.c','!cv54_next(completed_kind,kind)','!cv57_next(completed_kind,kind)')
edit('route.c','if(kind==CV54_INIT){if(!request_init(r))','if(cv57_game(kind)){if(request_game(r)!=kind)')
edit('route.c','kind==CV54_INIT?init_dispatch:guest_dispatch','cv57_game(kind)?init_dispatch:kind==CV57_FEATURE?feature_dispatch:guest_dispatch')
edit('route.c','logline(kind==CV54_INIT?"PASS initialize: actual original encrypted POST admitted; server authentication required"','logline(kind>=CV57_FEATURE?game_msg(kind,0):kind==CV54_INIT?"PASS initialize: actual original encrypted POST admitted; server authentication required"')
edit('route.c','if(!kind&&request_init(r))kind=CV54_INIT;','if(!kind&&request_feature(r))kind=CV57_FEATURE;\n if(!kind)kind=request_game(r);')
edit('route.c','if(kind!=CV54_INIT){','if(!cv57_game(kind)){')
edit('route.c','!cv54_next(active_kind,kind)','!cv57_next(active_kind,kind)')
edit('route.c','if(active_kind==CV54_INIT){memset(init_body','if(cv57_game(active_kind)){memset(init_body')
edit('route.c','logline(completed_kind==CV54_INIT?','logline(completed_kind>=CV57_FEATURE?game_msg(completed_kind,2):completed_kind==CV54_INIT?')
edit('build.sh','"$here/init_route.h" "$out/assets/source/"','"$here/init_route.h" "$here/tutorial_route.h" "$out/assets/source/"')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text();s=s.replace('org.bravefrontier.cv56mst','org.bravefrontier.cv57tutorial').replace('56001','57001').replace('CV56.1','CV57.1').replace('CV56','CV57').replace('Original_CDN_MST_Test','Original_Tutorial_Skip_Test').replace('Original CDN MST delivery','Original tutorial skip').replace('Independent CDN MST','Independent tutorial skip');p.write_text(s)
print('CV57: genuine server feature switch and original onboarding routes; no tutorial completion fabricated.')
