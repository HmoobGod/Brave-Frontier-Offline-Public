package android.system;
public class StructStat {
 public final long st_size,st_dev,st_ino,st_mtime,st_ctime;public final int st_mode;
 public StructStat(long size,int mode,long dev,long ino,long mtime,long ctime){st_size=size;st_mode=mode;st_dev=dev;st_ino=ino;st_mtime=mtime;st_ctime=ctime;}
}
