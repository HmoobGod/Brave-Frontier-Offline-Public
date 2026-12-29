#!/usr/bin/env python3
"""CV123: connect the Survey Office, Town and friend requests to the embedded server."""
import pathlib
import subprocess
import sys
here = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]).resolve()
subprocess.run([sys.executable, str(here.parent / "cv122/prepare.py"), str(out), sys.argv[2]], check=True)

def edit(name, old, new):
    p = out / name
    s = p.read_text()
    assert s.count(old) == 1, (name, old, s.count(old))
    p.write_text(s.replace(old, new))

# Menu requests the pinned server already answers. The server alone owns any change;
# like the CV111 queries they never advance the completed request.
edit("reward_route.h", "enum {CV122_EVENT_TOKEN=77};",
     "enum {CV122_EVENT_TOKEN=77};\nenum {CV123_CHALLENGE_BASE=78,CV123_CHALLENGE_USER_INFO,CV123_CHALLENGE_RANKING,CV123_CHALLENGE_RANK_REWARD,CV123_CHRONOLOGY,CV123_NOTICE_LIST,CV123_NOTICE_READ_UPDATE,CV123_BANNER_CLICK,CV123_USER_GEM_SHARD_INFO,CV123_USER_SUMMONER_INFO_EDIT,CV123_MYSTERY_BOX_LIST,CV123_MYSTERY_BOX_CLAIM,CV123_EVENT_EXCHANGE_INFO,CV123_EVENT_EXCHANGE_PURCHASE,CV123_FRIEND_SEARCH,CV123_FRIEND_RANDOM_SEARCH,CV123_FRIEND_DELETE,CV123_FRIEND_APPLY,CV123_FRIEND_GET_AGREE,CV123_FRIEND_AGREE,CV123_FRIEND_REFUSE,CV123_FRIEND_FAVORITE};")
p = out / "reward_routes.inc"
p.write_text(p.read_text() + (here / "routes.inc").read_text())
edit("gameplay_sequence.inc", "||k==CV122_EVENT_TOKEN;}",
     "||k==CV122_EVENT_TOKEN||(k>=CV123_CHALLENGE_BASE&&k<=CV123_FRIEND_FAVORITE);}")
edit("route.c", "||kind==CV122_EVENT_TOKEN)return phase==0?",
     "||kind==CV122_EVENT_TOKEN||(kind>=CV123_CHALLENGE_BASE&&kind<=CV123_FRIEND_FAVORITE))return phase==0?")

# Parade Garden asks for UpdateInfoLight again right after UpdateInfoLight: a read-only
# refresh. Allowed at the send gate only, so the inherited sequence rules stay unchanged.
edit("route.c", "if(!cv99_next(completed_kind,0,",
     "if(!(kind==CV64_LIGHT&&completed_kind==CV64_LIGHT)&&!cv99_next(completed_kind,0,")
edit("route.c", "if(!cv99_next(completed_kind,cv99_aux(active_kind)?0:active_kind,",
     "if(!(kind==CV64_LIGHT&&(active_kind?active_kind:completed_kind)==CV64_LIGHT)&&!cv99_next(completed_kind,cv99_aux(active_kind)?0:active_kind,")

for name in ("AndroidManifest.xml", "MainActivity.java", "WorkerEntry.java", "build.sh"):
    p = out / name
    s = p.read_text()
    assert "CV122" in s, name
    p.write_text(s.replace("CV122", "CV123").replace("122001", "123001"))
print("CV123 client generated")
