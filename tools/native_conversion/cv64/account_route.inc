/* Original V25 UserCreateResultScene requests UserInfo twice if recipe
 * permissions are absent, then UpdateInfoLight. LoginScene requests
 * optional BadgeInfo and ControlCenterEnter, then UpdateInfoLight.
 * The server authenticates original encrypted envelopes; route state is
 * only an admission order, not proof of account or tutorial completion. */
int cv64_next(int a,int b,int t,int m,int d){
 if(cv63_next(a,b,t,m,d))return 1;
 if(b==CV64_USER)
  return a==CV54_INIT||a==CV57_FEATURE||a==CV57_CREATE||a==CV57_SKIP||a==CV57_UPDATE||a==CV64_USER;
 if(b==CV64_BADGE)
  return (m&&d&&(a==CV57_FEATURE||a==CV64_USER));
 if(b==CV64_CONTROL)
  return (m&&d&&(a==CV57_FEATURE||a==CV64_USER||a==CV64_BADGE));
 if(b==CV64_LIGHT)
  return a==CV64_USER||a==CV64_BADGE||a==CV64_CONTROL||(a==CV57_FEATURE&&m&&d);
 if(a==CV64_USER||a==CV64_LIGHT)
  return b==CV57_SKIP||b==CV57_UPDATE||b==CV54_INIT||(b==CV57_FEATURE&&a==CV64_USER);
 return 0;
}
