#!/usr/bin/env python3
"""Host reflection/lifecycle fixture, not original SDK execution."""
import pathlib, tempfile, subprocess
here=pathlib.Path(__file__).resolve().parent
fixtures={
 'fixture.Prefs': 'package fixture; public class Prefs { public java.util.Map<String,String> data=new java.util.HashMap<>(); public java.util.Map<String,String> getAll(){return data;} }',
 'fixture.Context': 'package fixture; public class Context { public final java.util.Map<String,Prefs> stores=new java.util.HashMap<>(); public Prefs getSharedPreferences(String n,int m){if(m!=0)throw new AssertionError();return stores.computeIfAbsent(n,k->new Prefs());} }',
 'com.facebook.FacebookSdkNotInitializedException':'package com.facebook; public class FacebookSdkNotInitializedException extends RuntimeException {}',
 'com.facebook.FacebookSdk':'package com.facebook; public class FacebookSdk { public static boolean initialized; public static boolean isInitialized(){return initialized;} }',
 'com.facebook.AccessTokenCache':'package com.facebook; public class AccessTokenCache { static class SharedPreferencesTokenCachingStrategyFactory {} final fixture.Prefs p; AccessTokenCache(fixture.Prefs p,SharedPreferencesTokenCachingStrategyFactory f){this.p=p;} }',
 'androidx.localbroadcastmanager.content.LocalBroadcastManager':'package androidx.localbroadcastmanager.content; public class LocalBroadcastManager { public static LocalBroadcastManager getInstance(fixture.Context c){if(c==null)throw new AssertionError();return new LocalBroadcastManager();} }',
 'com.facebook.AccessTokenManager':'package com.facebook; public class AccessTokenManager { private static AccessTokenManager instance; public static boolean existing(){return instance!=null;} public static void seed(){instance=new AccessTokenManager(null,null);} final AccessTokenCache cache; AccessTokenManager(androidx.localbroadcastmanager.content.LocalBroadcastManager b,AccessTokenCache c){cache=c;} Object getCurrentAccessToken(){return null;} public static Object read(){if(instance==null)throw new FacebookSdkNotInitializedException();return instance.getCurrentAccessToken();} }',
 'sg.gumi.bravefrontier.Facebook':'package sg.gumi.bravefrontier; public class Facebook { public static int mode; public static boolean isLoggedIn(){if(mode==1)throw new IllegalArgumentException();if(mode==2)return false; Object token=com.facebook.AccessTokenManager.read();return mode==3||token!=null;} }',
}
harness='''package org.bravefrontier.cv29activity;
import java.net.*;import java.nio.file.*;import java.lang.reflect.*;import java.util.*;
public class LocalSessionTest {
 static int n;
 static void check(boolean b){if(!b)throw new AssertionError("check "+n);n++;}
 static Object call(Class<?> c,String name)throws Exception{return c.getMethod(name).invoke(null);}
 static void test(URL url,int mode)throws Exception{
  try(URLClassLoader l=new URLClassLoader(new URL[]{url},ClassLoader.getPlatformClassLoader())){
   Class<?> c=l.loadClass("fixture.Context"),p=l.loadClass("fixture.Prefs"),sdk=l.loadClass("com.facebook.FacebookSdk"),fb=l.loadClass("sg.gumi.bravefrontier.Facebook"),manager=l.loadClass("com.facebook.AccessTokenManager");
   Object ctx=c.getConstructor().newInstance();
   if(mode==1)sdk.getField("initialized").setBoolean(null,true);
   if(mode==2||mode==3){Object store=c.getMethod("getSharedPreferences",String.class,int.class).invoke(ctx,mode==2?OfflineLocalSession.MODERN:OfflineLocalSession.LEGACY,0);((Map)p.getField("data").get(store)).put("fixture","value");}
   if(mode==4)fb.getField("mode").setInt(null,1);
   if(mode==5)fb.getField("mode").setInt(null,2);
   if(mode==6)manager.getMethod("seed").invoke(null);
   if(mode==7)fb.getField("mode").setInt(null,3);
   boolean success=false;try{success=OfflineLocalSession.prepare(l,ctx,c,p);}catch(ReflectiveOperationException|IllegalStateException e){if(mode==0)throw e;}
   check(success==(mode==0));
   check(Boolean.valueOf(mode==0||mode==6).equals(call(manager,"existing")));
   check(Boolean.valueOf(mode==1).equals(call(sdk,"isInitialized")));
   if(mode==0){check(Boolean.FALSE.equals(call(fb,"isLoggedIn")));for(String key:new String[]{OfflineLocalSession.MODERN,OfflineLocalSession.LEGACY}){Object pref=c.getMethod("getSharedPreferences",String.class,int.class).invoke(ctx,key,0);check(((Map)p.getMethod("getAll").invoke(pref)).isEmpty());}}
   if(mode==2||mode==3){Object pref=c.getMethod("getSharedPreferences",String.class,int.class).invoke(ctx,mode==2?OfflineLocalSession.MODERN:OfflineLocalSession.LEGACY,0);check("value".equals(((Map)p.getMethod("getAll").invoke(pref)).get("fixture")));}
  }
 }
 public static void main(String[] args)throws Exception{URL u=Paths.get(args[0]).toUri().toURL();for(int m=0;m<8;m++)test(u,m);System.out.println("PASS: "+n+" CV45 local session host fixture checks");}
}'''
with tempfile.TemporaryDirectory() as d:
 root=pathlib.Path(d);f=root/'src';f.mkdir();files=[]
 for name,code in fixtures.items():
  path=f.joinpath(*name.split('.')).with_suffix('.java');path.parent.mkdir(parents=True,exist_ok=True);path.write_text(code);files.append(str(path))
 subprocess.run(['javac','-d',str(root/'fixture'),*files],check=True)
 h=root/'LocalSessionTest.java';h.write_text(harness)
 subprocess.run(['javac','-d',str(root/'host'),str(here/'OfflineLocalSession.java'),str(h)],check=True)
 subprocess.run(['java','-cp',str(root/'host'),'org.bravefrontier.cv29activity.LocalSessionTest',str(root/'fixture')],check=True)
