import json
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
