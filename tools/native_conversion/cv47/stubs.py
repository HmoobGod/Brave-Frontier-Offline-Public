#!/usr/bin/env python3
"""Minimal compiler-only original API declarations, verified against V25 DEX. Never ship as executable classes."""
import pathlib,sys
root=pathlib.Path(sys.argv[1]);base='ch.boye.httpclientandroidlib'
def put(name,body):
 pkg,cl=name.rsplit('.',1);p=root/pathlib.Path(name.replace('.','/')+'.java');p.parent.mkdir(parents=True,exist_ok=True);p.write_text('package '+pkg+';\n'+body+'\n')
for n in ('Header','ConnectionReuseStrategy','client.HttpRequestRetryHandler','client.RedirectStrategy','client.AuthenticationStrategy','client.UserTokenHandler','conn.ConnectionKeepAliveStrategy','conn.routing.HttpRoutePlanner','protocol.HttpProcessor','protocol.HttpContext','params.HttpParams'):
 put(base+'.'+n,'public interface '+n.split('.')[-1]+' {}')
for n in ('protocol.HttpRequestExecutor','ProtocolVersion'):
 put(base+'.'+n,'public class '+n.split('.')[-1]+' {}')
put(base+'.HttpVersion','public final class HttpVersion extends ProtocolVersion { public HttpVersion(int a,int b){} }')
put(base+'.HttpException','public class HttpException extends Exception {}')
put(base+'.HttpHost','public class HttpHost { public String toURI(){throw new AssertionError();} }')
put(base+'.HttpRequest','public interface HttpRequest { Header[] getAllHeaders(); }')
put(base+'.HttpEntityEnclosingRequest','public interface HttpEntityEnclosingRequest extends HttpRequest {}')
put(base+'.HttpEntity','public interface HttpEntity { long getContentLength(); }')
put(base+'.StatusLine','public interface StatusLine { int getStatusCode(); }')
put(base+'.HttpResponse','public interface HttpResponse { HttpEntity getEntity(); StatusLine getStatusLine(); }')
put(base+'.client.methods.HttpUriRequest','public interface HttpUriRequest extends '+base+'.HttpRequest { String getMethod(); java.net.URI getURI(); boolean isAborted(); }')
put(base+'.client.methods.HttpGet','public class HttpGet implements HttpUriRequest { public HttpGet(String u){} public String getMethod(){throw new AssertionError();} public java.net.URI getURI(){throw new AssertionError();} public boolean isAborted(){throw new AssertionError();} public '+base+'.Header[] getAllHeaders(){throw new AssertionError();} }')
put(base+'.protocol.BasicHttpContext','public class BasicHttpContext implements HttpContext {}')
put(base+'.conn.ClientConnectionManager','public interface ClientConnectionManager { void shutdown(); }')
put(base+'.client.RequestDirector','public interface RequestDirector { '+base+'.HttpResponse execute('+base+'.HttpHost t,'+base+'.HttpRequest r,'+base+'.protocol.HttpContext c) throws java.io.IOException,'+base+'.HttpException; }')
imports='import '+base+'.*;import '+base+'.client.*;import '+base+'.client.methods.*;import '+base+'.conn.*;import '+base+'.conn.routing.*;import '+base+'.protocol.*;import '+base+'.params.*;'
put(base+'.impl.client.DefaultHttpClient',imports+'''public class DefaultHttpClient { public DefaultHttpClient(){} public final HttpResponse execute(HttpUriRequest r,HttpContext c)throws java.io.IOException{throw new AssertionError();} public final ClientConnectionManager getConnectionManager(){throw new AssertionError();} protected RequestDirector createClientRequestDirector(HttpRequestExecutor e,ClientConnectionManager m,ConnectionReuseStrategy reuse,ConnectionKeepAliveStrategy keep,HttpRoutePlanner planner,HttpProcessor processor,HttpRequestRetryHandler retry,RedirectStrategy redirect,AuthenticationStrategy auth,AuthenticationStrategy proxy,UserTokenHandler token,HttpParams params){throw new AssertionError();} }''')
put(base+'.message.BasicHttpResponse','import '+base+'.*;public class BasicHttpResponse implements HttpResponse { public BasicHttpResponse(ProtocolVersion v,int s,String r){} public void setEntity(HttpEntity e){throw new AssertionError();} public HttpEntity getEntity(){throw new AssertionError();} public StatusLine getStatusLine(){throw new AssertionError();} }')
put(base+'.entity.ByteArrayEntity','import '+base+'.*;public class ByteArrayEntity implements HttpEntity { public ByteArrayEntity(byte[] b){} public long getContentLength(){throw new AssertionError();} }')
put(base+'.util.EntityUtils','import '+base+'.*;public final class EntityUtils {public static byte[] toByteArray(HttpEntity e)throws java.io.IOException{throw new AssertionError();}}')
put('sg.gumi.util.HttpConnectionMgr','import '+base+'.impl.client.DefaultHttpClient;class HttpConnectionMgr { HttpConnectionMgr(){} public synchronized DefaultHttpClient getConnection(){throw new AssertionError();} public synchronized void downloadStarted(DefaultHttpClient c){throw new AssertionError();} public synchronized void downloadFinished(DefaultHttpClient c){throw new AssertionError();}}')
