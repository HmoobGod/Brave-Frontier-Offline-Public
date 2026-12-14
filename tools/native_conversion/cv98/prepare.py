#!/usr/bin/env python3
"""CV98: legitimate network-state inspection, still no INTERNET or remote fallback."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv95/prepare.py'),str(out)],check=True)
def edit(n,a,b):
    p=out/n;s=p.read_text()
    if s.count(a)!=1:raise ValueError((n,a,s.count(a)))
    p.write_text(s.replace(a,b))
edit('AndroidManifest.xml','    <uses-sdk android:minSdkVersion="33" android:targetSdkVersion="30"/>','    <uses-sdk android:minSdkVersion="33" android:targetSdkVersion="30"/>\n    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>')
edit('build.sh',"""! grep -q 'uses-permission' "$out/delivery/permissions.txt" """.rstrip(),"""test "$(grep '^uses-permission' "$out/delivery/permissions.txt")" = "uses-permission: name='android.permission.ACCESS_NETWORK_STATE'" """.rstrip())
edit('PrivateInputs.java','        check(c.checkSelfPermission(android.Manifest.permission.INTERNET)!=PackageManager.PERMISSION_GRANTED,"INTERNET permission unexpectedly granted");','        check(c.checkSelfPermission(android.Manifest.permission.INTERNET)!=PackageManager.PERMISSION_GRANTED,"INTERNET permission unexpectedly granted");\n        check(c.checkSelfPermission(android.Manifest.permission.ACCESS_NETWORK_STATE)==PackageManager.PERMISSION_GRANTED,"network-state inspection permission missing");')
edit('startup_get.h','const char*cv59_rejection(const char*,size_t);','const char*cv59_rejection(const char*,size_t);\nconst char*cv98_get_hint(const char*,size_t);')
edit('init_route.c','const char*cv59_rejection(const char*s,size_t n){', '''/* Fixed original literal names only. Never copy URL, query, or identity.
 * This observation does not admit any request or change a response. */
const char*cv98_get_hint(const char*s,size_t n){
 if(!s||!n||n>8192)return 0;
 const char*origins[]={"https://bf-offline.invalid","http://bf-offline.invalid"};
 size_t off=0;for(unsigned i=0;i<2;i++){size_t z=strlen(origins[i]);if(n>z&&!memcmp(s,origins[i],z)&&s[z]=='/'){off=z;break;}}
 if(!off)return 0;
 const char*paths[]={"/bf/gme/languageCheck.php","/bf/gme/action/Daily_login.php","/bf/gme/action/Do_reward_act_ne.php","/bf/gme/action.php","/bf/gme/action_apple.php","/bf/gme/action_fb.php","/bf/gme/action_fblist.php","/bf/pusher/pres-auth.php"};
 const char*labels[]={"OBS rejected GET literal: languageCheck","OBS rejected GET literal: Daily_login","OBS rejected GET literal: Do_reward_act_ne","OBS rejected GET literal: action","OBS rejected GET literal: action_apple","OBS rejected GET literal: action_fb","OBS rejected GET literal: action_fblist","OBS rejected GET literal: pres-auth"};
 for(unsigned i=0;i<sizeof(paths)/sizeof(*paths);i++){size_t z=strlen(paths[i]);if(n-off>=z&&!memcmp(s+off,paths[i],z)&&(n-off==z||s[off+z]=='?'))return labels[i];}
 return 0;
}
const char*cv59_rejection(const char*s,size_t n){''')
edit('route.c','return cv59_rejection(t,n);}','const char*hint=cv98_get_hint(t,n);if(hint)logline(hint);return cv59_rejection(t,n);}')
edit('route.c',' if(!kind)stop(request_rejection(r));',''' if(!kind){
  Dl_info ci;void*selector=at(r,p[REQUEST_SELECTOR]);
  if(selector&&dladdr(selector,&ci)&&ci.dli_fbase==game_base){
   char line[128];snprintf(line,sizeof(line),"OBS rejected GET: original callback offset=0x%llx prior=%d",(unsigned long long)((uintptr_t)selector-(uintptr_t)game_base),completed_kind);logline(line);
  }
  stop(request_rejection(r));
 }''')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p=out/n;s=p.read_text()
    for a,b in [('org.bravefrontier.cv95return','org.bravefrontier.cv98network'),('95001','98001'),('CV95','CV98')]:s=s.replace(a,b)
    p.write_text(s)
print('CV98: network-state inspection only; no INTERNET; unknown GET still rejected')
