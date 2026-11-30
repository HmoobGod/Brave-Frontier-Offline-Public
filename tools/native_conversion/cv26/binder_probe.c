/* Independent ARM64 Linux guest diagnostic, not an Android application. */
#include <errno.h>
#include <fcntl.h>
#include <linux/android/binder.h>
#include <linux/android/binderfs.h>
#include <stdio.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/stat.h>
#include <unistd.h>
int main(void) {
    const char *names[] = {"binder","hwbinder","vndbinder"};
    int ctl = open("/dev/binderfs/binder-control", O_RDWR|O_CLOEXEC);
    if (ctl < 0) { perror("binder-control"); return 1; }
    for (unsigned i=0; i<3; i++) {
        struct binderfs_device dev = {0};
        snprintf(dev.name,sizeof dev.name,"%s",names[i]);
        if (ioctl(ctl,BINDER_CTL_ADD,&dev)<0 && errno!=EEXIST) {
            perror("BINDER_CTL_ADD"); return 2;
        }
        char path[128]; snprintf(path,sizeof path,"/dev/binderfs/%s",names[i]);
        struct stat st;
        if (stat(path,&st)<0 || !S_ISCHR(st.st_mode)) return 3;
        int fd=open(path,O_RDWR|O_CLOEXEC);
        struct binder_version version={0};
        if (fd<0 || ioctl(fd,BINDER_VERSION,&version)<0) {
            perror("BINDER_VERSION"); return 4;
        }
        if (version.protocol_version != BINDER_CURRENT_PROTOCOL_VERSION) return 5;
        printf("CV26_BINDER_NODE %s protocol=%d\n",names[i],version.protocol_version);
        close(fd);
    }
    close(ctl);
    return 0;
}
