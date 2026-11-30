/* CV18 isolated diagnostic, no sockets, no owner identity. Uses existing C ABI. */
#include "bridge.h"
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
static char path[4096],reply[MAX_REPLY];
static int done,code; static size_t reply_len; static const char *root;
static void die(int c){_exit(c);}
static bf_slice sl(const char*s){return (bf_slice){s,strlen(s)};}
static void sleep_ms(void){long ts[2]={0,100000000};nanosleep(ts,0);}
static void* server(void *unused){(void)unused;bf_run_v1(sl(root));return 0;}
static void complete(void *p,const bf_response_v1 *r){(void)p;if(r->body.size>MAX_REPLY)die(12);code=r->status;reply_len=r->body.size;if(reply_len)memcpy(reply,r->body.data,reply_len);__atomic_store_n(&done,1,__ATOMIC_RELEASE);}
static void pth(char *dst,const char*n){int x=snprintf(dst,4096,"%s/scratch/%s",root,n);if(x<0||x>=4096)die(13);}
#include "file_delivery.h"
#define O_DIRECTORY 040000
static void fetch(const char* target,int expect){
 bf_request_v1 r={sl("GET"),sl(target),{0,0},0,0};
 __atomic_store_n(&done,0,__ATOMIC_RELAXED);
 if(bf_dispatch_v1(&r,complete,0)!=BF_ACCEPTED)die(21);
 for(int i=0;i<600&&!__atomic_load_n(&done,__ATOMIC_ACQUIRE);i++)sleep_ms();
 if(!__atomic_load_n(&done,__ATOMIC_ACQUIRE)||code!=expect)die(22);
}
static void put(int d,const char* name,size_t expected){
 if(bf_publish_full(d,name,code,reply,reply_len,expected)!=BF_FILE_OK)die(23);
}
int main(int argc,char**argv){
 if(argc!=3||strcmp(argv[1],"--disposable-root")||argv[2][0]!='/'||bf_bridge_version()!=1||bf_state_v1()!=0)die(2);
 root=argv[2];unsigned long tid;if(pthread_create(&tid,0,server,0))die(3);
 for(int i=0;i<1200&&bf_state_v1()!=2;i++){if(bf_state_v1()>=3)die(4);sleep_ms();}if(bf_state_v1()!=2)die(4);
 pth(path,".");int d=open(path,O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);if(d<0)die(5);
 // Seed a partial file, then replace it with a full real response, not append.
 if(bf_publish_full(d,"home.bin",200,"partial",7,7)!=BF_FILE_OK)die(6);
 fetch("/content/home/home_new_btn_menu3.png",200);put(d,"home.bin",4096);
 fetch("/content/home_new_btn_menu3.png",200);put(d,"alias.bin",4096);
 fetch("/mst/Ver1002_B57MJYoF.dat",200);put(d,"mst.bin",731352);
 fetch("/content/wallpaper/title_logo20151028.jpg",200);put(d,"wallpaper.bin",967326);
 if(bf_publish_full(d,"home.bin",200,reply,reply_len,1)!=BF_FILE_INVALID)die(7);
 if(bf_publish_full(d,"../escape",200,reply,reply_len,0)!=BF_FILE_INVALID)die(8);
 fetch("/content/not-present-cv21.png",503);
 if(bf_publish_full(d,"home.bin",code,reply,reply_len,0)!=BF_FILE_HTTP)die(9);
 if(close(d))die(10);
 die(0);return 0;
}
