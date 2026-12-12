#!/usr/bin/env python3
"""CV85: correct trusted Android parent aliases without following child symlinks."""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve()
if '--existing' not in sys.argv[2:]:subprocess.run([sys.executable,str(here.parent/'cv84/prepare.py'),str(out)],check=True)
def edit(n,a,b):
 p=out/n;s=p.read_text();assert s.count(a)==1,(n,a,s.count(a));p.write_text(s.replace(a,b))
(out/'PrivatePath.java').write_bytes((here/'PrivatePath.java').read_bytes())
edit('EmbeddedOriginal.java','File original=PrivateInputs.root(c);','File original=PrivatePath.child(c.getFilesDir(),PrivateInputs.root(c).getName()).toFile();')
edit('EmbeddedOriginal.java','''PrivateInputs.check(Files.isDirectory(original.toPath(),LinkOption.NOFOLLOW_LINKS)
                &&original.toPath().toRealPath().equals(original.toPath()),"invalid existing original root");''','''PrivateInputs.check(PrivatePath.directory(original.toPath()),"invalid existing original root");''')
edit('RuntimeSupport.java','File shim=new File(app.getCodeCacheDir(),engine?"cv29-engine-adapter.dex":"cv29-adapter.dex");','File shim=PrivatePath.child(app.getCodeCacheDir(),engine?"cv29-engine-adapter.dex":"cv29-adapter.dex").toFile();')
edit('RuntimeSupport.java','shim.isFile()&&!shim.canWrite()&&shim.getCanonicalFile().equals(shim.getAbsoluteFile())','PrivatePath.regular(shim.toPath())&&!shim.canWrite()')
edit('RuntimeSupport.java','''File f=new File(app.getFilesDir(),"layout_home2.csv");
            if(f.isFile()&&f.getCanonicalFile().equals(f.getAbsoluteFile())&&f.length()==881)''','''File f=PrivatePath.child(app.getFilesDir(),"layout_home2.csv").toFile();
            if(PrivatePath.regular(f.toPath())&&f.length()==881)''')
for n in ('AndroidManifest.xml','WorkerEntry.java','MainActivity.java','build.sh'):
 p=out/n;s=p.read_text()
 for a,b in [('org.bravefrontier.cv84cache','org.bravefrontier.cv85paths'),('84001','85001'),('CV84','CV85')]:s=s.replace(a,b)
 p.write_text(s)
print('CV85: canonical trusted parent; original and adapter child symlinks still rejected; pins unchanged')
