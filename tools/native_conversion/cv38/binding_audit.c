/* Local read-only ELF symbol-resolution experiment. No call to any candidate,
 * no writes to a relocation, no executable patching, no runtime adapter. */
extern void *dlopen(const char*,int),*dlsym(void*,const char*);
extern char *dlerror(void);
extern long write(int,const void*,unsigned long);
extern unsigned long strlen(const char*),strtoul(const char*,char**,int);
extern int strcmp(const char*,const char*);
extern void _exit(int) __attribute__((noreturn));
struct info {const char *fname;void *base;const char *symbol;void *addr;};
extern int dladdr(const void*,struct info*);
#define NOW 2
#define GLOBAL 0x100
static void line(const char*s){if(s)write(2,s,strlen(s));write(2,"\n",1);}
static void *load(const char*p,int flags){void*h=dlopen(p,flags);if(!h){line(dlerror());_exit(3);}return h;}
int main(int argc,char **argv){
 if(argc<7||(argc-5)%2||argc>37)_exit(2);
 int early=!strcmp(argv[1],"early"),late=!strcmp(argv[1],"late"),baseline=!strcmp(argv[1],"baseline"),expected=!strcmp(argv[4],"marker");
 if((!early&&!late&&!baseline)||(!expected&&strcmp(argv[4],"own"))||(baseline&&expected))_exit(2);
 void *marker=early?load(argv[2],NOW|GLOBAL):0;
 void *game=load(argv[3],NOW);
 if(late)marker=load(argv[2],NOW|GLOBAL);
 unsigned total=0;
 for(int i=5;i<argc;i+=2){
  void *definition=dlsym(game,argv[i]);struct info own={0},actual={0},mark={0};
  if(!definition||!dladdr(definition,&own)||!own.base||!own.fname||strcmp(own.fname,argv[3]))_exit(5);
  char *end=0;unsigned long offset=strtoul(argv[i+1],&end,16);
  if(!offset||!end||*end||offset%8)_exit(6);
  void *resolved=*(void **)((char*)own.base+offset);
  if(!resolved||!dladdr(resolved,&actual))_exit(7);
  void *sentinel=marker?dlsym(marker,argv[i]):0;
  if(marker&&(!sentinel||!dladdr(sentinel,&mark)||!mark.fname||strcmp(mark.fname,argv[2])))_exit(8);
  int matches=expected?(resolved==sentinel&&actual.base==mark.base):(resolved==definition&&actual.base==own.base);
  line(matches?(expected?"MATCH marker":"MATCH own"):"MISMATCH");
  if(!matches)_exit(9);
  ++total;
 }
 if(!total)_exit(10);
 line("READ_ONLY_BINDING_AUDIT_PASS");_exit(0);
}
