/* CV23 co-resident diagnostic; CV18 wire protocol harness reused. No original JNI or game calls. */
#include "bridge.h"
extern void *dlopen(const char*,int),*dlsym(void*,const char*);
extern char *dlerror(void);
typedef struct {const char *name;void *base;const char *symbol;void *address;} dl_info;
extern int dladdr(const void*,dl_info*);
static uint32_t (*version_fn)(void);
static int32_t (*state_fn)(void),(*run_fn)(bf_slice),(*dispatch_fn)(const bf_request_v1*,bf_completion_v1,void*);
#define bf_bridge_version version_fn
#define bf_state_v1 state_fn
#define bf_run_v1 run_fn
#define bf_dispatch_v1 dispatch_fn

extern int pthread_create(unsigned long*,const void*,void*(*)(void*),void*);
extern int nanosleep(const void*,void*);
extern int open(const char*,int,...),close(int),fsync(int),rename(const char*,const char*);
extern long read(int,void*,unsigned long),write(int,const void*,unsigned long);
extern void _exit(int) __attribute__((noreturn));
extern unsigned long strlen(const char*);
extern void *memcpy(void*,const void*,unsigned long);
extern int strcmp(const char*,const char*);
extern int snprintf(char*,unsigned long,const char*,...);
#define O_RDONLY 0
#define O_WRONLY 1
#define O_CREAT 0100
#define O_EXCL 0200
#define O_NOFOLLOW 0100000
#define O_CLOEXEC 02000000
#define MAX_REQ (1u<<20)
#define MAX_REPLY (64u<<20)
static char path[4096],tmp[4096],req[MAX_REQ],reply[MAX_REPLY];
static int done,code; static size_t reply_len; static const char *root;
static void die(int c){_exit(c);}
static bf_slice sl(const char*s){return (bf_slice){s,strlen(s)};}
static void sleep_ms(void){long ts[2]={0,100000000};nanosleep(ts,0);}
static void* server(void *unused){(void)unused;bf_run_v1(sl(root));return 0;}
static void complete(void *p,const bf_response_v1 *r){(void)p;if(r->body.size>MAX_REPLY)die(12);code=r->status;reply_len=r->body.size;if(reply_len)memcpy(reply,r->body.data,reply_len);__atomic_store_n(&done,1,__ATOMIC_RELEASE);}
static void pth(char *dst,const char*n){int x=snprintf(dst,4096,"%s/scratch/%s",root,n);if(x<0||x>=4096)die(13);}
static void write_all(int fd,const char*b,size_t n){while(n){long k=write(fd,b,n);if(k<=0)die(14);b+=k;n-=k;}}
static void output(const char*n){pth(path,n);pth(tmp,".cv18-response-tmp");int f=open(tmp,O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW|O_CLOEXEC,0600);if(f<0)die(15);write_all(f,reply,reply_len);if(fsync(f)||close(f)||rename(tmp,path))die(16);if(code!=200||!reply_len)die(17);}
static void request(const char*m,const char*target,const char*b,size_t n,const char*out){bf_header h={sl("Content-Type"),sl("application/json")};bf_request_v1 r={sl(m),sl(target),{b,n},b?&h:0,b?1:0};__atomic_store_n(&done,0,__ATOMIC_RELAXED);if(bf_dispatch_v1(&r,complete,0)!=BF_ACCEPTED)die(18);for(int i=0;i<600&&!__atomic_load_n(&done,__ATOMIC_ACQUIRE);i++)sleep_ms();if(!__atomic_load_n(&done,__ATOMIC_ACQUIRE))die(19);output(out);}
static size_t input(const char*n){pth(path,n);int f=-1;for(int i=0;i<600;i++){f=open(path,O_RDONLY|O_NOFOLLOW|O_CLOEXEC);if(f>=0)break;sleep_ms();}if(f<0)die(20);size_t len=0;for(;;){if(len==MAX_REQ)die(21);long k=read(f,req+len,MAX_REQ-len);if(k<0)die(22);if(!k)break;len+=k;}if(close(f)||!len)die(23);return len;}
static void action(const char*in,const char*out){size_t n=input(in);request("POST","/bf/gme/action.php",req,n,out);}

