import com.android.apksig.ApkVerifier;
import java.io.File;
import java.security.MessageDigest;
public final class VerifySigned {
 public static void main(String[] args)throws Exception{
  ApkVerifier.Result r=new ApkVerifier.Builder(new File(args[0])).setMinCheckedPlatformVersion(33).build().verify();
  if(!r.isVerified()||!r.isVerifiedUsingV3Scheme()||r.getSignerCertificates().size()!=1)throw new SecurityException(r.getErrors().toString());
  byte[] h=MessageDigest.getInstance("SHA-256").digest(r.getSignerCertificates().get(0).getEncoded());StringBuilder s=new StringBuilder();for(byte b:h)s.append(String.format("%02x",b));
  System.out.println("Verified v3, signers=1, certSHA256="+s);
 }
}
