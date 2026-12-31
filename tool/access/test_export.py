"""Test the static gate using only temporary, synthetic pages."""
import tempfile
import unittest
import secrets
from pathlib import Path
from lock import export

class TestReader(unittest.TestCase):
    def test_closed_build_and_rotation(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            plain=root/'build/html'
            site=root/'build/protected'
            marker=secrets.token_bytes(32)
            paths=['index.html','nested/guide.html','_images/demo.png','_sources/guide.md.txt','searchindex.js','report.pdf']
            for item in paths:
                file=plain/item
                file.parent.mkdir(parents=True,exist_ok=True)
                file.write_bytes(marker)
            for pw in ('','short'):
                with self.assertRaises(ValueError):
                    export(root,pw)
            self.assertFalse(site.exists())
            first=secrets.token_urlsafe(24)
            self.assertEqual(export(root,first),len(paths))
            for item in paths[2:]:
                self.assertFalse((site/item).exists())
            self.assertIn('../_access/gate.js',(site/'nested/guide.html').read_text('utf8'))
            for file in site.rglob('*'):
                if file.is_file():
                    self.assertNotIn(marker,file.read_bytes())
                    self.assertNotIn(first.encode(),file.read_bytes())
            salt=site/'_access/site.json'
            old=salt.read_bytes()
            (plain/'nested/guide.html').unlink()
            self.assertEqual(export(root,secrets.token_urlsafe(24)),len(paths)-1)
            self.assertNotEqual(salt.read_bytes(),old)
            self.assertFalse((site/'nested/guide.html').exists())

if __name__=='__main__':
    unittest.main()
