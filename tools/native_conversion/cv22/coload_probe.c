/* Loader diagnostic only: private client and server, no JNI or game calls. */
#include <stddef.h>
extern void *dlopen(const char*,int);
extern void *dlsym(void*,const char*);
extern char *dlerror(void);
extern long write(int,const void*,unsigned long);
extern unsigned long strlen(const char*);
extern void _exit(int) __attribute__((noreturn));
static void line(const char*s){if(s){write(1,s,strlen(s));write(1,"\n",1);}}
int main(int argc,char**argv){
 if(argc!=4)_exit(2);
 void *runtime=dlopen(argv[1],2);if(!runtime){line(dlerror());_exit(3);}
 for(int i=2;i<=3;i++){
  void *h=dlopen(argv[i],2);if(!h){line(dlerror());_exit(i+2);}
  line(i==2?"first loaded":"second loaded");
  unsigned (*v)(void)=(unsigned(*)(void))dlsym(h,"bf_bridge_version");
  if(v){if(v()!=1)_exit(6);line("bridge ABI 1");}
 }
 _exit(0);
}
