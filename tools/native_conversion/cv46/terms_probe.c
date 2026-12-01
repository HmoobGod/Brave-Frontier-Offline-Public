/* Exact local terms response probe, no original game, no network. */
#include "bridge.h"
extern void *dlopen(const char *,int),*dlsym(void *,const char *);
extern int pthread_create(unsigned long*,const void*,void*(*)(void*),void*),pthread_detach(unsigned long),nanosleep(const void*,void*);
extern long write(int,const void*,size_t);
extern size_t strlen(const char*);
extern int memcmp(const void*,const void*,size_t),open(const char*,int,...),close(int);
extern void *memcpy(void*,const void*,size_t);
extern void _exit(int) __attribute__((noreturn));
static int32_t(*run)(bf_slice),(*state)(void),(*dispatch)(const bf_request_v1*,bf_completion_v1,void*);
static int done,status,html;static size_t n;static char bytes[16384];
static bf_slice sl(const char*s){return(bf_slice){s,strlen(s)};}
static void check(int x,const char*s){if(!x){write(2,"FAIL ",5);write(2,s,strlen(s));write(2,"\n",1);_exit(1);}write(2,"PASS ",5);write(2,s,strlen(s));write(2,"\n",1);}
static void pause100(void){long t[2]={0,100000000};nanosleep(t,0);}
static void*start(void*p){run(sl(p));return 0;}
static void receive(void*c,const bf_response_v1*r){(void)c;if(r&&r->body.size<sizeof(bytes)&&(!r->body.size||r->body.data)){status=r->status;n=r->body.size;if(n)memcpy(bytes,r->body.data,n);for(size_t i=0;i<r->header_count;i++){const bf_header*h=&r->headers[i];if(h->name.size==12&&!memcmp(h->name.data,"content-type",12)&&h->value.size>=9&&!memcmp(h->value.data,"text/html",9))html=1;}}__atomic_store_n(&done,1,__ATOMIC_RELEASE);}
int main(int argc,char**argv){check(argc==3,"arguments");void*h=dlopen(argv[1],2);check(h!=0,"pinned bridge load");run=dlsym(h,"bf_run_v1");state=dlsym(h,"bf_state_v1");dispatch=dlsym(h,"bf_dispatch_v1");check(run&&state&&dispatch,"bridge functions");unsigned long t;check(!pthread_create(&t,0,start,argv[2]),"server start");pthread_detach(t);for(int i=0;i<1200&&state()<2;i++)pause100();check(state()==2,"local server READY");bf_request_v1 req={sl("GET"),sl("/bf/web/terms.htm"),{0,0},0,0};check(dispatch(&req,receive,0)==BF_ACCEPTED,"local terms dispatch");for(int i=0;i<300&&!__atomic_load_n(&done,__ATOMIC_ACQUIRE);i++)pause100();check(done&&status==200&&html&&n>0,"actual local HTML response");int fd=open("terms.html",0101|0200,0600);check(fd>=0&&write(fd,bytes,n)==(long)n&&!close(fd),"exact response saved privately");_exit(0);}
