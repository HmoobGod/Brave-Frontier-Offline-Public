package sg.gumi.util;
import java.io.IOException;
import java.util.HashSet;
import java.util.Set;
import ch.boye.httpclientandroidlib.*;
import ch.boye.httpclientandroidlib.client.*;
import ch.boye.httpclientandroidlib.client.methods.*;
import ch.boye.httpclientandroidlib.conn.*;
import ch.boye.httpclientandroidlib.conn.routing.*;
import ch.boye.httpclientandroidlib.protocol.*;
import ch.boye.httpclientandroidlib.params.*;
import ch.boye.httpclientandroidlib.impl.client.DefaultHttpClient;
import ch.boye.httpclientandroidlib.message.BasicHttpResponse;
import ch.boye.httpclientandroidlib.entity.ByteArrayEntity;
import ch.boye.httpclientandroidlib.util.EntityUtils;
import org.bravefrontier.cv29activity.OfflineResourcePolicy;
import org.bravefrontier.cv29activity.OfflineResources;
/** Independent subclass in the same runtime package as the package-private
 * original manager. No original class definitions are replaced. Original
 * AsyncFileLoad.run and original GL callback event remain untouched. */
public final class Cv47LocalDownloadManager extends HttpConnectionMgr {
 private final Set<DefaultHttpClient> active=new HashSet<DefaultHttpClient>();
 private final Set<DefaultHttpClient> started=new HashSet<DefaultHttpClient>();
 public Cv47LocalDownloadManager(){super();}
 @Override public synchronized DefaultHttpClient getConnection(){
  if(active.size()>=4)throw new IllegalStateException("Offline asset concurrency limit");
  DefaultHttpClient client=new LocalClient();active.add(client);return client;
 }
 @Override public synchronized void downloadStarted(DefaultHttpClient c){
  if(!active.contains(c)||!started.add(c))throw new IllegalStateException("Offline asset lease invalid");
 }
 @Override public synchronized void downloadFinished(DefaultHttpClient c){
  if(c==null)return;
  started.remove(c);if(active.remove(c))c.getConnectionManager().shutdown();
 }
 public void prove()throws IOException{
  DefaultHttpClient c=getConnection();
  try{downloadStarted(c);HttpResponse r=c.execute(new HttpGet(OfflineResourcePolicy.url(1)),new BasicHttpContext());
   if(r.getStatusLine().getStatusCode()!=200||r.getEntity().getContentLength()!=OfflineResourcePolicy.size(1))throw new IOException("Original Apache response preflight failed");
   OfflineResourcePolicy.require(1,EntityUtils.toByteArray(r.getEntity()));
  }finally{downloadFinished(c);}
 }
 static final class LocalClient extends DefaultHttpClient {
  @Override protected RequestDirector createClientRequestDirector(HttpRequestExecutor e,ClientConnectionManager m,ConnectionReuseStrategy reuse,ConnectionKeepAliveStrategy keep,HttpRoutePlanner planner,HttpProcessor processor,HttpRequestRetryHandler retry,RedirectStrategy redirect,AuthenticationStrategy auth,AuthenticationStrategy proxy,UserTokenHandler token,HttpParams params){
   return new LocalDirector();
  }
 }
 static final class LocalDirector implements RequestDirector {
  @Override public HttpResponse execute(HttpHost target,HttpRequest request,HttpContext ctx)throws IOException,HttpException{
   if(!(request instanceof HttpUriRequest)||target==null)throw new IOException("Offline asset request rejected");
   HttpUriRequest r=(HttpUriRequest)request;
   Header[] headers=r.getAllHeaders();
   int id=OfflineResourcePolicy.classify(r.getMethod(),target.toURI(),r.getURI()==null?null:r.getURI().toString(),!r.isAborted()&&headers!=null&&headers.length==0&&!(r instanceof HttpEntityEnclosingRequest));
   if(id<0)throw new IOException("Offline asset route rejected");
   byte[] data=OfflineResources.read(id);
   if(r.isAborted())throw new IOException("Offline asset canceled");
   BasicHttpResponse response=new BasicHttpResponse(new HttpVersion(1,1),200,"OK");
   response.setEntity(new ByteArrayEntity(data));return response;
  }
 }
}
