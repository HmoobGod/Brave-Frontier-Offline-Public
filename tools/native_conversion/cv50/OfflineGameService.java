package org.bravefrontier.cv29activity;

import java.lang.reflect.*;

/** Restore the original constructor-only service state omitted by Cocos-only
 * lifecycle. Never call setup, sign-in, tracker creation, or cloud APIs. */
final class OfflineGameService {
    private static void require(boolean ok,String reason){if(!ok)throw new IllegalStateException(reason);}
    private static Class<?> exact(ClassLoader loader,String name)throws ReflectiveOperationException{
        Class<?> c=Class.forName(name,false,loader);
        require(c.getClassLoader()==loader,"game service classloader mismatch");return c;
    }
    private static Field field(Class<?> type,String name,Class<?> expected)throws ReflectiveOperationException{
        Field f=type.getDeclaredField(name);
        require(f.getType()==expected&&!Modifier.isStatic(f.getModifiers()),"game service field ABI mismatch");
        f.setAccessible(true);return f;
    }
    private static Field namedField(Class<?> type,String name,String expected)throws ReflectiveOperationException{
        Field f=type.getDeclaredField(name);
        require(f.getType().getName().equals(expected)&&!Modifier.isStatic(f.getModifiers()),"game service field ABI mismatch");
        f.setAccessible(true);return f;
    }
    static boolean prepare(ClassLoader loader,Object activity,Class<?> activityType,Object appContext)throws ReflectiveOperationException{
        Class<?> launcher=exact(loader,"sg.gumi.bravefrontier.BraveFrontier");
        Class<?> base=exact(loader,"sg.gumi.bravefrontier.BaseGameActivity");
        Class<?> service=exact(loader,"sg.gumi.bravefrontier.GameService");
        Class<?> helper=exact(loader,"sg.gumi.bravefrontier.GameHelper");
        require(launcher.getSuperclass()==base&&helper.getSuperclass()==service&&activityType.isInstance(activity)&&launcher.isInstance(activity)&&appContext!=null,"game service owner mismatch");
        require(launcher.getMethod("getActivity").invoke(null)==activity,"launcher not bound");
        Field binding=field(base,"mHelper",service);
        require(!Modifier.isFinal(binding.getModifiers()),"immutable original service binding");
        Method getter=base.getMethod("getGameService");
        require(getter.getReturnType()==service&&!Modifier.isStatic(getter.getModifiers()),"game service getter ABI mismatch");
        Field owner=field(service,"mActivity",activityType);
        Field tracker=namedField(service,"mTracker","com.google.android.gms.analytics.Tracker");
        Field context=namedField(helper,"mAppContext","android.content.Context");
        Field signIn=namedField(helper,"mGoogleSignInClient","com.google.android.gms.auth.api.signin.GoogleSignInClient");
        Field setup=field(helper,"mSetupDone",boolean.class),connecting=field(helper,"mConnecting",boolean.class),initiated=field(helper,"mUserInitiatedSignIn",boolean.class);
        // These are original static methods that dereference mHelper and then
        // take the original null-tracker path. They must be safe before native init.
        Method screen=launcher.getMethod("googleAnalyticsSendScreenView",String.class);
        Method user=launcher.getMethod("googleAnalyticsSetUserID",String.class);
        Method event=launcher.getMethod("googleAnalyticsTrackEvent",String.class,String.class,String.class,long.class);
        for(Method m:new Method[]{screen,user,event})require(Modifier.isStatic(m.getModifiers())&&m.getReturnType()==void.class,"analytics ABI mismatch");
        synchronized(activity){
            require(binding.get(activity)==null&&getter.invoke(activity)==null,"unexpected existing game service");
            // The pinned Global DEX factory selects this exact constructor.
            // Constructor only: do not invoke the original setup method.
            Object local=helper.getConstructor(activityType).newInstance(activity);
            validate(local,activity,appContext,owner,context,tracker,signIn,setup,connecting,initiated);
            binding.set(activity,local);
            try{
                require(getter.invoke(activity)==local,"original game service getter not bound");
                // The exact original methods return immediately when tracker is null.
                // No tracker or external client is created; no analytics event is sent.
                screen.invoke(null,"");user.invoke(null,"");event.invoke(null,"","","",0L);
                validate(local,activity,appContext,owner,context,tracker,signIn,setup,connecting,initiated);
                require(binding.get(activity)==local&&getter.invoke(activity)==local,"game service binding changed");
            }catch(ReflectiveOperationException|RuntimeException failure){
                if(binding.get(activity)==local)binding.set(activity,null);
                throw failure;
            }
        }
        return true;
    }
    private static void validate(Object local,Object activity,Object appContext,Field owner,Field context,Field tracker,Field signIn,Field setup,Field connecting,Field initiated)throws IllegalAccessException{
        require(owner.get(local)==activity&&context.get(local)==appContext&&tracker.get(local)==null&&signIn.get(local)==null&&!setup.getBoolean(local)&&!connecting.getBoolean(local)&&!initiated.getBoolean(local),"original service not in constructor-only local state");
    }
}
