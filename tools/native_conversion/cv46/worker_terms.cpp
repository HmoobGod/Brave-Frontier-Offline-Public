/* Included in the existing independently owned worker.cpp. Never runs on GL/UI. */
extern "C" JNIEXPORT jbyteArray JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeTermsPage(JNIEnv* e,jclass){
    try {
        const std::string method="GET",target="/bf/web/terms.htm",empty="";
        bf_request_v1 req{sl(method),sl(target),sl(empty),nullptr,0};
        auto reply=worker.request(req,std::chrono::seconds(30));
        bool html=false;
        for(const auto& h:reply.headers)if(h.first=="content-type"&&h.second.compare(0,9,"text/html")==0)html=true;
        if(reply.outcome!=bf::cv19::Outcome::reply||reply.http_status!=200||!html||reply.body.size()!=322){fail(e,"Local license notice unavailable");return nullptr;}
        auto n=static_cast<jsize>(reply.body.size());jbyteArray out=e->NewByteArray(n);
        if(out)e->SetByteArrayRegion(out,0,n,reinterpret_cast<const jbyte*>(reply.body.data()));
        return out;
    } catch(...){fail(e,"Local license notice failed");return nullptr;}
}