static void line(const char*s){if(s)write(2,s,strlen(s));write(2,"\n",1);}
static void *load(const char*name){void*h=dlopen(name,2);if(!h){line(dlerror());die(31);}return h;}
static void *sym(void*h,const char*name){void*p=dlsym(h,name);if(!p)die(32);return p;}
static void *base(void*p){dl_info d;if(!dladdr(p,&d)||!d.base)die(33);return d.base;}
static void audit(const char *file,void *owner,void *other,void *runtime,const char*label){
 int fd=open(file,O_RDONLY|O_NOFOLLOW|O_CLOEXEC);if(fd<0)die(34);
 unsigned long off; unsigned int total=0,own=0,cross=0,cxx=0,unmapped=0,zero=0,rest=0;
 for(;;){long n=read(fd,&off,sizeof off);if(n==0)break;if(n!=sizeof off||++total>100000||off%8)die(35);
  void *target=*(void**)((char*)owner+off);dl_info d;
  if(!target){zero++;continue;}if(!dladdr(target,&d)){unmapped++;continue;}
  if(d.base==owner)own++;else if(d.base==other)cross++;else if(d.base==runtime)cxx++;else rest++;
 }
 if(close(fd)||!total)die(36);
 char buf[256];int n=snprintf(buf,sizeof buf,"CV23 %s total=%u own=%u cross=%u cxx=%u other=%u null=%u unmapped=%u",label,total,own,cross,cxx,rest,zero,unmapped);
 if(n<0||n>=sizeof buf)die(36);line(buf);if(cross||unmapped)die(37);
}
static void setup(const char*game,const char*bridge,const char*server,const char*runtime,const char*goff,const char*soff,int client_first){
 void*rt=load(runtime);void*g,*b;if(client_first){g=load(game);b=load(bridge);}else{b=load(bridge);g=load(game);}
 void*s=load(server);version_fn=sym(b,"bf_bridge_version");state_fn=sym(b,"bf_state_v1");run_fn=sym(b,"bf_run_v1");dispatch_fn=sym(b,"bf_dispatch_v1");
 void*gb=base(sym(g,"JNI_OnLoad")),*sb=base(sym(s,"i2d_X509_ACERT_bio")),*rb=base(sym(rt,"__cxa_throw"));
 if(gb==sb||gb==rb||sb==rb)die(38);
 audit(goff,gb,sb,rb,"game");audit(soff,sb,gb,rb,"server");line("CV23 co-resident ready for startup");
}

int main(int argc,char**argv){int restart=argc==10&&!strcmp(argv[1],"--disposable-restart");if(argc!=10||(!restart&&strcmp(argv[1],"--disposable-root"))||argv[2][0]!='/'|| (strcmp(argv[9],"client-first")&&strcmp(argv[9],"server-first")))die(2);setup(argv[3],argv[4],argv[5],argv[6],argv[7],argv[8],!strcmp(argv[9],"client-first"));if(bf_bridge_version()!=1||bf_state_v1()!=0)die(2);root=argv[2];unsigned long tid;if(pthread_create(&tid,0,server,0))die(3);for(int i=0;i<1200&&bf_state_v1()!=2;i++){if(bf_state_v1()>=3)die(4);sleep_ms();}if(bf_state_v1()!=2)die(4);request("GET","/dls",0,0,"cv18_dls.json");request("GET","/accounts/guest/login/?dn=cv18-disposable&dp=Android&v=16&identifiers=%7B%22android_id%22%3A%22ab3489cd11880700%22%7D",0,0,"cv18_guest.json");if(!restart){action("cv18_init_req.json","cv18_init_rsp.json");action("cv18_create_req.json","cv18_create_rsp.json");}action("cv18_resume_req.json","cv18_resume_rsp.json");action("cv18_user_req.json","cv18_user_rsp.json");die(0);return 0;}
