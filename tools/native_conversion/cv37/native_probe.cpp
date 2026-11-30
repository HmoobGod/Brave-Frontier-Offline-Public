#include "trusted_download.hpp"
#include <cstdio>
#include <fstream>
#include <thread>
#include <chrono>
using namespace bf::cv37;
static void require(bool ok,const char* what){if(!ok){std::fprintf(stderr,"FAIL: %s\n",what);std::fflush(stderr);_exit(1);}}
static Digest hex(const char* value){Digest d{};require(std::strlen(value)==64,"digest width");for(size_t i=0;i<32;i++){unsigned byte=0;require(std::sscanf(value+2*i,"%2x",&byte)==1,"digest syntax");d[i]=static_cast<unsigned char>(byte);}return d;}
static std::string load(const std::string& p){std::ifstream f(p,std::ios::binary);return std::string(std::istreambuf_iterator<char>(f),{});}
int main(int argc,char** argv){
 require(argc==3&&std::string(argv[1])=="--disposable-root"&&argv[2][0]=='/'&&geteuid()!=0,"private disposable root");
 require(bf_bridge_version()==1&&bf_state_v1()==0,"exact bridge cold");
 std::string root=argv[2],dir=root+"/scratch";
 int fd=open(dir.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);require(fd>=0,"scratch fd");
 std::vector<Entry> entries={
  {"https://bf-offline.invalid/content/home/home_new_btn_menu3.png",dir+"/home.bin","home.bin",4096,hex("f9e5dd25cfd9ff64444c0a8ff224fccfd22e3fbe95eb4d4cefb8753761bc164d")},
  {"https://bf-offline.invalid/content/wallpaper/title_logo20151028.jpg",dir+"/wallpaper.bin","wallpaper.bin",967326,hex("26317c9fa8bcaaca3c52d5fa717c19cf849428ae31945eeb84e3972c949e6fae")},
  {"https://bf-offline.invalid/mst/Ver1002_B57MJYoF.dat",dir+"/mst.bin","mst.bin",731352,hex("c742f537867436f6da7f06e8cc1f224b424f0dbc2c155af0c6303359d69d1633")},
  {"https://bf-offline.invalid/content/not-present-cv37.png",dir+"/missing.bin","missing.bin",4096,hex("f9e5dd25cfd9ff64444c0a8ff224fccfd22e3fbe95eb4d4cefb8753761bc164d")}};
 Catalog catalog(fd,entries);close(fd);
 std::thread([root]{bf_run_v1({root.data(),root.size()});}).detach();
 auto deadline=std::chrono::steady_clock::now()+std::chrono::seconds(150);
 while(bf_state_v1()!=2){require(bf_state_v1()<3&&std::chrono::steady_clock::now()<deadline,"worker READY");std::this_thread::sleep_for(std::chrono::milliseconds(100));}
 std::puts("PASS: actual embedded ARM64 worker READY");std::fflush(stdout);
 bf::cv36::Transport transport(&bf_dispatch_v1);
 auto dls=transport.request({"GET","https://bf-offline.invalid/dls",{}, {}});
 require(dls.success&&dls.status==200&&std::string(dls.body.begin(),dls.body.end()).find("\"SREE\"")!=std::string::npos,"actual local DLS response");
 std::puts("PASS: actual local DLS envelope via CV36 transport");std::fflush(stdout);
 {std::ofstream partial(entries[0].request_destination,std::ios::binary);partial<<"partial";}
 for(size_t i=0;i<3;i++){
  auto& e=entries[i];auto r=catalog.fetch(transport,e.url,e.request_destination,{});
  require(r.success&&r.status==200&&r.body.empty(),"trusted file completion");
  auto data=load(e.request_destination);Digest d{};SHA256(reinterpret_cast<const unsigned char*>(data.data()),data.size(),d.data());require(data.size()==e.bytes&&d==e.digest,"persisted bytes");
  std::printf("PASS: actual server asset %s (%zu bytes)\n",e.leaf.c_str(),data.size());std::fflush(stdout);
 }
 auto rejected=catalog.fetch(transport,entries[0].url,dir+"/unregistered.bin",{});require(!rejected.success,"unregistered destination rejected");
 auto missing=catalog.fetch(transport,entries[3].url,entries[3].request_destination,{});require(!missing.success&&missing.status==503&&access(entries[3].request_destination.c_str(),F_OK)!=0,"missing asset rejected");
 auto data=load(entries[0].request_destination);Digest d{};SHA256(reinterpret_cast<const unsigned char*>(data.data()),data.size(),d.data());require(d==entries[0].digest,"existing asset preserved");
 std::puts("PASS: actual CV37 catalog delivery, rejection and preservation; standalone probe, not original client");std::fflush(stdout);_exit(0);
}
