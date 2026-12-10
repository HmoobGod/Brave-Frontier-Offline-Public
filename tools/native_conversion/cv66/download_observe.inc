/* Read-only original loader observation. Original methods own all state. */
static void (*original_download_success)(void*,int,const void*);
static void (*original_download_failure)(void*,const char*);
static _Bool (*original_loader_error)(void*);
static unsigned download_successes,download_failures,loader_error_reported;
static int cv66_owner(void){return armed&&pthread_equal(mailbox.owner,pthread_self());}
static const char*cv66_error_class(const char*msg){
 if(!msg||!*msg)return "empty message";
 if(!strncmp(msg,"Invalid file. Expected len:",27))return "original length validation";
 if(!strncmp(msg,"Invalid server response. Code:",30))return "original HTTP status validation";
 if(!strcmp(msg,"Failed to allocate memory."))return "original memory allocation";
 if(!strncmp(msg,"Offline asset",13)||!strncmp(msg,"Offline resource",16))return "local transport rejection";
 return "other original error (message withheld)";
}
__attribute__((visibility("default"))) void cv66_download_success(void*,int,const void*) __asm__("_ZN17WrapAsyncFileLoad26connectionDidFinishLoadingEiPKv");
void cv66_download_success(void*self,int size,const void*data){
 if(!original_download_success)stop("STOP download observation: original success binding unavailable");
 original_download_success(self,size,data);
 if(cv66_owner()){
  unsigned n=++download_successes;
  if(n<=8||n%10==0){char line[128];snprintf(line,sizeof(line),"OBS download: original native success handler returned (%u); file decode not assumed",n);logline(line);}
 }
}
__attribute__((visibility("default"))) void cv66_download_failure(void*,const char*) __asm__("_ZN17WrapAsyncFileLoad26connectionDidFailWithErrorEPKc");
void cv66_download_failure(void*self,const char*msg){
 if(!original_download_failure)stop("STOP download observation: original failure binding unavailable");
 if(cv66_owner()&&++download_failures<=8){char line[128];snprintf(line,sizeof(line),"OBS download: original failure handler called: %s",cv66_error_class(msg));logline(line);}
 original_download_failure(self,msg);
}
__attribute__((visibility("default"))) _Bool cv66_loader_error(void*) __asm__("_ZN10FileLoader7isErrorEv");
_Bool cv66_loader_error(void*self){
 if(!original_loader_error)stop("STOP download observation: original loader error binding unavailable");
 _Bool result=original_loader_error(self);
 if(result&&cv66_owner()&&!loader_error_reported){loader_error_reported=1;logline("OBS download: original FileLoader::isError returned true; original result preserved");}
 return result;
}
