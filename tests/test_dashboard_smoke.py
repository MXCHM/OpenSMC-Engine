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
    def test_analysis_action(self):
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest
        root=Path(__file__).resolve().parents[1]
        rows=[]
        for i in range(500):
            price=100+(i%20)
            rows.append([i*3600000,price,price+2,price-2,price+1,100])
        with patch("opensmc.market.fetch_candles",return_value=rows):
            app=AppTest.from_file(str(root/"app.py"),default_timeout=60).run()
            next(b for b in app.button if b.label=="Анализ").click().run()
            self.assertEqual(len(app.exception),0,str(app.exception))
            self.assertEqual(len(app.error),0,str(app.error))
            self.assertTrue(any(m.label=="Последняя цена закрытия" for m in app.metric))

    def test_research_walkforward_action(self):
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest
        root=Path(__file__).resolve().parents[1]
        rows=[[i*3600000,100,101,99,100,1] for i in range(160)]
        with patch("opensmc.archive.load_history",return_value=rows):
            app=AppTest.from_file(str(root/"pages"/"5_Research_Lab.py"),default_timeout=30).run()
            next(n for n in app.number_input if n.label.startswith("Обучающее")).set_value(100)
            next(n for n in app.number_input if n.label.startswith("Тестовое")).set_value(30)
            next(b for b in app.button if b.label=="Тестировать локальную историю").click().run()
            self.assertEqual(len(app.exception),0,str(app.exception))
            self.assertEqual(len(app.error),0,str(app.error))
            self.assertTrue(any("Позиции переходят" in c.value for c in app.caption))
            self.assertEqual(len(app.dataframe[0].value),2)
