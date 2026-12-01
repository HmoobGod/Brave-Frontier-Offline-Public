/* Fixed in-process guest route using only the host-generated private key.
 * Source contract: pinned community AccountController::HandleGuest.
 * No external transport, arbitrary target, credential logging, or retry. */
#include "guest_wire.hpp"
extern "C" JNIEXPORT jbyteArray JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeGuestLogin(JNIEnv* e,jclass,jstring identity){
    if(!identity||bf_state_v1()!=2){fail(e,"Local guest not ready");return nullptr;}
    if(e->GetStringUTFLength(identity)!=38){fail(e,"Local guest identity invalid");return nullptr;}
    const char* p=e->GetStringUTFChars(identity,nullptr);
    if(!p)return nullptr;
    std::string key;
    try{key.assign(p,38);}catch(...){e->ReleaseStringUTFChars(identity,p);fail(e,"Local guest identity unavailable");return nullptr;}
    e->ReleaseStringUTFChars(identity,p);
    try{
        std::string target;if(!cv52::guest_target(key,target)){fail(e,"Local guest identity invalid");return nullptr;}
        static std::mutex guest_lock; static bool attempted=false;
        {std::lock_guard<std::mutex> guard(guest_lock);if(attempted){fail(e,"Local guest already attempted");return nullptr;}attempted=true;}
        const std::string method="GET",empty="";
        bf_request_v1 req{sl(method),sl(target),sl(empty),nullptr,0};
        auto reply=worker.request(req,std::chrono::seconds(30));
        bool json=false;for(const auto& h:reply.headers)if(h.first=="content-type"&&cv52::json_type(h.second))json=true;
        if(reply.outcome!=bf::cv19::Outcome::reply||reply.http_status!=200||!json||reply.body.empty()||reply.body.size()>4096){fail(e,"Local guest unavailable or uncertain; no retry");return nullptr;}
        auto n=static_cast<jsize>(reply.body.size());jbyteArray out=e->NewByteArray(n);
        if(out)e->SetByteArrayRegion(out,0,n,reinterpret_cast<const jbyte*>(reply.body.data()));
        return out;
    }catch(...){fail(e,"Local guest unavailable; no retry");return nullptr;}
}
