from datetime import date
import unittest

from maintenance import TEAMS, Shift, forecast


class ForecastTests(unittest.TestCase):
    def test_dst_mismatch(self):
        pair = list(map(Shift.parse, TEAMS[1][1:]))
        slots = list(forecast(date(2027, 3, 8), pair))
        self.assertEqual(len(slots), 10)
        hours = [(end - start).total_seconds()/3600 for start, end in slots]
        self.assertEqual(hours, [3]*5 + [4]*5)

    def test_checked_in_report(self):
        from pathlib import Path
        start = date.fromisoformat(Path("meetings.md").read_text(encoding="utf-8").split("from ")[1][:10])
        for _, left, right in TEAMS:
            shifts = list(map(Shift.parse, (left,right)))
            for a,b in forecast(start, shifts):
                self.assertTrue(all(a.astimezone(s.zone).weekday() < 5 for s in shifts))
                self.assertGreaterEqual((b-a).total_seconds(), 1800)
