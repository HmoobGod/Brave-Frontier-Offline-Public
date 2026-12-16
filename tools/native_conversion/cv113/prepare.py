#!/usr/bin/env python3
"""CV113: remove radio-mode launch gate; native full story skip, preserve touch fix."""
import pathlib, shutil, subprocess, sys
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]: subprocess.run([sys.executable,str(here.parent/'cv112/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
edit('PrivateInputs.java','import android.provider.Settings;\n','')
edit('PrivateInputs.java','        check(Settings.Global.getInt(c.getContentResolver(),Settings.Global.AIRPLANE_MODE_ON,0)==1,"enable airplane mode and switch Wi-Fi off first");','        // Device radio mode is not an offline isolation boundary. INTERNET remains denied.')
for n in ('cv113_policy.h','cv113_fullskip.inc'):shutil.copyfile(here/n,out/n)
edit('cv112_native.inc','__attribute__((visibility("default"),noinline)) void cv112_process(void*)','static void cv113_before_process(void*,void*);\n__attribute__((visibility("default"),noinline)) void cv112_process(void*)')
# Retain the exact original process call but replace dialogue automation with full-skip.
p=out/'cv112_native.inc';s=p.read_text();start=s.index(' if(cv112_skip_ready&&self&&armed');end=s.index(' cv112_original_process(self);',start);assert 'cv112_set_skip(self,1)' in s[start:end];s=s[:start]+' cv113_before_process(self,__builtin_extract_return_addr(__builtin_return_address(0)));\n'+s[end:];s=s.replace('cv112_skip_ready,cv112_view_ready,cv112_skip_reported','cv112_skip_ready,cv112_view_ready');s=s.replace('PASS CV112: native script auto-skip profile and relocation bound','PASS CV112: original script processor profile and relocation bound');p.write_text(s+'\n#include "cv113_fullskip.inc"\n')
edit('route.c',' if(!cv112_bind(game))return 13;',' if(!cv112_bind(game)||!cv113_bind(game))return 13;')
edit('build.sh','"$here/cv112_native.inc" "$here/cv112_policy.h"','"$here/cv112_native.inc" "$here/cv112_policy.h" "$here/cv113_fullskip.inc" "$here/cv113_policy.h"')
# Adapter DEX bytes are unchanged; leave existing CV112 versioned cache intact.
for n in ('AndroidManifest.xml','MainActivity.java','WorkerEntry.java','build.sh'):
 p=out/n;s=p.read_text();assert 'CV112' in s;p.write_text(s.replace('CV112','CV113').replace('112001','113001'))
print('CV113 radio-state gate removed; INTERNET still denied; original full story skip and accepted viewport preserved')
