package org.bravefrontier.cv29activity;

import java.lang.reflect.*;
import java.util.Map;

/** Fresh private sandbox only. Construct the original SDK's local empty token manager;
 * never initialize cloud services, create a token, mutate SDK flags, or clear a cache.
 * Only the exact known uninitialized-SDK exception is handled at the Java boundary.
 */
final class OfflineLocalSession {
    static final String MODERN="com.facebook.AccessTokenManager.SharedPreferences";
    static final String LEGACY="com.facebook.SharedPreferencesTokenCachingStrategy.DEFAULT_KEY";
    static final String ABSENT="__bf_cv45_private_preflight_absent__";
    static Class<?> original(ClassLoader loader,String name)throws ReflectiveOperationException {
        Class<?> c=Class.forName(name,true,loader);
        require(c.getClassLoader()==loader,"original class loader mismatch");
        return c;
    }
    static void require(boolean ok,String why){if(!ok)throw new IllegalStateException(why);}
    static Object emptyStore(Object context,Class<?> contextType,Class<?> prefType,String name)throws ReflectiveOperationException {
        Object prefs=contextType.getMethod("getSharedPreferences",String.class,int.class).invoke(context,name,0);
        require(prefType.isInstance(prefs),"private token preference type");
        Object entries=prefType.getMethod("getAll").invoke(prefs);
        require(entries instanceof Map&&((Map<?,?>)entries).isEmpty(),"nonempty token cache; offline trial refused");
        return prefs;
    }
    static Object construct(Class<?> type,Class<?>[] sig,Object...args)throws ReflectiveOperationException {
        Constructor<?> c=type.getDeclaredConstructor(sig);c.setAccessible(true);return c.newInstance(args);
    }
    static boolean prepare(ClassLoader loader,Object context,Class<?> contextType,Class<?> prefType)throws ReflectiveOperationException {
        require(contextType.isInstance(context),"private context mismatch");
        Class<?> sdk=original(loader,"com.facebook.FacebookSdk");
        Class<?> fb=original(loader,"sg.gumi.bravefrontier.Facebook");
        Class<?> manager=original(loader,"com.facebook.AccessTokenManager");
        Method initialized=sdk.getMethod("isInitialized");
        Method loggedIn=fb.getMethod("isLoggedIn");
        require(Boolean.FALSE.equals(initialized.invoke(null)),"cloud SDK unexpectedly initialized");
        Field instance=manager.getDeclaredField("instance");instance.setAccessible(true);
        require(instance.getType()==manager&&Modifier.isStatic(instance.getModifiers()),"token manager ABI mismatch");
        Object modern=emptyStore(context,contextType,prefType,MODERN);
        emptyStore(context,contextType,prefType,LEGACY);
        synchronized(manager){
            require(instance.get(null)==null,"unexpected token manager instance");
            try {
                loggedIn.invoke(null);
                throw new IllegalStateException("expected original SDK-not-initialized exception not observed");
            } catch(InvocationTargetException e) {
                Throwable cause=e.getCause();
                if(cause==null||!cause.getClass().getName().equals("com.facebook.FacebookSdkNotInitializedException")||cause.getClass().getClassLoader()!=loader)throw e;
            }
            require(instance.get(null)==null,"unexpected manager side effect");
            Class<?> cache=original(loader,"com.facebook.AccessTokenCache");
            Class<?> factory=original(loader,"com.facebook.AccessTokenCache$SharedPreferencesTokenCachingStrategyFactory");
            Class<?> broadcast=original(loader,"androidx.localbroadcastmanager.content.LocalBroadcastManager");
            Object localBroadcast=broadcast.getMethod("getInstance",contextType).invoke(null,context);
            require(broadcast.isInstance(localBroadcast),"local broadcast manager missing");
            Object localCache=construct(cache,new Class<?>[]{prefType,factory},modern,construct(factory,new Class<?>[]{}));
            Object localManager=construct(manager,new Class<?>[]{broadcast,cache},localBroadcast,localCache);
            Method current=manager.getDeclaredMethod("getCurrentAccessToken");current.setAccessible(true);
            require(current.invoke(localManager)==null,"unexpected local token");
            instance.set(null,localManager);
            try {
                require(Boolean.FALSE.equals(loggedIn.invoke(null)),"original login status not logged out");
                require(Boolean.FALSE.equals(initialized.invoke(null)),"cloud SDK state changed");
                require(instance.get(null)==localManager&&current.invoke(localManager)==null,"local manager state changed");
                emptyStore(context,contextType,prefType,MODERN);emptyStore(context,contextType,prefType,LEGACY);
            } catch(ReflectiveOperationException|RuntimeException failure){
                if(instance.get(null)==localManager)instance.set(null,null);
                throw failure;
            }
        }
        return true;
    }
}
