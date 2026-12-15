#!/usr/bin/env python3
"""CV103: explicit offline presentation profile, unchanged original payloads and gameplay."""
import pathlib,subprocess,sys,shutil
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:
    subprocess.run([sys.executable,str(here.parent/'cv101/prepare.py'),str(out)],check=True)
def edit(n,a,b):
    p=out/n;s=p.read_text()
    if s.count(a)!=1:raise ValueError((n,a,s.count(a)))
    p.write_text(s.replace(a,b))
for n in ('banner_policy.h','OfflineArtworkProfile.java'):shutil.copyfile(here/n,out/n)
# Apply only to the private unpublished staging tree. The embedded original pack and
# all client MST bytes are retained. Never alter an existing save or staged baseline.
edit('LocalData.java','            TutorialDefaults.stage(temp);','            TutorialDefaults.stage(temp);\n            OfflineArtworkProfile.stage(temp);')
edit('LocalData.java','        TutorialDefaults.verify(root);','        TutorialDefaults.verify(root);\n        OfflineArtworkProfile.verify(root);')
edit('route.c','#include "quest_route.h"','#include "quest_route.h"\n#include "banner_policy.h"')
edit('route.c','static int empty_request_queue(void){','''/* V26's sole addObject call originates at BannerInfoMstResponse::readParam.
 * Both native LoginScene::createDownloadCheckList and HomeScene2::downloadFiles
 * enumerate this list. Omit only the exact unavailable web-only promotion rows.
 * Original autorelease is preserved; no added retain, no synthetic file or callback.
 * V25 and unexpected callers keep the original implementation. */
static void(*cv103_original_banner_add)(void*,void*);
static void*(*cv103_original_autorelease)(void*);
static void*cv103_banner_vtable;
static int cv103_banner_ready;
__attribute__((visibility("default"),noinline)) void cv103_banner_add(void*,void*) __asm__("_ZN17BannerInfoMstList9addObjectEP13BannerInfoMst");
void cv103_banner_add(void*list,void*obj){
 if(!cv103_original_banner_add)stop("STOP offline artwork: original banner binding unavailable");
 if(cv103_banner_ready&&list&&obj&&at(obj,0)==(char*)cv103_banner_vtable+16&&
    __builtin_extract_return_addr(__builtin_return_address(0))==(char*)game_base+0x13ce478){
  const char *id,*img,*url;size_t ni,nm,nu;
  if(cv103_str(obj,0x18,&id,&ni)&&cv103_str(obj,0x80,&img,&nm)&&cv103_str(obj,0x68,&url,&nu)&&cv103_banner_omit(id,ni,img,nm,url,nu)){
   (void)cv103_original_autorelease(obj);logline("PASS offline artwork: historical web-only banner omitted from original list");return;
  }
 }
 cv103_original_banner_add(list,obj);
}
static int empty_request_queue(void){''')
edit('route.c',' #undef G\n #undef R',''' /* Exact V26 addresses, original object vtable, and ordinary ELF linker binding.
  * No memory patching; if the profile does not match, retain original behavior. */
 G(cv103_original_banner_add,"_ZN17BannerInfoMstList9addObjectEP13BannerInfoMst");
 G(cv103_original_autorelease,"_ZN7cocos2d8CCObject11autoreleaseEv");
 G(cv103_banner_vtable,"_ZTV13BannerInfoMst");
 if((void*)cv103_original_banner_add==(void*)cv103_banner_add)return 12;
 if((void*)cv103_original_banner_add==(char*)game_base+0x130cae8&&
    (void*)cv103_original_autorelease==(char*)game_base+0x1f01fac&&
    cv103_banner_vtable==(char*)game_base+0x27351d0&&
    cv49_bound_slot(game,"_ZN17BannerInfoMstList9addObjectEP13BannerInfoMst",game_base,(void*)cv103_banner_add)){
  uint32_t instruction;memcpy(&instruction,(char*)game_base+0x13ce474,4);
  if(instruction==0x97e2c917u)cv103_banner_ready=1;
 }
 logline(cv103_banner_ready?"PASS offline artwork: exact V26 native banner-list profile bound":"NOTE offline artwork: native banner profile inactive; original list retained");
 #undef G
 #undef R''')
edit('build.sh','"$here/route.c" "$here/capacity.c" "$here/capacity.h"','"$here/route.c" "$here/banner_policy.h" "$here/capacity.c" "$here/capacity.h"')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
    p=out/n;s=p.read_text()
    for a,b in [('org.bravefrontier.cv101time','org.bravefrontier.cv103artwork'),('101001','103001'),('CV101','CV103')]:s=s.replace(a,b)
    p.write_text(s)
print('CV103: original resources intact; isolated offline banner and summon artwork profile')
