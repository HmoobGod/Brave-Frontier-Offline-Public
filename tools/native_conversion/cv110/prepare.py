#!/usr/bin/env python3
"""CV110: admit six exact original progression requests to the existing pinned server."""
import pathlib, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]: subprocess.run([sys.executable,str(here.parent/'cv109/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
edit('reward_route.h','enum {CV104_DAILY_SPIN=57};','enum {CV104_DAILY_SPIN=57};\nenum {CV110_SELECTOR=58,CV110_MERIT_TRADE,CV110_MERIT_ACCEPT,CV110_MERIT_DELIVER,CV110_BRAVE_INFO,CV110_BRAVE_CLAIM};')
p=out/'reward_routes.inc';s=p.read_text();assert 'CV110_SELECTOR' not in s;p.write_text(s+'''\n/* Exact native V26 IDs and URL getters; all costs and mutations belong to pinned server. */
CV78_ROUTE(CV110_SELECTOR,"k57TdKDj","","UnitSelectorGachaTicket")
CV78_ROUTE(CV110_MERIT_TRADE,"m9LiF6P2","YP2q9DXF","AchievementTrade")
CV78_ROUTE(CV110_MERIT_ACCEPT,"dx5qvm7L","9JLAI1k2","AchievementAccept")
CV78_ROUTE(CV110_MERIT_DELIVER,"vsaXI4M0","H2guKY1A","AchievementDeliver")
CV78_ROUTE(CV110_BRAVE_INFO,"m7g0Ekb5","action","DailyTaskUserInfo")
CV78_ROUTE(CV110_BRAVE_CLAIM,"oP3bn47e","action","DailyTaskClaimReward")
''')
edit('gameplay_sequence.inc','||k==CV104_DAILY_SPIN;}','||k==CV104_DAILY_SPIN||(k>=CV110_SELECTOR&&k<=CV110_BRAVE_CLAIM);}')
edit('gameplay_sequence.inc',' if(b==CV78_GACHA_ACTION)return a==CV78_GACHA_LIST||a==CV78_GACHA_ACTION;',''' /* Only actual player requests; selector follows native summon context, merit
  * actions follow achievement context, BP claim follows its catalogue. */
 if(b==CV110_SELECTOR)return a==CV78_GACHA_LIST||a==CV78_GACHA_ACTION||a==CV110_SELECTOR;
 if(b>=CV110_MERIT_TRADE&&b<=CV110_MERIT_DELIVER)return a==CV88_ACHIEVEMENT_INFO||a==CV88_ACHIEVEMENT_REWARD||(a>=CV110_MERIT_TRADE&&a<=CV110_MERIT_DELIVER);
 if(b==CV110_BRAVE_CLAIM)return a==CV110_BRAVE_INFO||a==CV110_BRAVE_CLAIM;
 if(b==CV78_GACHA_ACTION)return a==CV78_GACHA_LIST||a==CV78_GACHA_ACTION||a==CV110_SELECTOR;''')
edit('route.c','if(kind>=CV78_AREA&&kind<=CV88_ACHIEVEMENT_REWARD)return phase==0?','if((kind>=CV78_AREA&&kind<=CV88_ACHIEVEMENT_REWARD)||(kind>=CV110_SELECTOR&&kind<=CV110_BRAVE_CLAIM))return phase==0?')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text();assert 'CV109' in s;p.write_text(s.replace('CV109','CV110').replace('109001','110001'))
print('CV110 six exact routes; original server, all old bounds and lifecycle retained')
