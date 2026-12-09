import json
import tempfile
import unittest
import io
from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch
from notebook_audit import inspect, main

class AuditLimitTests(unittest.TestCase):
    def test_limit_and_batch_error(self):
        with tempfile.TemporaryDirectory() as d:
            good=Path(d)/"good.ipynb"
            bad=Path(d)/"bad.ipynb"
            good.write_text('{"nbformat":4,"cells":[]}')
            bad.write_text("broken")
            with self.assertRaisesRegex(ValueError,"size limit"):
                inspect(good,max_bytes=4)
            output=io.StringIO()
            with patch("sys.argv",["audit",str(bad),str(good)]),redirect_stdout(output):
                self.assertEqual(main(),1)
            rows=json.loads(output.getvalue())
            self.assertIn("audit_error",rows[0])
            self.assertEqual(rows[1]["code_cells"],0)
