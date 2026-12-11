import hashlib, pathlib, tempfile, unittest, zipfile
from unittest.mock import patch
import private_package as p
class Test(unittest.TestCase):
 def test_bundle(self):
  with tempfile.TemporaryDirectory() as d:
   r=pathlib.Path(d);s=r/'shell.apk';b=r/'base.zip';x=r/'dlc.zip';o=r/'out.apk'
   with zipfile.ZipFile(s,'w') as z:z.writestr('AndroidManifest.xml',b'fixture');z.writestr('classes.dex',b'dex');z.writestr('lib/arm64-v8a/libfixture.so',b'lib')
   b.write_bytes(b'base');x.write_bytes(b'dlc');h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
   pack={k:(f.stat().st_size,h(f)) for k,f in zip(p.PACKS,(b,x))};original=p.entries(s)
   with patch.object(p,'PACKS',pack):
    with self.assertRaises(ValueError):p.package(s,b,x,o,'0'*64)
    with self.assertRaises(ValueError):p.package(s,b,b,o,h(s))
    self.assertFalse(o.exists());p.package(s,b,x,o,h(s));self.assertEqual({k:v for k,v in p.entries(o).items() if k in original},original)
    with self.assertRaises(ValueError):p.package(s,b,x,o,h(s))
    with self.assertRaises(ValueError):p.package(o,b,x,r/'bad.apk',h(o))
    self.assertFalse((r/'bad.apk').exists())
if __name__=='__main__':unittest.main()
