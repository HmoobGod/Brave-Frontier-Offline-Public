/* Original-method stand-ins only; no native engine execution. */
#include <assert.h>
#include "route.c"
static unsigned checks,succ,fail,polls;
static _Bool result;
static char sample[]="abc";
#define CK(x) do{assert(x);++checks;}while(0)
static void success(void*p,int n,const void*d){assert(p==sample&&n==3&&d==sample);succ++;}
static void failure(void*p,const char*s){assert(p==sample&&s==sample);fail++;}
static _Bool poll_error(void*p){assert(p==sample);polls++;return result;}
int main(void){
 original_download_success=success;original_download_failure=failure;original_loader_error=poll_error;
 mailbox.owner=pthread_self();armed=1;
 for(unsigned i=0;i<147;i++)cv66_download_success(sample,3,sample);
 CK(succ==147&&download_successes==147);
 cv66_download_failure(sample,sample);CK(fail==1&&download_failures==1);
 CK(!strcmp(cv66_error_class("Invalid file. Expected len:12 received:1"),"original length validation"));
 CK(!strcmp(cv66_error_class("Invalid server response. Code:503"),"original HTTP status validation"));
 CK(!strcmp(cv66_error_class("Failed to allocate memory."),"original memory allocation"));
 CK(!strcmp(cv66_error_class("Offline asset route rejected"),"local transport rejection"));
 CK(!strcmp(cv66_error_class("sensitive fake data"),"other original error (message withheld)"));
 CK(!strcmp(cv66_error_class(0),"empty message"));
 CK(!cv66_loader_error(sample));result=1;CK(cv66_loader_error(sample));CK(cv66_loader_error(sample));
 CK(polls==3&&loader_error_reported==1);result=0;CK(!cv66_loader_error(sample));
 capacity_config_owner=pthread_self();capacity_ready=1;capacity_render_ready=1;local_leases=8;CK(route_capacity());
 CK(cv49_capacity_policy(4,1,1)==0);CK(cv49_capacity_policy(8,1,1)==1);CK(cv49_capacity_policy(8,0,1)==-1);CK(cv49_capacity_policy(8,1,0)==-1);
 printf("%u CV66 callback forwarding, original error preservation and capacity checks PASS\n",checks);
 return 0;
}
