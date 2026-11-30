#pragma once
#include "../cv14/bridge.h"
#include <chrono>
#include <condition_variable>
#include <memory>
#include <mutex>
#include <string>
#include <utility>
#include <vector>

// Worker-thread-only adapter. Caller publishes returned response through its
// existing Cocos response queue; no render callbacks or network fallback here.
namespace bf::cv19 {
enum class Outcome { reply, rejected, busy, uncertain, invalid_response };
struct Reply {
    Outcome outcome = Outcome::rejected;
    int32_t bridge_code = BF_INTERNAL;
    int32_t http_status = 0;
    std::string body;
    std::vector<std::pair<std::string,std::string>> headers;
};
using Dispatch = decltype(&bf_dispatch_v1);
class WorkerTransport {
    struct Pending {
        std::mutex mutex;
        std::condition_variable cv;
        bool done = false;
        Reply reply;
    };
    Dispatch dispatch_;
    std::mutex serial_;
    bool uncertain_ = false; // no retry after an unknown mutation outcome
    static std::string copy(bf_slice s, size_t cap) {
        if (s.size > cap || (s.size && !s.data)) throw 0;
        return s.size ? std::string(static_cast<const char*>(s.data),s.size) : std::string{};
    }
    static void complete(void* opaque, const bf_response_v1* r) noexcept {
        // CV14 guarantees one callback for accepted requests and none for rejections.
        std::unique_ptr<std::shared_ptr<Pending>> owner(static_cast<std::shared_ptr<Pending>*>(opaque));
        auto p = *owner;
        Reply out;
        out.bridge_code = BF_ACCEPTED;
        out.outcome = Outcome::invalid_response;
        try {
            if (!r || r->status < 100 || r->status > 599 || r->header_count > 128 ||
                (r->header_count && !r->headers)) throw 0;
            out.http_status = r->status;
            out.body = copy(r->body,64u*1024u*1024u);
            out.headers.reserve(r->header_count);
            for(size_t i=0;i<r->header_count;++i)
                out.headers.emplace_back(copy(r->headers[i].name,128),copy(r->headers[i].value,16384));
            out.outcome = Outcome::reply;
        } catch (...) {
            out.body.clear(); out.headers.clear(); out.http_status=0;
        }
        { std::lock_guard<std::mutex> guard(p->mutex); p->reply=std::move(out); p->done=true; }
        p->cv.notify_one();
    }
public:
    explicit WorkerTransport(Dispatch d):dispatch_(d){}
    Reply request(const bf_request_v1& req, std::chrono::milliseconds wait) {
        std::unique_lock<std::mutex> single(serial_,std::try_to_lock);
        Reply out;
        if(!single.owns_lock()){out.outcome=Outcome::busy;return out;}
        if(uncertain_){out.outcome=Outcome::uncertain;return out;}
        if(!dispatch_ || wait.count()<=0)return out;
        auto p=std::make_shared<Pending>();
        auto* context=new std::shared_ptr<Pending>(p);
        // The bridge copies input synchronously. Do not release callback context on timeout.
        const auto deadline=std::chrono::steady_clock::now()+wait;
        const int32_t rc=dispatch_(&req,&complete,context);
        if(rc!=BF_ACCEPTED){delete context;out.bridge_code=rc;return out;}
        std::unique_lock<std::mutex> guard(p->mutex);
        if(!p->cv.wait_until(guard,deadline,[&]{return p->done;})){
            uncertain_=true;out.bridge_code=rc;out.outcome=Outcome::uncertain;return out;
        }
        out=std::move(p->reply);
        if(out.outcome!=Outcome::reply)uncertain_=true;
        return out;
    }
};
}
