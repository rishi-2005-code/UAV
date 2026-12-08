import json
import hashlib
import tempfile
import unittest
from pathlib import Path
from notebook_audit import inspect

class NotebookAuditTests(unittest.TestCase):
    def test_counts_and_reports_errors_without_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"demo.ipynb"
            path.write_text(json.dumps({"nbformat":4,"cells":[
                {"cell_type":"markdown","source":["description"]},
                {"cell_type":"code","source":["raise RuntimeError()","\n/kaggle/input"],"execution_count":1,
                 "outputs":[{"output_type":"error","ename":"RuntimeError"}]},
                {"cell_type":"code","source":"print('not executed')","execution_count":None,"outputs":[]}
            ]}))
            report=inspect(path)
            self.assertEqual(report["code_cells"],2)
            self.assertEqual(report["executed_cells"],1)
            self.assertEqual(report["saved_output_cells"],1)
            self.assertEqual(report["saved_errors"],[{"cell":2,"error_type":"RuntimeError"}])
            self.assertEqual(report["external_paths"],["/kaggle/input"])
    def test_invalid_notebook(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"invalid.ipynb"
            path.write_text("{}")
            with self.assertRaises(ValueError): inspect(path)
    def test_fingerprint_and_orphaned_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"demo.ipynb"
            doc={"nbformat":4,"cells":[{"cell_type":"code","source":"print(1)","execution_count":None,"outputs":[{"output_type":"stream","text":"1"}]}]}
            path.write_text(json.dumps(doc))
            report=inspect(path)
            self.assertEqual(report["sha256"],hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertEqual(report["outputs_without_execution_count"],[1])
            doc["cells"][0]["source"]="print(2)"
            path.write_text(json.dumps(doc))
            self.assertNotEqual(report["sha256"],inspect(path)["sha256"])

    def test_malformed_notebook_structures(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"invalid.ipynb"
            for cells in ([None],[{"cell_type":"code","source":[1]}],[{"cell_type":"code","outputs":[None]}],[{"cell_type":"code","execution_count":True}]):
                path.write_text(json.dumps({"nbformat":4,"cells":cells}))
                with self.assertRaises(ValueError): inspect(path)
