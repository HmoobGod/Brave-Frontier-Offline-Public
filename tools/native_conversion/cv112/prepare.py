#!/usr/bin/env python3
"""CV112: retain original native scene processing and reconcile real EGL size."""
import pathlib, shutil, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]: subprocess.run([sys.executable,str(here.parent/'cv111/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
for n in ('cv112_policy.h','cv112_native.inc'):
 shutil.copyfile(here/n,out/n)
edit('route.c','/* V26\'s sole addObject call originates at BannerInfoMstResponse::readParam.', '#include "cv112_native.inc"\n/* V26\'s sole addObject call originates at BannerInfoMstResponse::readParam.')
edit('route.c',' #undef G\n #undef R\n dispatch=fn;', ' if(!cv112_bind(game))return 13;\n #undef G\n #undef R\n dispatch=fn;')
a='adapter/org/bravefrontier/cv29adapter/'
edit(a+'NativeRoute.java','    public static native void pump();','    public static native void pump();\n    public static native int syncSurface(int width,int height);')
edit(a+'EngineActivity.java','        RuntimeSupport.beforeCreate(this);','''        // Original BaseGameActivity::hideSystemUI applies these same flags on focus.
        // Set them before Cocos first lays out the fullscreen surface, not after nativeInit.
        getWindow().getDecorView().setSystemUiVisibility(0x1706);
        RuntimeSupport.beforeCreate(this);''')
edit(a+'ObservedRenderer.java','    private int width,height;', '''    private volatile int width,height;
    private void useCurrentEglSize(){
        android.opengl.EGLDisplay display=android.opengl.EGL14.eglGetCurrentDisplay();
        android.opengl.EGLSurface surface=android.opengl.EGL14.eglGetCurrentSurface(android.opengl.EGL14.EGL_DRAW);
        int[] w=new int[1],h=new int[1];
        if(display==null||surface==null||android.opengl.EGL14.EGL_NO_DISPLAY.equals(display)||android.opengl.EGL14.EGL_NO_SURFACE.equals(surface))return;
        if(android.opengl.EGL14.eglQuerySurface(display,surface,android.opengl.EGL14.EGL_WIDTH,w,0)&&android.opengl.EGL14.eglQuerySurface(display,surface,android.opengl.EGL14.EGL_HEIGHT,h,0)&&w[0]>0&&h[0]>0&&w[0]<=16384&&h[0]<=16384){
            super.setScreenWidthAndHeight(w[0],h[0]);width=w[0];height=h[0];
        }
    }''')
edit(a+'ObservedRenderer.java','        returnedFrames=0;','        returnedFrames=0;\n        useCurrentEglSize();')
edit(a+'ObservedRenderer.java','        super.onSurfaceChanged(gl,w,h);','''        super.onSurfaceChanged(gl,w,h);
        // Original V26 callback is a no-op. Restore original design policy only
        // if the real surface dimensions differ from the native frame.
        NativeRoute.syncSurface(w,h);''')
edit('RuntimeSupport.java','engine?"cv109-engine-adapter.dex":"cv109-adapter.dex"','engine?"cv112-engine-adapter.dex":"cv112-adapter.dex"')
edit('build.sh','cp "$here/route.c" "$here/banner_policy.h"','cp "$here/route.c" "$here/cv112_native.inc" "$here/cv112_policy.h" "$here/banner_policy.h"')
edit('build.sh','grep -q \'_ZN10TitleScene26isAndroidPermissionGrantedEv\' "$out/delivery/route-elf.txt"','grep -q \'_ZN10TitleScene26isAndroidPermissionGrantedEv\' "$out/delivery/route-elf.txt"\ngrep -q \'_ZN12ScriptEngine7processEv\' "$out/delivery/route-elf.txt"\ngrep -q \'Java_org_bravefrontier_cv29adapter_NativeRoute_syncSurface\' "$out/delivery/route-elf.txt"')
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text();assert 'CV111' in s;p.write_text(s.replace('CV111','CV112').replace('111001','112001'))
print('CV112 native viewport reconciliation and permitted auto-skip; accepted routes unchanged')
