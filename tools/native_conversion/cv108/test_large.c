#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "init_route.h"
#include "reward_route.h"
#include "error_route.h"
#include "cv40/async_dls.h"
static int checks;
#define OK(x) do { if(!(x)){fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#x);abort();}checks++; }while(0)
static unsigned char *envelope(const char *id,size_t b64,size_t *n){
 const char *tail="\"}}"; size_t cap=b64+256;unsigned char *s=malloc(cap);assert(s);
 int k=snprintf((char*)s,cap,"{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"---\"},\"a3vSYuq2\":{\"Kn51uR4Y\":\"",id);assert(k>0);
 memset(s+k,'A',b64);memcpy(s+k+b64,tail,strlen(tail)+1);*n=k+b64+strlen(tail);return s;
}
static bf_response_v1 reply;
static int delivered;
static int32_t fixture_dispatch(const bf_request_v1*r,bf_completion_v1 cb,void*ctx){(void)r;cb(ctx,&reply);return BF_ACCEPTED;}
static void fixture_delivery(void*ctx,int status,const unsigned char*b,size_t n){OK(ctx==&reply);OK(status==200);OK(n==reply.body.size);OK(memcmp(b,reply.body.data,n)==0);delivered++;}
int main(int argc,char **argv){
 size_t n;unsigned char *s=envelope("YPBU7MD8",12u*1024u*1024u,&n);reply=(bf_response_v1){200,{s,n},0,0};
 OK(n>CV54_RESP_CAP);OK(n<CV108_ACHIEVEMENT_RESP_CAP);OK(cv108_response_cap(CV88_ACHIEVEMENT_INFO)==16u*1024u*1024u);OK(cv108_response_cap(CV54_INIT)==CV54_RESP_CAP);OK(cv108_response_cap(CV88_ACHIEVEMENT_REWARD)==CV54_RESP_CAP);
 OK(cv79_reply(CV88_ACHIEVEMENT_INFO,&reply)==CV79_OK);OK(!cv79_reply(CV88_ACHIEVEMENT_REWARD,&reply));OK(!cv79_reply(CV54_INIT,&reply));
 bf_async_dls *m=calloc(1,sizeof(*m));assert(m);OK(bf_async_init(m,fixture_dispatch,fixture_delivery)==BF_ASYNC_OK);OK(bf_async_submit(m,&reply)==BF_ASYNC_OK);
 int pumped=0;for(int i=0;i<5000&&!pumped;i++){pumped=bf_async_pump(m);if(!pumped)usleep(1000);}OK(pumped==1);OK(delivered==1);free(m);
 reply.status=500;OK(!cv79_reply(CV88_ACHIEVEMENT_INFO,&reply));reply.status=200;s[n-3]='!';OK(!cv79_reply(CV88_ACHIEVEMENT_INFO,&reply));free(s);
 s=envelope("MfZyu1q9",12u*1024u*1024u,&n);reply.body=(bf_slice){s,n};OK(!cv79_reply(CV54_INIT,&reply));free(s);
 s=envelope("YPBU7MD8",16u*1024u*1024u,&n);reply.body=(bf_slice){s,n};OK(!cv79_reply(CV88_ACHIEVEMENT_INFO,&reply));free(s);
 if(argc==2){FILE*f=fopen(argv[1],"rb");assert(f);assert(!fseek(f,0,SEEK_END));long l=ftell(f);assert(l>0);rewind(f);s=malloc((size_t)l);assert(s);assert(fread(s,1,(size_t)l,f)==(size_t)l);fclose(f);reply.body=(bf_slice){s,(size_t)l};OK(reply.body.size>CV54_RESP_CAP);OK(cv79_reply(CV88_ACHIEVEMENT_INFO,&reply)==CV79_OK);OK(!cv79_reply(CV54_INIT,&reply));free(s);printf("PASS private master-derived envelope bytes=%ld\n",l);}
 printf("PASS CV108 checks=%d\n",checks);return 0;
}
