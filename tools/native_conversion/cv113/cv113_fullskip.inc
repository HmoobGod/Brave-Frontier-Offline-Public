/* Use the V26 original AdventureSystem full-skip interpreter. It advances the
 * actual script with its own parameter/branch callbacks, cleanup and completion.
 * No synthetic scene flags, MissionEnd, rewards or user touches. */
#include "cv113_policy.h"
static void (*cv113_set_full)(void*,_Bool);
static _Bool (*cv113_get_full)(void*),(*cv113_started)(void*),(*cv113_tutorial)(void*);
static int (*cv113_status)(void*);
static void *(*cv113_user)(void);
static int cv113_ready,cv113_logged;
static int cv113_bind(const char *game){
 *(void**)(&cv113_set_full)=sym(game_handle,"_ZN15AdventureSystem11setFullSkipEb",game_base);
 *(void**)(&cv113_get_full)=sym(game_handle,"_ZN15AdventureSystem11getFullSkipEv",game_base);
 *(void**)(&cv113_started)=sym(game_handle,"_ZN12ScriptEngine11getStartFlgEv",game_base);
 *(void**)(&cv113_status)=sym(game_handle,"_ZN15AdventureSystem6statusEv",game_base);
 *(void**)(&cv113_user)=sym(game_handle,"_ZN8UserInfo6sharedEv",game_base);
 *(void**)(&cv113_tutorial)=sym(game_handle,"_ZN8UserInfo13isTutoPlayingEv",game_base);
 cv113_ready=cv112_at((void*)cv112_original_process,0xfc7018)&&cv112_at(cv112_script_instance,0x28b0bc0)&&
  cv112_at((void*)cv113_set_full,0xfd9dfc)&&cv112_at((void*)cv113_get_full,0xfd9e10)&&cv112_at((void*)cv113_started,0xfcf340)&&
  cv112_at((void*)cv113_status,0xfd3ff4)&&cv112_at((void*)cv113_user,0x1295158)&&cv112_at((void*)cv113_tutorial,0x1295afc)&&
  cv112_word(0xfd9dfc,0x12000028u)&&cv112_word(0xfd9e00,0x3902e008u)&&cv112_word(0xfd9e08,0xb900981fu)&&
  cv112_word(0xfd9e10,0x3942e000u)&&cv112_word(0xfcf340,0x39456800u)&&cv112_word(0xfd3ff4,0xb9401800u)&&
  cv112_word(0xfc7050,0xf940b008u)&&cv112_word(0xfd6c08,0xb9401e60u)&&cv112_word(0xfd6c94,0x3942e269u)&&
  cv112_word(0xfc74cc,0x97f14cc9u)&&cv112_word(0xfc74d0,0x37000e00u)&&
  cv112_word(0x17f35a0,0x97d121f8u)&&cv112_word(0x17d579c,0x97d19979u)&&cv112_word(0x1836b28,0x97d01496u)&&
  cv112_word(0x185e7d8,0x97cf756au)&&cv112_word(0x1856664,0x97cf95c7u)&&cv112_word(0x1645ec8,0x97d7d7aeu)&&
  cv112_word(0x17d1fd0,0x97d1a76cu)&&cv112_word(0x17d111c,0x97d1ab19u)&&cv112_word(0x1826c20,0x97d05458u)&&
  cv49_bound_slot(game,"_ZN12ScriptEngine7processEv",game_base,(void*)cv112_process);
 logline(cv113_ready?"PASS CV113: exact native full-skip profile and nine story call sites bound":"NOTE CV113: story full-skip profile inactive; original processor retained");
 return 1;
}
static void cv113_before_process(void *self,void *caller){
 if(!cv113_ready||!self||!armed||!pthread_equal(mailbox.owner,pthread_self())||__atomic_load_n(&closing,__ATOMIC_ACQUIRE)||self!=*cv112_script_instance)return;
 uintptr_t pc=(uintptr_t)caller-(uintptr_t)game_base;
 if(!cv113_story_site(pc)||!cv113_started(self))return;
 void *adv=at(self,0x160);if(!adv)return;
 int status=cv113_status(adv),position;memcpy(&position,(char*)adv+0x1c,sizeof(position));
 if(status!=1||position!=0||cv113_get_full(adv))return;
 void *user=cv113_user();if(!user)return;
 if(cv113_fullskip_allowed(1,1,1,0,pc,1,cv113_tutorial(user),status,position,0)){
  cv113_set_full(adv,1);
  if(!cv113_logged&&cv113_get_full(adv)){cv113_logged=1;logline("PASS CV113: original full-skip interpreter selected before first story command; original completion retained");}
 }
}
