import unittest
from importlib.util import find_spec
from pathlib import Path

@unittest.skipUnless(find_spec("streamlit"),"Streamlit optional dependency unavailable")
class DashboardSmokeTests(unittest.TestCase):
    def test_dashboard(self):
        from streamlit.testing.v1 import AppTest
        root=Path(__file__).resolve().parents[1]
        for path in [root/"app.py",*sorted((root/"pages").glob("*.py"))]:
            with self.subTest(page=path.name):
                app=AppTest.from_file(str(path),default_timeout=30).run()
                self.assertEqual(len(app.exception),0,str(app.exception))
