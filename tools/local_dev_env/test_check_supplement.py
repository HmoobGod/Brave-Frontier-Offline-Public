import hashlib
import pathlib
import tempfile
import unittest
import zipfile
from check_supplement import verify

class SupplementTest(unittest.TestCase):
    def test_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            t, p = [pathlib.Path(d)/n for n in ('recovered.tsv','recovered.zip')]
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('a', b'abc')
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            header = f'CV107-R1\t{digest}\t{p.stat().st_size}\t1\n'
            row = 'a\t3\t'+hashlib.sha256(b'abc').hexdigest()+'\n'
            t.write_text(header+row)
            verify(t,p,digest,1)
            with self.assertRaises(ValueError): verify(t,p)
            t.write_text(header+row.replace('a\t3','a\t4'))
            with self.assertRaises(ValueError): verify(t,p,digest,1)
            t.write_text(header+row+row)
            with self.assertRaises(ValueError): verify(t,p,digest,1)
            t.write_text(header+row)
            p.unlink()
            with self.assertRaises(FileNotFoundError): verify(t,p,digest,1)

if __name__ == '__main__': unittest.main()
