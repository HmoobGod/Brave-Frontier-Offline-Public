/* V25 MissionStartScene::initConnect creates MissionStart at 0x1823290;
 * MissionResultScene::initConnect creates MissionEnd at 0x18c9eb8 and
 * FriendGet at 0x18ca0e0; LoginScene::initConnect creates FriendGet at
 * 0x174462c. The actual server owns mission prerequisites, energy,
 * serials, results and rewards. Never synthesize or replay a request. */
int cv68_next(int a,int b,int t,int m,int d){
 if(cv67_next(a,b,t,m,d))return 1;
 if(b==CV68_MISSION_START)return cv67_post_account(a)||a==CV68_FRIEND||a==CV68_MISSION_END;
 if(b==CV68_MISSION_END)return a==CV68_MISSION_START||a==CV57_SKIP||a==CV57_UPDATE;
 if(b==CV68_FRIEND)return cv67_post_account(a)||a==CV68_MISSION_END||a==CV68_FRIEND;
 if(a>=CV68_MISSION_START&&a<=CV68_FRIEND){
  return b==CV54_INIT||b==CV57_SKIP||b==CV57_UPDATE||b==CV64_USER||b==CV64_LIGHT||b==CV64_BADGE||b==CV64_CONTROL||(b>=CV67_DECK&&b<=CV67_CAMPAIGN);
 }
 return 0;
}
const char*cv68_label(int k){switch(k){
 case CV68_MISSION_START:return "OBS request group: MissionStart";
 case CV68_MISSION_END:return "OBS request group: MissionEnd";
 case CV68_FRIEND:return "OBS request group: FriendGet";
 default:return cv67_kind_label(k);}}
/* Only fixed labels from the public pinned registry. This classification
 * is observation, never authorization. One bounded parse plus one strict
 * complete validation; never log original account strings or ciphertext. */
static const struct {const char*id,*label,*invalid;} cv68_registry[]={
#include "public_registry.inc"
};
const char*cv68_rejected_group(const void*b,size_t n){
 if(!b||!n||n>CV54_REQ_CAP)return "OBS rejected request: absent or oversized envelope";
 struct cursor c={(const unsigned char*)b,(const unsigned char*)b+n};
 const char*id=0;size_t idn=0;
 if(!take(&c,'{'))goto unknown;
 for(unsigned i=0;i<2;i++){
  const char*k;size_t kn;if(i&&!take(&c,','))goto unknown;
  if(!key(&c,&k,&kn))goto unknown;
  if(eq(k,kn,"a3vSYuq2")){if(!body(&c))goto unknown;continue;}
  if(!eq(k,kn,"F4q6i9xe")||!take(&c,'{'))goto unknown;
  for(unsigned j=0;j<2;j++){
   const char*v;size_t vn;if(j&&!take(&c,','))goto unknown;
   if(!key(&c,&k,&kn)||!str(&c,&v,&vn))goto unknown;
   if(eq(k,kn,"Hhgi79M1")){id=v;idn=vn;break;}
  }
  if(id)break;
  goto unknown;
 }
 if(id)for(unsigned i=0;i<sizeof(cv68_registry)/sizeof(*cv68_registry);i++)if(eq(id,idn,cv68_registry[i].id))
   return cv57_envelope_id(b,n,0,cv68_registry[i].id)?cv68_registry[i].label:cv68_registry[i].invalid;
 return "OBS rejected request: no public registry group match";
 unknown:return "OBS rejected request: unrecognized envelope shape (private bytes withheld)";
}
