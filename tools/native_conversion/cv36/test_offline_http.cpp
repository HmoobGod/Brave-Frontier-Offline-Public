#include "offline_http.hpp"
#include <cassert>
#include <iostream>
#include <thread>
#include <atomic>
using namespace bf::cv36;
static int calls=0,status=200;static bool delayed=false;
static std::string target,body;static std::vector<std::pair<std::string,std::string>> headers;
static std::thread late;
static std::string str(bf_slice s){return s.size?std::string(static_cast<const char*>(s.data),s.size):"";}
static int32_t dispatch(const bf_request_v1* in,bf_completion_v1 callback,void* context){
 ++calls;target=str(in->target);body=str(in->body);headers.clear();for(size_t i=0;i<in->header_count;++i)headers.emplace_back(str(in->headers[i].name),str(in->headers[i].value));
 auto complete=[=]{const char raw[]={'a',0,'b'};bf_header h[]={{{"Set-Cookie",10},{"a=1",3}},{{"Set-Cookie",10},{"b=2",3}}};bf_response_v1 response{status,{raw,3},h,2};callback(context,&response);};
 if(delayed)late=std::thread([=]{std::this_thread::sleep_for(std::chrono::milliseconds(40));complete();});else complete();return BF_ACCEPTED;
}
struct Req{enum Type{kHttpGet,kHttpPost,kHttpUnkown};Type type=kHttpGet;std::string url="https://bf-offline.invalid/dls",data;std::vector<std::string> h;Type getRequestType(){return type;}const char* getUrl(){return url.c_str();}std::vector<std::string> getHeaders(){return h;}int getRequestDataSize(){return static_cast<int>(data.size());}char* getRequestData(){assert(!data.empty());return data.data();}};
struct Resp{int status=-1;bool ok=false;std::vector<char> data;std::string error;void setResponseCode(int n){status=n;}void setResponseData(std::vector<char>* v){data=*v;}void setSucceed(bool b){ok=b;}void setErrorBuffer(const char* s){error=s;}};
int main(){Transport t(dispatch);int checks=0;auto check=[&](bool x){assert(x);++checks;};
 Request r{"GET","https://bf-offline.invalid/dls?dn=a%20b&x=%7B%7D",{}, {"Accept: application/json","Host: bf-offline.invalid","X-Test:  a","X-Test: b"}};
 auto a=t.request(r);check(a.success&&a.status==200&&calls==1);check(target=="/dls?dn=a%20b&x=%7B%7D");check(a.body==std::vector<char>({'a',0,'b'}));check(a.headers.size()==2&&a.headers[1].second=="b=2");check(headers.size()==3&&headers[1].second=="a"&&headers[2].second=="b");
 for(auto url:{"https://bf-offline.invalid.evil/dls","http://bf-offline.invalid/dls","https://example.invalid/dls","https://bf-offline.invalid@other/dls","https://bf-offline.invalid:443/dls","https://bf-offline.invalid//dls","https://bf-offline.invalid/../dls","https://bf-offline.invalid/%2e%2e/dls","https://bf-offline.invalid/dls#x","https://bf-offline.invalid/dls?bad=%ZZ","https://bf-offline.invalid/a\\b","https://bf-offline.invalid/dls?x=a b"}){auto bad=r;bad.url=url;check(!t.request(bad).success&&calls==1);}
 for(auto header:{"Range: bytes=1-","Proxy-Authorization: bad","X: a\r\nb: c","NoColon","Bad Name: x","Upgrade: websocket"}){auto bad=r;bad.headers={header};check(!t.request(bad).success&&calls==1);}
 auto bad=r;bad.method="DELETE";check(!t.request(bad).success&&calls==1);bad=r;bad.body="x";check(!t.request(bad).success&&calls==1);
 r.method="POST";r.url="https://bf-offline.invalid/bf/gme/action.php";r.body=std::string("x\0y",3);r.headers={"Content-Type: application/json","Content-Length: 99"};a=t.request(r);check(a.success&&calls==2&&body==r.body);check(headers.size()==1&&headers[0].first=="Content-Type");
 status=503;a=t.request(r);check(!a.success&&a.status==503&&a.body.size()==3);status=302;a=t.request(r);check(!a.success&&a.status==302&&calls==4);status=200;
 Req q;Resp p;complete_source_request(t,q,p);check(p.ok&&p.status==200&&p.data.size()==3);q.type=Req::kHttpPost;q.data.clear();complete_source_request(t,q,p);check(p.ok&&body.empty());q.data=std::string("z\0q",3);complete_source_request(t,q,p);check(p.ok&&body==q.data);q.type=Req::kHttpUnkown;int before=calls;complete_source_request(t,q,p);check(!p.ok&&calls==before);
 delayed=true;a=t.request(r,std::chrono::milliseconds(1));check(!a.success);before=calls;check(!t.request(r).success&&calls==before);late.join();check(!t.request(r).success&&calls==before);
 std::cout<<"PASS: "<<checks<<" source worker transport checks\n";
}
