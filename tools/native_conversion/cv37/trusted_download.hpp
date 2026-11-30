#pragma once
#include "../cv36/offline_http.hpp"
#include "../cv21/file_delivery.h"
#include <openssl/sha.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#include <array>
#include <atomic>
#include <cstring>
#include <memory>
#include <mutex>
#include <set>

// Source-only interface. No access to proprietary Cocos objects or native hooks.
namespace bf::cv37 {
using Digest=std::array<unsigned char,32>;
struct Entry {
    std::string url, request_destination, leaf;
    size_t bytes;
    Digest digest;
};
inline bool leaf_ok(std::string_view s) {
    return !s.empty() && s.size()<=200 && s.front()!='.' &&
        std::all_of(s.begin(),s.end(),[](char c){return (c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='.'||c=='_'||c=='-';});
}
inline bool destination_ok(std::string_view s,std::string_view leaf) {
    if(s.size()>4096||s.empty()||s.front()!='/'||s.find_first_of("\\\r\n")!=s.npos||!bf::cv36::printable(s))return false;
    size_t begin=1;
    while(begin<s.size()){
        size_t end=s.find('/',begin);
        auto part=s.substr(begin,end==s.npos?s.size()-begin:end-begin);
        if(!leaf_ok(part))return false;
        if(end==s.npos)return part==leaf;
        begin=end+1;
    }
    return false;
}
class Catalog {
    int fd_=-1;
    const std::vector<Entry> entries_;
    mutable std::mutex serial_;
    mutable bool uncertain_=false;
    static bf::cv36::Result failure(std::string why,int status=0){bf::cv36::Result r;r.status=status;r.error=std::move(why);return r;}
public:
    // Only source application setup may supply this already-open, private cache directory
    // and pinned asset catalog. Never open a path taken from a CCHttpRequest.
    Catalog(int trusted_dirfd,std::vector<Entry> entries):entries_(std::move(entries)){
        if(entries_.empty()||entries_.size()>16384)throw std::invalid_argument("catalog size");
        std::set<std::string> leaves, destinations, urls;
        for(const auto& e:entries_){
            auto target=bf::cv36::target_for(e.url);
            if(target.find('?')!=std::string::npos || (target.rfind("/content/",0)!=0&&target.rfind("/mst/",0)!=0)||
                !leaf_ok(e.leaf)||!destination_ok(e.request_destination,e.leaf)||!e.bytes||e.bytes>64u*1024u*1024u||
                !leaves.insert(e.leaf).second||!destinations.insert(e.request_destination).second||!urls.insert(e.url).second)
                throw std::invalid_argument("invalid or duplicate asset catalog entry");
        }
        fd_=fcntl(trusted_dirfd,F_DUPFD_CLOEXEC,0);
        struct stat s{};
        if(fd_<0||fstat(fd_,&s)||!S_ISDIR(s.st_mode)||s.st_uid!=geteuid()||(s.st_mode&0077)){
            if(fd_>=0)close(fd_);
            fd_=-1;throw std::invalid_argument("cache must be a private owned directory");
        }
    }
    ~Catalog(){if(fd_>=0)close(fd_);}
    Catalog(const Catalog&)=delete;Catalog& operator=(const Catalog&)=delete;
    bf::cv36::Result fetch(bf::cv36::Transport& transport,const std::string& url,
        const std::string& requested_destination,const std::vector<std::string>& headers,
        std::chrono::milliseconds timeout=std::chrono::seconds(90))const{
        std::unique_lock<std::mutex> guard(serial_,std::try_to_lock);
        if(!guard.owns_lock()||uncertain_)return failure("Local file publisher busy or durability uncertain");
        const auto it=std::find_if(entries_.begin(),entries_.end(),[&](const Entry& e){return e.url==url&&e.request_destination==requested_destination;});
        if(it==entries_.end())return failure("Local asset/destination not in pinned catalog");
        auto r=transport.request({"GET",url,{},headers},timeout);
        if(!r.success){r.body.clear();return r;}
        if(r.body.size()!=it->bytes)return failure("Local asset length mismatch",r.status);
        Digest actual{};
        if(!SHA256(reinterpret_cast<const unsigned char*>(r.body.data()),r.body.size(),actual.data())||actual!=it->digest)
            return failure("Local asset digest mismatch",r.status);
        int rc=bf_publish_full(fd_,it->leaf.c_str(),r.status,r.body.data(),r.body.size(),it->bytes);
        if(rc==BF_FILE_DURABILITY_UNKNOWN){uncertain_=true;return failure("Local asset published; durability unknown; no retry",r.status);}
        if(rc!=BF_FILE_OK)return failure("Local asset publication failed",r.status);
        r.body.clear(); // original file response is a completion, not an in-memory download
        return r;
    }
};
// Immutable registration before worker startup. The source app supplies the catalog;
// absent configuration remains fail closed. No owner paths embedded here.
inline std::shared_ptr<const Catalog>& catalog_slot(){static std::shared_ptr<const Catalog> slot;return slot;}
inline bool install_catalog(std::shared_ptr<const Catalog> catalog){
    if(!catalog)return false;
    std::shared_ptr<const Catalog> empty;
    return std::atomic_compare_exchange_strong(&catalog_slot(),&empty,std::move(catalog));
}
inline std::shared_ptr<const Catalog> catalog_snapshot(){return std::atomic_load(&catalog_slot());}
template<class RequestType,class ResponseType>
void complete_source_request(bf::cv36::Transport& transport,RequestType& request,ResponseType& response){
    if(request.getRequestType()!=RequestType::kHttpUnkown){bf::cv36::complete_source_request(transport,request,response);return;}
    auto fail=[&](const char* why){std::vector<char> empty;response.setResponseData(&empty);response.setResponseCode(0);response.setSucceed(false);response.setErrorBuffer(why);};
    auto catalog=catalog_snapshot();
    if(!catalog){fail("Local file catalog not configured");return;}
    int n=request.getRequestDataSize();
    if(n<=0||n>4097){fail("Invalid local destination length");return;}
    const char* p=request.getRequestData();
    if(!p){fail("Missing local destination");return;}
    std::string destination(p,static_cast<size_t>(n));
    if(destination.back()=='\0')destination.pop_back();
    if(destination.empty()||destination.find('\0')!=destination.npos){fail("Invalid local destination encoding");return;}
    const char* url=request.getUrl();
    if(!url){fail("Missing local URL");return;}
    auto r=catalog->fetch(transport,url,destination,request.getHeaders());
    response.setResponseCode(r.status);response.setResponseData(&r.body);response.setSucceed(r.success);response.setErrorBuffer(r.error.c_str());
}
}
