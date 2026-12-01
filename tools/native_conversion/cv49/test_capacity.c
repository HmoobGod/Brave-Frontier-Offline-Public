#include "capacity.h"
#include <assert.h>
#include <elf.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
static unsigned checks;
#define CHECK(x) do{assert(x);checks++;}while(0)
static unsigned char image[2048];
static void fixture(void){
 memset(image,0,sizeof(image));
 Elf64_Ehdr e={0};memcpy(e.e_ident,ELFMAG,SELFMAG);e.e_ident[EI_CLASS]=ELFCLASS64;e.e_ident[EI_DATA]=ELFDATA2LSB;e.e_ident[EI_VERSION]=EV_CURRENT;e.e_version=EV_CURRENT;e.e_machine=EM_AARCH64;e.e_type=ET_DYN;e.e_ehsize=sizeof(e);e.e_shoff=128;e.e_shentsize=sizeof(Elf64_Shdr);e.e_shnum=4;e.e_phoff=64;e.e_phentsize=sizeof(Elf64_Phdr);e.e_phnum=1;memcpy(image,&e,sizeof(e));
 Elf64_Phdr p={.p_type=PT_LOAD,.p_flags=PF_R|PF_W,.p_vaddr=1024,.p_memsz=512};memcpy(image+64,&p,sizeof(p));
 Elf64_Shdr r={.sh_type=SHT_RELA,.sh_offset=512,.sh_size=sizeof(Elf64_Rela),.sh_entsize=sizeof(Elf64_Rela),.sh_link=2};memcpy(image+192,&r,sizeof(r));
 Elf64_Shdr sy={.sh_type=SHT_DYNSYM,.sh_offset=640,.sh_size=2*sizeof(Elf64_Sym),.sh_entsize=sizeof(Elf64_Sym),.sh_link=3};memcpy(image+256,&sy,sizeof(sy));
 Elf64_Shdr st={.sh_type=SHT_STRTAB,.sh_offset=768,.sh_size=16};memcpy(image+320,&st,sizeof(st));
 Elf64_Rela a={.r_offset=1024,.r_info=ELF64_R_INFO(1,R_AARCH64_JUMP_SLOT)};memcpy(image+512,&a,sizeof(a));
 Elf64_Sym s={.st_name=1};memcpy(image+640+sizeof(s),&s,sizeof(s));memcpy(image+769,"capability",11);
}
int main(int argc,char **argv){
 CHECK(cv49_capacity_policy(4,1,1)==0);CHECK(cv49_capacity_policy(3,1,1)==0);CHECK(cv49_capacity_policy(7,1,1)==0);CHECK(cv49_capacity_policy(8,1,1)==1);CHECK(cv49_capacity_policy(4,0,1)==-1);CHECK(cv49_capacity_policy(4,1,0)==-1);CHECK(cv49_capacity_policy(2,1,1)==-1);CHECK(cv49_capacity_policy(65,1,1)==-1);
 uint64_t slot=0;fixture();CHECK(cv49_find_slot(image,sizeof(image),"capability",&slot)&&slot==1024);CHECK(!cv49_find_slot(image,sizeof(image),"absent",&slot));CHECK(!cv49_find_slot(image,80,"capability",&slot));CHECK(!cv49_find_slot(image,sizeof(image),NULL,&slot));
 fixture();image[EI_CLASS]=ELFCLASS32;CHECK(!cv49_find_slot(image,sizeof(image),"capability",&slot));
 fixture();image[EI_DATA]=ELFDATA2MSB;CHECK(!cv49_find_slot(image,sizeof(image),"capability",&slot));
 fixture();Elf64_Rela a={.r_offset=1025,.r_info=ELF64_R_INFO(1,R_AARCH64_JUMP_SLOT)};memcpy(image+512,&a,sizeof(a));CHECK(!cv49_find_slot(image,sizeof(image),"capability",&slot));
 fixture();a.r_offset=1024;a.r_addend=1;memcpy(image+512,&a,sizeof(a));CHECK(!cv49_find_slot(image,sizeof(image),"capability",&slot));
 fixture();a.r_addend=0;a.r_info=ELF64_R_INFO(2,R_AARCH64_JUMP_SLOT);memcpy(image+512,&a,sizeof(a));CHECK(!cv49_find_slot(image,sizeof(image),"capability",&slot));
 fixture();memset(image+769,'x',15);CHECK(!cv49_find_slot(image,sizeof(image),"capability",&slot));
 fixture();Elf64_Phdr p={.p_type=PT_LOAD,.p_flags=PF_R,.p_vaddr=1024,.p_memsz=512};memcpy(image+64,&p,sizeof(p));CHECK(!cv49_find_slot(image,sizeof(image),"capability",&slot));
 fixture();Elf64_Shdr r={.sh_type=SHT_RELA,.sh_offset=512,.sh_size=2*sizeof(Elf64_Rela),.sh_entsize=sizeof(Elf64_Rela),.sh_link=2};memcpy(image+192,&r,sizeof(r));memcpy(image+512+sizeof(a),image+512,sizeof(a));CHECK(!cv49_find_slot(image,sizeof(image),"capability",&slot));
 fixture();char path[]="/tmp/cv49-capacity-XXXXXX";int fd=mkstemp(path);assert(fd>=0);assert(write(fd,image,sizeof(image))==(ssize_t)sizeof(image));assert(!close(fd));void *expected=image;memcpy(image+1024,&expected,sizeof(expected));CHECK(cv49_bound_slot(path,"capability",image,expected));CHECK(!cv49_bound_slot(path,"capability",image,image+1));CHECK(!cv49_bound_slot(path,"absent",image,expected));unlink(path);
 if(argc==2){FILE *f=fopen(argv[1],"rb");assert(f);assert(!fseek(f,0,SEEK_END));long n=ftell(f);assert(n>0);rewind(f);unsigned char *buf=malloc((size_t)n);assert(buf&&fread(buf,1,(size_t)n,f)==(size_t)n);fclose(f);CHECK(cv49_find_slot(buf,(size_t)n,"_ZN11CommonUtils25isCanSimultaneousDownloadEv",&slot));printf("Private original exact relocation found: 0x%llx\n",(unsigned long long)slot);free(buf);}
 printf("%u CV49 capacity and relocation checks PASS\n",checks);return 0;
}
