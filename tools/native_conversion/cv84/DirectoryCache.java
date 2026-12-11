package org.bravefrontier.cv29activity;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

/** Cache only verified immutable ZIP metadata. The accounting budget is a
 * conservative estimate, not a JVM heap measurement. No member bytes retained. */
final class DirectoryCache {
    static final long BUDGET=32L*1024*1024;
    static final int MAX_PACKS=128;
    private final long budget;
    private final int maxPacks;
    private long used;
    private final LinkedHashMap<String,SliceZip> entries=new LinkedHashMap<>(16,0.75f,true);
    DirectoryCache(){this(BUDGET,MAX_PACKS);}
    DirectoryCache(long b,int n){if(b<=0||n<=0||n>MAX_PACKS)throw new IllegalArgumentException("directory cache limits");budget=b;maxPacks=n;}
    synchronized SliceZip get(String key,SliceZip.Reader reader,long start,long length,String sha)throws IOException{
        // The caller includes descriptor identity, region and full pack pin in key.
        SliceZip hit=entries.get(key);
        if(hit!=null)return hit;
        SliceZip fresh=SliceZip.open(reader,start,length,sha);
        long cost=fresh.cacheWeight();
        if(cost>budget)return fresh;
        while(!entries.isEmpty()&&(used>budget-cost||entries.size()>=maxPacks)){
            Map.Entry<String,SliceZip> eldest=entries.entrySet().iterator().next();
            used-=eldest.getValue().cacheWeight();entries.remove(eldest.getKey());
        }
        entries.put(key,fresh);used+=cost;return fresh;
    }
    synchronized long weight(){return used;}
    synchronized int size(){return entries.size();}
}
