import com.android.apksig.ApkSigner;
import com.android.apksig.ApkVerifier;
import java.io.*;
import java.security.*;
import java.security.cert.X509Certificate;
import java.util.*;
/** Runs locally; no private assets or signing keys travel to CI. */
public class PrivateSign {
 public static void main(String[] a)throws Exception{
  if(a.length!=4)throw new IllegalArgumentException("input output PKCS12 alias; password from CV71_KEYPASS");
  char[] pass=Objects.requireNonNull(System.getenv("CV71_KEYPASS")).toCharArray();
  KeyStore ks=KeyStore.getInstance("PKCS12");try(InputStream in=new FileInputStream(a[2])){ks.load(in,pass);}
  PrivateKey key=(PrivateKey)ks.getKey(a[3],pass);Arrays.fill(pass,'\0');
  X509Certificate cert=(X509Certificate)ks.getCertificate(a[3]);
  if(new File(a[1]).exists())throw new IOException("refusing overwrite");
  ApkSigner.SignerConfig sc=new ApkSigner.SignerConfig.Builder(a[3],key,Collections.singletonList(cert)).build();
  new ApkSigner.Builder(Collections.singletonList(sc)).setInputApk(new File(a[0])).setOutputApk(new File(a[1])).setMinSdkVersion(33).setV1SigningEnabled(false).setV2SigningEnabled(true).setV3SigningEnabled(true).build().sign();
  ApkVerifier.Result r=new ApkVerifier.Builder(new File(a[1])).build().verify();
  if(!r.isVerified()||!r.isVerifiedUsingV3Scheme()||r.getSignerCertificates().size()!=1||!cert.equals(r.getSignerCertificates().get(0)))throw new SecurityException("APK verification failed: "+r.getErrors());
  System.out.println("Verified private APK, v3, exactly one expected signer");
 }
}
