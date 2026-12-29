import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"

class TestApp(unittest.TestCase):
    def test_workspace_navigation_and_flow(self):
        at = AppTest.from_file(str(APP),default_timeout=30).run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.metric),4)
        at.radio[0].set_value("Agent workspace").run()
        self.assertFalse(at.exception)
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertTrue(any("success" in c.value.lower() for c in at.caption))
        self.assertGreater(len(at.dataframe),0)
        at.radio[0].set_value("Evaluation").run()
        self.assertFalse(at.exception)
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[0].value,"19/19")
        at.radio[0].set_value("Knowledge base").run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.expander),4)
