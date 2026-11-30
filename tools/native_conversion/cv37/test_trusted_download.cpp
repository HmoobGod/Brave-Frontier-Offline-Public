#include "trusted_download.hpp"
#include <cassert>
#include <fstream>
#include <iostream>
#include <filesystem>
#include <thread>
using namespace bf::cv37;
static int calls, status=200;static std::string response("asset\0bytes",11);
static std::string target;static bool late=false;static std::thread callback_thread;
static int32_t dispatch(const bf_request_v1* req,bf_completion_v1 cb,void* ctx){
    ++calls;target.assign(static_cast<const char*>(req->target.data),req->target.size);
    assert(std::string(static_cast<const char*>(req->method.data),req->method.size)=="GET");assert(req->body.size==0);
    auto body=response;int code=status;
    auto complete=[=]{bf_response_v1 out{code,{body.data(),body.size()},nullptr,0};cb(ctx,&out);};
    if(late)callback_thread=std::thread([=]{std::this_thread::sleep_for(std::chrono::milliseconds(35));complete();});else complete();return BF_ACCEPTED;
}
static Digest digest(const std::string& s){Digest d{};assert(SHA256(reinterpret_cast<const unsigned char*>(s.data()),s.size(),d.data()));return d;}
static std::string read(const std::filesystem::path& p){std::ifstream f(p,std::ios::binary);return std::string(std::istreambuf_iterator<char>(f),{});}
static void write(const std::filesystem::path& p,const std::string& s){std::ofstream f(p,std::ios::binary);f.write(s.data(),s.size());}
struct Req{enum Type{kHttpGet,kHttpPost,kHttpUnkown};Type type=kHttpUnkown;std::string url,dest;std::vector<std::string> headers;Type getRequestType(){return type;}const char* getUrl(){return url.c_str();}int getRequestDataSize(){return static_cast<int>(dest.size());}char* getRequestData(){assert(!dest.empty());return dest.data();}std::vector<std::string> getHeaders(){return headers;}};
struct Resp{int status=-1;bool ok=true;std::vector<char> body={'x'};std::string error;void setResponseCode(int n){status=n;}void setResponseData(std::vector<char>* b){body=*b;}void setSucceed(bool b){ok=b;}void setErrorBuffer(const char* s){error=s;}};
int main(int argc,char** argv){
    int checks=0;auto check=[&](bool b){if(!b){std::cerr<<"FAIL check "<<checks+1<<"\n";std::abort();}++checks;};
    auto reject=[&](auto f){try{f();check(false);}catch(const std::invalid_argument&){check(true);}};
    char temp[]="/tmp/bf-cv37-XXXXXX";assert(mkdtemp(temp));std::filesystem::path dir(temp),file=dir/"asset.bin",other=dir/"other.bin";
    int fd=open(temp,O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);assert(fd>=0);
    std::string url="https://bf-offline.invalid/content/asset.bin";Entry e{url,file.string(),"asset.bin",response.size(),digest(response)};
    reject([&]{Catalog c(-1,{e});});reject([&]{Catalog c(fd,{});});
    for(auto invalid:{"../asset.bin",".asset.bin","foo/bar","", "asset\\bin"}){auto bad=e;bad.leaf=invalid;reject([&]{Catalog c(fd,{bad});});}
    for(auto invalid:{"https://example.invalid/content/asset.bin","https://bf-offline.invalid/dls","https://bf-offline.invalid/content/asset.bin?x=1"}){auto bad=e;bad.url=invalid;reject([&]{Catalog c(fd,{bad});});}
    auto bad=e;bad.request_destination="/tmp/../asset.bin";reject([&]{Catalog c(fd,{bad});});bad=e;bad.bytes=0;reject([&]{Catalog c(fd,{bad});});
    reject([&]{Catalog c(fd,{e,e});});chmod(temp,0755);reject([&]{Catalog c(fd,{e});});chmod(temp,0700);
    auto catalog=std::make_shared<Catalog>(fd,std::vector<Entry>{e});bf::cv36::Transport transport(dispatch);
    Req req;req.url=url;req.dest=file.string();Resp resp;
    bf::cv37::complete_source_request(transport,req,resp);check(!resp.ok&&calls==0&&resp.body.empty());
    check(!install_catalog(nullptr));check(install_catalog(catalog));check(!install_catalog(catalog));close(fd);
    write(file,"partial");bf::cv37::complete_source_request(transport,req,resp);check(resp.ok&&resp.status==200&&calls==1);check(read(file)==response&&resp.body.empty());check(target=="/content/asset.bin");
    req.dest=file.string()+std::string(1,'\0');bf::cv37::complete_source_request(transport,req,resp);check(resp.ok&&calls==2);
    req.dest=file.string()+std::string("\0x",2);bf::cv37::complete_source_request(transport,req,resp);check(!resp.ok&&calls==2);
    req.dest=other.string();bf::cv37::complete_source_request(transport,req,resp);check(!resp.ok&&calls==2&&!std::filesystem::exists(other));
    req.dest.clear();bf::cv37::complete_source_request(transport,req,resp);check(!resp.ok&&calls==2);
    req.dest=file.string();req.url="https://example.invalid/content/asset.bin";bf::cv37::complete_source_request(transport,req,resp);check(!resp.ok&&calls==2);
    req.url=url;req.headers={"Range: bytes=1-"};bf::cv37::complete_source_request(transport,req,resp);check(!resp.ok&&calls==2&&read(file)==response);req.headers.clear();
    auto original=response;response="wrong";bf::cv37::complete_source_request(transport,req,resp);check(!resp.ok&&resp.status==200&&calls==3&&read(file)==original);
    response=original;response[0]='X';bf::cv37::complete_source_request(transport,req,resp);check(!resp.ok&&calls==4&&read(file)==original);response=original;
    status=503;bf::cv37::complete_source_request(transport,req,resp);check(!resp.ok&&resp.status==503&&calls==5&&read(file)==original&&resp.body.empty());
    status=206;bf::cv37::complete_source_request(transport,req,resp);check(!resp.ok&&resp.status==206&&calls==6&&read(file)==original);status=200;
    write(dir/".bf-download-asset.bin","stale");bf::cv37::complete_source_request(transport,req,resp);check(!resp.ok&&calls==7&&read(file)==original&&read(dir/".bf-download-asset.bin")=="stale");std::filesystem::remove(dir/".bf-download-asset.bin");
    // A destination symlink is replaced atomically, never followed.
    write(other,"protected");std::filesystem::remove(file);std::filesystem::create_symlink(other,file);bf::cv37::complete_source_request(transport,req,resp);check(resp.ok&&read(file)==original&&read(other)=="protected"&&!std::filesystem::is_symlink(file));
    auto before=calls;late=true;auto r=catalog->fetch(transport,url,file.string(),{},std::chrono::milliseconds(1));check(!r.success&&calls==before+1&&read(file)==original);callback_thread.join();late=false;r=catalog->fetch(transport,url,file.string(),{});check(!r.success&&calls==before+1);
    // Optional private actual asset bytes: fixture bridge only, no production or genuine backend claim.
    if(argc==2){std::string bytes=read(argv[1]);assert(!bytes.empty());response=bytes;auto p=dir/"wallpaper.jpg";int dirfd=open(temp,O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);assert(dirfd>=0);
        Entry actual{"https://bf-offline.invalid/content/wallpaper/title_logo20151028.jpg",p.string(),"wallpaper.jpg",bytes.size(),digest(bytes)};
        Catalog c(dirfd,{actual});close(dirfd);bf::cv36::Transport fresh(dispatch);auto rr=c.fetch(fresh,actual.url,p.string(),{});check(rr.success&&rr.body.empty()&&read(p)==bytes);response[0]^=1;rr=c.fetch(fresh,actual.url,p.string(),{});check(!rr.success&&read(p)==bytes);
    }
    std::filesystem::remove_all(dir);std::cout<<"PASS: "<<checks<<" trusted file delivery checks\n";
}
