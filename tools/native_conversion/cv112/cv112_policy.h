#ifndef CV112_POLICY_H
#define CV112_POLICY_H
#include <math.h>
/* A resize is legitimate only for bounded physical and retained logical sizes.
 * Cocos policies 0,1,2 are ExactFit, NoBorder, ShowAll; 3 is uninitialized. */
struct cv112_geometry {float frame_w,frame_h,design_w,design_h; int policy;};
static inline int cv112_dimension(float x){return isfinite(x)&&x>=1.0f&&x<=16384.0f;}
static inline int cv112_plan(struct cv112_geometry g,int w,int h){
 if(!cv112_dimension((float)w)||!cv112_dimension((float)h)||!cv112_dimension(g.frame_w)||!cv112_dimension(g.frame_h))return -1;
 if(g.frame_w==(float)w&&g.frame_h==(float)h)return 0;
 if(!cv112_dimension(g.design_w)||!cv112_dimension(g.design_h)||g.policy<0||g.policy>2)return -1;
 return 1;
}
static inline int cv112_resize(void *v,struct cv112_geometry g,int w,int h,void(*frame)(void*,float,float),void(*design)(void*,float,float,int)){
 int plan=cv112_plan(g,w,h);if(plan<=0)return plan;if(!v||!frame||!design)return -1;
 frame(v,(float)w,(float)h);design(v,g.design_w,g.design_h,g.policy);return 1;
}
static inline int cv112_skip_on(int owner,int same,int valid,int enabled){return owner&&same&&valid&&!enabled;}
#endif
