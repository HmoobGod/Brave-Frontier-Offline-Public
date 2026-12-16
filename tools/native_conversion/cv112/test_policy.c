#include <assert.h>
#include <stdio.h>
#include <math.h>
#include "cv112_policy.h"
static int checks,stage;
#define OK(c) do{++checks;assert(c);}while(0)
static void frame(void*v,float w,float h){struct cv112_geometry*g=v;assert(stage++==0);g->frame_w=w;g->frame_h=h;g->design_w=w;g->design_h=h;}
static void design(void*v,float w,float h,int p){struct cv112_geometry*g=v;assert(stage++==1);g->design_w=w;g->design_h=h;g->policy=p;}
int main(void){
 const int widths[]={1080,1440,1080,720},heights[]={2400,3200,2100,1600};
 for(int p=0;p<=2;p++)for(int i=0;i<4;i++){
  struct cv112_geometry g={1080,2200,640,960,p};stage=0;
  OK(cv112_plan(g,widths[i],heights[i])==1);OK(cv112_resize(&g,g,widths[i],heights[i],frame,design)==1);
  OK(stage==2);OK(g.frame_w==widths[i]);OK(g.frame_h==heights[i]);OK(g.design_w==640&&g.design_h==960&&g.policy==p);
  OK(cv112_resize(&g,g,widths[i],heights[i],frame,design)==0);OK(stage==2);
 }
 struct cv112_geometry g={1080,2400,640,960,3};stage=0;
 OK(cv112_plan(g,1080,2400)==0);OK(cv112_resize(&g,g,1080,2200,frame,design)==-1);OK(stage==0);
 g.policy=-1;OK(cv112_plan(g,1080,2200)==-1);g.policy=2;
 OK(cv112_plan(g,0,2200)==-1);OK(cv112_plan(g,1080,-1)==-1);OK(cv112_plan(g,17000,2200)==-1);
 g.frame_w=NAN;OK(cv112_plan(g,1080,2200)==-1);g.frame_w=1080;g.design_w=INFINITY;OK(cv112_plan(g,1080,2200)==-1);g.design_w=640;
 OK(cv112_resize(0,g,1080,2200,frame,design)==-1);OK(cv112_resize(&g,g,1080,2200,0,design)==-1);OK(cv112_resize(&g,g,1080,2200,frame,0)==-1);OK(stage==0);
 for(int owner=0;owner<=1;owner++)for(int same=0;same<=1;same++)for(int valid=0;valid<=1;valid++)for(int on=0;on<=1;on++)OK(!!cv112_skip_on(owner,same,valid,on)==(owner&&same&&valid&&!on));
 printf("PASS CV112 geometry and skip policy checks=%d\n",checks);return 0;
}
