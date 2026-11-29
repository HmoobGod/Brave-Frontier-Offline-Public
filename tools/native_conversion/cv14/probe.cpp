// Standalone Android diagnostic only. Run with an explicitly disposable data root.
// No socket client, no external URL, no owner account, no APK installation.
#include "bridge.h"
#include <chrono>
#include <condition_variable>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <mutex>
#include <string>
#include <thread>
#include <fcntl.h>
#include <unistd.h>
using namespace std::chrono_literals;
namespace fs=std::filesystem;
[[noreturn]] static void finish(int n,const char* msg){std::fprintf(stderr,"%s\n",msg);std::fflush(nullptr);std::_Exit(n);}
static bf_slice slice(const std::string& s){return {s.data(),s.size()};}
struct Result {std::mutex m;std::condition_variable cv;bool done=false;int code=0;std::string body;};
static void complete(void* context,const bf_response_v1* r) noexcept{
    auto& x=*static_cast<Result*>(context);
    try{
        std::lock_guard<std::mutex> l(x.m);
        x.code=r->status;
        if(r->body.size)x.body.assign(static_cast<const char*>(r->body.data),r->body.size);
        x.done=true;x.cv.notify_one();
    }catch(...){finish(7,"callback copy failed");}
}
static void receipt(const fs::path& p,const std::string& s){
    int fd=open(p.c_str(),O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW|O_CLOEXEC,0600);
    if(fd<0)finish(8,"receipt create failed");
    size_t off=0;
    while(off<s.size()){
        auto n=write(fd,s.data()+off,s.size()-off);
        if(n<=0)finish(8,"receipt write failed");
        off+=static_cast<size_t>(n);
    }
    if(fsync(fd)||close(fd))finish(8,"receipt sync failed");
}
static void get(const std::string& path,const fs::path& out){
    std::string method="GET"; Result result;
    bf_request_v1 r{slice(method),slice(path),{nullptr,0},nullptr,0};
    auto accepted=bf_dispatch_v1(&r,complete,&result);
    if(accepted!=BF_ACCEPTED)finish(5,"request not admitted");
    std::unique_lock<std::mutex> l(result.m);
    if(!result.cv.wait_for(l,30s,[&]{return result.done;}))
        finish(6,"request completion timeout; no retry");
    std::fprintf(stderr,"HTTP %d, body bytes %zu\n",result.code,result.body.size());
    if(result.code!=200||result.body.empty())finish(7,"unexpected HTTP reply");
    receipt(out,result.body);
}
int main(int argc,char** argv){
    if(argc!=3||std::string(argv[1])!="--disposable-root")finish(2,"usage: probe --disposable-root ABSOLUTE_PATH");
    try{
        auto root=fs::path(argv[2]);
        if(!root.is_absolute()||fs::canonical(root)!=root||!fs::is_directory(root/"save")||fs::is_symlink(root/"save")||!fs::is_empty(root/"save"))finish(2,"fresh disposable save required");
        for(auto dir:{"game_content","scratch","mst","system","archive"})if(!fs::is_directory(root/dir)||fs::is_symlink(root/dir))finish(2,"staged directory missing or symlink");
        auto dls=root/"scratch"/"cv14_dls.json";
        auto guest=root/"scratch"/"cv14_guest.json";
        if(fs::exists(dls)||fs::is_symlink(dls)||fs::exists(guest)||fs::is_symlink(guest))finish(2,"refuse overwrite");
        if(bf_bridge_version()!=1||bf_state_v1()!=0)finish(3,"unexpected initial ABI or state");
        std::string path=root.string();
        std::thread([path]{auto rc=bf_run_v1(slice(path));std::fprintf(stderr,"server returned %d\n",rc);}).detach();
        auto until=std::chrono::steady_clock::now()+120s;
        while(bf_state_v1()!=2){
            if(bf_state_v1()>=3||std::chrono::steady_clock::now()>=until)finish(4,"server not ready");
            std::this_thread::sleep_for(100ms);
        }
        get("/dls",dls);
        // One synthetic fresh guest, following pinned upstream wire-test parameter names.
        get("/accounts/guest/login/?dn=cv14-disposable&dp=Android&vid=11111111-2222-4333-8444-555555555555&v=11&ak=0000000000000000&device_id=&altvid=66666666-7777-4888-8999-aaaaaaaaaaaa&identifiers=%7B%22android_id%22%3A%221234567890abcdef%22%7D&daid=11111111-2222-4333-8444-555555555555",guest);
        finish(0,"DLS and guest HTTP replies captured privately; JSON/token semantics require validation; Initialize not attempted");
    }catch(...){finish(2,"probe exception");}
}
