package org.bravefrontier.cv24probe;

import android.app.Activity;
import android.os.Bundle;
import android.opengl.GLSurfaceView;
import android.util.Log;
import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;

/** Independent runtime diagnostic, not Brave Frontier or a reconstruction. */
public final class ProbeActivity extends Activity {
    private GLSurfaceView surface;
    private static native int nativeCheck();
    private static native int nativeDraw();
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        System.loadLibrary("cv24probe");
        int status = nativeCheck();
        if (status != 0) throw new IllegalStateException("native check " + status);
        Log.i("CV24", "JNI_ARM64_BRIDGE_COLD_PASS");
        surface = new GLSurfaceView(this);
        surface.setEGLContextClientVersion(2);
        surface.setRenderer(new GLSurfaceView.Renderer() {
            private boolean reported;
            @Override public void onSurfaceCreated(GL10 gl, EGLConfig config) { reported = false; }
            @Override public void onSurfaceChanged(GL10 gl, int w, int h) { gl.glViewport(0,0,w,h); }
            @Override public void onDrawFrame(GL10 gl) {
                if (!reported) {
                    int rc = nativeDraw();
                    if (rc != 0) throw new IllegalStateException("native GL " + rc);
                    Log.i("CV24", "ARM64_GL_FRAME_PASS");
                    reported = true;
                }
            }
        });
        setContentView(surface);
    }
    @Override protected void onResume() { super.onResume(); if (surface != null) surface.onResume(); Log.i("CV24","ACTIVITY_RESUME"); }
    @Override protected void onPause() { if (surface != null) surface.onPause(); Log.i("CV24","ACTIVITY_PAUSE"); super.onPause(); }
}
