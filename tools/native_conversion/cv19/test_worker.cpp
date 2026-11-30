#include "worker_transport.hpp"
#include <cassert>
#include <thread>
#include <atomic>
#include <iostream>
using namespace bf::cv19;
using namespace std::chrono_literals;
static std::thread delayed;
static std::atomic<int> calls{0};
static void deliver(bf_completion_v1 cb,void* ctx,int code=200){
    char bytes[]={'a',0,'b'};
    bf_header h[]={{{"Set-Cookie",10},{"a=1",3}},{{"Set-Cookie",10},{"b=2",3}}};
    bf_response_v1 r{code,{bytes,3},h,2}; cb(ctx,&r); bytes[0]='z';
}
static int32_t inline_ok(const bf_request_v1*,bf_completion_v1 cb,void* ctx){++calls;deliver(cb,ctx,404);return BF_ACCEPTED;}
static int32_t async_ok(const bf_request_v1*,bf_completion_v1 cb,void* ctx){++calls;delayed=std::thread([=]{std::this_thread::sleep_for(50ms);deliver(cb,ctx);});return BF_ACCEPTED;}
static int32_t reject(const bf_request_v1*,bf_completion_v1,void*){++calls;return BF_NOT_READY;}
static int32_t malformed(const bf_request_v1*,bf_completion_v1 cb,void* ctx){++calls;cb(ctx,nullptr);return BF_ACCEPTED;}
int main(){
    bf_request_v1 req{};
    WorkerTransport a(inline_ok); auto r=a.request(req,100ms);
    assert(r.outcome==Outcome::reply && r.http_status==404 && r.body==std::string("a\0b",3));
    assert(r.headers.size()==2 && r.headers[0].second=="a=1" && r.headers[1].second=="b=2");
    WorkerTransport b(async_ok); r=b.request(req,500ms);delayed.join();assert(r.outcome==Outcome::reply && r.http_status==200);
    WorkerTransport c(async_ok);r=c.request(req,1ms);assert(r.outcome==Outcome::uncertain);int n=calls;
    assert(c.request(req,100ms).outcome==Outcome::uncertain && calls==n);delayed.join();
    assert(c.request(req,100ms).outcome==Outcome::uncertain && calls==n);
    WorkerTransport d(reject);r=d.request(req,100ms);assert(r.outcome==Outcome::rejected && r.bridge_code==BF_NOT_READY);
    WorkerTransport e(malformed);r=e.request(req,100ms);assert(r.outcome==Outcome::invalid_response && r.body.empty());
    assert(e.request(req,100ms).outcome==Outcome::uncertain);
    WorkerTransport f(nullptr); assert(f.request(req,100ms).outcome==Outcome::rejected);
    WorkerTransport g(async_ok);std::thread worker([&]{assert(g.request(req,500ms).outcome==Outcome::reply);});
    while(calls==n+2)std::this_thread::yield();
    assert(g.request(req,100ms).outcome==Outcome::busy);worker.join();delayed.join();
    std::cout<<"CV19 worker transport host regression PASS\n";
}
