#!/usr/bin/env python3
"""CV79: exact server error delivery with refusal-aware original sequencing."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv78/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
for n in ('error_route.h','error_envelope.inc'):(out/n).write_bytes((here/n).read_bytes())
edit('init_route.c','#include "gameplay_route.h"','#include "gameplay_route.h"\n#include "error_route.h"')
with (out/'init_route.c').open('a') as f:f.write('\n#include "error_envelope.inc"\n')
edit('route.c','#include "gameplay_route.h"','#include "gameplay_route.h"\n#include "error_route.h"')
edit('route.c','static int active_kind,completed_kind,deferred_kind,title_reported,time_seen,maintenance_seen,daily_seen;','static int active_kind,completed_kind,deferred_kind,title_reported,time_seen,maintenance_seen,daily_seen;\n/* Render-owner state, never changed from the server callback thread. */\nstatic int reply_outcome=CV79_OK;')
edit('route.c','cv57_game_reply(active_kind,r)?r:0','cv79_reply(active_kind,r)?r:0')
edit('route.c',' if(!empty_request_queue()||get_client()!=client||at(game_base,p[RESPONSE_QUEUE])!=queue.queue)stop("FAIL route: native queue lifetime changed");',''' if(cv57_game(active_kind)){
  bf_response_v1 check={status,{bytes,n},0,0};reply_outcome=cv79_reply(active_kind,&check);if(!reply_outcome)stop("FAIL route: invalid game response at delivery");
 }
 if(!empty_request_queue()||get_client()!=client||at(game_base,p[RESPONSE_QUEUE])!=queue.queue)stop("FAIL route: native queue lifetime changed");''')
# HTTP transport success is not gameplay success. Preserve actual HTTP 200 + body.
edit('route.c',' logline(active_kind>=CV57_FEATURE?game_msg(active_kind,1):',' if(cv57_game(active_kind)&&reply_outcome!=CV79_OK){logline("OBS game refusal: genuine embedded error published to original callback; no action success assumed");return;}\n logline(active_kind>=CV57_FEATURE?game_msg(active_kind,1):')
edit('route.c','!cv78_next(completed_kind,kind,time_seen,maintenance_seen,daily_seen)','!cv79_next(completed_kind,0,reply_outcome,time_seen,maintenance_seen,daily_seen,kind)')
# Do not clear refusal state for auxiliary requests until a subsequent game reply.
# For normal game submissions retain prior outcome until its actual reply is delivered.
edit('route.c','!cv78_next(cv63_aux(active_kind)?completed_kind:active_kind,kind,time_seen,maintenance_seen,daily_seen)','!cv79_next(completed_kind,cv63_aux(active_kind)?0:active_kind,reply_outcome,time_seen,maintenance_seen,daily_seen,kind)')
edit('route.c','if(!cv63_aux(active_kind))completed_kind=active_kind;','if(!cv63_aux(active_kind)&&reply_outcome==CV79_OK)completed_kind=active_kind;')
edit('route.c','logline(cv63_aux(active_kind)?game_msg(active_kind,2):','if(reply_outcome!=CV79_OK){logline("OBS game refusal: original queue drained; prior successful route retained");return;}logline(cv63_aux(active_kind)?game_msg(active_kind,2):')
edit('build.sh','"$here/gameplay_sequence.inc" "$out/assets/source/"','"$here/gameplay_sequence.inc" "$here/error_route.h" "$here/error_envelope.inc" "$out/assets/source/"')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text()
 for a,b in [('org.bravefrontier.cv78gameplay','org.bravefrontier.cv79errors'),('78001','79001'),('CV78','CV79')]:s=s.replace(a,b)
 p.write_text(s)
print('CV79 genuine error-only envelopes and refusal-aware sequencing; no automatic retry')
