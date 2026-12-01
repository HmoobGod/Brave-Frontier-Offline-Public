/* Fixed CV37 resource routes; called only on the existing downloader worker. */
extern "C" JNIEXPORT jbyteArray JNICALL Java_org_bravefrontier_cv29activity_LocalWorker_nativeResource(JNIEnv* e,jclass,jint id){
    static const char* const targets[]={"/content/home/home_new_btn_menu3.png","/content/wallpaper/title_logo20151028.jpg","/mst/Ver1002_B57MJYoF.dat"};
    static const size_t sizes[]={4096,967326,731352};
    try{
        if(id<0||id>=3){fail(e,"Offline asset route rejected");return nullptr;}
        const std::string method="GET",target=targets[id],empty="";
        bf_request_v1 req{sl(method),sl(target),sl(empty),nullptr,0};
        auto reply=worker.request(req,std::chrono::seconds(30));
        if(reply.outcome!=bf::cv19::Outcome::reply||reply.http_status!=200||reply.body.size()!=sizes[id]){fail(e,"Offline asset unavailable");return nullptr;}
        auto n=static_cast<jsize>(reply.body.size());jbyteArray out=e->NewByteArray(n);
        if(out)e->SetByteArrayRegion(out,0,n,reinterpret_cast<const jbyte*>(reply.body.data()));
        return out;
    }catch(...){fail(e,"Offline asset failed");return nullptr;}
}
