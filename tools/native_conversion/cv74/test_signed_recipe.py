import hashlib,json,pathlib,tempfile,unittest,zipfile
from signed_recipe import make,restore,sha
from large_classic import validate_classic
class Test(unittest.TestCase):
 def test_restore(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);a=p/'fixture.apk';b=p/'base';x=p/'dlc';i=p/'index';b.write_bytes(b'B'*31);x.write_bytes(b'D'*41);i.write_bytes(b'I'*71)
   names=['assets/offline-packs/base.zip','assets/offline-packs/dlc.zip','assets/offline-bulk/bulk-index.bin'];sources=[b,x,i];rows=[]
   with zipfile.ZipFile(a,'w') as z:
    z.writestr('AndroidManifest.xml',b'fixture');z.writestr('classes.dex',b'fixture dex')
    for name,f in zip(names,sources):z.write(f,name,compress_type=zipfile.ZIP_STORED);rows.append({'name':name,'size':f.stat().st_size,'sha256':sha(f)})
   v=p/'verification.json';v.write_text(json.dumps({'bytes':a.stat().st_size,'sha256':sha(a),'payload_metadata':rows}));validate_classic(a)
   r=p/'recipe';make(a,v,r);o=p/'restored.apk';self.assertEqual(restore(r,b,x,i,p,o),sha(a));self.assertEqual(a.read_bytes(),o.read_bytes())
   with self.assertRaises(ValueError):restore(r,b,x,i,p,o)
   b.write_bytes(b'C'*31)
   with self.assertRaises(ValueError):restore(r,b,x,i,p,p/'bad.apk')
   self.assertFalse((p/'bad.apk').exists());b.write_bytes(b'B'*31)
   s=r/'skeleton.bin';s.write_bytes(s.read_bytes()+b'x')
   with self.assertRaises(ValueError):restore(r,b,x,i,p,p/'bad2.apk')
   self.assertFalse((p/'bad2.apk').exists())
 def test_classic(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'a.zip'
   with zipfile.ZipFile(p,'w',allowZip64=True) as z:
    with z.open('small','w',force_zip64=True) as f:f.write(b'abc')
   with self.assertRaises(ValueError):validate_classic(p)
if __name__=='__main__':unittest.main()
