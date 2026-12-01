package org.bravefrontier.cv29activity;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
/** Only the community server's own license notice and bundled license are supported.
 * No original publisher agreement, account state, or acceptance is generated. */
final class OfflineWebPolicy {
    static final String TERMS="https://bf-offline.invalid/bf/web/terms.htm";
    static final String LICENSE="https://bf-offline.invalid/bf/web/license.txt";
    static final String NOTICE_PIN="dbbcdcbcec6be5e28b744460e5e8b90b37c943b42b597e0a9864dada64fe2c0f";
    static final String LICENSE_PIN="8486a10c4393cee1c25392769ddd3b2d6c242d6ec7928e1414efff7dfb2f07ef";
    enum Route { TERMS, LICENSE, BLANK, REJECT }
    static Route classify(String url,String method,boolean main){
        if(!main||!"GET".equals(method)||url==null)return Route.REJECT;
        if(TERMS.equals(url))return Route.TERMS;
        if(LICENSE.equals(url))return Route.LICENSE;
        if("about:blank".equals(url))return Route.BLANK;
        return Route.REJECT;
    }
    static String sha(byte[] bytes)throws Exception{
        byte[] digest=MessageDigest.getInstance("SHA-256").digest(bytes);
        StringBuilder out=new StringBuilder(64);for(byte b:digest)out.append(String.format(java.util.Locale.ROOT,"%02x",b&255));return out.toString();
    }
    static byte[] notice(byte[] upstream)throws Exception{
        if(upstream==null||upstream.length!=322||!NOTICE_PIN.equals(sha(upstream)))throw new IllegalArgumentException("unrecognized local notice");
        String html=new String(upstream,StandardCharsets.UTF_8);
        // Preserve the actual upstream notice, explicitly identify the offline license,
        // and replace its external link with the exact bundled AGPL copy.
        String source="https://github.com/decompfrontier/server/LICENSE";
        if(html.indexOf(source)<0||html.indexOf(source)!=html.lastIndexOf(source)||!html.contains("<body>"))throw new IllegalArgumentException("notice structure");
        return html.replace(source,LICENSE).replace("<body>","<body><p><strong>Community offline-server license notice</strong></p><p>This is not the original publisher's online service agreement. No online account or service is used.</p>").getBytes(StandardCharsets.UTF_8);
    }
    static byte[] license(byte[] data)throws Exception{
        if(data==null||data.length!=34523||!LICENSE_PIN.equals(sha(data)))throw new IllegalArgumentException("bundled license mismatch");return data.clone();
    }
    static boolean navigable(Route route){return route!=Route.REJECT;}
}
