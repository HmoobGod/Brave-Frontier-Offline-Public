/* Read-only load diagnostic. No game calls, JNI, or startup. */
#include <stddef.h>
extern void *dlopen(const char*,int);
extern void *dlsym(void*,const char*);
extern char *dlerror(void);
extern long write(int,const void*,unsigned long);
extern unsigned long strlen(const char*);
extern void _exit(int) __attribute__((noreturn));
#define RTLD_NOW 2
#define RTLD_LOCAL 0
static void line(const char *s){if(s){write(1,s,strlen(s));write(1,"\n",1);}}
int main(int argc,char**argv){
 if(argc!=3)_exit(2);
 void *r=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);
 if(!r){line("runtime failed");line(dlerror());_exit(3);}
 line("runtime loaded");
 void *target=dlopen(argv[2],RTLD_NOW|RTLD_LOCAL);
 if(!target){line("target failed");line(dlerror());_exit(4);}
 line("target loaded");
 unsigned (*version)(void)=(unsigned(*)(void))dlsym(target,"bf_bridge_version");
 if(version){if(version()!=1)_exit(5);line("bridge ABI 1");}
 _exit(0);
}
