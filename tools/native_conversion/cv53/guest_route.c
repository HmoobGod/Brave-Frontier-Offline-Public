#include "guest_route.h"
#include <string.h>
#include <stdio.h>
static int hex(unsigned char c){return(c>='0'&&c<='9')||(c>='a'&&c<='f')||(c>='A'&&c<='F');}
int cv53_key_valid(const char*k,size_t n){if(!k||n!=38||memcmp(k,"local-",6))return 0;int nz=0;for(size_t i=6;i<n;i++){if(!hex(k[i])||(k[i]>='A'&&k[i]<='F'))return 0;nz|=k[i]!='0';}return nz;}
int cv53_guest_url(const char*s,size_t n){
 static const char *origins[]={"https://bf-offline.invalid/","http://bf-offline.invalid/"};
 static const char *keys[]={"dn","dp","vid","v","ak","device_id","altvid","identifiers","daid"};
 if(!s||!n||n>8192)return 0;
 size_t i=0;for(unsigned j=0;j<2;j++){size_t k=strlen(origins[j]);if(n>k&&!memcmp(s,origins[j],k)){i=k;break;}}if(!i)return 0;
 int kind=0;const char*path="accounts/guest/get/";size_t k=strlen(path);if(n>i+k&&!memcmp(s+i,path,k))kind=CV53_LOOKUP;else{path="accounts/guest/login/";k=strlen(path);if(n>i+k&&!memcmp(s+i,path,k))kind=CV53_LOGIN;}
 if(!kind||s[i+k]!='?')return 0;
 i+=k+1;if(i==n)return 0;unsigned seen=0;
 while(i<n){size_t begin=i;while(i<n&&s[i]!='='&&s[i]!='&')i++;if(i==n||s[i]!='=')return 0;unsigned bit=0;for(unsigned j=0;j<sizeof(keys)/sizeof(*keys);j++)if(i-begin==strlen(keys[j])&&!memcmp(s+begin,keys[j],i-begin)){bit=1u<<j;break;}if(!bit||(seen&bit))return 0;seen|=bit;i++;
  while(i<n&&s[i]!='&'){unsigned char c=s[i++];if(c=='%'){if(n-i<2||!hex(s[i])||!hex(s[i+1]))return 0;i+=2;}else if(!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||(c&&strchr("-_.~+/=",c))))return 0;}
  if(i<n&&++i==n)return 0;
 }return kind;
}
int cv53_next(int completed,int requested){return (completed==0&&requested==CV53_DLS)||(completed==CV53_DLS&&(requested==CV53_LOOKUP||requested==CV53_LOGIN))||(completed==CV53_LOOKUP&&requested==CV53_LOGIN);}
int cv53_target(int kind,const char*k,char*out,size_t n){if(!out||!n)return 0;out[0]=0;if(!k||!cv53_key_valid(k,strlen(k))||(kind!=CV53_LOOKUP&&kind!=CV53_LOGIN))return 0;int rc=snprintf(out,n,"/accounts/guest/%s/?device_id=%s",kind==CV53_LOOKUP?"get":"login",k);if(rc<0||(size_t)rc>=n){out[0]=0;return 0;}return 1;}
int cv53_guest_response(const bf_response_v1*r){if(!r||r->status!=200||!r->body.data||!r->body.size||r->body.size>4096||r->header_count>128||(r->header_count&&!r->headers))return 0;unsigned count=0;for(size_t i=0;i<r->header_count;i++){const bf_header*h=&r->headers[i];if(h->name.size==12&&h->name.data&&!memcmp(h->name.data,"content-type",12)){const char*v=h->value.data;if(!v||h->value.size<16||memcmp(v,"application/json",16)||(h->value.size>16&&v[16]!=';'))return 0;count++;}}return count==1;}
