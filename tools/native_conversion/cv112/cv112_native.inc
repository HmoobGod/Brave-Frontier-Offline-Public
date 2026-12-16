/* The already pinned original library contains the native ScriptEngine and
 * Cocos EGL viewport functions. Use them, not forged scene state or touch offsets. */
#include "cv112_policy.h"
static void (*cv112_original_process)(void*),(*cv112_set_skip)(void*,_Bool);
static _Bool (*cv112_get_skip)(void*),(*cv112_get_valid)(void*);
static void **cv112_script_instance;
static int cv112_skip_ready,cv112_view_ready,cv112_skip_reported;
static void *(*cv112_view)(void);
static void (*cv112_frame)(void*,float,float),(*cv112_design)(void*,float,float,int);
static void *cv112_view_vtable;
__attribute__((visibility("default"),noinline)) void cv112_process(void*) __asm__("_ZN12ScriptEngine7processEv");
void cv112_process(void *self){
 if(!cv112_original_process)stop("STOP CV112: original script processor unavailable");
 if(cv112_skip_ready&&self&&armed&&pthread_equal(mailbox.owner,pthread_self())&&self==*cv112_script_instance){
  if(cv112_skip_on(1,1,cv112_get_valid(self),cv112_get_skip(self))){
   cv112_set_skip(self,1);
   if(!cv112_skip_reported){cv112_skip_reported=1;logline("PASS CV112: native permitted script auto-skip enabled; original processor retained");}
  }
 }
 cv112_original_process(self);
}
static int cv112_at(void *address,uintptr_t off){return address&&((uintptr_t)address-(uintptr_t)game_base)==off;}
static int cv112_word(uintptr_t off,uint32_t expected){uint32_t actual;memcpy(&actual,(char*)game_base+off,sizeof(actual));return actual==expected;}
static int cv112_bind(const char *game){
 *(void**)(&cv112_original_process)=sym(game_handle,"_ZN12ScriptEngine7processEv",game_base);
 if(!cv112_original_process||(void*)cv112_original_process==(void*)cv112_process)return 0;
 *(void**)(&cv112_set_skip)=sym(game_handle,"_ZN12ScriptEngine11setAutoSkipEb",game_base);
 *(void**)(&cv112_get_skip)=sym(game_handle,"_ZN12ScriptEngine11getAutoSkipEv",game_base);
 *(void**)(&cv112_get_valid)=sym(game_handle,"_ZN12ScriptEngine16getAutoSkipValidEv",game_base);
 cv112_script_instance=sym(game_handle,"ScriptEngineInstance",game_base);
 cv112_skip_ready=cv112_at((void*)cv112_original_process,0xfc7018)&&cv112_at((void*)cv112_set_skip,0xfcfb84)&&cv112_at((void*)cv112_get_skip,0xfce754)&&cv112_at((void*)cv112_get_valid,0xfcea38)&&cv112_at(cv112_script_instance,0x28b0bc0)&&cv112_word(0xfc7068,0x3949a668u)&&cv112_word(0xfc7070,0x3949aa68u)&&cv112_word(0xfcfb84,0x12000028u)&&cv112_word(0xfcfb88,0x3909a808u)&&cv112_word(0xfce754,0x3949a800u)&&cv112_word(0xfcea38,0x3949a400u)&&cv49_bound_slot(game,"_ZN12ScriptEngine7processEv",game_base,(void*)cv112_process);
 logline(cv112_skip_ready?"PASS CV112: native script auto-skip profile and relocation bound":"NOTE CV112: native skip profile inactive; original processor retained");
 *(void**)(&cv112_view)=sym(game_handle,"_ZN7cocos2d9CCEGLView16sharedOpenGLViewEv",game_base);
 *(void**)(&cv112_frame)=sym(game_handle,"_ZN7cocos2d17CCEGLViewProtocol12setFrameSizeEff",game_base);
 *(void**)(&cv112_design)=sym(game_handle,"_ZN7cocos2d17CCEGLViewProtocol23setDesignResolutionSizeEff16ResolutionPolicy",game_base);
 cv112_view_vtable=sym(game_handle,"_ZTVN7cocos2d9CCEGLViewE",game_base);
 cv112_view_ready=cv112_at((void*)cv112_view,0x1f2b294)&&cv112_at((void*)cv112_frame,0x1f2aa04)&&cv112_at((void*)cv112_design,0x1f2a8f8)&&cv112_at(cv112_view_vtable,0x282bbf0)&&cv112_word(0x1f2aa2c,0x91004260u)&&cv112_word(0x1f2aa3c,0x9100c260u)&&cv112_word(0x1f2a924,0x2d450660u)&&cv112_word(0x1f2a928,0x2d490e62u)&&cv112_word(0x1f2a998,0xb900ee74u);
 logline(cv112_view_ready?"PASS CV112: native viewport profile bound":"NOTE CV112: native viewport profile inactive; original geometry retained");
 return 1;
}
static struct cv112_geometry cv112_read_geometry(const void *v){
 struct cv112_geometry g;const char *b=v;
 memcpy(&g.frame_w,b+0x28,4);memcpy(&g.frame_h,b+0x2c,4);
 memcpy(&g.design_w,b+0x48,4);memcpy(&g.design_h,b+0x4c,4);
 memcpy(&g.policy,b+0xec,4);return g;
}
JNIEXPORT jint JNICALL Java_org_bravefrontier_cv29adapter_NativeRoute_syncSurface(JNIEnv*e,jclass k,jint w,jint h){
 (void)e;(void)k;
 if(!cv112_view_ready||!armed||!pthread_equal(mailbox.owner,pthread_self())||__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||!cv112_dimension((float)w)||!cv112_dimension((float)h))return -1;
 void *view=cv112_view();if(!cv112_at(view,0x29ba618)||at(view,0)!=(char*)cv112_view_vtable+16)return -1;
 struct cv112_geometry g=cv112_read_geometry(view);
 int rc=cv112_resize(view,g,w,h,cv112_frame,cv112_design);
 if(rc==1){struct cv112_geometry next=cv112_read_geometry(view);if(next.frame_w!=(float)w||next.frame_h!=(float)h||next.design_w!=g.design_w||next.design_h!=g.design_h||next.policy!=g.policy){logline("NOTE CV112: native viewport readback differed; no further geometry changes");return -1;}}
 char msg[192];snprintf(msg,sizeof(msg),"%s CV112 surface: previous %.0fx%.0f EGL %dx%d design %.0fx%.0f policy %d",rc==1?"PASS synchronized":rc==0?"PASS matched":"NOTE retained",g.frame_w,g.frame_h,w,h,g.design_w,g.design_h,g.policy);logline(msg);
 return rc;
}
