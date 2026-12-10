import json
import tempfile
import unittest
from pathlib import Path
from notebook_audit import inspect

class CodeHashTests(unittest.TestCase):
    def test_code_hash_distinguishes_source_from_saved_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"demo.ipynb"
            cell={"cell_type":"code","source":["print(1)"],"execution_count":1,"outputs":[]}
            doc={"nbformat":4,"cells":[cell]}
            def save():
                path.write_text(json.dumps(doc),encoding="utf-8")
                return inspect(path)
            first=save()
            cell["outputs"]=[{"output_type":"stream","text":"1"}]
            cell["execution_count"]=2
            second=save()
            self.assertNotEqual(first["sha256"],second["sha256"])
            self.assertEqual(first["code_sha256"],second["code_sha256"])
            cell["source"]="print(1)"
            self.assertEqual(first["code_sha256"],save()["code_sha256"])
            cell["source"]="print(2)"
            self.assertNotEqual(first["code_sha256"],save()["code_sha256"])
