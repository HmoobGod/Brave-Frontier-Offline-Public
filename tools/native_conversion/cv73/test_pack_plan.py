import pathlib, unittest, tempfile, zipfile, hashlib
from unittest.mock import patch
import private_bulk_package as p
class PlanTest(unittest.TestCase):
    def test_shards(self):
        pins=[('base',None,20,''),('dlc',None,30,''),('index',None,10,''),('b',None,50,''),('c',None,40,''),('a',None,50,''),('d',None,12,'')]
        g=p.shards(pins,100)
        self.assertEqual(g[0],pins[:3]);self.assertEqual(sorted(x[0] for a in g for x in a),sorted(x[0] for x in pins));self.assertTrue(all(sum(x[2] for x in a)<=100 for a in g));self.assertEqual(g,p.shards(pins,100))
        with self.assertRaises(ValueError):p.shards(pins,59)
        with self.assertRaises(ValueError):p.shards(pins+[('bad',None,101,'')],100)
    def test_classic_package(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d);shell=root/'shell.apk';out=root/'out.apk';b=root/'base.zip';b.write_bytes(b'base')
            with zipfile.ZipFile(shell,'w') as z:z.writestr('AndroidManifest.xml',b'manifest');z.writestr('classes.dex',b'dex')
            h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
            pins=[('assets/offline-packs/base.zip',b,4,h(b))]
            with patch.object(p,'plan',return_value=pins):
                p.package(shell,b,b,b,root,out,h(shell))
                with zipfile.ZipFile(out) as z:self.assertEqual(z.read(pins[0][0]),b'base');self.assertEqual(z.read('classes.dex'),b'dex')
                with self.assertRaises(ValueError):p.package(shell,b,b,b,root,out,h(shell))
            with patch.object(p,'plan',return_value=[('assets/offline-packs/base.zip',b,zipfile.ZIP64_LIMIT,h(b))]):
                with self.assertRaisesRegex(ValueError,'budget'):p.package(shell,b,b,b,root,root/'bad.apk',h(shell))
if __name__=='__main__':unittest.main()
