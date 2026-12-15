#!/usr/bin/env python3
"""CV104: route original DailyLogin spin to the pinned authenticated server."""
import pathlib, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable, str(here.parent/'cv103/prepare.py'), str(out)], check=True)
def edit(name, old, new):
    p = out/name
    s = p.read_text()
    if s.count(old) != 1:
        raise ValueError((name, old, s.count(old)))
    p.write_text(s.replace(old,new))
# Exact V26 getRequestID is 4aClzokO; getUrl returns the empty string.
# The canonical action.php route is sufficient; no symbolic URL is guessed.
# Kind 56 is already reserved for the auxiliary account update GET.
edit('reward_route.h', 'CV88_ACHIEVEMENT_REWARD};', 'CV88_ACHIEVEMENT_REWARD};\nenum {CV104_DAILY_SPIN=57};')
p = out/'reward_routes.inc'
with p.open('a') as f:
    f.write('\n/* Original encrypted spin request, not CV63 legacy login list. */\nCV78_ROUTE(CV104_DAILY_SPIN,"4aClzokO","","DailyLogin")\n')
edit('gameplay_sequence.inc', 'k<=CV88_ACHIEVEMENT_REWARD);', 'k<=CV88_ACHIEVEMENT_REWARD)||k==CV104_DAILY_SPIN;')
edit('gameplay_sequence.inc', ' if(cv68_next(a,b,t,m,d))return 1;', ''' /* Native Home can open the wheel, but only its original spin request
  * may reach the transactional handler. Never create a request here. */
 if(b==CV104_DAILY_SPIN)return (a>=CV67_HOME&&a<=CV67_CAMPAIGN)||cv78_menu(a);
 if(cv68_next(a,b,t,m,d))return 1;''')
edit('route.c', ' if(kind>=CV78_AREA&&kind<=CV88_ACHIEVEMENT_REWARD)', ''' if(kind==CV104_DAILY_SPIN)return phase==0?"PASS daily spin: original authenticated POST admitted":phase==1?"PASS daily spin: genuine embedded response published":"PASS daily spin: original response queue drained; reward result not assumed";
 if(kind>=CV78_AREA&&kind<=CV88_ACHIEVEMENT_REWARD)''')
for name in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p = out/name
    s = p.read_text()
    for a,b in [('org.bravefrontier.cv103artwork','org.bravefrontier.cv104daily'),('103001','104001'),('CV103','CV104')]:
        s = s.replace(a,b)
    p.write_text(s)
print('CV104: original authenticated DailyLogin POST; unchanged server transaction and callbacks')
