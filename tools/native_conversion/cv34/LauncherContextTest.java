package org.bravefrontier.cv29activity;
public class LauncherContextTest {
 public static class Engine {int calls; protected void create(Object state){calls++;} protected void pause(){calls+=2;} public void back(){calls+=4;} }
 public static class Base extends Engine { @Override protected void create(Object state){throw new AssertionError("cloud base");} @Override protected void pause(){throw new AssertionError("cloud base");}}
 public static class Original extends Base {private static Original act;static Object context; final String name;Original(String name){this.name=name;}public static Original getActivity(){return act;}public static Object getAppContext(){return context;}public static String getBundleName(){return act.name;} @Override protected void create(Object state){throw new AssertionError("cloud launcher");}}
 public static class Adapter extends Original {Adapter(String n){super(n);} @Override protected void create(Object s){throw new AssertionError("adapter reentry");} @Override public void back(){throw new AssertionError("adapter reentry");}}
 public static class Wrong {static Object act;public static Object getAppContext(){return null;}public static Object getActivity(){return null;}public static String getBundleName(){return "";}}
 interface Action{void run() throws Throwable;}
 static int checks;
 static void ok(boolean v){if(!v)throw new AssertionError("assertion "+checks);checks++;}
 static void reject(Action a)throws Throwable{try{a.run();throw new AssertionError("expected rejection");}catch(Exception e){checks++;}}
 public static void main(String[] args)throws Throwable{
  Adapter a=new Adapter("real.host"),other=new Adapter("other");Object ctx=new Object();Original.context=ctx;
  reject(()->LauncherContext.bind(Original.class,new Engine(),ctx,"real.host"));
  reject(()->LauncherContext.bind(Original.class,a,new Object(),"real.host"));ok(Original.act==null);
  LauncherContext.bind(Original.class,a,ctx,"real.host");ok(Original.getActivity()==a);ok("real.host".equals(Original.getBundleName()));
  LauncherContext.bind(Original.class,a,ctx,"real.host");ok(Original.getActivity()==a);
  reject(()->LauncherContext.bind(Original.class,other,ctx,"other"));ok(Original.getActivity()==a);
  reject(()->LauncherContext.bind(Wrong.class,new Wrong(),ctx,"real.host"));
  reject(()->new OfflineLifecycle(Original.class,Engine.class,a));reject(()->new OfflineLifecycle(Base.class,Engine.class,new Engine()));
  OfflineLifecycle l=new OfflineLifecycle(Base.class,Engine.class,a);l.resolve("create",Object.class);l.resolve("pause");l.resolve("back");
  l.call("create",(Object)null);ok(a.calls==1);l.call("pause");ok(a.calls==3);l.call("back");ok(a.calls==7);
  reject(()->l.resolve("create",Object.class));reject(()->l.call("missing"));reject(()->l.resolve("missing"));
  System.out.println("PASS: "+checks+" launcher identity and original ancestor dispatch checks (host only)");
 }
}
