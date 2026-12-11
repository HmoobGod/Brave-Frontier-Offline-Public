package org.bravefrontier.cv29activity;

import android.content.res.AssetFileDescriptor;
import android.system.ErrnoException;
import android.system.Os;
import android.system.OsConstants;
import android.system.StructStat;
import java.io.FileDescriptor;
import java.io.IOException;
import java.nio.ByteBuffer;

/** Read absolute offsets on the backing descriptor, not the bounded asset stream. */
final class RawAssetReader implements SliceZip.Reader {
    private final FileDescriptor fd;
    private final long backingSize;
    private RawAssetReader(FileDescriptor fd,long size){this.fd=fd;backingSize=size;}
    /** A missing compatible seekable backing region can use the already verified staged path. */
    static RawAssetReader open(AssetFileDescriptor a,long start,long length)throws IOException {
        if(start<0||length<=0||start>Long.MAX_VALUE-length)return null;
        FileDescriptor fd=a.getFileDescriptor();
        if(fd==null||!fd.valid())return null;
        final StructStat stat;
        try{stat=Os.fstat(fd);}catch(ErrnoException ex){return null;}
        if(!OsConstants.S_ISREG(stat.st_mode)||start>stat.st_size||length>stat.st_size-start)return null;
        return new RawAssetReader(fd,stat.st_size);
    }
    @Override public long size(){return backingSize;}
    @Override public int read(ByteBuffer dst,long pos)throws IOException {
        if(pos<0||pos>backingSize||dst.remaining()>backingSize-pos||!dst.hasArray())throw new IOException("raw descriptor read bounds");
        int n;
        try{n=Os.pread(fd,dst.array(),dst.arrayOffset()+dst.position(),dst.remaining(),pos);}
        catch(ErrnoException ex){throw new IOException("raw descriptor positional read",ex);}
        if(n<0||n>dst.remaining())throw new IOException("raw descriptor read result");
        dst.position(dst.position()+n);return n;
    }
}
