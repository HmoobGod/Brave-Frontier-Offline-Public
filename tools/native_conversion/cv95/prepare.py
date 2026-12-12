#!/usr/bin/env python3
"""CV95: returning login auxiliary requests, preserving original route guards."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv92/prepare.py'),str(out)],check=True)
def edit(n,a,b):
    p=out/n;s=p.read_text()
    if s.count(a)!=1:raise ValueError((n,a,s.count(a)))
    p.write_text(s.replace(a,b))
edit('init_route.c',' if(cv67_next(a,b,t,m,d))return 1;\n if(b==CV68_MISSION_START)', ''' if(cv67_next(a,b,t,m,d))return 1;
 /* Returning LoginScene fetches friends before maintenance and daily-list
  * checks. These auxiliary requests do not advance completed_kind. The
  * original scene update may also request server time after account refresh.
  * Keep the same one-shot flags, exact URL/body and genuine reply checks. */
 if(b==CV58_TIME&&(a==CV64_USER||a==CV68_FRIEND)&&!t)return 1;
 if(b==CV59_MAINTENANCE&&a==CV68_FRIEND&&!m)return 1;
 if(b==CV63_DAILY&&a==CV68_FRIEND&&m&&!d)return 1;
 if(b==CV68_MISSION_START)''')
edit('route.c','static void submit_request(void*c,void*r,int kind,int already_retained){\n if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||!cv79_next(completed_kind,0,reply_outcome,time_seen,maintenance_seen,daily_seen,kind)||admitted||mailbox.busy||!c||!r||get_client()!=c)stop("STOP route: sequencing or ownership rejected");','''/* Only classified internal enum values and boolean flags; no request bytes. */
static void cv95_sequence_stop(int kind,int active){
 char line[192];snprintf(line,sizeof(line),"STOP route: sequence rejected prior=%d active=%d next=%d outcome=%d time=%d maintenance=%d daily=%d",completed_kind,active,kind,reply_outcome,!!time_seen,!!maintenance_seen,!!daily_seen);stop(line);
}
static void submit_request(void*c,void*r,int kind,int already_retained){
 if(__atomic_load_n(&closing,__ATOMIC_ACQUIRE))stop("STOP route: client closing");
 if(!cv79_next(completed_kind,0,reply_outcome,time_seen,maintenance_seen,daily_seen,kind))cv95_sequence_stop(kind,0);
 if(admitted)stop("STOP route: prior admission still active");
 if(mailbox.busy)stop("STOP route: mailbox still busy");
 if(!c||!r||get_client()!=c)stop("STOP route: request ownership rejected");''')
edit('route.c','if(admitted){if(__atomic_load_n(&published,__ATOMIC_ACQUIRE)!=1||!cv79_next(completed_kind,cv63_aux(active_kind)?0:active_kind,reply_outcome,time_seen,maintenance_seen,daily_seen,kind))stop("STOP route: overlapping or unordered original request");','if(admitted){if(__atomic_load_n(&published,__ATOMIC_ACQUIRE)!=1)stop("STOP route: overlapping unpublished original request");if(!cv79_next(completed_kind,cv63_aux(active_kind)?0:active_kind,reply_outcome,time_seen,maintenance_seen,daily_seen,kind))cv95_sequence_stop(kind,active_kind);')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p=out/n;s=p.read_text()
    for a,b in [('org.bravefrontier.cv92assets','org.bravefrontier.cv95return'),('92001','95001'),('CV92','CV95')]:s=s.replace(a,b)
    p.write_text(s)
print('CV95: bounded returning-login auxiliary routes; original client and response guards retained')
