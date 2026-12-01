#include "capacity.h"
#include <elf.h>
#include <fcntl.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#define LIMIT (64u*1024u*1024u)
static int span(uint64_t off,uint64_t len,size_t size){return off<=size&&len<=size-off;}
static void copy_at(void *out,const unsigned char *b,uint64_t off,size_t n){memcpy(out,b+off,n);}
static int section(const unsigned char *b,size_t size,const Elf64_Ehdr *e,unsigned i,Elf64_Shdr *s){
    if(i>=e->e_shnum)return 0;
    copy_at(s,b,e->e_shoff+(uint64_t)i*sizeof(*s),sizeof(*s));
    return span(s->sh_offset,s->sh_size,size);
}
int cv49_find_slot(const void *bytes,size_t size,const char *symbol,uint64_t *result){
    if(!bytes||!symbol||!*symbol||!result||size<sizeof(Elf64_Ehdr)||size>LIMIT)return 0;
    const unsigned char *b=bytes;Elf64_Ehdr e;copy_at(&e,b,0,sizeof(e));
    if(memcmp(e.e_ident,ELFMAG,SELFMAG)||e.e_ident[EI_CLASS]!=ELFCLASS64||e.e_ident[EI_DATA]!=ELFDATA2LSB||e.e_ident[EI_VERSION]!=EV_CURRENT||e.e_version!=EV_CURRENT||e.e_machine!=EM_AARCH64||e.e_type!=ET_DYN||e.e_ehsize!=sizeof(e)||e.e_shentsize!=sizeof(Elf64_Shdr)||!e.e_shnum||e.e_shnum>4096||e.e_phentsize!=sizeof(Elf64_Phdr)||!e.e_phnum||e.e_phnum>128||!span(e.e_shoff,(uint64_t)e.e_shnum*sizeof(Elf64_Shdr),size)||!span(e.e_phoff,(uint64_t)e.e_phnum*sizeof(Elf64_Phdr),size))return 0;
    unsigned matches=0;uint64_t slot=0;
    for(unsigned i=0;i<e.e_shnum;i++){
        Elf64_Shdr r;copy_at(&r,b,e.e_shoff+(uint64_t)i*sizeof(r),sizeof(r));
        if(r.sh_type!=SHT_RELA)continue;
        if(!span(r.sh_offset,r.sh_size,size)||r.sh_entsize!=sizeof(Elf64_Rela)||r.sh_size%sizeof(Elf64_Rela))return 0;
        Elf64_Shdr sy,st;if(!section(b,size,&e,r.sh_link,&sy)||sy.sh_type!=SHT_DYNSYM||sy.sh_entsize!=sizeof(Elf64_Sym)||sy.sh_size%sizeof(Elf64_Sym)||!section(b,size,&e,sy.sh_link,&st)||st.sh_type!=SHT_STRTAB)return 0;
        for(uint64_t j=0;j<r.sh_size;j+=sizeof(Elf64_Rela)){
            Elf64_Rela a;copy_at(&a,b,r.sh_offset+j,sizeof(a));
            if(ELF64_R_TYPE(a.r_info)!=R_AARCH64_JUMP_SLOT)continue;
            uint64_t k=ELF64_R_SYM(a.r_info);if(k>=sy.sh_size/sizeof(Elf64_Sym))return 0;
            Elf64_Sym s;copy_at(&s,b,sy.sh_offset+k*sizeof(s),sizeof(s));
            if(s.st_name>=st.sh_size)return 0;
            const char *name=(const char *)b+st.sh_offset+s.st_name;
            if(!memchr(name,0,st.sh_size-s.st_name))return 0;
            if(strcmp(name,symbol))continue;
            if(++matches!=1||a.r_addend||a.r_offset%sizeof(void *)||a.r_offset>LIMIT-sizeof(void *))return 0;
            slot=a.r_offset;
        }
    }
    if(matches!=1||!slot)return 0;
    unsigned mapped=0;
    for(unsigned i=0;i<e.e_phnum;i++){
        Elf64_Phdr p;copy_at(&p,b,e.e_phoff+(uint64_t)i*sizeof(p),sizeof(p));
        if(p.p_type==PT_LOAD&&(p.p_flags&PF_W)&&slot>=p.p_vaddr&&p.p_memsz>=sizeof(void *)&&slot-p.p_vaddr<=p.p_memsz-sizeof(void *))mapped++;
    }
    if(mapped!=1)return 0;
    *result=slot;return 1;
}
int cv49_bound_slot(const char *file,const char *symbol,void *base,void *expected){
    if(!file||!base||!expected)return 0;
    int fd=open(file,O_RDONLY|O_CLOEXEC|O_NOFOLLOW);if(fd<0)return 0;
    struct stat st;if(fstat(fd,&st)||!S_ISREG(st.st_mode)||st.st_size<(off_t)sizeof(Elf64_Ehdr)||st.st_size>LIMIT){close(fd);return 0;}
    size_t n=(size_t)st.st_size;void *b=mmap(NULL,n,PROT_READ,MAP_PRIVATE,fd,0);close(fd);
    if(b==MAP_FAILED)return 0;
    uint64_t offset=0;int ok=cv49_find_slot(b,n,symbol,&offset);munmap(b,n);
    if(!ok||offset>UINTPTR_MAX-(uintptr_t)base)return 0;
    void *actual;memcpy(&actual,(void *)((uintptr_t)base+offset),sizeof(actual));
    return actual==expected;
}
