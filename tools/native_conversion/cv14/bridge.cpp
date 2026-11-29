// Derived from CV12 bridge. The C++ ABI is private to matching NDK r29 DSOs.
#include "bridge.h"
#include "embedded.hpp"
#include <atomic>
#include <memory>
#include <string>
#include <vector>
namespace {
using namespace bf::embedded;
constexpr size_t max_body=8u*1024u*1024u;
bool valid(bf_slice v,size_t cap){return v.size<=cap&&(!v.size||v.data);}
std::string copy(bf_slice v){return v.size?std::string(static_cast<const char*>(v.data),v.size):std::string{};}
bf_slice view(const std::string& s){return {s.data(),s.size()};}
struct Delivery {
    bf_completion_v1 callback; void* context; std::atomic<bool> done{false};
    Delivery(bf_completion_v1 cb,void* c):callback(cb),context(c){}
    void send(Response r) noexcept {
        if(done.exchange(true))return;
        try {
            std::vector<bf_header> headers;headers.reserve(r.headers.size());
            for(auto& [k,v]:r.headers)headers.push_back({view(k),view(v)});
            bf_response_v1 result{r.status,view(r.body),headers.data(),headers.size()};
            try { callback(context,&result); } catch(...) {}
        } catch(...) {
            bf_response_v1 result{500,{nullptr,0},nullptr,0};
            try { callback(context,&result); } catch(...) {}
        }
    }
};
}
extern "C" uint32_t bf_bridge_version(void){return 1;}
extern "C" int32_t bf_dispatch_v1(const bf_request_v1* in,bf_completion_v1 completion,void* context){
    if(!in||!completion||!valid(in->method,8)||!valid(in->target,8192)||!valid(in->body,max_body)||in->header_count>128||(in->header_count&&!in->headers))return BF_INVALID;
    try {
        Request r{copy(in->method),copy(in->target),copy(in->body),{}};
        r.headers.reserve(in->header_count);
        for(size_t i=0;i<in->header_count;++i){const auto& h=in->headers[i];if(!valid(h.name,128)||!valid(h.value,16384))return BF_INVALID;r.headers.emplace_back(copy(h.name),copy(h.value));}
        if(!normalize(r))return BF_INVALID;
        if(state()!=State::ready)return BF_NOT_READY;
        auto result=std::make_shared<Delivery>(completion,context);
        try {dispatch(std::move(r),[result](Response out){result->send(std::move(out));});}
        catch(...){result->send({500,"",{}});}
        return BF_ACCEPTED;
    }catch(...){return BF_INTERNAL;}
}
extern "C" int32_t bf_state_v1(void){return static_cast<int32_t>(bf::embedded::state());}
extern "C" int32_t bf_run_v1(bf_slice root){
    if(!valid(root,4096)||!root.size)return BF_INVALID;
    try {
        auto path=copy(root);
        if(path.front()!='/'||path.find('\0')!=std::string::npos)return BF_INVALID;
        if(state()!=State::cold)return BF_NOT_READY;
        run(path);
        return state()==State::stopped?BF_ACCEPTED:BF_INTERNAL;
    }catch(...){return BF_INTERNAL;}
}
