#include "file_delivery.h"
#ifdef BF_FREESTANDING_ANDROID
extern int openat(int,const char*,int,...),close(int),fsync(int),renameat(int,const char*,int,const char*),unlinkat(int,const char*,int);
extern long write(int,const void*,unsigned long);
extern int *__errno(void);
#define errno (*__errno())
#define EINTR 4
#define O_WRONLY 1
#define O_CREAT 0100
#define O_EXCL 0200
#define O_NOFOLLOW 0100000
#define O_CLOEXEC 02000000
#else
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdio.h>
#endif
#define MAX_BYTES (64u*1024u*1024u)
static int valid_leaf(const char* s){
 if(!s||!s[0]||s[0]=='.')return 0;
 size_t n=0;
 for(;s[n];++n){unsigned char c=(unsigned char)s[n];
  if(n>=200||!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='.'||c=='_'||c=='-'))return 0;
 }
 return n!=0;
}
int bf_publish_full(int dirfd,const char* leaf,int status,const void* bytes,size_t size,size_t expected){
 if(dirfd<0||!valid_leaf(leaf))return BF_FILE_INVALID;
 if(status!=200)return BF_FILE_HTTP;
 if(!bytes||!size||size>MAX_BYTES||(expected&&expected!=size))return BF_FILE_INVALID;
 char tmp[224];const char prefix[]=".bf-download-";size_t i=0,j=0;
 for(;prefix[i];++i)tmp[i]=prefix[i];
 for(;leaf[j];++j)tmp[i+j]=leaf[j];tmp[i+j]=0;
 int fd=openat(dirfd,tmp,O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW|O_CLOEXEC,0600);
 if(fd<0)return BF_FILE_IO;
 const char* p=bytes;size_t n=size;int ok=1;
 while(n){long k=write(fd,p,n);if(k<0&&errno==EINTR)continue;
  if(k<=0){ok=0;break;}p+=k;n-=(size_t)k;
 }
 if(ok&&fsync(fd))ok=0;
 if(close(fd))ok=0;
 if(!ok||renameat(dirfd,tmp,dirfd,leaf)){
  unlinkat(dirfd,tmp,0);return BF_FILE_IO;
 }
 // Publication already happened. Do not retry or claim the old file survived.
 return fsync(dirfd)?BF_FILE_DURABILITY_UNKNOWN:BF_FILE_OK;
}
