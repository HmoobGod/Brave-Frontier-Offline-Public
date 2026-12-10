/* V25 TutorialStepScene::initPartyStatus queues DeckEdit; HomeScene2::updateEvent
 * explicitly creates HomeInfo, UpdateInfo, UpdateEventInfo, NoticeUpdate,
 * ChallengeArenaResetInfo and UserLoginCampaignInfo. All are registered in
 * the pinned server. Never create a request, modify plaintext or replay it. */
static int cv67_post_account(int k){return k==CV64_USER||k==CV64_LIGHT||k==CV64_BADGE||k==CV64_CONTROL||k==CV57_SKIP||k==CV57_UPDATE||(k>=CV67_DECK&&k<=CV67_CAMPAIGN);}
int cv67_next(int a,int b,int t,int m,int d){
 if(cv64_next(a,b,t,m,d))return 1;
 if(!cv67_post_account(a))return 0;
 /* DeckEdit and Home polling are only eligible after original onboarding or
  * an authenticated account refresh. The real server validates player identity. */
 if(b>=CV67_DECK&&b<=CV67_CAMPAIGN)return 1;
 if(a>=CV67_DECK&&a<=CV67_CAMPAIGN)return b==CV64_USER||b==CV64_LIGHT||b==CV64_BADGE||b==CV64_CONTROL||b==CV57_UPDATE||b==CV57_SKIP||b==CV54_INIT;
 return 0;
}
const char*cv67_kind_label(int k){switch(k){
 case CV54_INIT:return "OBS request group: Initialize";
 case CV57_NAME:return "OBS request group: NgwordCheck";
 case CV57_CREATE:return "OBS request group: CreateUser";
 case CV57_SKIP:return "OBS request group: TutorialSkip";
 case CV57_UPDATE:return "OBS request group: TutorialUpdate";
 case CV64_USER:return "OBS request group: UserInfo";
 case CV64_LIGHT:return "OBS request group: UpdateInfoLight";
 case CV64_BADGE:return "OBS request group: BadgeInfo";
 case CV64_CONTROL:return "OBS request group: ControlCenterEnter";
 case CV67_DECK:return "OBS request group: DeckEdit";
 case CV67_HOME:return "OBS request group: HomeInfo";
 case CV67_UPDATE:return "OBS request group: UpdateInfo";
 case CV67_EVENT:return "OBS request group: UpdateEventInfo";
 case CV67_NOTICE:return "OBS request group: NoticeUpdate";
 case CV67_ARENA:return "OBS request group: ChallengeArenaResetInfo";
 case CV67_CAMPAIGN:return "OBS request group: UserLoginCampaignInfo";
 default:return 0;}}
const char*cv67_rejected_group(const void*b,size_t n){
 /* A complete valid envelope for a known public ID but wrong URL is useful;
  * never echo arbitrary body/header bytes. */
 const int known[]={CV54_INIT,CV57_NAME,CV57_CREATE,CV57_SKIP,CV57_UPDATE,CV64_USER,CV64_LIGHT,CV64_BADGE,CV64_CONTROL,CV67_DECK,CV67_HOME,CV67_UPDATE,CV67_EVENT,CV67_NOTICE,CV67_ARENA,CV67_CAMPAIGN};
 for(unsigned i=0;i<sizeof(known)/sizeof(*known);i++)if(cv57_envelope_id(b,n,0,cv57_id(known[i])))return cv67_kind_label(known[i]);
 return "OBS request group: unmatched or invalid envelope (private bytes withheld)";
}
