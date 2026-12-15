import unittest
from datetime import datetime, timezone
from opensmc.sessions import active_sessions

def ms(month,day,hour,minute=0):
    return int(datetime(2026,month,day,hour,minute,tzinfo=timezone.utc).timestamp()*1000)

class SessionTests(unittest.TestCase):
    def test_winter_london(self):
        self.assertIn("london",active_sessions(ms(1,15,7)))
        self.assertNotIn("london",active_sessions(ms(1,15,10)))
    def test_summer_london(self):
        self.assertIn("london",active_sessions(ms(7,15,6)))
        self.assertNotIn("london",active_sessions(ms(7,15,9)))
    def test_asia(self):
        self.assertIn("asia",active_sessions(ms(1,15,1)))
        self.assertNotIn("asia",active_sessions(ms(1,15,5)))
