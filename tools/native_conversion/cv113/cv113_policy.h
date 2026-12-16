#ifndef CV113_POLICY_H
#define CV113_POLICY_H
#include <stdint.h>
/* Exact return sites of the native story-scene calls to ScriptEngine::process.
 * Full skip is never applied to arbitrary gameplay or tutorial callers. */
static inline int cv113_story_site(uintptr_t pc){
 switch(pc){
 case 0x17f35a4: /* MissionEventScene */
 case 0x17d57a0: /* DungeonEventScene */
 case 0x1836b2c: /* AreaEventScene */
 case 0x185e7dc: /* LandEventScene */
 case 0x1856668: /* GateEventScene */
 case 0x1645ecc: /* SpecialEventScene */
 case 0x17d1fd4: /* AnotherMissionEventScene */
 case 0x17d1120: /* AnotherDungeonEventScene */
 case 0x1826c24: /* AnotherAreaEventScene */
 return 1;
 default:return 0;
 }
}
/* The original adventure status is 1 while active, and 0 is first command.
 * Do not switch a partially executed script into full-skip mode. */
static inline int cv113_fullskip_allowed(int profile,int owner,int same,int closing,uintptr_t pc,int started,int tutorial,int status,int position,int full){
 return profile&&owner&&same&&!closing&&cv113_story_site(pc)&&started&&!tutorial&&status==1&&position==0&&!full;
}
#endif
