/* The pinned server emits error-only GmeAction replies with flag=1,
 * cmd=2/4/6, message and empty URL. Accept only that exact schema.
 * Never decode or rewrite the genuine message, or log its contents. */
static int cv79_hex4(struct cursor*c,unsigned *v){
 *v=0;for(int i=0;i<4;i++){if(c->p==c->end)return 0;unsigned ch=*c->p++,n;
 if(ch>='0'&&ch<='9')n=ch-'0';else if(ch>='a'&&ch<='f')n=ch-'a'+10;else if(ch>='A'&&ch<='F')n=ch-'A'+10;else return 0;*v=(*v<<4)|n;}return 1;
}
static int cv79_message(struct cursor*c){
 if(!take(c,'"'))return 0;const unsigned char*start=c->p;
 while(c->p<c->end&&(size_t)(c->p-start)<=8192u){unsigned v=*c->p++;
 if(v=='"')return 1;
 if(v<32)return 0;
 if(v=='\\'){if(c->p==c->end)return 0;v=*c->p++;if(v=='u'){unsigned cp;if(!cv79_hex4(c,&cp)||cp==0)return 0;
 if(cp>=0xd800&&cp<=0xdbff){unsigned low;if(c->end-c->p<2||c->p[0]!='\\'||c->p[1]!='u')return 0;c->p+=2;if(!cv79_hex4(c,&low)||low<0xdc00||low>0xdfff)return 0;}
 else if(cp>=0xdc00&&cp<=0xdfff)return 0;
 }else if(!v||!strchr("\"\\/bfnrt",(int)v))return 0;continue;}
 if(v>=128){unsigned cp,n,min;if(v>=0xc2&&v<=0xdf){cp=v&31;n=1;min=0x80;}else if(v>=0xe0&&v<=0xef){cp=v&15;n=2;min=0x800;}else if(v>=0xf0&&v<=0xf4){cp=v&7;n=3;min=0x10000;}else return 0;
 while(n--){if(c->p==c->end)return 0;unsigned u=*c->p++;if((u&0xc0)!=0x80)return 0;cp=(cp<<6)|(u&63);}if(cp<min||cp>0x10ffff||(cp>=0xd800&&cp<=0xdfff))return 0;}
 }return 0;
}
static int cv79_error(struct cursor*c){
 unsigned seen=0,cmd=0;if(!take(c,'{'))return 0;
 for(unsigned i=0;i<4;i++){const char*k,*v;size_t kn,vn;if(i&&!take(c,','))return 0;if(!key(c,&k,&kn))return 0;
 if(eq(k,kn,"3e9aGpus")&&!(seen&1)){if(!take(c,'1'))return 0;seen|=1;}
 else if(eq(k,kn,"iPD12YCr")&&!(seen&2)){ws(c);if(c->p==c->end)return 0;unsigned ch=*c->p++;if(ch!='2'&&ch!='4'&&ch!='6')return 0;cmd=ch-'0';seen|=2;}
 else if(eq(k,kn,"ZC0msu2L")&&!(seen&4)){if(!cv79_message(c))return 0;seen|=4;}
 else if(eq(k,kn,"zcJeTx18")&&!(seen&8)){if(!str(c,&v,&vn)||vn)return 0;seen|=8;}
 else return 0;
 }return seen==15&&take(c,'}')?(int)cmd:0;
}
int cv79_reply(int kind,const bf_response_v1*r){
 const char*id=cv57_id(kind);if(!id||!r||r->status!=200||!r->body.data||!r->body.size||r->body.size>CV54_RESP_CAP||r->header_count>128||(r->header_count&&!r->headers))return 0;
 if(cv57_game_reply(kind,r))return CV79_OK;
 if(r->body.size>16384u)return 0;
 struct cursor c={(const unsigned char*)r->body.data,(const unsigned char*)r->body.data+r->body.size};unsigned seen=0;int cmd=0;if(!take(&c,'{'))return 0;
 for(unsigned i=0;i<2;i++){const char*k;size_t kn;if(i&&!take(&c,','))return 0;if(!key(&c,&k,&kn))return 0;
 if(eq(k,kn,"F4q6i9xe")&&!(seen&1)&&header(&c,1,id))seen|=1;
 else if(eq(k,kn,"b5PH6mZa")&&!(seen&2)&&(cmd=cv79_error(&c)))seen|=2;
 else return 0;}
 if(seen!=3||!take(&c,'}'))return 0;ws(&c);return c.p==c.end?cmd:0;
}
/* A refusal does not advance the prior successfully drained route. Return to
 * game can admit a real native refresh after prior account activity, not before.
 * No new requests are constructed. Close is terminal in this engine process. */
int cv79_next(int completed,int active,int outcome,int t,int m,int d,int next){
 if(outcome==CV79_CLOSE)return 0;
 if(outcome==CV79_RETRY||outcome==CV79_RETURN){
  if(cv78_next(completed,next,t,m,d))return 1;
  if(outcome==CV79_RETURN&&(cv67_post_account(completed)||completed==CV68_MISSION_START||completed==CV68_MISSION_END||completed==CV68_FRIEND||cv78_menu(completed)||cv78_battle(completed)))
   return next==CV67_HOME||next==CV64_USER||next==CV64_LIGHT||next==CV54_INIT;
  return 0;
 }
 return cv78_next(active?active:completed,next,t,m,d);
}
