from pathlib import Path
import sys
root=Path(sys.argv[1]);prefix='ch.boye.httpclientandroidlib'
def write(name,body):
 pkg,cl=name.rsplit('.',1);p=root.joinpath(*pkg.split('.'),cl+'.java');p.parent.mkdir(parents=True,exist_ok=True);p.write_text('package '+pkg+';\n'+body+'\n')
for pkg,cl in [('','ConnectionReuseStrategy'),('conn','ConnectionKeepAliveStrategy'),('conn.routing','HttpRoutePlanner'),('protocol','HttpProcessor'),('protocol','HttpContext'),('client','HttpRequestRetryHandler'),('client','RedirectStrategy'),('client','AuthenticationStrategy'),('client','UserTokenHandler'),('params','HttpParams'),('','Header')]:
 write(prefix+('.'+pkg if pkg else '')+'.'+cl,'public interface '+cl+' {}')
write(prefix+'.conn.ClientConnectionManager','public interface ClientConnectionManager { void shutdown(); }')
write(prefix+'.protocol.HttpRequestExecutor','public class HttpRequestExecutor {}')
write(prefix+'.protocol.BasicHttpContext','public class BasicHttpContext implements HttpContext {}')
write(prefix+'.HttpHost','public final class HttpHost { public String toURI(){throw new AssertionError();} }')
write(prefix+'.HttpRequest','public interface HttpRequest {}')
write(prefix+'.HttpEntityEnclosingRequest','public interface HttpEntityEnclosingRequest extends HttpRequest {}')
write(prefix+'.HttpEntity','public interface HttpEntity { long getContentLength(); }')
write(prefix+'.StatusLine','public interface StatusLine { int getStatusCode(); }')
write(prefix+'.HttpResponse','public interface HttpResponse { HttpEntity getEntity(); StatusLine getStatusLine(); }')
write(prefix+'.HttpException','public class HttpException extends Exception {}')
write(prefix+'.ProtocolVersion','public class ProtocolVersion {}')
write(prefix+'.HttpVersion','public class HttpVersion extends ProtocolVersion { public HttpVersion(int a,int b){} }')
write(prefix+'.client.methods.HttpUriRequest','public interface HttpUriRequest extends '+prefix+'.HttpRequest { String getMethod(); java.net.URI getURI(); boolean isAborted(); '+prefix+'.Header[] getAllHeaders(); }')
write(prefix+'.client.methods.HttpGet','public class HttpGet implements HttpUriRequest { public HttpGet(String s){} public String getMethod(){throw new AssertionError();} public java.net.URI getURI(){throw new AssertionError();} public boolean isAborted(){throw new AssertionError();} public '+prefix+'.Header[] getAllHeaders(){throw new AssertionError();} }')
write(prefix+'.client.RequestDirector','public interface RequestDirector { '+prefix+'.HttpResponse execute('+prefix+'.HttpHost h,'+prefix+'.HttpRequest r,'+prefix+'.protocol.HttpContext c)throws java.io.IOException,'+prefix+'.HttpException; }')
write(prefix+'.message.BasicHttpResponse','public class BasicHttpResponse implements '+prefix+'.HttpResponse { public BasicHttpResponse('+prefix+'.ProtocolVersion p,int code,String reason){} public void setEntity('+prefix+'.HttpEntity e){} public '+prefix+'.HttpEntity getEntity(){throw new AssertionError();} public '+prefix+'.StatusLine getStatusLine(){throw new AssertionError();} }')
write(prefix+'.entity.ByteArrayEntity','public class ByteArrayEntity implements '+prefix+'.HttpEntity { public ByteArrayEntity(byte[] b){} public long getContentLength(){throw new AssertionError();} }')
write(prefix+'.util.EntityUtils','public class EntityUtils { public static byte[] toByteArray('+prefix+'.HttpEntity e)throws java.io.IOException{throw new AssertionError();} }')
write(prefix+'.impl.client.DefaultHttpClient','public class DefaultHttpClient { public final '+prefix+'.conn.ClientConnectionManager getConnectionManager(){throw new AssertionError();} public final '+prefix+'.HttpResponse execute('+prefix+'.client.methods.HttpUriRequest r,'+prefix+'.protocol.HttpContext c)throws java.io.IOException{throw new AssertionError();} protected '+prefix+'.client.RequestDirector createClientRequestDirector('+','.join(prefix+'.'+t+' a'+str(i) for i,t in enumerate(['protocol.HttpRequestExecutor','conn.ClientConnectionManager','ConnectionReuseStrategy','conn.ConnectionKeepAliveStrategy','conn.routing.HttpRoutePlanner','protocol.HttpProcessor','client.HttpRequestRetryHandler','client.RedirectStrategy','client.AuthenticationStrategy','client.AuthenticationStrategy','client.UserTokenHandler','params.HttpParams']))+'){throw new AssertionError("network stub");} }')
write('sg.gumi.util.HttpConnectionMgr','class HttpConnectionMgr { public '+prefix+'.impl.client.DefaultHttpClient getConnection(){throw new AssertionError("network stub");} public void downloadStarted('+prefix+'.impl.client.DefaultHttpClient c){} public void downloadFinished('+prefix+'.impl.client.DefaultHttpClient c){} }')
