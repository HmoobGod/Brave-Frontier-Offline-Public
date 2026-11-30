// CV20 diagnostic: actual CV19 WorkerTransport linked against CV14 C ABI.
// No game client, owner accounts, network transport, or public private data.
#include "../cv19/worker_transport.hpp"
#include <filesystem>
#include <fstream>
#include <thread>
#include <cstdlib>
#include <iostream>
#include <fcntl.h>
#include <unistd.h>
namespace fs=std::filesystem;
using namespace std::chrono_literals;
using namespace bf::cv19;
[[noreturn]] static void fail(int rc){std::_Exit(rc);}
static bf_slice sl(const std::string& s){return {s.data(),s.size()};}
static void publish(const fs::path& target,const std::string& bytes){
    auto tmp=target;tmp+=".tmp";
    if(fs::exists(target))fail(15);
    int fd=open(tmp.c_str(),O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW|O_CLOEXEC,0600);
    if(fd<0)fail(15);
    for(size_t at=0;at<bytes.size();){
        auto n=write(fd,bytes.data()+at,bytes.size()-at);
        if(n<=0)fail(16);
        at+=static_cast<size_t>(n);
    }
    if(fsync(fd)||close(fd)||rename(tmp.c_str(),target.c_str()))fail(16);
}
static std::string read_input(const fs::path& p){
    auto deadline=std::chrono::steady_clock::now()+60s;
    while(!fs::exists(p)){
        if(std::chrono::steady_clock::now()>=deadline)fail(20);
        std::this_thread::sleep_for(50ms);
    }
    if(fs::is_symlink(p)||!fs::is_regular_file(p)||fs::file_size(p)>1024*1024)fail(21);
    std::ifstream in(p,std::ios::binary);
    std::string bytes((std::istreambuf_iterator<char>(in)),{});
    if(!in||bytes.empty()||bytes.size()>1024*1024)fail(22);
    return bytes;
}
int main(int argc,char** argv){
    try {
        bool restart=argc==3&&std::string(argv[1])=="--disposable-restart";
        if(argc!=3||(!restart&&std::string(argv[1])!="--disposable-root"))fail(2);
        fs::path root(argv[2]);auto scratch=root/"scratch";
        if(!root.is_absolute()||fs::canonical(root)!=root||bf_bridge_version()!=1||bf_state_v1()!=0)fail(2);
        for(auto n:{"save","scratch","mst","system","archive","game_content"})
            if(fs::is_symlink(root/n)||!fs::is_directory(root/n))fail(2);
        if(!fs::is_empty(scratch)||(!restart&&!fs::is_empty(root/"save")))fail(2);
        std::thread([p=root.string()]{bf_run_v1(sl(p));}).detach();
        auto until=std::chrono::steady_clock::now()+120s;
        while(bf_state_v1()!=2){
            if(bf_state_v1()>=3||std::chrono::steady_clock::now()>=until)fail(4);
            std::this_thread::sleep_for(100ms);
        }
        WorkerTransport worker(&bf_dispatch_v1);
        auto call=[&](std::string method,std::string target,std::string body,const char* out){
            std::string k="Content-Type",v="application/json";bf_header h{sl(k),sl(v)};
            bf_request_v1 req{sl(method),sl(target),sl(body),body.empty()?nullptr:&h,body.empty()?size_t(0):size_t(1)};
            auto r=worker.request(req,60s);
            if(r.outcome!=Outcome::reply||r.http_status!=200||r.body.empty())fail(17);
            publish(scratch/out,r.body);
            // Only aggregate header counts; never print cookie/session contents.
            size_t cookies=0;for(const auto& h:r.headers)if(h.first=="set-cookie"||h.first=="Set-Cookie")++cookies;
            std::cerr<<"HTTP "<<r.http_status<<" bytes "<<r.body.size()<<" headers "<<r.headers.size()<<" cookie headers "<<cookies<<"\n";
        };
        auto action=[&](const char* in,const char* out){call("POST","/bf/gme/action.php",read_input(scratch/in),out);};
        call("GET","/dls","","cv18_dls.json");
        call("GET","/accounts/guest/login/?dn=cv18-disposable&dp=Android&v=16&identifiers=%7B%22android_id%22%3A%22ab3489cd11880700%22%7D","","cv18_guest.json");
        if(!restart){action("cv18_init_req.json","cv18_init_rsp.json");action("cv18_create_req.json","cv18_create_rsp.json");}
        action("cv18_resume_req.json","cv18_resume_rsp.json");action("cv18_user_req.json","cv18_user_rsp.json");
        std::_Exit(0);
    } catch(...) {fail(30);}
}
