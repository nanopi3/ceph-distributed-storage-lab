import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from integrity import digest
class TestIntegrity(unittest.TestCase):
 def test_same_and_different(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/'a';b=Path(d)/'b';a.write_bytes(b'hello');b.write_bytes(b'hello');self.assertEqual(digest(a),digest(b));b.write_bytes(b'changed');self.assertNotEqual(digest(a),digest(b))
