#include <jni.h>
#include <GLES2/gl2.h>
#include "../cv14/bridge.h"
static JavaVM *vm;
JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM *v, void *reserved) {
    (void)reserved;
    JNIEnv *env = 0;
    if ((*v)->GetEnv(v,(void**)&env,JNI_VERSION_1_6)!=JNI_OK || !env) return JNI_ERR;
    vm=v;
    return JNI_VERSION_1_6;
}
JNIEXPORT jint JNICALL Java_org_bravefrontier_cv24probe_ProbeActivity_nativeCheck(JNIEnv *env,jclass clazz) {
    (void)clazz;
#if !defined(__aarch64__)
    return 1;
#else
    JavaVM *current=0;
    if (!vm || (*env)->GetJavaVM(env,&current)!=JNI_OK || current!=vm) return 2;
    if (bf_bridge_version()!=1 || bf_state_v1()!=0) return 3;
    return 0;
#endif
}
JNIEXPORT jint JNICALL Java_org_bravefrontier_cv24probe_ProbeActivity_nativeDraw(JNIEnv *env,jclass clazz) {
    (void)env;(void)clazz;
    if (!glGetString(GL_VERSION)) return 4;
    glClearColor(1.0f,0.0f,0.0f,1.0f);
    glClear(GL_COLOR_BUFFER_BIT);
    unsigned char pixel[4]={0,0,0,0};
    glReadPixels(0,0,1,1,GL_RGBA,GL_UNSIGNED_BYTE,pixel);
    if (glGetError()!=GL_NO_ERROR || pixel[0]<240 || pixel[1]>15 || pixel[2]>15) return 5;
    return 0;
}
