package org.bravefrontier.cv29activity;
import java.lang.reflect.Method;
public final class InheritedLifecycleTest {
    public static class Framework {
        int calls;
        protected void onStart(){calls+=1;}
        protected void onStop(){calls+=2;}
        protected void onDestroy(){calls+=4;}
        public void onBackPressed(){calls+=8;}
        protected void onSaveInstanceState(Object state){if(state!=null)throw new AssertionError();calls+=16;}
        protected void onActivityResult(int request,int result,Object data){if(request!=3||result!=7||data!=null)throw new AssertionError();calls+=32;}
        protected void onNewIntent(Object intent){if(intent!=null)throw new AssertionError();calls+=64;}
        protected void onCreate(Object state){throw new AssertionError("wrong framework target");}
    }
    public static class Engine extends Framework {
        @Override protected void onCreate(Object state){calls+=128;}
        protected void onResume(){calls+=256;}
        protected void onPause(){calls+=512;}
        private void forbidden(){}
        public static void badStatic(){}
        public int badReturn(){return 0;}
    }
    public static class Base extends Engine {
        @Override protected void onStart(){throw new AssertionError("cloud start");}
        @Override protected void onStop(){throw new AssertionError("cloud stop");}
        @Override protected void onActivityResult(int a,int b,Object data){throw new AssertionError("cloud result");}
        @Override protected void onResume(){throw new AssertionError("cloud resume");}
    }
    public static class Launcher extends Base {
        @Override protected void onCreate(Object state){throw new AssertionError("cloud create");}
        @Override public void onBackPressed(){throw new AssertionError("cloud back");}
        @Override protected void onDestroy(){throw new AssertionError("cloud destroy");}
    }
    public static class Adapter extends Launcher {
        @Override protected void onStart(){throw new AssertionError("adapter recursion");}
        @Override protected void onNewIntent(Object data){throw new AssertionError("adapter recursion");}
    }
    static int checks;
    static void ok(boolean b){if(!b)throw new AssertionError("check "+checks);checks++;}
    interface Action{void run() throws Throwable;}
    static void reject(Action a)throws Throwable{try{a.run();throw new AssertionError("expected rejection");}catch(Exception e){checks++;}}
    static void phase(OfflineLifecycle l,String name,Class<?> owner,Class<?>[] params,Object...args)throws Throwable{
        Method declared=OfflineLifecycle.declaration(Engine.class,name,params);
        ok(declared.getDeclaringClass()==owner);
        // Mirror Android's declared-only lookup as an explicit test, unlike OpenJDK findSpecial.
        ok(owner.getDeclaredMethod(name,params).equals(declared));
        ok(l.resolve(name,params)==owner);
        l.call(name,args);
    }
    public static void main(String[] args)throws Throwable{
        Adapter a=new Adapter();OfflineLifecycle l=new OfflineLifecycle(Base.class,Engine.class,a);
        Class<?>[] none={};Class<?>[] one={Object.class};
        reject(()->Engine.class.getDeclaredMethod("onStart"));
        phase(l,"onCreate",Engine.class,one,(Object)null);
        phase(l,"onStart",Framework.class,none);
        phase(l,"onResume",Engine.class,none);
        phase(l,"onPause",Engine.class,none);
        phase(l,"onStop",Framework.class,none);
        phase(l,"onDestroy",Framework.class,none);
        phase(l,"onBackPressed",Framework.class,none);
        phase(l,"onSaveInstanceState",Framework.class,one,(Object)null);
        phase(l,"onActivityResult",Framework.class,new Class<?>[]{int.class,int.class,Object.class},3,7,null);
        phase(l,"onNewIntent",Framework.class,one,(Object)null);
        ok(a.calls==1023);
        reject(()->l.resolve("missing"));
        reject(()->l.resolve("forbidden"));
        reject(()->l.resolve("badStatic"));
        reject(()->l.resolve("badReturn"));
        reject(()->l.resolve("onStart"));
        reject(()->l.resolve("onNewIntent",String.class));
        ok(a.calls==1023);
        System.out.println("PASS: "+checks+" inherited lifecycle declaration and nonvirtual dispatch host checks");
    }
}
