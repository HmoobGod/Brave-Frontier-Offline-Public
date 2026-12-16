#!/usr/bin/env python3
"""CV108: bounded genuine large achievement response transport; retain every other cap."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv107/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
edit('init_route.h','#define CV54_RESP_CAP (8u*1024u*1024u)','#define CV54_RESP_CAP (8u*1024u*1024u)\n#define CV108_ACHIEVEMENT_RESP_CAP (16u*1024u*1024u)\nsize_t cv108_response_cap(int kind);')
edit('init_route.c','static int cv57_envelope_id(','''/* The pinned original achievement master catalogue can exceed 8 MiB on wire.
 * Only the exact read-only request ID is eligible for the larger bound. */
static size_t cv108_id_cap(const char*id){return id&&!strcmp(id,"YPBU7MD8")?CV108_ACHIEVEMENT_RESP_CAP:CV54_RESP_CAP;}
static int cv57_envelope_id(''')
edit('init_route.c','response?CV54_RESP_CAP:CV54_REQ_CAP','response?cv108_id_cap(id):CV54_REQ_CAP')
edit('init_route.c','int cv57_game(int kind){return cv57_id(kind)!=0;}','int cv57_game(int kind){return cv57_id(kind)!=0;}\nsize_t cv108_response_cap(int kind){return cv108_id_cap(cv57_id(kind));}')
edit('error_envelope.inc','r->body.size>CV54_RESP_CAP','r->body.size>cv108_response_cap(kind)')
edit('cv40/async_dls.h','#define BF_DLS_CAP (8u*1024u*1024u)','#define BF_DLS_CAP (16u*1024u*1024u) /* physical mailbox ceiling; route-specific bounds checked before copy */')
edit('route.c','static void checked_init_reply(void*unused,const bf_response_v1*r){(void)unused;guest_completion(guest_context,cv79_reply(active_kind,r)?r:0);}','''static void checked_init_reply(void*unused,const bf_response_v1*r){
 (void)unused;int outcome=cv79_reply(active_kind,r);
 if(active_kind==CV88_ACHIEVEMENT_INFO){
  char line[192];snprintf(line,sizeof(line),"OBS achievement response: status=%d bytes=%zu cap=%zu outcome=%d",r?r->status:0,r?r->body.size:0,cv108_response_cap(active_kind),outcome);logline(line);
 }
 guest_completion(guest_context,outcome?r:0);
}''')
edit('route.c','cv57_game(active_kind)?CV54_RESP_CAP:4096u','cv57_game(active_kind)?cv108_response_cap(active_kind):4096u')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text().replace('107001','108001').replace('CV107','CV108');p.write_text(s)
# Clarify the persistent identity and remove first-install wording from the upgrade UI.
p=out/'MainActivity.java';s=p.read_text().replace('Keep your previous installation and saves; this is a new app identity.','Keep this application installed when updating; existing resources and saves stay in the same app identity.');p.write_text(s)
print('CV108: read-only achievement response cap 16 MiB; all other protocol bounds retained')
