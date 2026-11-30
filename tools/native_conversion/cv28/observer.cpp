#include <jni.h>
#include "../cv14/bridge.h"
static JavaVM* vm=nullptr;
extern "C" JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* v,void*){
    JNIEnv* e=nullptr;
    if(v->GetEnv(reinterpret_cast<void**>(&e),JNI_VERSION_1_6)!=JNI_OK||!e)return JNI_ERR;
    vm=v;return JNI_VERSION_1_6;
}
extern "C" JNIEXPORT jint JNICALL Java_org_bravefrontier_cv28client_ClientActivity_nativeBridgeCheck(JNIEnv* e,jclass){
#if !defined(__aarch64__)
    (void)e;return 2;
#else
    JavaVM* current=nullptr;
    return e->GetJavaVM(&current)==JNI_OK&&current==vm&&bf_bridge_version()==1&&bf_state_v1()==0?0:1;
#endif
}
