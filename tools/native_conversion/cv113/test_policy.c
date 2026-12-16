#include <assert.h>
#include <stdio.h>
#include "cv113_policy.h"
static unsigned checks;
#define OK(x) do{++checks;assert(x);}while(0)
int main(void){
 uintptr_t sites[]={0x17f35a4,0x17d57a0,0x1836b2c,0x185e7dc,0x1856668,0x1645ecc,0x17d1fd4,0x17d1120,0x1826c24};
 for(unsigned i=0;i<sizeof(sites)/sizeof(sites[0]);i++){
  uintptr_t p=sites[i];OK(cv113_story_site(p));OK(!cv113_story_site(p-4));OK(!cv113_story_site(p+4));
  OK(cv113_fullskip_allowed(1,1,1,0,p,1,0,1,0,0));
  OK(!cv113_fullskip_allowed(0,1,1,0,p,1,0,1,0,0));OK(!cv113_fullskip_allowed(1,0,1,0,p,1,0,1,0,0));
  OK(!cv113_fullskip_allowed(1,1,0,0,p,1,0,1,0,0));OK(!cv113_fullskip_allowed(1,1,1,1,p,1,0,1,0,0));
  OK(!cv113_fullskip_allowed(1,1,1,0,p,0,0,1,0,0));OK(!cv113_fullskip_allowed(1,1,1,0,p,1,1,1,0,0));
  OK(!cv113_fullskip_allowed(1,1,1,0,p,1,0,0,0,0));OK(!cv113_fullskip_allowed(1,1,1,0,p,1,0,2,0,0));
  OK(!cv113_fullskip_allowed(1,1,1,0,p,1,0,1,-1,0));OK(!cv113_fullskip_allowed(1,1,1,0,p,1,0,1,1,0));OK(!cv113_fullskip_allowed(1,1,1,0,p,1,0,1,0,1));
 }
 OK(!cv113_story_site(0));OK(!cv113_story_site(0x1b8e3c4));OK(!cv113_story_site(0x18025cc));OK(!cv113_fullskip_allowed(1,1,1,0,0,1,0,1,0,0));
 printf("PASS CV113 full skip policy checks=%u\n",checks);return 0;
}
