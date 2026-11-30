import argparse,sys,os,pathlib as P,subprocess,json
p=argparse.ArgumentParser();p.add_argument('--root',type=P.Path,required=True);p.add_argument('--kit',type=P.Path,required=True);p.add_argument('--bundle',type=P.Path,required=True);p.add_argument('--probe',type=P.Path,required=True);p.add_argument('--guard',type=P.Path,required=True);p.add_argument('--receipt',type=P.Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.guard.resolve().parent));import private_probe as g
root,kit,bundle,probe=(x.resolve(strict=True) for x in (a.root,a.kit,a.bundle,a.probe));g.verify(bundle,g.PINS);g.verify(kit,g.BIONIC);g.guard_selftest()
for line in (kit/'SHA256SUMS').read_text().splitlines():
 h,n=line.split('  ',1);x=(kit/n).resolve(strict=True)
 if not x.is_relative_to(kit) or g.sha(x)!=h:raise RuntimeError('kit pin')
for n in ('save','scratch'):
 x=root/n;assert x.is_dir() and not x.is_symlink() and not any(x.iterdir());os.chown(x,65534,65534);os.chmod(x,0o700)
scratch=root/'scratch';cmd=[str(kit/'qemu-aarch64-static'),'-L',str(kit),'-E','ANDROID_ROOT=/system','-E','ANDROID_RUNTIME_ROOT=/apex/com.android.runtime','-E','ANDROID_TZDATA_ROOT=/apex/com.android.tzdata','-E','ANDROID_DATA='+str(scratch),'-E','LD_LIBRARY_PATH='+str(bundle)+':'+str(kit/'apex/com.android.runtime/lib64/bionic'),str(kit/'apex/com.android.runtime/bin/linker64'),str(probe),'--disposable-root',str(root)]
with open(str(a.receipt)+'.private.log','xb') as log:r=subprocess.run(cmd,cwd=scratch,env={'PATH':'/usr/bin:/bin','HOME':str(scratch),'LANG':'C','LC_ALL':'C','TMPDIR':str(scratch)},stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,preexec_fn=g.drop_and_guard,close_fds=True,timeout=180)
paths={'wallpaper.bin':'content/wallpaper/title_logo20151028.jpg','home.bin':'content/home/home_new_btn_menu3.png','alias.bin':'content/home/home_new_btn_menu3.png','mst.bin':'mst/Ver1002_B57MJYoF.dat'}
assert not (root/'game_content/content/home_new_btn_menu3.png').exists()
report={'exit':r.returncode,'probe_sha256':g.sha(probe),'network_guard':'PASS','assets':{},'alias_request':'/content/home_new_btn_menu3.png'}
for k,v in paths.items():
 f=scratch/k;orig=root/'game_content'/v
 if f.exists():report['assets'][k]={'bytes':f.stat().st_size,'same_sha256':g.sha(f)==g.sha(orig)}
report['partial_replacement_length_rejection_invalid_leaf_missing_preservation_pass']=r.returncode==0
report['no_temp_files']=not any(scratch.glob('.bf-download-*'))
with a.receipt.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
print(json.dumps(report,indent=2));assert r.returncode==0 and report['no_temp_files'] and len(report['assets'])==4 and all(v['same_sha256'] for v in report['assets'].values())
