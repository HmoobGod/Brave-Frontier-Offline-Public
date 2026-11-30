#include <jni.h>
#include <GLES2/gl2.h>
#include <fcntl.h>
#include <unistd.h>
#include <thread>
#include <mutex>
#include <string>
#include <vector>
#include "../cv19/worker_transport.hpp"
#include "../cv21/file_delivery.h"

static bf::cv19::WorkerTransport worker(&bf_dispatch_v1);
static std::mutex start_lock;
static bool launched=false;
static JavaVM* vm=nullptr;
struct Utf {
    JNIEnv* env; jstring src; const char* p;
    Utf(JNIEnv* e,jstring s):env(e),src(s),p(s?e->GetStringUTFChars(s,nullptr):nullptr){}
    ~Utf(){if(p)env->ReleaseStringUTFChars(src,p);}
    std::string str() const {if(!p)throw 0;return p;}
};
static bf_slice sl(const std::string& s){return {s.data(),s.size()};}
static void fail(JNIEnv* e,const char* message){
    if(e->ExceptionCheck())return;
    jclass c=e->FindClass("java/io/IOException");
    if(c)e->ThrowNew(c,message);
}
extern "C" JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* v,void*) {
    JNIEnv* e=nullptr;
    if(v->GetEnv(reinterpret_cast<void**>(&e),JNI_VERSION_1_6)!=JNI_OK||!e)return JNI_ERR;
    vm=v;return JNI_VERSION_1_6;
}
extern "C" JNIEXPORT jint JNICALL Java_org_bravefrontier_cv27tablet_TabletActivity_nativeCheck(JNIEnv* e,jclass){
    JavaVM* current=nullptr;
    if(e->GetJavaVM(&current)!=JNI_OK||current!=vm||bf_bridge_version()!=1)return 1;
#if !defined(__aarch64__)
    return 2;
#else
    return 0;
#endif
}
extern "C" JNIEXPORT jint JNICALL Java_org_bravefrontier_cv27tablet_TabletActivity_nativeState(JNIEnv*,jclass){return bf_state_v1();}
extern "C" JNIEXPORT jint JNICALL Java_org_bravefrontier_cv27tablet_TabletActivity_nativeStart(JNIEnv* e,jclass,jstring root){
    try{
        std::lock_guard<std::mutex> lock(start_lock);
        if(launched||bf_state_v1()!=0)return 1;
        std::string path=Utf(e,root).str();
        if(path.empty()||path.front()!='/')return 2;
        std::thread([path]{bf_run_v1(sl(path));}).detach();
        launched=true;return 0;
    }catch(...){return 3;}
}
extern "C" JNIEXPORT jbyteArray JNICALL Java_org_bravefrontier_cv27tablet_TabletActivity_nativeRequest(JNIEnv* e,jclass,jstring method,jstring target,jbyteArray body,jint status){
    try{
        auto m=Utf(e,method).str(),t=Utf(e,target).str();
        std::string b;
        if(body){
            auto n=e->GetArrayLength(body);
            if(n<0||n>8*1024*1024)throw 0;
            b.resize(static_cast<size_t>(n));
            if(n)e->GetByteArrayRegion(body,0,n,reinterpret_cast<jbyte*>(b.data()));
            if(e->ExceptionCheck())return nullptr;
        }
        const std::string hk="Content-Type",hv="application/json";
        bf_header h{sl(hk),sl(hv)};
        bf_request_v1 req{sl(m),sl(t),sl(b),body?&h:nullptr,body?1u:0u};
        auto r=worker.request(req,std::chrono::seconds(90));
        if(r.outcome!=bf::cv19::Outcome::reply){fail(e,"Native worker rejected or uncertain; no retry");return nullptr;}
        if(r.http_status!=status){
            const auto msg=std::string("Unexpected local HTTP status ")+std::to_string(r.http_status);
            fail(e,msg.c_str());return nullptr;
        }
        auto n=static_cast<jsize>(r.body.size());
        jbyteArray out=e->NewByteArray(n);
        if(out&&n)e->SetByteArrayRegion(out,0,n,reinterpret_cast<const jbyte*>(r.body.data()));
        return out;
    }catch(...){fail(e,"Native request failed");return nullptr;}
}
extern "C" JNIEXPORT jint JNICALL Java_org_bravefrontier_cv27tablet_TabletActivity_nativePublish(JNIEnv* e,jclass,jstring dir,jstring name,jbyteArray data,jint expected){
    try{
        auto path=Utf(e,dir).str(),leaf=Utf(e,name).str();
        if(!data||expected<=0)return BF_FILE_INVALID;
        jsize n=e->GetArrayLength(data);
        if(n<=0||n>64*1024*1024)return BF_FILE_INVALID;
        std::vector<jbyte> b(static_cast<size_t>(n));
        e->GetByteArrayRegion(data,0,n,b.data());
        if(e->ExceptionCheck())return BF_FILE_INVALID;
        int fd=open(path.c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);
        if(fd<0)return BF_FILE_IO;
        int rc=bf_publish_full(fd,leaf.c_str(),200,b.data(),b.size(),static_cast<size_t>(expected));
        close(fd);return rc;
    }catch(...){return BF_FILE_INVALID;}
}
extern "C" JNIEXPORT jint JNICALL Java_org_bravefrontier_cv27tablet_TabletActivity_nativeDraw(JNIEnv*,jclass){
    if(!glGetString(GL_VERSION))return 1;
    glClearColor(0.0f,1.0f,0.0f,1.0f);glClear(GL_COLOR_BUFFER_BIT);
    unsigned char px[4]={0,0,0,0};
    glReadPixels(0,0,1,1,GL_RGBA,GL_UNSIGNED_BYTE,px);
    return glGetError()==GL_NO_ERROR&&px[0]<16&&px[1]>=240&&px[2]<16?0:2;
}
